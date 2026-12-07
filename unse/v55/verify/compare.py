import json, pathlib, time
from playwright.sync_api import sync_playwright

JS = r"""() => {
  function setBirth(y,m,d,h,g){
    document.getElementById('userName').value='비교';
    document.getElementById('birthYear').value=String(y);
    document.getElementById('birthMonth').value=String(m);
    document.getElementById('birthDay').value=String(d);
    document.getElementById('birthHour').value=String(h);
    document.getElementById('exactTimeInput').value='';
    document.querySelectorAll('#genderGroup .pill-btn').forEach(b=>{ if(b.dataset.val===g) b.click(); });
    document.querySelectorAll('#calGroup .pill-btn').forEach(b=>{ if(b.dataset.val==='solar') b.click(); });
    return runSajuDiagnosis({quiet:true});
  }
  const out={n:0,sum:0,good:0,warn:0,neutral:0,boundary:0,min:100,max:0,days:0,rows:[],errs:[]};
  let x=424242;
  const rnd=()=>{x=(x*1664525+1013904223)>>>0;return x/4294967296;};
  for(let i=0;i<120;i++){
    const y=1910+Math.floor(rnd()*110), m=1+Math.floor(rnd()*12), d=1+Math.floor(rnd()*28), h=Math.floor(rnd()*24), g=rnd()<0.5?'male':'female';
    if(!setBirth(y,m,d,h,g)) continue;
    out.n++;
    const a=currentAnalysis;
    for(let mm=1;mm<=12;mm++){
      for(const dd of [5,15,25]){
        const ev=evaluateDayFortune(a,2026,mm,dd);
        out.sum+=ev.score; out.days++;
        if(ev.score>out.max) out.max=ev.score;
        if(ev.score<out.min) out.min=ev.score;
        if(ev.status==='good') out.good++; else if(ev.status==='warn') out.warn++; else out.neutral++;
        if(ev.boundary) out.boundary++;
        out.rows.push({p:i, date:`2026-${String(mm).padStart(2,'0')}-${dd}`, s:ev.score, st:ev.status, b:ev.boundary?1:0});
      }
    }
  }
  out.mean=Math.round(out.sum/out.days*100)/100;
  out.goodPct=Math.round(out.good/out.days*1000)/10;
  out.warnPct=Math.round(out.warn/out.days*1000)/10;
  out.neutralPct=Math.round(out.neutral/out.days*1000)/10;
  out.boundaryPct=Math.round(out.boundary/out.days*1000)/10;
  return out;
}"""

# v55 고유: 결합 전/후와 근거를 함께 남긴다
JS55 = r"""() => {
  function setBirth(y,m,d,h,g){
    document.getElementById('userName').value='비교';
    document.getElementById('birthYear').value=String(y);
    document.getElementById('birthMonth').value=String(m);
    document.getElementById('birthDay').value=String(d);
    document.getElementById('birthHour').value=String(h);
    document.getElementById('exactTimeInput').value='';
    document.querySelectorAll('#genderGroup .pill-btn').forEach(b=>{ if(b.dataset.val===g) b.click(); });
    document.querySelectorAll('#calGroup .pill-btn').forEach(b=>{ if(b.dataset.val==='solar') b.click(); });
    return runSajuDiagnosis({quiet:true});
  }
  const out={n:0,sum:0,baseSum:0,good:0,warn:0,neutral:0,boundary:0,min:100,max:0,days:0,rows:[],rules:{},agree:{}};
  let x=424242;
  const rnd=()=>{x=(x*1664525+1013904223)>>>0;return x/4294967296;};
  for(let i=0;i<120;i++){
    const y=1910+Math.floor(rnd()*110), m=1+Math.floor(rnd()*12), d=1+Math.floor(rnd()*28), h=Math.floor(rnd()*24), g=rnd()<0.5?'male':'female';
    if(!setBirth(y,m,d,h,g)) continue;
    out.n++;
    const a=currentAnalysis;
    for(let mm=1;mm<=12;mm++){
      for(const dd of [5,15,25]){
        const ev=evaluateDayFortune(a,2026,mm,dd);
        out.sum+=ev.score; out.baseSum+=ev.engine.baseScore; out.days++;
        if(ev.score>out.max) out.max=ev.score;
        if(ev.score<out.min) out.min=ev.score;
        if(ev.status==='good') out.good++; else if(ev.status==='warn') out.warn++; else out.neutral++;
        if(ev.boundary) out.boundary++;
        out.agree[ev.engine.agreement]=(out.agree[ev.engine.agreement]||0)+1;
        ev.engine.rules.forEach(r=>{ out.rules[r]=(out.rules[r]||0)+1; });
        out.rows.push({p:i, date:`2026-${String(mm).padStart(2,'0')}-${dd}`, s:ev.score, base:ev.engine.baseScore, d:ev.engine.delta, st:ev.status, b:ev.boundary?1:0, ag:ev.engine.agreement});
      }
    }
  }
  out.mean=Math.round(out.sum/out.days*100)/100;
  out.baseMean=Math.round(out.baseSum/out.days*100)/100;
  out.goodPct=Math.round(out.good/out.days*1000)/10;
  out.warnPct=Math.round(out.warn/out.days*1000)/10;
  out.neutralPct=Math.round(out.neutral/out.days*1000)/10;
  out.boundaryPct=Math.round(out.boundary/out.days*1000)/10;
  return out;
}"""

