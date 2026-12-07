"""v55 ⑦ 신규 봉인 블라인드 시험 — 《滴天髓闡微》通神論 十二·八格篇의 명조 6기.

- 봉인 표본: sealed-pitiansui.json. v54의 개발 표본(『자평진전』 부집명례 91기)과
  겹치지 않는 별도 원전에서 뽑았다(파이썬으로 간지 중복 0건 확인).
- 규칙: 이 표본은 엔진 규칙을 확정한 뒤 **한 번만** 평가한다. 결과를 보고 규칙을 고치지 않는다.
- 한계: ① 웹 원문(공개 고전 DB)에서 옮겨 적어 인쇄본 판본·쪽수는 확인하지 못했다.
        ② 6기뿐이라 통계적 결론을 낼 수 없다. ③ 원전의 격 이름은 '用神' 기준인 경우가 있어
        월령 본기로 격을 세우는 앱과 명명 기준이 다를 수 있다 — 그 차이도 결과에 적는다.
"""
import json, pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
OUT = HERE / 'results'
CLASSIC_MAP = {
    '正官格': ['정관격'], '雜氣正官': ['정관격'], '財格': ['정재격', '편재격'], '印格': ['정인격', '편인격'],
    '食神格': ['식신격'], '偏官格': ['편관격'], '傷官格': ['상관격'], '陽刃格': ['양인격'],
    '建祿格': ['건록격', '월겁격'], '雜格': ['특수'], '倒沖格': ['특수'], '朝陽格': ['특수'],
    '合祿格': ['특수'], '井欄格': ['특수'], '遙合格': ['특수'], '刑合格': ['특수'],
}

def main():
    sealed = json.loads((HERE / 'sealed-pitiansui.json').read_text(encoding='utf-8'))
    dev = json.loads((HERE / 'classics-japyeong.json').read_text(encoding='utf-8'))
    dev_set = set(''.join(c['pillars']) for c in dev)
    overlap = [c['name'] for c in sealed if ''.join(c['pillars']) in dev_set]
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + str(BASE / 'index.html'))
        pg.wait_for_timeout(800)
        rows = []
        for c in sealed:
            r = pg.evaluate("""(ps) => {
              const f = v55PillarDate(ps);
              if (!f || f.error) return { error: f && f.error };
              initPathBSelects();
              for (let i = 0; i < 4; i++) {
                document.getElementById('pb' + i + 's').value = String(STEMS_CHARS.indexOf(ps[i][0]));
                document.getElementById('pb' + i + 'b').value = String(BRANCHES_CHARS.indexOf(ps[i][1]));
              }
              runPathBAnalysis();
              const a = currentAnalysis;
              return { app: a.gyeokgukName, sp: a.specialGrid ? a.specialGrid.name : ((a.specialTree && a.specialTree.adopted) || ''),
                       base: a.gyeokgukBase, mBranch: a.mBranch, dStem: a.dStem, str: a.strengthScore100,
                       gyeokPos: a.gyeokHiddenPos, date: f };
            }""", c['pillars'])
            if r.get('error'):
                rows.append({ 'name': c['name'], 'cat': c['cat'], 'error': r['error'] })
                continue
            nm = str(r['app']); want = CLASSIC_MAP.get(c['cat'], [])
            isSp = bool(r.get('sp'))
            ok = any(w == '특수' and isSp or (w != '특수' and nm.startswith(w)) for w in want)
            rows.append({ 'name': c['name'], 'cat': c['cat'], 'app': nm, 'ok': ok,
                          'special': r.get('sp'), 'gyeokPos': r.get('gyeokPos'), 'strength': r.get('str'),
                          'note': '월령 본기 기준 격' })
        b.close()
    hit = sum(1 for r in rows if r.get('ok'))
    tested = sum(1 for r in rows if 'app' in r)
    out = {
        'source': '《滴天髓闡微》通神論 十二·八格 (第009篇), 웹 원문 https://yuanhai.org/shuji/ditiansui-chanwei/009-ba-ge/',
        'sealed': len(sealed), 'tested': tested, 'hit': hit,
        'rate': round(hit / tested * 1000) / 10 if tested else None,
        'overlapWithDevSet': overlap,
        'rows': rows,
        'caveats': [
            '6기뿐이라 통계적 결론을 낼 수 없다.',
            '웹 원문에서 옮겨 적어 인쇄본 판본·권·쪽수는 확인하지 못했다(원문 URL만 확인).',
            '원전이 用神 기준으로 격을 부른 경우(예: 己巳庚午丙午甲午를 傷官生財格)와 월령 본기 기준(양인격)이 달라 불일치가 생긴다 — 이는 엔진 오류가 아니라 명명 기준 차이다.',
            '이 결과를 본 뒤 규칙을 고치지 않았다(봉인 1회 평가).'
        ],
        'pageErrors': errs[:3]
    }
    (OUT / 'blind-sealed.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: out[k] for k in ['sealed', 'tested', 'hit', 'rate', 'overlapWithDevSet']}, ensure_ascii=False))
    for r in rows:
        print(r.get('cat'), '→', r.get('app'), r.get('ok'), r.get('name'))

if __name__ == '__main__':
    main()
