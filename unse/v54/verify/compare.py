import json, pathlib, sys, time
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
  const out={n:0,sum:0,good:0,warn:0,neutral:0,boundary:0,min:100,max:0,sigSum:0,days:0};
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

results = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, path in [('v53', '/workspace/darak-saju/unse/v53/index.html'), ('v54', '/workspace/darak-saju/unse/v54/index.html')]:
        pg = b.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + path)
        pg.wait_for_timeout(700)
        t0 = time.time()
        r = pg.evaluate(JS)
        r['sec'] = round(time.time() - t0, 1)
        r['errors'] = errs[:3]
        results[name] = r
        print(name, json.dumps(r, ensure_ascii=False))
        pg.close()
    b.close()
(pathlib.Path(__file__).resolve().parent / 'results/compare-v53-v54.json').write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding='utf-8')
