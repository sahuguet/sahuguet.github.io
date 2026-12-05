import json
L={int(k):v for k,v in json.load(open('levels_full.json')).items()}
BLOG='https://robozzle.blogspot.com'
res={}
def add(i,kind,label,url):
    res.setdefault(i,[]).append(dict(kind=kind,label=label,url=url))
featured={244:'/p/waveform.html',500:'/2018/12/solved-robozzle-puzzle-500-movable-paint.html',503:'/p/marine-march.html',981:'/p/stack-memory-tutorial-1.html',
 9808:'/2018/12/robozzle-9808-colorful-line.html',9833:'/2018/12/robozzle-puzzle-number-9833-huh-solved.html',9879:'/2018/12/robozzle-9879-double-counting-solved.html',10797:'/2018/12/solved-puzzle-10797-strange-stack.html'}
for i,p in featured.items(): add(i,'writeup','Solution write-up (RoboZZle Solutions blog)',BLOG+p)
ext={41:'windmill041',42:'powers042',45:'around-we-go-1045',154:'missing-red-tile154',159:'labyrinth159',166:'left-on-green-first-time166',168:'simple-flattening168',
 204:'let-lines-guide-you204',206:'the206',224:'evil-green224',225:'timer225',280:'fun-with-paint280',285:'skull285',289:'colorful-bar289',376:'leftovers376',
 416:'red-cross416',425:'flip-flop425',449:'green-turn449',514:'evil-knievels-evil-cave514',532:'spirelli532',536:'recursed536',548:'cube-extreme548',
 615:'turn-around615',616:'turn-around-2',656:'limit-your-stack656',2647:'priorities-priorities2647'}
for i,p in ext.items(): add(i,'solution','Solution image + comments (robozzlesolutions.blogspot.com)',f'http://robozzlesolutions.blogspot.com/2011/01/{p}.html')
vid={34:'nwz4DKGQNDU',152:'9IfXkJ6xzOI',179:'5z9FXj_W5zU',195:'hKF_s50x3lI',305:'qzxXLHCIIGE',332:'BFUZP8BDdsY',346:'NxFx5QKAjhM',358:'xsiCF0vlLMk',594:'vkXVFg007j8',1127:'9ScEDD9dK10',1422:'ZqubeOixixE'}
for i,v in vid.items(): add(i,'video','Video walkthrough (YouTube)','https://www.youtube.com/watch?v='+v)
nn={143:'double-recursion-2',499:'felling-a-little-cross',108:'first-kind-of-memory',311:'follow-directions-II',305:'follow-directions',416:'red-cross',61:'red-green',109:'second-kind-of-memory',587:'the-cross'}
for i,p in nn.items(): add(i,'solution','Solution screenshot (Nnadozie/robozzleExercises)','https://github.com/Nnadozie/robozzleExercises/tree/master/'+p)
# short hints, paraphrased from the cited pages
hints={
 981:[('Start with a forward move, then a call to F1 that only fires on green. Somewhere around slot 4 or 5 a blue-conditioned call to F1 is likely; there are no right turns, so combine lefts and forwards. Blue and green calls stack the rest of F1; make the stacked instruction red-conditioned so it only acts on red.',BLOG+'/p/stack-memory-tutorial-1.html')],
 354:[('Leave the red tile, turn, then call F2 to build up the stack.',BLOG+'/p/stack-memory-tutorial-1.html')],
 532:[('If on blue call F1, otherwise move forward and turn right. Only the first non-blue tile matters; the other colours are irrelevant.',BLOG+'/p/stack-memory-tutorial-1.html')],
 352:[('Solve 354 first; the same stack idea carries over.',BLOG+'/p/stack-memory-tutorial-1.html')],
 656:[('F2 repeats a fixed number of times; when its conditional call fails on a non-blue tile, the stacked commands after it run. F1 mostly turns the robot to face up for the next column.','http://robozzlesolutions.blogspot.com/2011/01/limit-your-stack656.html')],
 305:[('Ask yourself: what to stack, how to stack it, and how to throw away (pop) used stack entries.','https://github.com/Nnadozie/robozzleExercises/tree/master/follow-directions')],
 311:[('The order in which the green-conditioned calls stack up for right turns is the tricky part.','https://github.com/Nnadozie/robozzleExercises/tree/master/follow-directions-II')],
 444:[('Count red tiles with several red-conditioned calls to F2 in a row; F2 moves forward and recurses on blue.',BLOG+'/p/solution-list.html')],
 1251:[('Paint the starting square red so the robot can recognise it later before jumping to F2.',BLOG+'/p/solution-list.html')],
}
stack_ids={981,354,532,352,1736,10797,656,179,536,152,346,358,594,1422,332,9879,444,472,714,305,311,108,109,143,1061}
paint_ids={500,280,9808,289,1251}
out=[];skipped=0
for i in sorted(L):
    l=L[i]; b=l['board']; r=l['robot']
    ok=len(b)==12 and all(len(x)==16 for x in b) and 0<=r['y']<12 and 0<=r['x']<16 and b[r['y']][r['x']]!='.' and any(c.isupper() for x in b for c in x) and l['funcs'] and l['funcs'][0]>0
    if not ok: skipped+=1; continue
    rec={k:l[k] for k in ('id','name','author','date','board','robot','funcs','paint','diff','votes','liked','disliked','solvers','comments','featured') if l.get(k) not in (None,'',0,False) or k in('id','board','robot','funcs')}
    if l.get('about'): rec['about']=l['about']
    if i in res: rec['links']=res[i]
    if i in hints: rec['hints']=[dict(text=t,source=s) for t,s in hints[i]]
    if 'solution' in l: rec['solution']=l['solution']
    tags=[]
    if i in stack_ids: tags.append('stack')
    if i in paint_ids or l['paint']: tags.append('paint')
    if tags: rec['tags']=tags
    out.append(rec)
print('levels',len(out),'skipped',skipped,'with links',sum('links' in r for r in out),'hints',sum('hints' in r for r in out),'solutions',sum('solution' in r for r in out),'featured',sum(r.get('featured',False) for r in out))
missing=[i for i in set(res)|set(hints) if i not in L]; print('refs to missing puzzles',sorted(missing))
s=json.dumps(out,separators=(',',':'),ensure_ascii=False); open('levels.json','w').write(s); print(len(s)//1024,'KB')
