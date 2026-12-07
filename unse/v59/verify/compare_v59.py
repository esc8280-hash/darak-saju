"""v59 엔진 대조 — 같은 120명×36일(4,320일)로 v58과 v59의 점수를 비교한다.

- v58: /unse/v58/index.html (이전 판, 수정 없음)
- v59: /unse/v59/index.html (이번 판)
같은 사람·같은 날짜에서 점수 총합·판정 분포·경계일·점수 변동률을 낸다.
결과는 results/compare-v58-v59.json (개인 이름·생년월일 없음: 인덱스·날짜·점수만).
"""
import json, pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent  # unse/
OUT = HERE / 'results'
OUT.mkdir(exist_ok=True)

JS = r"""() => {
  function setB(y,m,d,h,g){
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
  const out={charts:0,days:0,sum:0,good:0,warn:0,neutral:0,boundary:0,rows:[]};
  let x=424242; const rnd=()=>{x=(x*1664525+1013904223)>>>0;return x/4294967296;};
  let made=0;
  while(made<120){
    const y=1910+Math.floor(rnd()*110), m=1+Math.floor(rnd()*12), d=1+Math.floor(rnd()*28), h=2*Math.floor(rnd()*12), g=rnd()<0.5?'male':'female';
    if(!setB(y,m,d,h,g)) continue;
    out.charts++; made++;
    const a=currentAnalysis;
    for(let mm=1;mm<=12;mm++) for(const dd of [5,15,25]){
      const ev=evaluateDayFortune(a,2026,mm,dd);
      out.days++; out.sum+=ev.score;
      if(ev.status==='good') out.good++; else if(ev.status==='warn') out.warn++; else out.neutral++;
      if(ev.boundary) out.boundary++;
      out.rows.push({c:made-1, d:`2026-${String(mm).padStart(2,'0')}-${String(dd).padStart(2,'0')}`, s:ev.score, st:ev.status, b:ev.boundary?1:0});
    }
  }
  out.mean=Math.round(out.sum/out.days*100)/100;
  out.goodPct=Math.round(out.good/out.days*1000)/10;
  out.warnPct=Math.round(out.warn/out.days*1000)/10;
  out.boundaryPct=Math.round(out.boundary/out.days*1000)/10;
  return out;
}"""

def run(page_path):
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + str(page_path))
        pg.wait_for_timeout(900)
        r = pg.evaluate(JS)
        r['pageErrors'] = errs[:3]
        b.close()
        return r

def main():
    v58 = run(ROOT / 'v58' / 'index.html')
    v59 = run(ROOT / 'v59' / 'index.html')
    rows58 = v58.pop('rows'); rows59 = v59.pop('rows')
    changed = 0; statusChanged = 0; deltas = []
    for a, b in zip(rows58, rows59):
        if a['s'] != b['s']: changed += 1
        if a['st'] != b['st']: statusChanged += 1
        deltas.append(b['s'] - a['s'])
    n = len(deltas)
    deltas_sorted = sorted(deltas)
    out = {
        'v58': v58, 'v59': v59,
        'compare': {
            'days': n,
            'scoreChanged': changed, 'scoreChangedPct': round(changed / n * 1000) / 10,
            'statusChanged': statusChanged, 'statusChangedPct': round(statusChanged / n * 1000) / 10,
            'meanDelta': round(sum(deltas) / n * 100) / 100,
            'minDelta': deltas_sorted[0], 'maxDelta': deltas_sorted[-1],
            'deltaDist': {str(k): deltas.count(k) for k in sorted(set(deltas))}
        },
        'note': 'v59에서 지지 육합화 판정·세력 반영과 40·60 문턱 완충(결정창 확대)이 일진 점수·판정을 바꾼 차이입니다. 같은 사람·같은 날짜 대조이며 개인 정보는 담지 않습니다.'
    }
    (OUT / 'compare-v58-v59.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(out['compare'], ensure_ascii=False))
    print('v58', v58['sum'], 'v59', v59['sum'])

if __name__ == '__main__':
    main()
