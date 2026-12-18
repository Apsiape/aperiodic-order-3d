"""Oriented planar windows from explicitly painted fields."""
from collections import Counter
L=7*(240+41)
def plane():
    return [bytearray(L+4) for _ in range(L+4)]
def paint(field,x,y,w,h,color):
    fill=bytes([color])*w
    for k in range(y+2,y+2+h):
        field[k][x+2:x+2+w]=fill
def window(f,x,y): # coordinates relative to box, the array has a two-site margin
    return bytes(f[y+1][x+1:x+4]+f[y+2][x+1:x+4]+f[y+3][x+1:x+4])
# Generate the solids and gaps from the initial half-solid.
starts=[120]
for i in range(6): starts.append(starts[-1]+41+240)
solid=[-120]+[g+41 for g in starts]
tracks=[24,56,88,104,152,184,216]
flags=bytearray(L+4)
flags[:3]=bytes([80,81,82])
flags[-3:]=bytes([83,84,85])
for a in starts:
    flags[2+a-1:2+a+41]=bytes(range(1,43))
def value(row,col,k):
    factor=(row%7)+1
    if factor==7:
        slope=pow(k,-1,7) if k else 0
    else:
        slope=sum([k]*factor)
    return 1+(col+slope)%7
book=[[value(r,c,t) for t in range(7)] for r in range(7) for c in range(7)]
assert all(sorted(u)==list(range(1,8)) for u in book)
for a in range(49):
    for b in range(a):
        assert book[a][:4]!=book[b][:4] and book[a][4:]!=book[b][4:]
transmit,compare,ends=plane(),plane(),plane()
for index,g in enumerate(starts):
    for j,origin in enumerate(solid):
        for t,v in enumerate(tracks):
            p=origin+v
            if 0<=p<L:
                paint(transmit,g,p,41,1,value(index+1,j,t))
                paint(transmit,p,g,1,41,value(j,index+1,t))
    for i,h in enumerate(starts):
        paint(compare,h-1,g,42,41,1+(i==index))
    paint(ends,0,g,1,41,index+1)
    paint(ends,L-1,g,1,41,(index+1)%7+1)
region=set()
for g in starts:
    for d in (19,20,21):
        for t in range(L):
            region.add((t,g+d))
            region.add((g+d,t))
# Use explicit incoming AND outgoing residues, no inference in the window comparison.
def generate(kind,d):
    f=plane()
    if kind=='C':
        for j,g in enumerate(starts):
            a,b=j,(j+1)%7
            pos=starts[d]+20
            paint(f,0,g+20,pos,1,1+8*a+a)
            paint(f,pos,g+20,1,1,1+8*a+b)
            paint(f,pos+1,g+20,L-pos-1,1,1+8*b+b)
    elif kind=='H':
        paint(f,-2,starts[d]+20,L+4,1,1)
    else: paint(f,starts[d]+20,-2,1,L+4,1)
    return [window(f,x,y) for x,y in region]
vertical=[generate('V',v) for v in range(6)]
horizontal=[generate('H',v) for v in range(6)]
def chk(kind):
    extra={'C':ends,'X':plane(),'E':compare,'N':compare}[kind]
    static=[bytes(flags[x+1:x+4]+flags[y+1:y+4])+window(transmit,x,y)+window(extra,x,y) for x,y in region]
    count=0
    for i in range(6):
        for j in range(6):
            if kind in ('C','E') and i!=j: continue
            if kind=='N' and i==j: continue
            h=generate('C',i) if kind=='C' else horizontal[j]
            words=Counter(zip(static,vertical[i],h))
            if not count: first=words
            assert words==first,(kind,i,j)
            count+=1
    print(kind,count,sum(first.values()),len(first),flush=True)
for k in ('X','E','N','C'): chk(k)
