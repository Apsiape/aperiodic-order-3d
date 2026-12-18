"""Checks on the compiler, colour gadgets and interface with raw predicates.
Run from a writable directory. The two histogram engines are separate.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import rule as r
import coordinates as c
from itertools import product
from collections import Counter
import json

def solutions(masks,edges,pins):
    # Count by propagation and branching. Stop on a second extension.
    adj=[[] for _ in masks]
    for (i,j),k in edges.items():
        adj[i].append((j,k))
        adj[j].append((i,k))
    def solve(m,stack):
        while stack:
            i=stack.pop()
            if not m[i]:
                return
            if m[i].bit_count()>1: continue
            for j,k in adj[i]:
                new=m[j]&(m[i] if k==1 else ~m[i])
                if new!=m[j]:
                    m[j]=new
                    stack.append(j)
        choice=next((i for i,v in enumerate(m) if v.bit_count()>1),None)
        if choice is None:
            yield (2-m[3],2-m[4])
            return
        for b in range(6):
            if m[choice]>>b&1:
                u=m.copy()
                u[choice]=1<<b
                yield from solve(u,[choice])
    m=masks[:]
    for i,x in enumerate(pins): m[i]&=2-x
    gen=solve(m,list(range(len(m))))
    return next(gen,None),next(gen,None)

def compiler():
    for k in (r.AND,r.ADD,r.INV,r.SHL,r.SHR,r.COPY,r.CHECK):
        for a,b,x in product(range(2),repeat=3):
            out={r.AND:a&b,r.ADD:a^b^x,r.INV:1-a,r.SHL:b if x else a,
                 r.SHR:b if x else a,r.COPY:a,r.CHECK:a}[k]
            carry=(a+b+x)//2 if k==r.ADD else 0
            assert solutions(*r.TABLE[k],(a,b,x))==((out,carry),None)
    for d,e in product((2,3),(25,27)):
        ctx,img=r.build(d,e,256)
        rom=r.ROM(img,ctx.B)
        graph=r.Graph(ctx,rom)
        assert graph.length==len(ctx.ins)
        opcount=Counter()
        for w,op in enumerate(ctx.ins):
            assert r.bits(rom,ctx.hdr+w*ctx.B,ctx.B)==op
            k=op&255
            opcount[k]+=1
            a,b,c0=[(op>>(8+e*i))%(1<<e) for i in range(3)]
            if k>=r.INV: assert a<w
            if k in (r.AND,r.ADD,r.SHL,r.SHR): assert b<w
            if k in (r.SHL,r.SHR): assert c0<e
            if w>=graph.last: assert k==r.COPY
            h=(w*197)%ctx.N
            i=((w<<e)+h)*512+3
            v=graph.decode(i)
            assert v[:5]==(1,w,h,3,k)
            if k==r.LIT: assert v[-1]==2-((op>>(h+8))&1)
            if k==r.SELF: assert v[-1]==2-((img[h//8]>>(h%8))&1)
        assert opcount[r.INPUT]==graph.width and opcount[r.CHECK]==1
        for k,(masks,edges) in enumerate(r.TABLE):
            w=next(i for i,u in enumerate(ctx.ins) if u%256==k)
            for h in (0,1,ctx.N-1):
                start=((w<<e)+h)*512
                dec=[graph.decode(start+i) for i in range(512)]
                for i in range(5,512): assert dec[i][-1]==masks[i]
                for i,(ok,_,_,_,_,link,src,mask) in enumerate(dec[:3]):
                    if link:
                        assert src<start
                        assert graph.edge(src,start+i,graph.decode(src),dec[i])==1
                    else: assert mask==2
                for (i,j),relation in edges.items():
                    assert graph.edge(start+i,start+j,dec[i],dec[j])==relation
        print('compiler',d,e,len(ctx.ins),len(img),flush=True)

class SmallGraph:
    def decode(self,i):
        return (63,)
    def edge(self,i,j,x,y):
        return 2
    def out(self,face,i):
        return face*10+i

def raster_test(d):
    # Scale down address arithmetic. Keep real gaps, solids, guards, tracks
    # and ports. Exercise the same raw predicates on both sides of cuts.
    p=r.Numeric(d,9,7)
    p.graph=SmallGraph()
    mid=p.m*r.S//2
    sets={}
    def at(x,y):
        if (x,y) not in sets: sets[x,y]=r.layout(p,p.graph,x,y)
        return sets[x,y]
    g=1 if d==2 else 2
    def line(k,i=0): return 128+64*(k*p.D+i)
    lo=104
    u=line(g)
    assert at(u,u)[1]==1 and at(u,u+64)[1]==2
    for face in range(2*d):
        k=0 if face in (0,2) else g*2
        if face>=4: k=1 if face==4 else 3
        v=line(g,face*10)
        tr=line(k)
        a=1 if face in (2,3,4,5) else 0
        def cross(xx,yy):
            return at(xx,yy) if a else at(yy,xx)
        assert cross(v,tr)[1]==1
        assert cross(line((3 if d==2 else 5) if face<4 else 6),tr)[1]==1
        for pos in (lo+4,lo+8):
            assert cross(pos,tr)[0][a]['count' if pos==lo+4 else 'test']==1
    def site(x,y,addr,mode,a,b):
        lines,rel=at(*addr)
        assert ((mode in ('E','N'))==(rel!=0))
        f=c.background(x,y,rel!=0)|c.data(x,y,mode,a,b)
        extra={}
        for axis,(t,l) in enumerate(((x,y),(y,x))):
            k=str(axis)
            j,_,gap,*_=c.AX[t]
            if lines[axis]['test'] and l==0 and gap:
                extra['list'+k]=1+int(j<6)
            if lines[1-axis]['count'] and l in (0,c.L-1) and gap:
                extra['terminal'+k]=1+(j+int(l>0))%7
        raw=list(addr)+([mid] if d==3 else [])+[f|r.pack(extra)]
        s=r.Site(p,p.graph,raw)
        assert s.ok,(x,y,addr,mode,r.unpack(raw[-1]))
        return s
    count=0
    for mode,addr,a,b in [('idle',(2,3),-1,-1),('V',(u,lo),2,-1),
            ('H',(lo,u),-1,3),('E',(u,u),5,5),('N',(u,u+64),0,5),
            ('CV',(u,lo+4),2,-1),('CH',(lo+4,u),-1,4),
            ('V',(u,lo+8),0,-1),('H',(lo+8,u),-1,3)]:
        for axis in range(2):
            # Each sweep includes all solid and gap entries and exits.
            levels=[0,119,120,140,160,c.L-1,32,125,239,421]
            for b0 in levels:
                last=None
                for t in range(c.L):
                    x,y=(t,b0) if axis==0 else (b0,t)
                    s=site(x,y,addr,mode,a,b)
                    if last is not None:
                        assert r.horizontal(last,s,axis,p),(x,y,mode,axis)
                        count+=1
                    last=s
    for i in range(7):
        y=c.C[i]
        for x in range(c.L):
            # equality/inequality signals on full coloured crossings
            for j in range(6):
                assert site(x,y,(u,u),'E',j,j).ok
    for a in range(6):
        for back,front in [(lo-1,lo),(lo,lo+1),(lo+3,lo+4),(lo+4,lo+5),
                           (lo+7,lo+8),(lo+8,lo+9)]:
            for t in range(c.L):
                def get(z,y):
                    mode='idle' if z<lo else 'CV' if z==lo+4 else 'V'
                    return site(t,y,(u,z),mode,a if z>=lo else -1,-1)
                s,t1=get(back,c.L-1),get(front,0)
                assert r.horizontal(s,t1,1,p)
                count+=1
    # Validate actual overlap encoding, including the face which drops a tile.
    raw=site(10,10,(2,3),'idle',-1,-1).raw
    other=site(11,10,(2,3),'idle',-1,-1).raw
    def physical(origin,second):
        v=[origin]+[0]*(d-1)
        for corner in product(range(2),repeat=d):
            v+=([0]*(d+1) if any(corner[1:]) else second if corner[0] else raw)
        return v
    low=physical(p.t-1,other)
    high=[0]*d+other+[0]*((d+1)*((1<<d)-1))
    assert p.accepts(low) and p.accepts(high) and p.match(low,high,0)
    bad=high[:]
    bad[-1]=1
    assert not p.accepts(bad)
    if d==3:
        for j in (1,3):
            addr=(line(6),line(j)+8)
            for x in range(c.L):
                s=site(x,0,addr,'V',0,-1)
                field=(s.raw[-1]&15)|((x==140)<<71)
                z=mid-1 if j==1 else mid+1
                t=r.Site(p,p.graph,[*addr,z,field])
                assert t.ok and (r.vertical(t,s,p) if j==1 else r.vertical(s,t,p))
        for z in (mid+2,3*mid//2,p.m*r.S-1):
            def layer(z,bit):
                return r.Site(p,p.graph,[0,0,z,bit<<71])
            for a,b in product(range(2),repeat=2):
                s,t=layer(z,a),layer((z+1)%(2*mid),b)
                assert s.ok and t.ok
                assert r.vertical(s,t,p,False)==(a==b or z==3*mid//2)
                assert r.vertical(s,t,p,True)==(a==b or z!=3*mid//2)
    print('raw',d,count,flush=True)

if __name__=='__main__':
    assert __debug__
    compiler()
    c.setup(False)
    for dim in (2,3): raster_test(dim)
    print('OK')
