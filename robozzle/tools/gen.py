import json
W,H=16,12
def blank(): return [['.']*W for _ in range(H)]
def path(g,pts,c='b'):
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        dx=(x1>x0)-(x1<x0); dy=(y1>y0)-(y1<y0); x,y=x0,y0
        while True:
            if g[y][x]=='.': g[y][x]=c
            if (x,y)==(x1,y1): break
            x+=dx;y+=dy
def put(g,x,y,c): g[y][x]=c
def star(g,x,y): g[y][x]=g[y][x].upper()
L=[]
# 1
g=blank(); path(g,[(1,5),(14,5)])
for x in (4,8,12,14): star(g,x,5)
L.append(dict(name="First steps",board=g,robot=dict(x=1,y=5,d=0),funcs=[3],sol=[["F","F1"]]))
# 2
g=blank(); path(g,[(2,2),(10,2),(10,9)]); put(g,10,2,'r')
for x,y in ((6,2),(10,6),(10,9)): star(g,x,y)
L.append(dict(name="Red means turn",board=g,robot=dict(x=2,y=2,d=0),funcs=[3],sol=[["F","r:R","F1"]]))
# 3 spiral
g=blank(); pts=[(1,1),(13,1),(13,10),(1,10),(1,3),(11,3),(11,8),(3,8),(3,5),(9,5)]
path(g,pts)
for p in pts[1:-1]: put(g,*p,'r')
for p in [(7,1),(13,6),(6,10),(9,5),(6,8)]: star(g,*p)
L.append(dict(name="Spiral",board=g,robot=dict(x=1,y=1,d=0),funcs=[3],sol=[["F","r:R","F1"]]))
# 4 stairs
g=blank(); pts=[(1,10)]; x,y=1,10
for i in range(7): x+=1; pts.append((x,y)); y-=1; pts.append((x,y))
path(g,pts); star(g,x,y); star(g,5,7); star(g,3,9)
L.append(dict(name="Staircase",board=g,robot=dict(x=1,y=10,d=0),funcs=[5],sol=[["F","L","F","R","F1"]]))
# 5 comb
g=blank(); path(g,[(1,8),(14,8)])
for x in (3,7,11):
    put(g,x,8,'g'); path(g,[(x,7),(x,5)]); put(g,x,5,'R')
star(g,14,8)
L.append(dict(name="Dead ends",board=g,robot=dict(x=1,y=8,d=0),funcs=[4,2],sol=[["F","g:L","r:F2","F1"],["L","L"]]))
# 6 big stairs
g=blank(); pts=[(1,10)]; x,y=1,10
for i in range(3): x+=3; pts.append((x,y)); y-=3; pts.append((x,y))
path(g,pts); star(g,x,y); star(g,4,7); star(g,7,4); star(g,10,10-6+0) if False else None
L.append(dict(name="Big steps",board=g,robot=dict(x=1,y=10,d=0),funcs=[5,3],sol=[["F2","L","F2","R","F1"],["F","F","F"]]))

D=[(1,0),(0,1),(-1,0),(0,-1)]
def run(lv):
    b=[list(r) for r in lv['board']]; r=lv['robot']; x,y,d=r['x'],r['y'],r['d']
    stack=[(0,0)]; steps=0
    while stack and steps<5000:
        f,pc=stack.pop(); prog=lv['sol'][f]
        if pc>=len(prog): continue
        stack.append((f,pc+1)); ins=prog[pc]; steps+=1
        if ':' in ins:
            c,ins=ins.split(':')
            if b[y][x].lower()!=c: continue
        if ins=='F':
            x+=D[d][0];y+=D[d][1]
            if not(0<=x<W and 0<=y<H) or b[y][x]=='.': return 'fell',steps
            if b[y][x].isupper():
                b[y][x]=b[y][x].lower()
                if not any(c.isupper() for row in b for c in row): return 'WIN',steps
        elif ins=='L': d=(d+3)%4
        elif ins=='R': d=(d+1)%4
        else: stack.append((int(ins[1])-1,0))
        if len(stack)>200: stack=stack[-200:]
    return 'loop',steps
out=[]
for lv in L:
    lv['board']=[''.join(r) for r in lv['board']]
    print(lv['name'],run(lv))
    out.append({k:lv[k] for k in('name','board','robot','funcs')})
json.dump(out,open('levels.json','w'))
for lv in out: print(lv['name']); print('\n'.join(lv['board']))
