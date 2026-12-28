import json, pathlib
w=pathlib.Path.cwd();old=w.parent/'south-sports-dorm-20261202'
frame=next(x for x in json.loads((w/'frames.json').read_text()) if x['role']=='dorm')
x,y=frame['origin'];X,Y=frame['max']
v=json.loads((w/'vectors.json').read_text())['dorm-3F']
leaves=[dict(layer='建-图框',bbox=[[x,y,0],[X,Y,0]],points=[],path=[])]
for q in v:
 a={**q,'points':[[px+x,py+y,0] for px,py in q['xy']]}
 if 'arc' in q:
  arc=q['arc'];a['arc']={'center':[arc['center'][0]+x,arc['center'][1]+y],'ends':[[px+x,py+y] for px,py in arc['ends']]}
 leaves.append(a)
(w/'cad-paths.json').write_text(json.dumps({'leaves':leaves},ensure_ascii=False))
s=(old/'plan_dorm.py').read_text()
start=s.index('rails=[]')
end=s.index('def op(x):',start)
s=s[:start]+'rails=[]\n'+s[end:]
(w/'plan_dorm.py').write_text(s)
