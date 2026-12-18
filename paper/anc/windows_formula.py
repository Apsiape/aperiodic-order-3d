"""Count oriented windows by coordinates, inferring counter words from updates."""
import json
from collections import Counter
from itertools import product
from pathlib import Path

L = 1967
centres = [140 + 281*i for i in range(7)]
track = dict(zip((24,56,88,104,152,184,216), range(7)))
def perm(i,j,x):
    return ((i+1)*x+j if i<6 else x**5+j)%7
book = [tuple(perm(i,j,x) for x in range(7)) for i,j in product(range(7),repeat=2)]
assert all(len(set(w)) == 7 for w in book)
assert len({w[:4] for w in book}) == len({w[4:] for w in book}) == 49

def axis_info(z):
    i,p = divmod(z+120,281)
    tag = z//L, z%L==0, z%L==L-1, p-240 if p>=240 else -1-(p==239)
    return i%7,p,tag
axis = {z:axis_info(z) for z in range(-1,L+1)}
def site(x,y,mode):
    i,p,fx = axis[x]
    j,q,fy = axis[y]
    assert max(p,q)>=240
    s = -1
    if p>=240 and q in track: s = perm((i+1)%7,j,track[q])
    if q>=240 and p in track: s = perm(i,(j+1)%7,track[p])
    extra = -1
    if mode == 'mark' and p>=239 and q>=240: extra = int(i==j)
    if mode == 'CV' and q>=240 and x in (0,L-1): extra = (j+(x==L-1))%7
    if mode == 'CH' and p>=240 and y in (0,L-1): extra = (i+(y==L-1))%7
    if mode == 'LV' and p>=240 and y==0: extra = int(i in (0,2,5))
    if mode == 'LH' and q>=240 and x==0: extra = int(j in (0,2,5))
    return fx,fy,s,extra
offsets = tuple(product((-1,0,1),repeat=2))
band = {z+d for z in centres for d in (-1,0,1)}
anchors = [(x,y) for x in range(L) for y in (range(L) if x in band else band)]
def which(z):
    i,p,_ = axis[z]
    return i if 259<=p<=261 else -1
def features(mode):
    vocab = {}
    out = []
    for x,y in anchors:
        key = tuple(site(x+a,y+b,mode) for a,b in offsets)
        out.append((vocab.setdefault(key,len(vocab)),which(x),which(y),x,y))
    return out

def trial(name,info,settings):
    first = None
    for a,b in settings:
        # Offsets, the fixed instructions and seam flags fix the part of a
        # candidate line visible here. Keep its live bit or first residue.
        if name=='CV':
            h = Counter((w,i==a,(j+(x-1>centres[a]))%7 if j>=0 else -1)
                        for w,i,j,x,y in info)
        elif name=='CH':
            h = Counter((w,(i+(y-1>centres[b]))%7 if i>=0 else -1,j==b)
                        for w,i,j,x,y in info)
        elif name=='halo':
            h = Counter((w,i==a and y==0,False) for w,i,j,x,y in info)
        else:
            h = Counter((w,i==a,j==b) for w,i,j,x,y in info)
        if first is None: first=h
        assert h==first,(name,a,b)
    # Full multiplicity distribution, label names may differ across engines.
    return [len(settings),len(first),sorted(Counter(first.values()).items())]
out = {'anchors':len(anchors),'codes':len(book),'modes':{}}
m = out['modes']
pairs = list(product(range(6),repeat=2))
for mode in ('plain','mark','CV','CH','LV','LH'):
    info=features(mode)
    if mode=='plain':
        m['X']=trial('X',info,pairs)
        for usage in ('linked','cap','halo'):
            m[usage]=trial(usage,info,[(i,None) for i in range(6)])
    elif mode=='mark':
        for kind in ('E','N'):
            m[kind]=trial(kind,info,[(i,j) for i,j in pairs if (i==j)==(kind=='E')])
    else:
        live = (0,2,5) if mode[0]=='L' else range(6)
        m[mode]=trial(mode,info,[(i,None) if mode[1]=='V' else (None,i) for i in live])
Path('windows_formula.run.json').write_text(json.dumps(out,sort_keys=True,indent=1)+'\n',encoding='utf-8')

