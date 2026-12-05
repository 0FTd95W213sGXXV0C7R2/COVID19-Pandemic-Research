"""Offline integration tests for the actual archive CLI."""
import unittest, tempfile, json, hashlib, sys, io, zipfile
from pathlib import Path
from unittest.mock import patch
import a03_dpc_archive as archive

class ArchiveTest(unittest.TestCase):
    def test_resume_and_reject(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            out=root/"out"; out.mkdir()
            b=io.BytesIO()
            with zipfile.ZipFile(b,"w") as z:
                z.writestr("xl/workbook.xml","<workbook/>")
            data=b.getvalue()
            target=out/"test.xlsx"; target.write_bytes(data)
            manifest=root/"input.json"
            manifest.write_text(json.dumps({"records":[{"url":"https://www.mhlw.go.jp/test.xlsx","bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}]}))
            with patch.object(sys,"argv",["archive","--manifest",str(manifest),"--output",str(out)]), patch.object(archive.urllib.request,"urlopen",side_effect=AssertionError("network forbidden")):
                archive.main()
                saved=(out/"archive_manifest.json").read_bytes()
                archive.main()
                self.assertEqual(saved,(out/"archive_manifest.json").read_bytes())
                target.write_bytes(b"corrupt")
                with self.assertRaises(ValueError): archive.main()
                self.assertEqual(target.read_bytes(),b"corrupt")
                self.assertEqual(saved,(out/"archive_manifest.json").read_bytes())

if __name__=="__main__": unittest.main()
