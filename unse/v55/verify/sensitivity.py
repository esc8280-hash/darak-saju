import json, pathlib, time
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent

JS = r"""(mode) => {
  function setBirth(y,m,d,h,g){
    document.getElementById('userName').value='민감도';
    document.getElementById('birthYear').value=String(y);
    document.getElementById('birthMonth').value=String(m);
    document.getElementById('birthDay').value=String(d);
    document.getElementById('birthHour').value=String(h);
    document.getElementById('exactTimeInput').value='';
    document.querySelectorAll('#genderGroup .pill-btn').forEach(b=>{ if(b.dataset.val===g) b.click(); });
    document.querySelectorAll('#calGroup .pill-btn').forEach(b=>{ if(b.dataset.val==='solar') b.click(); });
    return runSajuDiagnosis({quiet:true});
  }
  if(!setBirth(1952,5,15,0,'male')) return {fail:true};
  const a=currentAnalysis;
  const days=[]; let seed=20261207; const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296;};
  for(let i=0;i<720;i++) days.push([2026,1+Math.floor(rnd()*12),1+Math.floor(rnd()*28)]);
  const st=()=>days.map(d=>evaluateDayFortune(a,d[0],d[1],d[2]).status);
  const base=st();
  const scale=(f,all)=>{const walk=o=>Object.keys(o).forEach(k=>{if(typeof o[k]==='number'){if(all||(k!=='scoreBase'&&k!=='scoreScale'))o[k]=Math.round(o[k]*f*10000)/10000;}else if(o[k]&&typeof o[k]==='object')walk(o[k]);});walk(DAY_TUNE);};
  const out={};
  const factors=[0.9,1.1,0.8,1.2,0.7,1.3];
  factors.forEach(f=>{
    ['signal','all'].forEach(mm=>{
      const snap=JSON.parse(JSON.stringify(DAY_TUNE));
      scale(f, mm==='all');
      const s2=st();
      const restore=(o,src)=>Object.keys(src).forEach(k=>{if(typeof src[k]==='number')o[k]=src[k];else if(src[k]&&typeof src[k]==='object')restore(o[k],src[k]);});
      restore(DAY_TUNE,snap);
      out[mm+' x'+f]=Math.round(s2.filter((s,i)=>s!==base[i]).length/s2.length*1000)/10;
    });
  });
  return out;
}"""

res = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, path in [('v53', BASE.parent / 'v53/index.html'), ('v54', BASE.parent / 'v54/index.html'), ('v55', BASE / 'index.html')]:
        pg = b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + str(path)); pg.wait_for_timeout(700)
        r = pg.evaluate(JS)
        r['pageErrors'] = errs[:3]
        res[name] = r
        print(name, r)
        pg.close()
    b.close()
(HERE / 'results' / 'sensitivity.json').write_text(json.dumps({
    'chart': '1952-05-15 00시(자시) 남 · 2026년 720일 · 난수시드 20261207',
    'unit': '확정 판정(good/warn/neutral)이 기준선과 달라진 날의 비율(%)',
    'note': 'signal=신호 가중치만, all=v53 방식대로 scoreBase·scoreScale까지 함께 흔듦. v53은 경계일 개념이 없어 status만 비교했다.',
    'result': res
}, ensure_ascii=False, indent=1), encoding='utf-8')
