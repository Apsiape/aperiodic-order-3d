"""Oriented planar windows from coordinates and incoming counter values."""
from collections import Counter
from itertools import product
L = 1967
centres = [140+281*i for i in range(7)]
track = {p:i for i,p in enumerate((24,56,88,104,152,184,216))}
def perm(i,j,x):
    return ((i+1)*x+j if i<6 else x**5+j)%7
codes = [tuple(perm(i,j,x) for x in range(7)) for i,j in product(range(7),repeat=2)]
assert all(len(set(w))==7 for w in codes)
assert len({w[:4] for w in codes})==len({w[4:] for w in codes})==49
def coord(a):
    i,p=divmod(a+120,281)
    cut=a//L,a%L==0,a%L==L-1
    if p>=240: return i%7,p,(*cut,p-240)
    return i%7,p,(*cut,-1-(p==239))
axis={a:coord(a) for a in range(-2,L+2)}
def site(x,y,mode):
    i,p,fx=axis[x]
    j,q,fy=axis[y]
    # Only sites in a gap in at least one axis are visible.
    assert max(p,q)>=240
    symbol=-1
    if p>=240 and q in track: symbol=perm((i+1)%7,j,track[q])
    if q>=240 and p in track: symbol=perm(i,(j+1)%7,track[p])
    mark=int(i==j) if mode=='M' and p>=239 and q>=240 else -1
    end=(j+(x==L-1))%7 if mode=='C' and q>=240 and x in (0,L-1) else -1
    return fx,fy,symbol,mark,end
def stat(x,y,mode):
    return tuple(site(x+a,y+b,mode) for a,b in product((-1,0,1),repeat=2))
def possibilities(x):
    i,p,_=axis[x]
    return (i,p-260) if 259<=p<=261 else (-1,0)
# Locations and offsets of the visible lines are static window data.
band={a+d for a in centres for d in range(-1,2)}
anchors=[(x,y) for x in range(L) for y in (range(L) if x in band else band)]
def check(mode,choices):
    base=None
    vocab={}
    info=[]
    for x,y in anchors:
        key=stat(x,y,mode)
        k=vocab.setdefault(key,len(vocab))
        i,dx=possibilities(x)
        j,dy=possibilities(y)
        info.append((k,i,j,x))
    for a,b in choices:
        if mode=='C':
            # If a counter is present, retain its first visible incoming value.
            # All further before and after fields follow from this and the pulse.
            hist=Counter((k,i==a,(j+(x-1>centres[a]))%7 if j>=0 else -1) for k,i,j,x in info)
        else:
            hist=Counter((k,i==a,j==b) for k,i,j,x in info)
        if base is None: base=hist
        assert hist==base,(mode,a,b)
    print(mode,len(choices),sum(base.values()),len(base),flush=True)
allpairs=list(product(range(6),repeat=2))
check('X',allpairs)
check('M',[(i,j) for i,j in allpairs if i==j])
check('M',[(i,j) for i,j in allpairs if i!=j])
check('C',[(i,None) for i in range(6)])
