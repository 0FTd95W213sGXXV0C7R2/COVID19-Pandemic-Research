/* Standalone XLSX (ZIP/DEFLATE/XML) reader for reproducible FDMA source audits.
 * Zero dependencies; evaluated in a JavaScript runtime by the research pipeline.
 * Invalid compressed payloads, duplicated ZIP entries and size mismatches fail closed.
 */
const FDMA_XLSX = (() => {
  const alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
  const lut = {};
  for (let i = 0; i < alphabet.length; i++) lut[alphabet[i]] = i;

  function base64Bytes(s) {
    s = s.replace(/\s/g, "");
    const out = new Uint8Array(Math.floor(s.length * 3 / 4));
    let k = 0;
    for (let i = 0; i < s.length; i += 4) {
      const a = lut[s[i]], b = lut[s[i+1]], c = lut[s[i+2]], d = lut[s[i+3]];
      if (a === undefined || b === undefined) throw Error("Invalid base64");
      out[k++] = (a << 2) | (b >> 4);
      if (s[i+2] !== "=") out[k++] = ((b & 15) << 4) | (c >> 2);
      if (s[i+3] !== "=") out[k++] = ((c & 3) << 6) | d;
    }
    return out.slice(0, k);
  }

  function utf8(bytes) {
    const chunks = [], chars = [];
    for (let i = 0; i < bytes.length;) {
      let b = bytes[i++], u;
      if (b < 128) u = b;
      else if (b < 224) u = ((b & 31) << 6) | (bytes[i++] & 63);
      else if (b < 240) u = ((b & 15) << 12) | ((bytes[i++] & 63) << 6) | (bytes[i++] & 63);
      else {
        let cp = ((b & 7) << 18) | ((bytes[i++] & 63) << 12) | ((bytes[i++] & 63) << 6) | (bytes[i++] & 63);
        cp -= 65536;
        chars.push(String.fromCharCode(0xD800 + (cp >> 10)));
        u = 0xDC00 + (cp & 1023);
      }
      chars.push(String.fromCharCode(u));
      if (chars.length > 2048) { chunks.push(chars.join("")); chars.length = 0; }
    }
    return chunks.join("") + chars.join("");
  }

  const lenBase = [3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
  const lenExtra = [0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
  const distBase = [1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
  const distExtra = [0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];

  function inflateRaw(data, expected) {
    if (expected > 30000000) throw Error("ZIP entry size limit");
    let at = 0, bits = 0, register = 0, used = 0, done;
    const out = new Uint8Array(expected + 16);
    function read(n) {
      while (bits < n) {
        if (at >= data.length) throw Error("Truncated deflate");
        register |= data[at++] << bits;
        bits += 8;
      }
      const result = register & ((1 << n) - 1);
      register >>>= n;
      bits -= n;
      return result;
    }
    function huffman(lengths) {
      const counts = new Int32Array(16), next = new Int32Array(16);
      const table = Array.from({ length: 16 }, () => new Map());
      for (const n of lengths) if (n) counts[n]++;
      let code = 0;
      for (let n = 1; n <= 15; n++) { code = (code + counts[n-1]) * 2; next[n] = code; }
      for (let i = 0; i < lengths.length; i++) if (lengths[i]) table[lengths[i]].set(next[lengths[i]]++, i);
      return table;
    }
    function symbol(table) {
      let code = 0;
      for (let n = 1; n <= 15; n++) {
        code = (code << 1) | read(1);
        if (table[n].has(code)) return table[n].get(code);
      }
      throw Error("Invalid Huffman symbol");
    }
    do {
      done = read(1);
      const type = read(2);
      if (type === 0) {
        if (bits % 8) read(bits % 8);
        const count = read(16);
        read(16);
        for (let i = 0; i < count; i++) out[used++] = read(8);
        continue;
      }
      let literalTree, distanceTree;
      if (type === 1) {
        literalTree = huffman(Array.from({length: 288}, (_, i) => i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8));
        distanceTree = huffman(Array(32).fill(5));
      } else if (type === 2) {
        const nLit = read(5) + 257, nDist = read(5) + 1, nCodes = read(4) + 4;
        const order = [16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];
        const clens = Array(19).fill(0);
        for (let i = 0; i < nCodes; i++) clens[order[i]] = read(3);
        const codes = huffman(clens), combined = [];
        while (combined.length < nLit + nDist) {
          const s = symbol(codes);
          if (s < 16) combined.push(s);
          else {
            let n = s === 16 ? read(2) + 3 : s === 17 ? read(3) + 3 : read(7) + 11;
            const value = s === 16 ? combined.at(-1) : 0;
            while (n--) combined.push(value);
          }
        }
        literalTree = huffman(combined.slice(0, nLit));
        distanceTree = huffman(combined.slice(nLit));
      } else throw Error("Reserved DEFLATE block");
      while (true) {
        const s = symbol(literalTree);
        if (s < 256) { out[used++] = s; continue; }
        if (s === 256) break;
        const j = s - 257, size = lenBase[j] + read(lenExtra[j]);
        const di = symbol(distanceTree), delta = distBase[di] + read(distExtra[di]);
        if (!Number.isFinite(delta) || delta > used) throw Error("Invalid back reference");
        for (let i = 0; i < size; i++) { out[used] = out[used - delta]; used++; }
      }
    } while (!done);
    if (used !== expected) throw Error("Inflated size mismatch " + used + "/" + expected);
    return out.slice(0, used);
  }

  const unescapeXml = text => text.replace(/&(#x[0-9a-fA-F]+|#[0-9]+|amp|lt|gt|quot|apos);/g, (_, e) =>
    e === "amp" ? "&" : e === "lt" ? "<" : e === "gt" ? ">" :
    e === "quot" ? '"' : e === "apos" ? "'" : String.fromCodePoint(e.startsWith("#x") ? parseInt(e.slice(2),16) : parseInt(e.slice(1),10)));
  
  function read(base64) {
    const data = base64Bytes(base64);
    const u16 = i => data[i] | (data[i+1] << 8);
    const u32 = i => (data[i] | data[i+1]<<8 | data[i+2]<<16 | data[i+3]<<24) >>> 0;
    let end = -1;
    for (let i = data.length - 22; i >= Math.max(0,data.length-65557); i--) if (u32(i) === 0x06054b50) { end=i; break; }
    if (end < 0) throw Error("ZIP end record missing");
    const entries = {};
    let cursor = u32(end+16);
    while (u32(cursor) === 0x02014b50) {
      const n=u16(cursor+28), ex=u16(cursor+30), c=u16(cursor+32);
      const name=String.fromCharCode(...data.slice(cursor+46,cursor+46+n));
      if (entries[name]) throw Error("Duplicate ZIP entry " + name);
      entries[name]={offset:u32(cursor+42),compressed:u32(cursor+20),size:u32(cursor+24),method:u16(cursor+10)};
      cursor += 46+n+ex+c;
    }
    function entry(name) {
      const f=entries[name];
      if (!f) throw Error("Missing XLSX component " + name);
      const start=f.offset;
      if (u32(start)!==0x04034b50) throw Error("Bad local ZIP header");
      const off=start+30+u16(start+26)+u16(start+28);
      const payload=data.slice(off,off+f.compressed);
      return utf8(f.method===8 ? inflateRaw(payload,f.size) : f.method===0 ? payload : (()=>{throw Error("Unsupported compression")})());
    }
    const strings=[...entry("xl/sharedStrings.xml").matchAll(/<si>([\s\S]*?)<\/si>/g)].map(m =>
      unescapeXml([...m[1].replace(/<rPh\b[\s\S]*?<\/rPh>/g,"").matchAll(/<t(?: [^>]*)?>([\s\S]*?)<\/t>/g)].map(t=>t[1]).join("")));
    function parseSheet(num) {
      const xml=entry("xl/worksheets/sheet"+num+".xml"), rows=[];
      for (const rowMatch of xml.matchAll(/<row\b[^>]*r="(\d+)"[^>]*>([\s\S]*?)<\/row>/g)) {
        const r=+rowMatch[1], cells={};
        for (const match of rowMatch[2].matchAll(/<c\b([^>]*)>([\s\S]*?)<\/c>/g)) {
          const attrs=match[1];
          const col=attrs.match(/\br="([A-Z]+)(\d+)"/);
          if (!col) continue;
          const type=attrs.match(/\bt="([^"]+)"/)?.[1]||"n";
          const raw=match[2].match(/<v>([\s\S]*?)<\/v>/)?.[1];
          const inline=match[2].match(/<is>[\s\S]*?<t>([\s\S]*?)<\/t>[\s\S]*?<\/is>/)?.[1];
          if (raw===undefined && inline===undefined) continue;
          const value=raw===undefined ? unescapeXml(inline) : type==="s" ? strings[+raw] : unescapeXml(raw);
          cells[col[1]]={value,type,raw:raw??null};
        }
        rows[r]=cells;
      }
      return rows;
    }
    return { entries: Object.keys(entries), sharedCount: strings.length, strings, sheets:[null,parseSheet(1),parseSheet(2),parseSheet(3),parseSheet(4)] };
  }
  return {read};
})();