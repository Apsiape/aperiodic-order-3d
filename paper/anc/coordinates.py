"""Direct product of coordinate functions. No hash is used for equality."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import rule as r
from hashlib import sha256
from collections import Counter
from itertools import product
from functools import lru_cache
import json

def setup(reduced):
    global L,H,G,C,T,band,AX
    r.select_frame(reduced)
    H,G,T=r.SOLID,r.GAP,r.TRACKS
    L=7*(H+G)
    C=[H//2+G//2+i*(H+G) for i in range(7)]
    band=sorted({z+i for z in C for i in (-1,0,1)})
    def dimension(x):
        k,u=divmod(x+H//2,H+G)
        return k%7,u,max(u-H+1,0),x%L==0,x%L==L-1,u==H-1
    AX={x:dimension(x) for x in range(-4,L+4)}
    background.cache_clear()
    words=[[r.encoded(i+1,j+1,k) for k in range(7)] for i,j in product(range(7),repeat=2)]
    assert all(sorted(w)==list(range(1,8)) for w in words)
    assert min(len({tuple(w[s]) for w in words}) for s in (slice(4),slice(4,None)))==49

@lru_cache(maxsize=300000)
def background(x,y,comparison=False):
    i,p,u,a,b,c=AX[x]
    j,q,v,d,e,f=AX[y]
    ss=not (u or v)
    track=0
    if u and q in T:
        track=r.encoded(1+(i+1)%7,1+j,T.index(q))
    if v and p in T:
        track=r.encoded(1+i,1+(j+1)%7,T.index(p))
    mark=int(comparison and v!=0 and (u!=0 or c))*(1+(i==j))
    return r.pack(dict(xFirst=a,xLast=b,yFirst=d,yLast=e,end0=c,end1=f,
                       gap0=u,gap1=v,offset0=(p+1)*ss,offset1=(q+1)*ss,
                       index0=(i+1)*ss,index1=(j+1)*ss,track=track,mark=mark))

def data(x,y,mode,a,b):
    # Returns just the occupied fields, including the encoded zero bits.
    value=0
    for t,(u,v,sel,other) in enumerate(((x,y,a,b),(y,x,b,a))):
        if u in C:
            j=C.index(u)
            if sel>=0:
                value|=r.pack({'pulse'+str(t):1+(j==sel)})
            elif mode==('CH','CV')[t]:
                h=C[other]
                value|=r.pack({'before'+str(t):1+(j+(v>h))%7,
                               'after'+str(t):1+(j+(v>=h))%7})
    return value

def check(out,key,trials):
    h0=None
    count=0
    for h in trials:
        if h0 is None:
            h0=h
        assert h==h0,(key,count,(h-h0).most_common(1))
        count+=1
    assert count
    # Digest only transports the result of exact comparisons between programs.
    m=sha256()
    for w,n in sorted(h0.items()):
        m.update(w)
        m.update(n.to_bytes(4,'little'))
    out[key]=[count,sum(h0.values()),len(h0),m.hexdigest()]

def samples(mode):
    for a,b in product(range(-1,6),repeat=2):
        if (a>=0)!=(mode in ('V','CV','X','E','N')): continue
        if (b>=0)!=(mode in ('H','CH','X','E','N')): continue
        if mode=='E' and a!=b or mode=='N' and a==b: continue
        yield a,b

def interior(out):
    where=[(x,y) for y in range(2,L-2)
           for x in (range(2,L-2) if y in band else band)]
    assert len(where)==42*(L-4)-441
    # Retain all nine 72-bit sites. Collect identical fixed words only
    # when the entire vector of signal addresses is identical as well.
    for marked in (False,True):
        base=Counter()
        for x,y in where:
            w=0
            for j,(dy,dx) in enumerate(product(range(-1,2),repeat=2)):
                v=background(x+dx,y+dy,marked)
                assert not (v>>18)&((1<<22)-1)
                w|=v<<(72*j)
            # At each coordinate retain its displacement if in the band
            # and otherwise its rank between consecutive lanes.
            def desc(v):
                if v in band: return v
                return next((t-2 for t in C if t>v),C[-1]+2)
            base[w,desc(x),desc(y)]+=1
        for mode in (('E','N') if marked else ('idle','V','H','X','CV','CH')):
            def trial(a,b):
                h=Counter()
                for (w,x,y),n in base.items():
                    f=w
                    for j,(dy,dx) in enumerate(product(range(-1,2),repeat=2)):
                        f|=data(x+dx,y+dy,mode,a,b)<<(72*j)
                    h[f.to_bytes(81,'little')]+=n
                return h
            check(out,'body '+mode,(trial(a,b) for a,b in samples(mode)))

def edges(out):
    # Pair of visible half-lines. Minus side is before the cut. A list
    # appears only at the positive (first-row) side.
    for axis in (0,1):
        for left,right in [('0','0'),('0','P'),('P','0'),('P','P'),
                           ('K','K'),('K','0'),('0','K')]+[
                          (a,str(mask)) for a in ('P','0') for mask in range(1,64)]:
            mask=int(right) if right not in ('K','P','0') else 63
            def trial(sel,sign):
                h=Counter()
                for u,v in product(band,((-2,-1) if sign==0 else (0,1))):
                    w=bytearray()
                    for dy,dx in product(range(-1,2),repeat=2):
                        x,y=(u+dx,v+dy) if not axis else (v+dx,u+dy)
                        a,b=(x,y) if not axis else (y,x)
                        idx=AX[a][0]
                        f={}
                        z=left if b<0 else right
                        val=1+(idx+int(b<0))%7
                        if z=='K':
                            if b in (-1,0): f['terminal'+str(axis)]=val
                            if a in C:
                                f['before'+str(axis)]=f['after'+str(axis)]=val
                        elif z!='0':
                            if b==0 and z!='P': f['list'+str(axis)]=1+((mask>>idx)&1)
                            if a in C: f['pulse'+str(axis)]=1+int(idx==sel)
                        w.extend((background(x,y)|r.pack(f)).to_bytes(9,'little'))
                        w.append(int(b>=0))  # symbolic longitudinal address
                    h[bytes(w)]+=1
                return h
            signals=range(6) if left=='P' or right not in ('0','K') else [-1]
            for s in range(2):
                check(out,f'cut {axis} {left} {right} {s}',
                      (trial(a,s) for a in signals if a<0 or mask>>a&1))

def motion(out):
    # Relative height -1,0,1 is implicit in the position of the slice.
    # The y address is recorded as the box number relative to the cut.
    types={}
    for y in range(L):
        key=tuple((u//L,u%L==0,u%L==L-1) for u in range(y-3,y+4))
        types.setdefault(key,y)
    cases=[(f'slab {y} {i} {j}',y,(i,0,-j),None) for y in types.values()
           for i,j in product(range(2),repeat=2)]
    cases+=[(f'launch {z} {s}',0,tuple(0 if (z+t)*s>0 else None for t in (-1,0,1)),-z)
            for s in (-1,1) for z in (0,s,2*s)]
    for key,y,line,plane in cases:
        def trial(k):
            h=Counter()
            for x0 in range(C[k]-1,C[k]+2):
                for y0 in sorted({y+v+d for v in line if v!=None for d in (-1,0,1)}):
                    before,after=bytearray(),bytearray()
                    for z,b,a in product(range(-1,2),repeat=3):
                        x,t=x0+a,y0+b
                        addr=t//L+1
                        if z==plane:
                            w=background(x,t)|r.pack({'pulse0':2 if x==C[k] else 0})
                        else:
                            w=r.pack(dict(yFirst=t%L==0,yLast=t%L==L-1))
                        live=(line[z+1]==t-y and x==C[k])
                        for dst,raw in ((before,w),(after,w|(int(live)<<71))):
                            dst.extend(raw.to_bytes(9,'little'))
                            dst.append(addr)
                    assert before!=after
                    h[bytes(before+after)]+=1
            return h
        check(out,key,(trial(k) for k in range(7)))

def run():
    report={}
    for small in (True,False):
        setup(small)
        out=report[str(L)]={}
        interior(out)
        edges(out)
        motion(out)
        print(L,len(out),sum(v[0] for v in out.values()),flush=True)
    Path('coordinates.run.json').write_text(json.dumps(report,sort_keys=True,indent=1)+'\n',encoding='utf-8')
if __name__=='__main__':
    run()
