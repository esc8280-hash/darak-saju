"""v55 ⑥ 엄격 시간순 검증(Temporal Validation) 실행기 — 익명 집계만 공개한다.

- 입력: 실제 사연 파일(저장소에 올리지 않는다). 기본 경로는 환경변수 DARAK_PRIVATE_EVENTS,
  없으면 ../private/events.json 을 찾는다. 없으면 '입력 비공개 — 실행 불가'로 결과에 적는다.
- 출력: results/temporal.json — 사람 이름·생년월일·사건 연도를 담지 않고,
  해시 앞 6자리 + 사건 수 + 모델별 적중/시험 수만 담는다.
- 이유: 이 저장소는 공개(GitHub Pages)다. v54 verify/results/loocv.json에는 본인 이름과
  생년월일, 지인 생년월일이 그대로 남아 있었다(성적서 Ⅶ장에 보고).
  v55 공개 자료는 익명·집계만 싣는다.
"""
import json, pathlib, os, hashlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
OUT = HERE / 'results'

def load_private():
    cands = [os.environ.get('DARAK_PRIVATE_EVENTS'), str(HERE / 'private' / 'events.json')]
    for c in cands:
        if c and pathlib.Path(c).is_file():
            return json.loads(pathlib.Path(c).read_text(encoding='utf-8'))
    return None

def main():
    people = load_private()
    if not people:
        (OUT / 'temporal.json').write_text(json.dumps({
            'status': 'not-run', 'reason': '실제 사연 입력이 비공개(저장소 밖)라 공개 실행기만으로는 돌릴 수 없습니다. 성적서에 실행 방법과 결과 요약을 적었습니다.'
        }, ensure_ascii=False, indent=1), encoding='utf-8')
        print('input not found — recorded as not-run')
        return
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + str(BASE / 'index.html'))
        pg.wait_for_timeout(800)
        rows = []
        for per in people:
            r = pg.evaluate("""(per) => {
              function setB(y,m,d,h,g){
                document.getElementById('birthYear').value=String(y);
                document.getElementById('birthMonth').value=String(m);
                document.getElementById('birthDay').value=String(d);
                document.getElementById('birthHour').value=String(h);
                document.getElementById('exactTimeInput').value='';
                document.querySelectorAll('#genderGroup .pill-btn').forEach(b=>{ if(b.dataset.val===g) b.click(); });
                document.querySelectorAll('#calGroup .pill-btn').forEach(b=>{ if(b.dataset.val==='solar') b.click(); });
                return runSajuDiagnosis({quiet:true});
              }
              if(!setB(per.y,per.m,per.d,per.h,per.g)) return {error:'chart'};
              return personalCalibrationTemporal(currentAnalysis, per.events);
            }""", per)
            r['id'] = hashlib.sha256(per['label'].encode('utf-8')).hexdigest()[:6]
            rows.append(r)
        b.close()
    agg = {}
    for k in ['none', 'v53', 'v54', 'v55']:
        hit = sum(r['models'][k]['hit'] for r in rows if 'models' in r)
        tested = sum(r['models'][k]['tested'] for r in rows if 'models' in r)
        agg[k] = {'hit': hit, 'tested': tested, 'rate': round(hit / tested * 1000) / 10 if tested else None}
    out = {
        'protocol': '대상 연도 T 이전 사건만 학습(시간순 절단) · 사건 2건 미만은 검증 불가',
        'models': {'none': '원국 기본 위험연도', 'v53': 'v53 보정', 'v54': 'v54 보정(오늘 기준 최근가중)', 'v55': 'v55 보정(기준연도=대상연도, 미래정보 차단)'},
        'people': [{'id': r['id'], 'n': r.get('n'), 'unverifiable': r.get('unverifiable'), 'note': r.get('note'),
                    'models': {k: {'hit': r['models'][k]['hit'], 'tested': r['models'][k]['tested'], 'rate': r['models'][k]['rate']} for k in ['none', 'v53', 'v54', 'v55']} if 'models' in r else r} for r in rows],
        'aggregate': agg,
        'note': '표본이 4명·사건 10여 건뿐이라 우연과 구분되지 않습니다. 이 결과로 보정 기능의 우수성을 주장하지 않습니다.',
        'pageErrors': errs[:3]
    }
    (OUT / 'temporal.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(out['aggregate'], ensure_ascii=False))

if __name__ == '__main__':
    main()
