import re
def split(en):
    s='R' if re.search(r'\bright\b',en) else 'L' if re.search(r'\bleft\b',en) else ''
    if re.search(r'(right ventricle|left ventricle|right coronary|left coronary)',en): s=''
    b=en.replace(', nsn','')
    if s: b=re.sub(r'\b(left|right) ','',b)
    return b.strip(),s
def rows():
    nm=dict(l.rstrip('\n').replace('"','').split('\t') for l in open('parts.txt',encoding='utf8'))
    for l in open('ids.txt'):
        i=l.strip(); en=nm.get(i) or nm.get(i.replace('nsn','')) or '?'
        yield i,en
