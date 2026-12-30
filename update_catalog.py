"""Rebuild the embedded catalog using books.csv. Python standard library only."""
import csv
import json
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
FIELD_NAMES=['전집 번호','책 제목','저자','저자의 출신 국가','원문의 언어','옮긴이','출판연도','ISBN']
KEYS=['id','title','author','country','language','translator','year','isbn']
with (ROOT/'books.csv').open(encoding='utf-8-sig',newline='') as f:
    reader=csv.DictReader(f)
    if reader.fieldnames!=FIELD_NAMES: raise ValueError('CSV 열 이름을 확인하세요.')
    books=[]
    for row in reader:
        if not all(row[k].strip() for k in FIELD_NAMES): raise ValueError('빈 셀이 있는 행: '+str(row))
        values=[row[k].strip() for k in FIELD_NAMES]
        values[0],values[6]=int(values[0]),int(values[6])
        books.append(dict(zip(KEYS,values)))
if len(set(b['id'] for b in books))!=len(books): raise ValueError('중복 전집 번호')
books.sort(key=lambda b:b['id'])
data=json.dumps(books,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
p=ROOT/'index.html'
html=p.read_text(encoding='utf-8')
html,n=re.subn(r'(<script type="application/json" id="catalog">).*?(</script>)',lambda m:m[1]+data+m[2],html,count=1,flags=re.S)
if n!=1: raise ValueError('catalog 스크립트를 찾을 수 없습니다.')
p.write_text(html,encoding='utf-8')
print(f'{len(books)}권 적용 완료')
