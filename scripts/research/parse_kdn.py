"""Parse the JPT lists of private HEIs approved (AKTIF) / no longer approved (TIDAK AKTIF) to recruit international
students. Uses the PDF's ruled table cells (pdfplumber extract_tables), which keeps each institution's name in its
own cell. Usage: parse_kdn.py <pdf> <out.json>"""
import json, re, sys
import pdfplumber

DATE = re.compile(r'\d{2}\.\d{2}\.\d{4}')


def main(src, dst):
    out, section = [], None
    with pdfplumber.open(src) as pdf:
        for pno, pg in enumerate(pdf.pages, 1):
            for table in pg.extract_tables():
                for row in table:
                    cells = [(c or '').strip() for c in row]
                    if not any(cells):
                        continue
                    if cells[0] and not cells[0].isdigit() and not any(cells[1:]):
                        if not cells[0].startswith(('SENARAI', 'Rujukan')):
                            section = re.sub(r'\s+', ' ', cells[0])
                        continue
                    if not re.fullmatch(r'\d{1,3}', cells[0]) or len(cells) < 9:
                        continue
                    name_cell = cells[1]
                    old = None
                    m = re.search(r'Nama\s+Lama\s*:?', name_cell, re.I)
                    if m:
                        old = re.sub(r'\s+', ' ', name_cell[m.end():]).strip(); name_cell = name_cell[:m.start()]
                    dates = DATE.findall(' '.join(cells[3:5] + cells[7:9]))
                    out.append({'page': pno, 'bil': int(cells[0]), 'section': section,
                                'name_lines': [l.strip() for l in name_cell.split('\n') if l.strip()],
                                'old_name': old, 'address': re.sub(r'\s+', ' ', cells[2]).strip() or None,
                                'dates': dates, 'rating': re.sub(r'\s+', ' ', cells[5] + ' / ' + cells[6]).strip(' /') or None})
    json.dump(out, open(dst, 'w'), indent=1, ensure_ascii=False)
    print(len(out), 'rows')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
