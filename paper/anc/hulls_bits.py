"""Check finite fill by propagating bit masks from the outside first.
Identify exposed obstacles from the accessible region and measure contacts
at each. Compare against the inside-first graph calculation in hulls_sets.
"""
from collections import defaultdict
from pathlib import Path
import json

def measure(n):
    w=n+2
    grid=(1<<(w*w))-1
    left=grid//((1<<w)-1)
    right=left<<(w-1)
    edges=left|right|((1<<w)-1)|(((1<<w)-1)<<(w*(w-1)))
    def grow(x):
        y=x | ((x&~right)<<1) | ((x&~left)>>1)
        return (y | (y<<w) | (y>>w))&grid
    def saturate(seed,area):
        while True:
            following=grow(seed)&area
            if following==seed: return seed
            seed=following
    def layers():
        if n==4:
            for j in range(n):
                for i in range(n):
                    yield 1<<((j+1)*w+1+i)
        else:
            for margin in range(6):
                lo=1+margin
                hi=n-margin
                box=sum(((1<<(hi-lo+1))-1)<<(w*j+lo) for j in range(lo,hi+1))
                yield box & ((box^(box<<1)) | (box^(box>>1)) |
                             (box^(box<<w)) | (box^(box>>w)))
    masks=list(layers())
    tally=defaultdict(int)
    for k in range(1<<len(masks)):
        occupied=sum(v for i,v in enumerate(masks) if (k>>i)&1)
        outside=saturate(edges,grid^occupied)
        rest=occupied
        total=exposed=edgesum=0
        painted=0
        while rest:
            a=saturate(rest&-rest,rest)
            total+=1
            rest ^= a
            exterior=saturate(edges,grid^a)
            contact=exterior & grow(a)
            assert contact and saturate(contact&-contact,contact)==contact
            assert not contact & occupied
            if not contact & outside: continue
            assert contact & outside==contact
            exposed+=1
            edgesum+=contact.bit_count()
            filled=grid^exterior
            assert not grow(filled)&painted
            painted|=filled
        assert painted==grid^outside
        key=(occupied.bit_count(),total,exposed,painted.bit_count(),edgesum)
        tally[key]+=1
    return [[list(k),v] for k,v in sorted(tally.items())]
out={'4x4':measure(4),'concentric':measure(11)}
Path('hulls_bits.run.json').write_text(json.dumps(out,sort_keys=True)+'\n',encoding='utf-8')

