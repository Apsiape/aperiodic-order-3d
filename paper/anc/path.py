"""Radius-one windows of a pulse moving on a reduced vertical frame."""

def port():
    results = []
    for rail in range(7):
        X = 6+11*rail
        windows = {}
        path = [(t,10) for t in range(-4,1)]+[(t,max(10,min(22,26-t))) for t in range(22)]
        for t,r in path:
            for z in range(max(-3,t-1),min(21,t+2)):
                for y in (r-1,r,r+1):
                    for x in (X-1,X,X+1):
                        sig = x%11,y,z
                        shift = 13+9*(x-X)+3*(y-r)+z-t
                        windows[sig] = windows.get(sig,0) | (1<<shift)
        results.append(windows)
    assert all(x==results[-1] for x in results)
    types = set((*k,v) for k,v in results[-1].items())
    tag = sum(v*(x+13*y+567*z+2269) for x,y,z,v in types)
    return [len(results),len(results[0]),len(types),tag]

if __name__ == '__main__':
    print(port())
