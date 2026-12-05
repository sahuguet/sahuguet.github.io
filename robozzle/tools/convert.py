import xml.etree.ElementTree as ET, json, os, re, html
NS={'a':'http://schemas.datacontract.org/2004/07/RoboCoder.GameState','s':'http://schemas.microsoft.com/2003/10/Serialization/Arrays'}
SRC=os.environ.get('RZ_SRC','src')  # folder holding the cloned source repos (see tools/README.md)
def t(l,k): e=l.find('a:'+k,NS); return e.text if e is not None and e.text is not None else ''
root=ET.parse(SRC+'/arch/levels.xml').getroot()
levels={}
for l in root.findall('a:LevelInfo2',NS):
    items=[s.text or '' for s in l.find('a:Items',NS)]; cols=[s.text or '' for s in l.find('a:Colors',NS)]
    board=[]
    for it,co in zip(items,cols):
        row=''
        for i,c in zip(it,co):
            if i=='#': row+='.'
            else:
                k={'R':'r','G':'g','B':'b'}.get(c,'b')
                row+=k.upper() if i=='*' else k
        board.append(row)
    funcs=[int(s.text) for s in l.find('a:SubLengths',NS)]
    while len(funcs)>1 and funcs[-1]==0: funcs.pop()
    vc=int(t(l,'DifficultyVoteCount') or 0); vs=int(t(l,'DifficultyVoteSum') or 0)
    id_=int(t(l,'Id'))
    levels[id_]=dict(id=id_,name=html.unescape(t(l,'Title')).strip() or f'Puzzle {id_}',author=t(l,'SubmittedBy'),date=t(l,'SubmittedDate')[:10],
        about=re.sub(r'\s+',' ',html.unescape(t(l,'About'))).strip()[:400],board=board,
        robot=dict(x=int(t(l,'RobotCol')),y=int(t(l,'RobotRow')),d=int(t(l,'RobotDir'))),funcs=funcs,paint=int(t(l,'AllowedCommands') or 0),
        diff=round(vs/vc,2) if vc else None,votes=vc,liked=int(t(l,'Liked') or 0),disliked=int(t(l,'Disliked') or 0),
        solvers=int(t(l,'Solutions') or 0),comments=int(t(l,'CommentCount') or 0),featured=t(l,'Featured')=='true')
for f in os.listdir(SRC+'/RobozzleSolver/data/puzzles'):
    if int(f) in levels: continue
    j=json.load(open(SRC+'/RobozzleSolver/data/puzzles/'+f))
    if not j: continue
    g=lambda k:'' if isinstance(j.get(k),dict) else str(j.get(k,''))
    board=[]
    for it,co in zip(j['Items'],j['Colors']):
        board.append(''.join('.' if i=='#' else ({'R':'r','G':'g','B':'b'}.get(c,'b').upper() if i=='*' else {'R':'r','G':'g','B':'b'}.get(c,'b')) for i,c in zip(it,co)))
    funcs=[int(x) for x in j['SubLengths']]
    while len(funcs)>1 and funcs[-1]==0: funcs.pop()
    vc=int(g('DifficultyVoteCount') or 0); vs=int(g('DifficultyVoteSum') or 0); id_=int(g('Id'))
    levels[id_]=dict(id=id_,name=html.unescape(g('Title')).strip() or f'Puzzle {id_}',author=g('SubmittedBy'),date=g('SubmittedDate')[:10],
        about=re.sub(r'\s+',' ',html.unescape(g('About'))).strip()[:400],board=board,robot=dict(x=int(g('RobotCol')),y=int(g('RobotRow')),d=int(g('RobotDir'))),
        funcs=funcs,paint=int(g('AllowedCommands') or 0),diff=round(vs/vc,2) if vc else None,votes=vc,liked=int(g('Liked') or 0),disliked=int(g('Disliked') or 0),
        solvers=int(g('Solutions') or 0),comments=int(g('CommentCount') or 0),featured=g('Featured')=='true',src='RobozzleSolver')
print('levels',len(levels))
# --- simulator (same rules as the game) ---
D=[(1,0),(0,1),(-1,0),(0,-1)]
def run(lv,prog,limit=1_000_000):
    b=[list(r) for r in lv['board']]; H=len(b); W=len(b[0]); r=lv['robot']; x,y,d=r['x'],r['y'],r['d']
    if b[y][x].isupper(): b[y][x]=b[y][x].lower()
    if not any(c.isupper() for row in b for c in row): return 'nostars',0
    stack=[[0,0]]; steps=0; maxst=1
    while steps<limit:
        while stack and stack[-1][1]>=len(prog[stack[-1][0]]): stack.pop()
        if not stack: return 'out',steps
        top=stack[-1]; s=prog[top[0]][top[1]]; top[1]+=1
        if s is None: continue
        steps+=1; op,c=s['op'],s.get('c')
        if c and b[y][x].lower()!=c: continue
        if op=='F':
            x+=D[d][0];y+=D[d][1]
            if not(0<=x<W and 0<=y<H) or b[y][x]=='.': return 'fell',steps
            if b[y][x].isupper():
                b[y][x]=b[y][x].lower()
                if not any(c.isupper() for row in b for c in row): return 'win',steps
        elif op in('L','R'): d=(d+(3 if op=='L' else 1))%4
        elif op[0]=='p': b[y][x]=op[1].upper() if b[y][x].isupper() else op[1]
        else:
            if top[1]>=len(prog[top[0]]): stack.pop()
            stack.append([int(op[1])-1,0]); maxst=max(maxst,len(stack))
            if len(stack)>100000: return 'stack',steps
    return 'limit',steps
# --- solutions from arnfaldur/RobozzleSolver ---
OPN={0:'F',1:'L',2:'R',3:'f1',4:'f2',5:'f3',6:'f4',7:'f5',9:'pr',10:'pg',12:'pb'}
CN={0:None,0x20:'r',0x40:'g',0x80:'b'}
def dec(v):
    v&=0xFF; o=v&0x1F; c=v&0xE0
    if o not in OPN or c not in CN: return None
    return {'op':OPN[o],'c':CN[c]}
stats={}
for f in os.listdir(SRC+'/RobozzleSolver/data/solutions'):
    id_=int(f); lv=levels.get(id_)
    if not lv: stats['nolevel']=stats.get('nolevel',0)+1; continue
    sols=json.load(open(f'{SRC}/RobozzleSolver/data/solutions/{f}'))
    best=None
    for s in sols:
        prog=[[dec(v) for v in fn][:lv['funcs'][i] if i<len(lv['funcs']) else 0] for i,fn in enumerate(s)][:len(lv['funcs'])]
        while len(prog)<len(lv['funcs']): prog.append([])
        res,st=run(lv,prog)
        if res=='win':
            n=sum(1 for fn in prog for s_ in fn if s_)
            if not best or n<best[1]: best=(prog,n,st)
        else: stats['bad_'+res]=stats.get('bad_'+res,0)+1
    if best:
        p=[[(s['c']+':' if s['c'] else '')+s['op'] if s else '' for s in fn] for fn in best[0]]
        while p and not any(p[-1]): p.pop()
        p=[[s for s in fn] for fn in p]
        lv['solution']={'program':p,'steps':best[2],'source':f'https://github.com/arnfaldur/RobozzleSolver/blob/master/data/solutions/{id_}','by':'RobozzleSolver (automatic solver by arnfaldur)'}
        stats['ok']=stats.get('ok',0)+1
print(stats)
print(sorted(l['solution']['steps'] for l in levels.values() if 'solution' in l)[-10:])
json.dump(levels,open('levels_full.json','w'))
