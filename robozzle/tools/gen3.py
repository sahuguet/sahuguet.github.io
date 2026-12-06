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
def star(g,*ps):
    for x,y in ps: g[y][x]=g[y][x].upper()
D=[(1,0),(0,1),(-1,0),(0,-1)]
def run(lv,sol,limit=20000):
    b=[list(r) for r in lv['board']]; r=lv['robot']; x,y,d=r['x'],r['y'],r['d']
    st=[[0,0]]; steps=0; maxd=1
    while steps<limit:
        while st and st[-1][1]>=len(sol[st[-1][0]]): st.pop()
        if not st: return 'out',steps,maxd
        t=st[-1]; ins=sol[t[0]][t[1]]; t[1]+=1
        if not ins: continue
        steps+=1
        if ':' in ins:
            c,ins=ins.split(':')
            if b[y][x].lower()!=c: continue
        if ins=='F':
            x+=D[d][0];y+=D[d][1]
            if not(0<=x<W and 0<=y<H) or b[y][x]=='.': return 'fell',steps,maxd
            if b[y][x].isupper():
                b[y][x]=b[y][x].lower()
                if not any(c.isupper() for row in b for c in row): return 'WIN',steps,maxd
        elif ins in('L','R'): d=(d+(3 if ins=='L' else 1))%4
        elif ins[0]=='p': b[y][x]=ins[1].upper() if b[y][x].isupper() else ins[1]
        else:
            if t[1]>=len(sol[t[0]]): st.pop()
            st.append([int(ins[1])-1,0]); maxd=max(maxd,len(st))
    return 'loop',steps,maxd
packs={}
def lvl(pack,name,g,robot,funcs,sol,hint,paint=0,bad=()):
    L=dict(name=name,board=[''.join(r) for r in g],robot=dict(zip('xyd',robot)),funcs=funcs,paint=paint,hint=hint,sol=sol)
    res=run(L,sol); assert res[0]=='WIN',(name,res)
    for b in bad:
        rb=run(L,b); assert rb[0]!='WIN',(name,'naive solution wins',b)
    used=sum(1 for f in sol for s in f if s); assert all(len(f)<=n for f,n in zip(sol,funcs)) and len(sol)<=len(funcs),name
    L['steps']=res[1]; packs.setdefault(pack,[]).append(L); print(f'{pack:6}{name:26} {res}  slots {funcs}')
# ---------------- Kids 1: functions ----------------
g=blank(); path(g,[(4,8),(8,8),(8,6),(4,6),(4,8)]); star(g,(8,8),(8,6),(4,6),(6,6))
lvl('kf','Around the block',g,(4,8,0),[3,5,3],[["f2","f3","f1"],["F","F","F","F","L"],["F","F","L"]],
    "The two long sides are the same, and so are the two short sides. Put a long side in F2, a short side in F3, then repeat.")
g=blank(); pts=[(1,10),(3,10),(3,8),(5,8),(5,6),(7,6),(7,4),(9,4),(9,2),(11,2)]; path(g,pts); star(g,(3,10),(5,8),(7,6),(9,4),(11,2))
lvl('kf','Stairs for two',g,(1,10,0),[5,2],[["f2","L","f2","R","f1"],["F","F"]],
    "Every step is two moves forward. Put \"forward, forward\" in F2 and use it twice in each step.")
g=blank(); c=(7,6); path(g,[(7,4),(7,8)]); path(g,[(5,6),(9,6)]); star(g,(7,4),(9,6),(7,8),(5,6))
lvl('kf','Flower',g,(7,6,3),[3,6],[["f2","L","f1"],["F","F","L","L","F","F"]],
    "Make F2 visit one petal and come back to the middle. Then F1 only has to turn and repeat.")
g=blank()
for y in range(3,11):
    for x in range(4,8): g[y][x]='G'
