"""v56 ⑦ 민감도 시험 — v55와 v56에 같은 합성 명식·같은 720일·같은 난수로 가중치를 흔든다.

- 방식① 신호: 신호 가중치만 ±10/20/30% (점수 기본값·배율 고정)
- 방식② 전체: v53이 쓰던 방식대로 scoreBase·scoreScale까지 함께 흔든다
- 명식은 합성(1985-03-21 06시 남)만 쓴다. 실제 개인 생년월일을 쓰지 않는다.
결과: results/sensitivity.json
"""
import json, pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = HERE / 'results'
OUT.mkdir(exist_ok=True)

JS = r"""() => {
  function setB(y,m,d,h,g){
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
  if(!setB(1985,3,21,6,'male')) return {fail:'setBirth'};
  const a=currentAnalysis;
  const days=[]; let seed=20261207; const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296;};
  for(let i=0;i<720;i++) days.push([2026,1+Math.floor(rnd()*12),1+Math.floor(rnd()*28)]);
  const statusOf=()=>days.map(d=>evaluateDayFortune(a,d[0],d[1],d[2]).status);
  const base=statusOf();
  const runMode=(mode,factor)=>{
    const snap=JSON.parse(JSON.stringify(DAY_TUNE));
    const walk=(o)=>Object.keys(o).forEach(k=>{
      if(typeof o[k]==='number'){ if(mode==='all'||(k!=='scoreBase'&&k!=='scoreScale')) o[k]=Math.round(o[k]*factor*10000)/10000; }
      else if(o[k]&&typeof o[k]==='object') walk(o[k]);
    });
    walk(DAY_TUNE);
    const st=statusOf();
    const restore=(o,src)=>Object.keys(src).forEach(k=>{ if(typeof src[k]==='number') o[k]=src[k]; else if(src[k]&&typeof src[k]==='object') restore(o[k],src[k]); });
    restore(DAY_TUNE,snap);
    const flip=st.filter((s,i)=>s!==base[i]).length;
    return Math.round(flip/st.length*1000)/10;
  };
  const out={signal:{},all:{},boundaryPct:Math.round(days.filter(d=>evaluateDayFortune(a,d[0],d[1],d[2]).boundary).length/days.length*1000)/10};
  [0.9,1.1,0.8,1.2,0.7,1.3].forEach(f=>{ out.signal['x'+f]=runMode('signal',f); out.all['x'+f]=runMode('all',f); });
  return out;
}"""

def run(path):
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + str(path)); pg.wait_for_timeout(900)
        r = pg.evaluate(JS); r['pageErrors'] = errs[:3]
        b.close(); return r

def main():
    v55 = run(ROOT / 'v55' / 'index.html')
    v56 = run(ROOT / 'v56' / 'index.html')
    out = {
        'chart': '합성 명식(1985-03-21 06시 남) · 2026년 720일 · 난수시드 20261207',
        'unit': '확정 판정(good/warn/neutral)이 기준선과 달라진 날의 비율(%)',
        'result': {'v55': v55, 'v56': v56},
        'note': 'signal=신호 가중치만, all=v53 방식대로 scoreBase·scoreScale까지 함께 흔듦. 실제 개인 생년월일을 쓰지 않는다.'
    }
    (OUT / 'sensitivity.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({'v55': {k: v55[k] for k in ('signal', 'all', 'boundaryPct')}, 'v56': {k: v56[k] for k in ('signal', 'all', 'boundaryPct')}}, ensure_ascii=False))

if __name__ == '__main__':
    main()
