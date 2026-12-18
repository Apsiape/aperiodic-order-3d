"""Radius-one windows of a pulse moving on a reduced vertical frame."""
import itertools
from collections import Counter

def tunnel():
    # Reduced pitch (11), one pulse per half, y shift spread over 12 layers.
    # Consecutive z planes have fixed coarse labels and y cut flags.
    # Compare full radius-1 histograms near the two taps and along the tunnel.
    rows = 38
    def calc(lane):
        # Start with a low port at y=10. The high port at y=22
        # shifts one unit per step at steps 5,...,16 to meet the next low port.
        grid = set()
        for x in (6+11*lane,):
            grid.add((x,22,0))
            for z in range(1,22):
                for xx,yy,zz in list(grid):
                    if zz == z-1:
                        grid.add((xx,yy-int(5 <= z <= 16),z))
            for z in range(-4,1):
                grid.add((x,10,z))
        colors = Counter()
        for x in range(1,77):
            for y in range(1,rows-1):
                for z in range(-3,21):
                    if not any((x+dx,y+dy,z+dz) in grid for dx in (-1,0,1)
                               for dy in (-1,0,1) for dz in (-1,0,1)):
                        continue
                    code = 0
                    # radius 1 around the anchor, ordered dx,dy,dz with dz fastest
                    for dx,dy,dz in itertools.product((-1,0,1),repeat=3):
                        code = 2*code + int((x+dx,y+dy,z+dz) in grid)
                    # Static background near a live lane, with hidden lane number.
                    colors[(x%11,y,z,code)] += 1
        return colors
    all_hist = [calc(lane) for lane in range(7)]
    assert all(v == all_hist[0] for v in all_hist)
    h = all_hist[0]
    return [len(all_hist),sum(h.values()),len(h),
            sum((1+a+13*b+567*(c+4))*word*n for (a,b,c,word),n in h.items())]

if __name__ == '__main__':
    print(tunnel())
