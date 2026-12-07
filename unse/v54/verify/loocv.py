"""v54 개인 보정 교차 검증(LOOCV) — 실제 사연이 확인된 사람만 사용한다.

- 조을상(1952-05-15 23:59): 본인이 적은 삶의 연표에서 사건 10건
- 지인 A~D: 사용자가 알려 준 실제 사건 1건씩
사건 단위 LOO: 사건 하나를 빼고 나머지로 보정한 뒤, 뺀 사건의 해를 보정 상위 5년이 잡는지 센다.
인물 단위 일반화: 사람마다 원국이 달라 다른 사람 사건으로 그 사람을 학습할 수 없다.
따라서 '인물 단위 교차 검증'은 각 인물의 사건을 전부 빼고(그 사람에 대한 학습 0건) 기본 규칙만으로
평가하는 것과 같아 A(보정 미적용)와 같은 값이 된다 — 그 사실을 결과에 적는다.
"""
import json, pathlib
from playwright.sync_api import sync_playwright

BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(__file__).resolve().parent / 'results'
OUT.mkdir(exist_ok=True)

PEOPLE = [
    {
        'label': '조을상(본인)', 'y': 1952, 'm': 5, 'd': 15, 'h': 23, 'mi': 59, 'g': 'male',
        'events': [
            {'year': 1958, 'type': 'relation', 'field': 'relation', 'note': '부친 별거(1955~1960)'},
            {'year': 1972, 'month': 6, 'type': 'accident', 'field': 'accident', 'note': '석회광산 종아리 상처'},
            {'year': 1984, 'month': 8, 'type': 'accident', 'field': 'accident', 'note': '팔목 동맥·인대 파열 수술'},
            {'year': 1997, 'type': 'relation', 'field': 'relation', 'note': '이성 문제로 인간관계 마찰'},
            {'year': 2001, 'month': 3, 'type': 'loss', 'field': 'loss', 'note': '부친 별세'},
            {'year': 2011, 'month': 5, 'type': 'accident', 'field': 'accident', 'note': '어깨 회전근개 수술'},
            {'year': 2016, 'month': 9, 'type': 'loss', 'field': 'loss', 'note': '모친상'},
            {'year': 2023, 'month': 3, 'type': 'accident', 'field': 'accident', 'note': '오른쪽 어깨 수술'},
            {'year': 2025, 'month': 3, 'type': 'accident', 'field': 'accident', 'note': '발목 접질림 7주'},
            {'year': 2025, 'month': 4, 'type': 'accident', 'field': 'accident', 'note': '접촉사고'}
        ]
    },
    {'label': '지인 A', 'y': 1952, 'm': 10, 'd': 29, 'h': 12, 'mi': 0, 'g': 'male',
     'events': [{'year': 2024, 'type': 'health', 'field': 'health', 'note': '늑막암 판정'}]},
    {'label': '지인 B', 'y': 1952, 'm': 9, 'd': 3, 'h': 21, 'mi': 30, 'g': 'male',
     'events': [{'year': 2025, 'type': 'health', 'field': 'health', 'note': '방광암 수술'}]},
    {'label': '지인 C', 'y': 1948, 'm': 12, 'd': 3, 'h': 10, 'mi': 0, 'g': 'male',
     'events': [{'year': 2025, 'month': 6, 'type': 'health', 'field': 'health', 'note': '암 수술'}]},
    {'label': '지인 D', 'y': 1952, 'm': 7, 'd': 11, 'h': 12, 'mi': 0, 'g': 'female',
     'events': [{'year': 1983, 'type': 'loss', 'field': 'loss', 'note': '남편 사별'}]}
]


def main():
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + str(BASE / 'index.html'))
        pg.wait_for_timeout(700)
        pg.evaluate('window.__T = ' + (pathlib.Path(__file__).resolve().parent / 'tests_v54.js').read_text(encoding='utf-8'))
        out = []
        for per in PEOPLE:
            r = pg.evaluate("""(p) => {
              const ok = __T.setBirth(p.y, p.m, p.d, p.h, p.g);
              if (!ok) return { label: p.label, error: 'chart fail' };
              const a = currentAnalysis;
              const cv = personalCalibrationLOOCV(a, p.events);
              const cal = p.events.length ? computePersonalCalibration(a, p.events, { skipOverfit: true }) : null;
              const calV54 = p.events.length ? computePersonalCalibration(a, p.events, { skipOverfit: true, mode: 'v54' }) : null;
              return {
                label: p.label, birth: `${p.y}-${p.m}-${p.d} ${p.h}:${p.mi}`,
                events: p.events.length,
                loo: cv,
                hitInSample: {
                  base: p.events.filter(e => (a.coldDiag.keyDangerYears || []).some(d => d.year === e.year)).length,
                  b: cal ? p.events.filter(e => (cal.calKeys || []).some(d => d.year === e.year)).length : null,
                  c: calV54 ? p.events.filter(e => (calV54.calKeys || []).some(d => d.year === e.year)).length : null
                },
                top5: cal ? cal.calKeys.map(d => d.year) : [],
                top5v54: calV54 ? calV54.calKeys.map(d => d.year) : []
              };
            }""", per)
            out.append(r)
        res = {'people': out, 'note': '사건 단위 LOO. 인물 단위 LOO는 각 인물의 학습 사건을 모두 빼면 A(보정 미적용)와 같아져 별도 값이 없다.', 'pageErrors': errs}
        (OUT / 'loocv.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
        for r in out:
            print(json.dumps({k: v for k, v in r.items() if k != 'loo'}, ensure_ascii=False)[:400])
            if 'loo' in r:
                print('  LOO', json.dumps({k: {'rate': v['rate'], 'ci': v['ciPct'], 'tested': v['tested']} for k, v in r['loo']['models'].items()}, ensure_ascii=False))
        print('errors', errs)
        b.close()


if __name__ == '__main__':
    main()
