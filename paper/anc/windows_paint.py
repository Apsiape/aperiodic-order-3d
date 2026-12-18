"""Paint the fields of each window and compare both counter values explicitly."""
from collections import Counter
import json
from pathlib import Path

L=7*(240+41)
def blank():
    return [bytearray(L+4) for _ in range(L+4)]
def rect(field,x,y,w,h,color):
    ink=bytes([color])*w
    for row in range(y+2,y+h+2):
        field[row][x+2:x+2+w]=ink
def read(f,x,y):
    return bytes(f[y+1][x+1:x+4]+f[y+2][x+1:x+4]+f[y+3][x+1:x+4])
starts=[120]
while len(starts)<7: starts.append(starts[-1]+41+240)
solids=[-120]+[g+41 for g in starts]
marks=[24,56,88,104,152,184,216]
flags=bytearray(L+4)
flags[:3]=bytes([80,81,82])
flags[-3:]=bytes([83,84,85])
for a in starts: flags[2+a-1:2+a+41]=bytes(range(1,43))
def color(r,c,k):
    n=r%7+1
    t=(pow(k,-1,7) if k else 0) if n==7 else sum([k]*n)
    return (c+t)%7+1
words=[[color(a,b,t) for t in range(7)] for a in range(7) for b in range(7)]
for k,w in enumerate(words):
    assert sorted(w)==list(range(1,8))
    for v in words[:k]: assert v[:4]!=w[:4] and v[4:]!=w[4:]
tracks=blank()
zone=set()
for lane,g in enumerate(starts):
    for j,origin in enumerate(solids):
        for t,d in enumerate(marks):
            p=origin+d
            if 0<=p<L:
                rect(tracks,g,p,41,1,color(lane+1,j,t))
                rect(tracks,p,g,1,41,color(j,lane+1,t))
    for d in (19,20,21):
        for pos in range(L):
            zone.add((pos,g+d))
            zone.add((g+d,pos))
coords=list(zone)
fixed=[bytes(flags[x+1:x+4]+flags[y+1:y+4])+read(tracks,x,y) for x,y in coords]

def extras(kind):
    layer=blank()
    for r,g in enumerate(starts):
        if kind in ('E','N'):
            for c,h in enumerate(starts): rect(layer,h-1,g,42,41,1+int(c==r))
        if kind=='LV': rect(layer,g,0,41,1,1+int(r in [0,2,5]))
        if kind=='LH': rect(layer,0,g,1,41,1+int(r in [0,2,5]))
        if kind=='CV':
            rect(layer,0,g,1,41,1+r)
            rect(layer,L-1,g,1,41,1+(r+1)%7)
        if kind=='CH':
            rect(layer,g,0,41,1,1+r)
            rect(layer,g,L-1,41,1,1+(r+1)%7)
    return [read(layer,*c) for c in coords]

def live(kind,index):
    f=blank()
    t=starts[index]+20
    if kind in ('CV','CH'):
        for j,g in enumerate(starts):
            a,b=j,(j+1)%7
            for x,n,ink in [(0,t,8*a+a+1),(t,1,8*a+b+1),(t+1,L-t-1,8*b+b+1)]:
                if kind=='CV': rect(f,x,g+20,n,1,ink)
                else: rect(f,g+20,x,1,n,ink)
    elif kind=='halo': rect(f,t,-2,1,2,1)
    elif kind=='cap': rect(f,t,0,1,L,1)
    elif kind=='H': rect(f,-2,t,L+4,1,1)
    elif kind=='V': rect(f,t,-2,1,L+4,1)
    return [read(f,*c) for c in coords]

v=[live('V',d) for d in range(6)]
h=[live('H',d) for d in range(6)]
nothing=live('off',0)
def run(kind):
    overlay=extras(kind)
    n=0
    for a in range(6):
        if kind in ('LV','LH') and a not in (0,2,5): continue
        for b in range(6):
            if kind not in ('X','N') and a!=b: continue
            if kind=='N' and a==b: continue
            col,row=v[a],h[b]
            if kind in ('cap','halo'): col=live(kind,a)
            if kind in ('linked','cap','halo','LV'): row=nothing
            if kind=='LH': col=nothing
            if kind=='CV': row=live(kind,a)
            if kind=='CH': col=live(kind,b)
            freq=Counter(zip(fixed,overlay,col,row))
            if not n: initial=freq
            assert freq==initial,(kind,a,b)
            n+=1
    return [n,len(initial),sorted(Counter(initial.values()).items())]
out={'anchors':len(coords),'codes':len(words),
     'modes':{k:run(k) for k in ['N','E','X','LV','LH','CV','CH','cap','halo','linked']}}
Path('windows_paint.run.json').write_text(json.dumps(out,indent=1,sort_keys=True)+'\n',encoding='utf-8')

