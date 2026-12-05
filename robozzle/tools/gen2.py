import json
exec(open('gen.py').read().split("D=[(1,0)")[0])  # reuse helpers + old levels in L
D=[(1,0),(0,1),(-1,0),(0,-1)]
def run(lv,sol):
    b=[list(r) for r in lv['board']]; r=lv['robot']; x,y,d=r['x'],r['y'],r['d']
    stack=[[0,0]]; steps=0
    while steps<5000:
        while stack and stack[-1][1]>=len(sol[stack[-1][0]]): stack.pop()
        if not stack: return 'out',steps
        top=stack[-1]; ins=sol[top[0]][top[1]]; top[1]+=1; steps+=1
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
        elif ins in('pr','pg','pb'): b[y][x]=ins[1].upper() if b[y][x].isupper() else ins[1]
        else:
            if top[1]>=len(sol[top[0]]): stack.pop()
            stack.append([int(ins[1])-1,0])
    return 'loop',steps
N=[]
# Left and right: winding path, green=left, red=right
g=blank(); pts=[(1,10),(5,10),(5,7),(2,7),(2,4),(8,4),(8,8),(12,8),(12,2)]
path(g,pts); 
for p,c in zip(pts[1:-1],'ggrrrgg'): put(g,*p,c)
star(g,12,2); star(g,3,4); star(g,8,6); star(g,3,7)
N.append(dict(name="Left and right",board=g,robot=dict(x=1,y=10,d=0),funcs=[4],sol=[["F","g:L","r:R","F1"]]))
# Snake
g=blank(); x0,x1=1,13; pts=[(x0,1)]; y=1; east=True
while y+2<=9:
    xe=x1 if east else x0; pts+= [(xe,y),(xe,y+2)]; y+=2; east=not east
pts.append((x1 if east else x0,y)); path(g,pts)
for i,p in enumerate(pts[1:-1]): put(g,*p,'r' if p[0]==x1 else 'g')
for p in [(7,1),(4,3),(10,5),(2,7),(pts[-1])]: star(g,*p)
N.append(dict(name="Snake",board=g,robot=dict(x=1,y=1,d=0),funcs=[4],sol=[["F","r:R","g:L","F1"]]))
# Square (counting, one colour)
g=blank(); pts=[(4,8),(4,3),(9,3),(9,8),(5,8)]; path(g,pts)
for p in [(4,3),(9,3),(9,8),(5,8),(7,3)]: star(g,*p)
N.append(dict(name="Square",board=g,robot=dict(x=4,y=8,d=3),funcs=[2,5],sol=[["F2","F1"],["F","F","F","F","F","R"][:5]+[]]))
N[-1]['funcs']=[2,6]; N[-1]['sol']=[["F2","F1"],["F","F","F","F","F","R"]]
# Square wave
g=blank(); pts=[(1,6)]; x=1
for i in range(3): pts+= [(x+2,6),(x+2,5),(x+4,5),(x+4,6)]; x+=4
pts.append((x+1,6)); path(g,pts)
for p in [(3,5),(7,5),(11,5),(x+1,6)]: star(g,*p)
N.append(dict(name="Square wave",board=g,robot=dict(x=1,y=6,d=0),funcs=[3,5,5],sol=[["F2","F3","F1"],["F","F","L","F","R"],["F","F","R","F","L"]]))
# Count and turn (recursion)
g=blank(); path(g,[(1,9),(6,9),(6,1)]); put(g,6,9,'r'); path(g,[(6,4),(13,4)]); star(g,13,4); star(g,6,6)
N.append(dict(name="Count and turn",board=g,robot=dict(x=1,y=9,d=0),funcs=[3,4,2],sol=[["F2","R","F3"],["F","b:F2","r:L","F"],["F","F3"]]))
# Breadcrumbs (paint)
g=blank()
for r in range(H): pass
path(g,[(1,6),(9,6),(9,9),(5,9),(5,6)],'g'); 
for p in [(9,6),(9,9),(5,9)]: put(g,*p,'r')
star(g,9,9); star(g,1,6); star(g,2,6)
N.append(dict(name="Breadcrumbs",board=g,robot=dict(x=4,y=6,d=0),funcs=[5],paint=True,sol=[["F","r:R","b:L","pb","F1"]]))
allL=L+N
for lv in allL:
    lv['board']=[''.join(r) if not isinstance(r,str) else r for r in lv['board']]
    print(f"{lv['name']:16}",run(lv,lv['sol']))
order=["First steps","Red means turn","Staircase","Spiral","Left and right","Snake","Dead ends","Square","Big steps","Square wave","Count and turn","Breadcrumbs"]
by={l['name']:l for l in allL}
out=[{k:by[n][k] for k in('name','board','robot','funcs','paint') if k in by[n]} for n in order]
open('lv2.min.json','w').write(json.dumps(out,separators=(',',':')))
for lv in N: print(lv['name']); print('\n'.join(lv['board']))
