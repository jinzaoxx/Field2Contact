"""Verify the released task results with the Python standard library."""
from collections import defaultdict, Counter
from pathlib import Path
from hashlib import sha256
from statistics import median
from math import isclose
import csv

HERE=Path(__file__).resolve().parent
def read(name):
    with (HERE/(name+'.csv')).open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))
actions={(r['task'],r['i'],r['j']):r for r in read('outcomes')}
assert len(actions)==150
assert len({r['trace_sha'] for r in actions.values()})==150
results=defaultdict(list)
index={}
for c in read('choices'):
    t,b,a,i,j,s=(c[k] for k in ('task','backend','arm','i','j','seed'))
    key=t,b,a,i,s
    assert key not in index and s in ['101','202','303']
    index[key]=j
    results[t,b,a].append(actions[t,i,j])
for r in read('overall'):
    k=tuple(r[f] for f in ('task','backend','arm'))
    arr=results.pop(k)
    assert len(arr)==int(r['n'])==dict(banana=48,brush=18,bag=24)[k[0]]
    for col in ['contact','gentle','success']:
        assert sum(int(a[col]) for a in arr)==int(r[col])
        assert isclose(float(r[col+'_pct']),100*int(r[col])/len(arr))
    values=[float(a['physical']) for a in arr if a['physical']]
    assert len(values)==int(r['measured'])
    if values:assert isclose(median(values),float(r['median']))
    else:assert r['median']==''
    if k[-1] in ('raw','full'):
        print('%-7s  %s  %-5s   %2d/%s   %5.1f%%'%(*k,int(r['success']),r['n'],float(r['success_pct'])))
assert not results
for r in read('paired'):
    t,b,a,endpoint=(r[f] for f in ('task','backend','base','endpoint'))
    changes=Counter()
    for (task,back,arm,i,s),j in index.items():
        if (task,back,arm)!=(t,b,a):continue
        new=index[t,b,'full',i,s]
        changes[int(actions[t,i,new][endpoint])-int(actions[t,i,j][endpoint])]+=1
    assert (changes[1],changes[-1],changes[0])==tuple(int(r[d]) for d in ['gain','loss','ties'])
movies={}
for f in read('films'):
    t,i,b,s=f['task'],f['i'],f['backend'],f['seed']
    movies[f['id']]=f
    for side,arm in [('left','raw'),('right','full')]:
        j=f[side+'_j']
        ac=actions[t,i,j]
        assert ac['success']==f[side+'_success'] and ac['trace_sha']==f[side+'_trace']
        if f['mode']=='policy':assert index[t,b,arm,i,s]==j
        elif f['mode']=='shared':
            assert {v for (tt,bb,aa,ii,ss),v in index.items() if tt==t and i==ii and aa in ('raw','full')}=={j}
        elif f['mode']=='tie':
            assert index[t,b,arm,i,s]==j and f['left_j']==f['right_j']
        elif f['mode']=='cross':
            bb='act' if side=='left' else 'dp3'
            assert index[t,bb,'raw',i,s]==index[t,bb,'full',i,s]==j
        else: assert f['mode']=='fixed'
    movie=HERE.parent/'films/tasks'/(f['id']+'.mp4')
    assert sha256(movie.read_bytes()).hexdigest()==f['sha256']
for p in read('previews'):
    assert p['trace']==movies[p['source']][p['side']+'_trace']
    assert sha256((HERE.parent/'films/tasks'/(p['id']+'.mp4')).read_bytes()).hexdigest()==p['sha256']
fixture=read('fixture')
assert len(fixture)==2 and len({row['q_m'] for row in fixture})==1
assert len({row['reference_mesh_sha']for row in fixture})==1
assert [r['success']for r in fixture]==['0','1']
assert actions['bag','9','1']['trace_sha']==fixture[0]['trace_sha']
assert sha256((HERE.parent/'films/tasks/bag-fixture.mp4').read_bytes()).hexdigest()==fixture[0]['comparison_sha']
print('All task summaries, paired outcomes and replay hashes verified.')
