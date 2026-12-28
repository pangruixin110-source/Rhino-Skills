from pathlib import Path
import json,collections,re
w=Path(__file__).resolve().parent;j=json.loads((w/'cad-survey.json').read_text());stats={tuple(i['path']):dict(i,bbox=[[1e30]*3,[-1e30]*3],leaves=0,linear=0)for i in j['instances']}
for r in j['leaves']:
 for k in range(1,len(r['path'])+1):
  a=stats[tuple(r['path'][:k])];a['leaves']+=1;a['linear']+=r.get('linear',False)
  for ax in range(3):a['bbox'][0][ax]=min(a['bbox'][0][ax],r['bbox'][0][ax]);a['bbox'][1][ax]=max(a['bbox'][1][ax],r['bbox'][1][ax])
# Retain modeling layers and candidate stair/rail leaves; all furniture remains available in original CAD.
keep={'建-墙-砖','建-窗','建-门','建-图框','看线','建-尺寸','PUB_TEXT','文字','A_INDX(索引)','_0','A_DOOR(门)'}
leaves=[r for r in j['leaves']if r['layer']in keep or any(re.search('stair|step|楼梯|台阶|扶手',n,re.I)for n in r['names'])];s={'leaves':leaves,'instances':list(stats.values()),'frames':j['frames'],'texts':j['texts'],'layers':j['layers']};(w/'cad-slim.json').write_text(json.dumps(s,ensure_ascii=False,separators=(',',':')))
print('leaves retained',len(leaves));print('names',collections.Counter(i['name']for i in j['instances']).most_common(30));print('levels',[(r['text'],r.get('position'))for r in j['texts']if re.search(r'[1-6]F|GF|B1|RF|[一二三四五六]层|台阶|楼梯',r['text'],re.I)]);print('large instances',[(i['name'],i['layer'],i['bbox'],i['leaves'])for i in stats.values()if i['bbox'][1][0]-i['bbox'][0][0]>5000 and i['bbox'][1][1]-i['bbox'][0][1]>5000 and i['leaves']<200]);print('kanxian',[(r.get('length'),r['bbox'])for r in leaves if r['layer']=='看线'])
