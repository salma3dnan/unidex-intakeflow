import pdfplumber, re, json, sys
pdf = pdfplumber.open(sys.argv[1])
SEC = re.compile(r'^(UNIVERSITI SWASTA|KAMPUS CAWANGAN LUAR NEGERI|KOLEJ UNIVERSITI SWASTA|KOLEJ SWASTA)\s*([–-]\s*(.+))?$')
entries=[]; section=None; state=None; cur=None
for pno,page in enumerate(pdf.pages,1):
    words=page.extract_words(keep_blank_chars=False, use_text_flow=False, x_tolerance=1.5)
    # header columns
    c1,c2,c3,c5=60,234,425,692
    # group lines
    lines={}
    for w in words:
        lines.setdefault(round(w['top']/3),[]).append(w)
    for k in sorted(lines):
        ws=sorted(lines[k],key=lambda w:w['x0'])
        full=' '.join(w['text'] for w in ws)
        m=SEC.match(full.strip())
        if m and ws[0]['x0']<c2 and ws[-1]['x0']<c2+250:
            section=m.group(1); state=(m.group(3) or '').strip(); continue
        if full.startswith('* IPTS') or full.strip().isdigit() and ws[0]['x0']>page.width*0.8: continue
        if 'Nama dan Alamat' in full or full.strip() in ('Perakuan','Pendaftaran','Ketua Eksekutif Perakuan','Perakuan Ketua Eksekutif'): continue
        cols=['','','','','']
        for w in ws:
            x=w['x0']; i=0 if x<c1 else 1 if x<c2 else 2 if x<c3 else 4 if x>=c5 else 3
            cols[i]+=(' ' if cols[i] else '')+w['text']
        if re.fullmatch(r'\d{1,3}',cols[0].strip()) and cols[1]:
            cur={'section':section,'state':state,'bil':int(cols[0]),'page':pno,'c1':[],'c2':[],'c3':[],'c4':[]}
            entries.append(cur)
        if cur is None: continue
        for i,key in ((1,'c1'),(2,'c2'),(3,'c3'),(4,'c4')):
            if cols[i]: cur[key].append(cols[i])
json.dump(entries,open(sys.argv[2],'w'),indent=1,ensure_ascii=False)
from collections import Counter
print(len(entries)); print(Counter((e['section']) for e in entries))