g[10][4]='g'
lvl('kf','Mow the lawn',g,(4,10,0),[3,6,6],[["f2","f3","f1"],["F","F","F","L","F","L"],["F","F","F","R","F","R"]],
    "Mow one row going right, step up, then one row going left. Use one function for each direction.")
# ---------------- Kids 2: colours ----------------
g=blank(); pts=[(3,3),(12,3),(12,8),(3,8),(3,3)]; path(g,pts)
for p in pts[1:]: put(g,*p,'r')
star(g,(8,3),(12,6),(6,8),(3,5))
lvl('kc','Red light, turn right',g,(3,3,0),[3],[["F","r:R","f1"]],
    "A red tile means turn right. Make the turn only happen on red.",bad=[[["F","R","f1"]]])
g=blank(); pts=[(13,10),(13,1),(2,1),(2,9),(11,9),(11,3),(4,3),(4,7),(9,7),(9,5),(6,5)]; path(g,pts)
for p in pts[1:-1]: put(g,*p,'g')
star(g,(13,5),(7,1),(2,6),(11,6),(6,5))
lvl('kc','Green means left',g,(13,10,3),[3],[["F","g:L","f1"]],"This time green tiles tell the robot to turn left.")
g=blank(); pts=[(1,10),(5,10),(5,7),(2,7),(2,3),(6,3),(6,1),(10,1),(10,6),(13,6),(13,10)]; path(g,pts)
turns='ggrrrrrgr'  # computed below
dirs=[]
for a,b_,c_ in zip(pts,pts[1:],pts[2:]):
    d1=(b_[0]-a[0],b_[1]-a[1]); d2=(c_[0]-b_[0],c_[1]-b_[1]); cr=d1[0]*d2[1]-d1[1]*d2[0]
    put(g,*b_,'r' if cr>0 else 'g')
star(g,(3,7),(4,3),(8,1),(12,6),(13,10))
lvl('kc','Snake river',g,(1,10,0),[4],[["F","g:L","r:R","f1"]],"Green turns left, red turns right. Both turns fit in F1.")
g=blank(); path(g,[(1,8),(14,8)])
for x in (3,6,9,12): put(g,x,8,'g'); put(g,x,7,'B')
star(g,(14,8))
lvl('kc','Picking cherries',g,(1,8,0),[3,6],[["F","g:f2","f1"],["L","F","L","L","F","L"]],
    "On a green tile, call F2. F2 picks the cherry above and comes back facing the right way.")
g=blank(); path(g,[(1,6),(14,6)])
for x,c_ in ((3,'g'),(5,'r'),(7,'g'),(9,'r'),(11,'r'),(13,'g')):
    put(g,x,6,c_); put(g,x,5 if c_=='g' else 7,'B')
lvl('kc','Cherries up and down',g,(1,6,0),[4,6,6],[["F","g:f2","r:f3","f1"],["L","F","L","L","F","L"],["R","F","R","R","F","R"]],
    "Cherries above green tiles, cherries below red ones. Give each kind its own helper function.")
# ---------------- Kids 3: painting ----------------
g=blank(); path(g,[(3,9),(11,9)]); put(g,11,9,'R'); path(g,[(3,8),(3,2)]); star(g,(3,2)); star(g,(7,9))
lvl('kp','Leave a mark',g,(3,9,0),[2,5],[["pg","f2"],["F","r:L","r:L","g:R","f2"]],
    "Paint your starting tile green before you leave. When you come back, green tells you where to turn.",paint=2,
    bad=[[["f2"],["F","r:L","r:L","g:R","f2"]]])
g=blank(); path(g,[(2,6),(8,6)]); put(g,8,6,'R'); path(g,[(7,5),(7,2)]); star(g,(7,2),(7,4))
lvl('kp','Paint the crossroads',g,(2,6,0),[5,2],[["F","r:f2","g:R","pg","f1"],["L","L"]],
    "Paint every tile green as you go. When you get back to the crossroads it will be green, so you can turn there.",paint=2,
    bad=[[["F","r:f2","g:R","f1"],["L","L"]]])