results = {}
BASE = pathlib.Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, path, js in [('v53', BASE.parent / 'v53/index.html', JS), ('v54', BASE.parent / 'v54/index.html', JS), ('v55', BASE / 'index.html', JS55)]:
        pg = b.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + str(path))
        pg.wait_for_timeout(700)
        t0 = time.time()
        r = pg.evaluate(js)
        r['sec'] = round(time.time() - t0, 1)
        r['errors'] = errs[:3]
        results[name] = r
        print(name, {k: v for k, v in r.items() if k not in ('rows',)})
        pg.close()
    b.close()

out = pathlib.Path(__file__).resolve().parent / 'results'
out.mkdir(parents=True, exist_ok=True)
# 대응표: 같은 사람·같은 날짜 행을 맞세운다
r53, r54, r55 = results['v53']['rows'], results['v54']['rows'], results['v55']['rows']
table = []
for a, b2, c in zip(r53, r54, r55):
    assert a['p'] == b2['p'] == c['p'] and a['date'] == b2['date'] == c['date']
    table.append({'p': a['p'], 'date': a['date'], 'v53': a['s'], 'v54': b2['s'], 'v55': c['s'],
                  'v55base': c['base'], 'delta': c['d'], 'st53': a['st'], 'st54': b2['st'], 'st55': c['st'],
                  'changed53to54': a['s'] != b2['s'], 'changed54to55': b2['s'] != c['s'],
                  'statusChanged54to55': b2['st'] != c['st'], 'agree': c['ag']})
summary = {
    'people': results['v55']['n'], 'days': results['v55']['days'],
    'totals': {'v53': results['v53']['sum'], 'v54': results['v54']['sum'], 'v55': results['v55']['sum']},
    'means': {'v53': results['v53']['mean'], 'v54': results['v54']['mean'], 'v55': results['v55']['mean']},
    'v55baseMean': results['v55']['baseMean'],
    'status': {
        'v53': [results['v53']['goodPct'], results['v53']['warnPct'], results['v53']['neutralPct'], results['v53']['boundaryPct']],
        'v54': [results['v54']['goodPct'], results['v54']['warnPct'], results['v54']['neutralPct'], results['v54']['boundaryPct']],
        'v55': [results['v55']['goodPct'], results['v55']['warnPct'], results['v55']['neutralPct'], results['v55']['boundaryPct']]
    },
    'changed54to55Score': sum(1 for r in table if r['changed54to55']),
    'changed54to55Status': sum(1 for r in table if r['statusChanged54to55']),
    'agree': results['v55'].get('agree', {}),
    'rules': results['v55'].get('rules', {}),
    'seconds': {'v53': results['v53']['sec'], 'v54': results['v54']['sec'], 'v55': results['v55']['sec']},
    'pageErrors': {k: results[k]['errors'] for k in results}
}
(out / 'compare-v53-v54-v55.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding='utf-8')
(out / 'compare-table-4320.json').write_text(json.dumps(table, ensure_ascii=False), encoding='utf-8')
print(json.dumps(summary, ensure_ascii=False, indent=1)[:2500])
