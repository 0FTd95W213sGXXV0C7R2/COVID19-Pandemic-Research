"""Verify saved C02-4 keys and comparisons offline. No workbook execution or network."""
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDITS = ROOT / 'data' / 'audits'
data = json.loads((AUDITS / 'CODEX_C02_4_384_20261214.json').read_bytes())
api = json.loads((AUDITS / data['api_audit']).read_bytes())
expected = {}
for sector in api['sector_series']:
    for x in sector['rows']:
        t = x['time']
        key = t[:4] + '-' + t[6:8] + '|' + x['industry']
        assert key not in expected and x['unit'] == '万人'
        assert (x['sex'], x['employment'], x['leave']) == ('0', '00', '01')
        expected[key] = (t, x['value'], sector['api_response_sha256'])
seen = set()
sources = {}
for r in data['records']:
    key = r['key']
    assert key not in seen and (r['time'], r['api'], r['reference']) == expected[key]
    seen.add(key)
    delta = int(r['api']) - int(r['raw'])
    assert r['api_minus_source'] == delta
    assert r['classification'] == ('vintage_difference_cause_hold' if delta else 'exact')
    if r['source'] not in sources:
        sources[r['source']] = json.loads((AUDITS / r['source']).read_bytes())
    src = sources[r['source']]
    if 'pointer' in r:
        for token in r['pointer'].strip('/').split('/'):
            src = src[int(token)] if isinstance(src, list) else src[token]
        fields = ('pdf_published_2021_value','pdf_value','pdf_literal','original_value',
                  'original_string','originalRaw','original')
        assert any(src.get(k) == r['raw'] for k in fields)
    else:
        month, code = key.split('|')
        old = month.startswith('2017')
        catalog = src['originals'] if old else src['newer_publication_scope']['months']
        entry, = [x for x in catalog if x['month'] == month]
        assert r['url'] == entry['official_url']
        if old:
            for field in ('originalSha256', 'provenanceSha256'):
                assert r[field] == entry[field]
        assert r['a1'] == ('N' if old else 'P') + dict(zip(('00','10','67','78'),('15','25','82','93')))[code]
        assert r['headers']['N7' if old else 'P9'] == '休業者'
        if 'local_original' in r:
            path = ROOT / r['local_original']
            assert hashlib.sha256(path.read_bytes()).hexdigest() == r['originalSha256']
            meta = path.with_suffix('.json').read_bytes()
            assert hashlib.sha256(meta).hexdigest() == r['provenanceSha256']
            assert json.loads(meta)['sourceURL'] == r['url']
assert seen == expected.keys() and len(seen) == 384
counts = Counter(x['classification'] for x in data['records'])
assert counts == data['counts'] == {'exact':345, 'vintage_difference_cause_hold':39}
print(len(seen), dict(counts))