g=blank(); pts=[(3,8),(3,3),(10,3),(10,8),(3,8)]; path(g,pts)
for p in pts[1:4]: put(g,*p,'r')
path(g,[(3,9),(3,10)]); star(g,(7,3),(10,6),(6,8),(3,10))
lvl('kp','Once around the block',g,(3,8,3),[2,4],[["pg","f2"],["F","r:R","g:L","f2"]],
    "Mark the corner where you start. When you see your mark again, you have been all the way round.",paint=2,
    bad=[[["f2"],["F","r:R","g:L","f2"]]])
# ---------------- Stack counting ----------------
g=blank(); path(g,[(3,7),(11,7)]); put(g,11,7,'R'); path(g,[(5,6),(5,2)]); star(g,(5,2),(5,4))
lvl('sk','Boomerang',g,(5,7,0),[3,5,2],[["f2","R","f3"],["F","b:f2","r:L","r:L","F"],["F","f3"]],
    "Each blue tile you cross can leave one \"forward\" waiting on the stack for the trip back.",
    bad=[[["F","r:L","r:L","f1"]],[["f2","R","f3"],["F","r:L","r:L","f2"],["F","f3"]]])
g=blank(); path(g,[(1,9),(5,9)]); put(g,5,9,'r'); path(g,[(5,8),(5,0)]); path(g,[(6,1),(10,1)]); star(g,(10,1),(5,4))
lvl('sk','Double it',g,(1,9,0),[3,5,2],[["f2","R","f3"],["F","b:f2","r:L","F","F"],["F","f3"]],
    "Go north twice as far as you went east: leave two moves on the stack for every tile.",
    bad=[[["f2","R","f3"],["F","b:f2","r:L","F"],["F","f3"]]])
g=blank(); path(g,[(1,9),(9,9)]); put(g,9,9,'r'); path(g,[(9,8),(9,3)]); path(g,[(10,5),(13,5)]); star(g,(13,5),(9,7))
lvl('sk','Halve it',g,(1,9,0),[3,5,2],[["f2","R","f3"],["F","F","b:f2","r:L","F"],["F","f3"]],
    "Move two tiles per recursive call, but leave only one move waiting.",
    bad=[[["f2","R","f3"],["F","b:f2","r:L","F"],["F","f3"]]])
g=blank(); path(g,[(1,10),(5,10)]); put(g,5,10,'r')
x,y=5,10; pts=[(x,y)]
for i in range(6): y-=1; pts.append((x,y)); x+=1; pts.append((x,y))
path(g,pts); path(g,[(9,6),(13,6)]); star(g,(13,6),(7,8))
lvl('sk','Staircase count',g,(1,10,0),[2,6,2],[["f2","f3"],["F","b:f2","L","F","R","F"],["F","f3"]],
    "One waiting entry on the stack can hold a whole stair step, not just one move.",
    bad=[[["f2","f3"],["F","b:f2","L","F","R"],["F","f3"]]])
g=blank(); path(g,[(1,9),(13,9)])
for x_ in (3,6,7,10): put(g,x_,9,'r')
put(g,13,9,'g'); path(g,[(13,8),(13,2)],'g'); path(g,[(14,5),(15,5)]); star(g,(15,5),(13,7))
lvl('sk','Count the reds',g,(1,9,0),[3,4,2,2],[["f2","R","f4"],["F","g:L","r:f3","b:f2"],["f2","F"],["F","f4"]],
    "Only red tiles should leave something on the stack. Blue tiles can loop with a tail call, which adds nothing.",
    bad=[[["f2","R","f4"],["F","g:L","b:f2","r:f2"],["f2","F"],["F","f4"]],[["f2","R","f4"],["F","g:L","f3",""],["f2","F"],["F","f4"]]])
for k,v in packs.items():
    for L in v: L['board']=[r for r in L['board']]
json.dump(packs,open('packs.json','w'))
