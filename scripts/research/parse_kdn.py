import pdfplumber, re, json, sys
pdf=pdfplumber.open(sys.argv[1]); out=[]
SEC=re.compile(r'^(UNIVERSITI SWASTA|KAMPUS CAWANGAN|KOLEJ UNIVERSITI SWASTA|KOLEJ SWASTA|IPTS)')
DATE=re.compile(r'\d{2}\.\d{2}\.\d{4}')
for pno,pg in enumerate(pdf.pages,1):
    ws=pg.extract_words(x_tolerance=1.5)
    lines={}
    for w in ws: lines.setdefault(round(w['top']),[]).append(w)
    rows=sorted(lines.items())
    nums=[]; secs=[]
    for top,lw in rows:
        lw.sort(key=lambda w:w['x0'])
        txt=' '.join(w['text'] for w in lw)
        if lw[0]['x0']<16 and SEC.match(txt): secs.append((top,txt)); continue
        if lw[0]['x0']<30 and re.fullmatch(r'\d{1,3}',lw[0]['text']):
            dates=DATE.findall(txt); setara=re.search(r'SETARA\s*\d|SETARA\s*-|Tiada|TIADA',txt)
            nums.append({'top':top,'bil':int(lw[0]['text']),'dates':dates,'rating':' '.join(w['text'] for w in lw if 380<w['x0']<478),'page':pno})
    for i,n in enumerate(nums):
        lo=(nums[i-1]['top']+n['top'])/2 if i else 60
        hi=(nums[i+1]['top']+n['top'])/2 if i+1<len(nums) else 10000
        # stop at a section header between
        for st,_ in secs:
            if lo<st<n['top']: lo=st
            if n['top']<st<hi: hi=st
        sec=[s for st,s in secs if st<n['top']]
        name=[]; 
        for top,lw in rows:
            if lo<=top<hi:
                t=' '.join(w['text'] for w in lw if 30<=w['x0']<122)
                if t: name.append(t)
        n['name_lines']=name; n['section']=sec[-1] if sec else None
        out.append(n)
json.dump(out,open(sys.argv[2],'w'),indent=1,ensure_ascii=False)
print(len(out))
