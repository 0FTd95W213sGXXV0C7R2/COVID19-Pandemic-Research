import csv, gzip
from pathlib import Path
from urllib.parse import unquote
ROOT=Path(__file__).resolve().parents[1]
PREFIX='https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/'
def iter_rows(item_id):
    with (ROOT/'management/MASTER_DATA_CATALOG.csv').open(encoding='utf-8-sig',newline='') as f:
        matches=[r for r in csv.DictReader(f) if r['項目ID']==item_id]
    if len(matches)!=1: raise ValueError('Unknown or duplicate item')
    url=matches[0]['統一CSV URL']
    if not url.startswith(PREFIX): raise ValueError('Unregistered local collection URL')
    path=(ROOT/unquote(url[len(PREFIX):])).resolve()
    if not path.is_relative_to(ROOT.resolve()): raise ValueError('Unsafe catalog path')
    op=gzip.open if path.suffix=='.gz' else open
    with op(path,'rt',encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f,strict=True)
        if len(reader.fieldnames or [])!=27: raise ValueError('Not canonical CSV')
        yield from reader
