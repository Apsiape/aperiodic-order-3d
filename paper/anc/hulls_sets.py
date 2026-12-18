"""Check the finite hull step on a star graph by sets and graph searches."""
from collections import Counter
from itertools import product
from functools import lru_cache
import json
from pathlib import Path

def examine(n, cases):
    board=set(product(range(-1,n+1),repeat=2))
    adj={p:{(p[0]+dx,p[1]+dy) for dx,dy in product((-1,0,1),repeat=2)
         if dx or dy} & board for p in board}
    def reach(p,allowed):
        seen={p}
        todo=[p]
        while todo:
            for q in (adj[todo.pop()] & allowed)-seen:
                seen.add(q)
                todo.append(q)
        return seen
    def nbrs(group):
        return set().union(*(adj[p] for p in group))-group
    @lru_cache(maxsize=2048)
    def data(comp):
        exterior=reach((-1,-1),board-comp)
        hull=board-exterior
        rim=nbrs(hull)
        assert rim and rim==nbrs(comp)&exterior and reach(next(iter(rim)),rim)==rim
        assert reach(next(iter(comp)),hull)==hull
        return hull,rim
    counts=Counter()
    for bad in cases:
        parts=[]
        unseen=set(bad)
        while unseen:
            comp=reach(next(iter(unseen)),unseen)
            unseen-=comp
            hull,rim=data(frozenset(comp))
            assert not rim & bad
            for h,r in parts:
                assert h < hull or hull < h or (not h & hull and not r & hull)
            parts.append((hull,rim))
        outer=[(h,r) for h,r in parts if not any(h < g for g,s in parts)]
        free=board-set().union(*(h for h,r in outer))
        assert reach((-1,-1),free)==free
        assert not bad & free
        assert all(r<=free for h,r in outer)
        k=(len(bad),len(parts),len(outer),len(board)-len(free),sum(len(r) for h,r in outer))
        counts[k]+=1
    return [[list(k),v] for k,v in sorted(counts.items())]

def all_masks():
    for mask in range(1<<16):
        yield {(i%4,i//4) for i in range(16) if mask & (1<<i)}
def rings():
    for mask in range(1<<6):
        yield {(x,y) for x,y in product(range(11),repeat=2)
               if mask & (1<<max(abs(x-5),abs(y-5)))}
results={'4x4':examine(4,all_masks()),'concentric':examine(11,rings())}
Path('hulls_sets.run.json').write_text(json.dumps(results,sort_keys=True)+'\n',encoding='utf-8')

