"""Exhaust every position and axial transition of the smaller raw frame.
The histogram engines separately vary all colours and visible neighbours.
Use bounded row memory. Layout is constant on each box, so cache by address.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import rule as r
import coordinates as c
from functools import lru_cache

if __name__=='__main__':
    c.setup(True)
    assert r.S==c.L==399
    for d in (2,3):
        program,image=r.build(d,25,256)
        print('reduced',d,len(program.ins),len(image),flush=True)
    # Reduce address lengths for the local frame test. Choose two actual
    # adjacent vertices of the INV template, and two with no edge.
    ctx,img=r.build(2,25,256)
    p=r.Numeric(2,9,7)
    p.graph=r.Graph(ctx,r.ROM(img,ctx.B))
    r.layout=lru_cache(maxsize=32)(r.layout)
    w=next(i for i,v in enumerate(ctx.ins) if v%256==r.INV)
    pin=(w*ctx.N)*r.V
    def vertex(v):
        return 128+64*(p.D+pin+v)
    u=vertex(3)
    # Each sweep checks all unary constraints and all pairs in the box.
    modes=[('idle',2,3,-1,-1),('V',u,104,1,-1),('H',104,u,-1,0),
           ('E',u,u,1,1),('N',vertex(0),u,1,0),('X',u,vertex(0),0,1),
           ('CV',u,108,0,-1),('CH',108,u,-1,1),
           ('V',u,112,1,-1),('H',112,u,-1,0)]
    L=r.S
    total=pairs=0
    for name,col,row,a,b in modes:
        lines,relation=r.layout(p,p.graph,col,row)
        assert relation=={'E':1,'N':2}.get(name,0)
        previous=[]
        for y in range(L):
            current=[]
            for x in range(L):
                value=c.background(x,y,bool(relation))|c.data(x,y,name,a,b)
                for k,(t,l) in enumerate(((x,y),(y,x))):
                    j,_,gap,*_=c.AX[t]
                    if gap and l==0 and lines[k]['test']:
                        value|=(1+((lines[k]['mask']>>j)&1))<<(44+2*k)
                    if gap and l in (0,L-1) and lines[1-k]['count']:
                        value|=(1+(j+(l>0))%7)<<(48+3*k)
                s=r.Site(p,p.graph,[col,row,value])
                assert s.ok,(name,col,row,x,y,r.unpack(value))
                total+=1
                if x:
                    assert r.horizontal(current[-1],s,0,p),(name,x,y,0)
                    pairs+=1
                if y:
                    assert r.horizontal(previous[x],s,1,p),(name,x,y,1)
                    pairs+=1
                current.append(s)
            previous=current
        print(name,total,pairs,flush=True)
    assert (total,pairs)==(10*L**2,20*L*(L-1))
