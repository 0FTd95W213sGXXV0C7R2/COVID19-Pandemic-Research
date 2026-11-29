"""Transcribe the government chronology from local official files (PyMuPDF)."""
import argparse
import csv
import re
import subprocess
from pathlib import Path

PREFECTURE = re.compile(r'[\u4e00-\u9fff]{2,3}[都道府県]')
RANGE = re.compile(r'(\d+)/(\d+)～(\d+)/(\d+)')


def extract(source_dir):
    import fitz

    observations = {}
    with fitz.open(source_dir / 'chr22_4-1.pdf') as document:
        for page in list(document)[1:5]:
            spans = [span for block in page.get_text('dict')['blocks'] if 'lines' in block
                     for line in block['lines'] for span in line['spans']]
            names = [span for span in spans if PREFECTURE.fullmatch(span['text'].strip())]
            prefectures = {span['text'].strip() for span in names}
            if len(names) != 47 or len(prefectures) != 47:
                raise ValueError(f'Unexpected prefecture headings on PDF page {page.number+1}')
            for span in spans:
                match = RANGE.fullmatch(span['text'].strip())
                if not match:
                    continue
                y = span['origin'][1]
                nearest = min(names, key=lambda name: abs(name['origin'][1] - y))
                if abs(nearest['origin'][1] - y) >= 4 or span['color'] not in (0, 0xFFFFFF):
                    raise ValueError(f'Unexpected chart layout: {span}')
                year = 2021 if page.number < 4 else 2022
                # The legend marks emergency bars red with white text, priority bars with black text.
                kind = 'emergency' if span['color'] == 0xFFFFFF else 'priority'
                a, b, c, d = map(int, match.groups())
                key = (f'{kind}_{year}', nearest['text'].strip(), f'{year}-{a:02}-{b:02}', f'{year}-{c:02}-{d:02}')
                observations.setdefault(key, []).append(str(page.number + 102))
    rows = [(*key, 'CAO2022', ';'.join(pages)) for key, pages in observations.items()]

    mlit = (source_dir / 'nt102000.html').read_text(encoding='utf-8')
    first = set('埼玉県 千葉県 東京都 神奈川県 大阪府 兵庫県 福岡県'.split())
    last = set('北海道 埼玉県 千葉県 東京都 神奈川県'.split())
    middle = set('京都府 大阪府 兵庫県'.split())
    for token in ('4月7日から5月6日', '4月16日の第29回', '5月14日、第34回', '5月21日の第35回', '5月25日の第36回',
                  '埼玉県、千葉県、東京都、神奈川県、大阪府、兵庫県及び福岡県',
                  '北海道、埼玉県、千葉県、東京都、神奈川県、京都府、大阪府及び兵庫県'):
        if token not in mlit:
            raise ValueError(f'Unexpected MLIT text: {token}')
    for prefecture in prefectures:
        start = '2020-04-07' if prefecture in first else '2020-04-16'
        release_day = 25 if prefecture in last else 21 if prefecture in middle else 14
        rows.append(('emergency_2020', prefecture, start, f'2020-05-{release_day}', 'MLIT2020', '§2（7）'))

    gifu = subprocess.check_output(['pdftotext', '-f', '2', '-l', '2', '-layout',
                                    source_dir / '000810687.pdf', '-'], text=True)
    if '岐阜県' not in gifu or '令和３年５月９日～令和３年６月20日' not in gifu:
        raise ValueError('Gifu exception cannot be checked in the MHLW source')
    rows.append(('priority_2021', '岐阜県', '2021-05-09', '2021-06-20', 'MHLW2021', 'p.2 岐阜県'))
    return sorted(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source_dir', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    rows = extract(args.source_dir)
    with args.output.open('w', encoding='utf-8', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(['series', 'prefecture', 'start_date', 'end_date', 'source_id', 'locator'])
        writer.writerows(rows)
