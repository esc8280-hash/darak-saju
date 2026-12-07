# -*- coding: utf-8 -*-
"""t25 v59↔v60 같은 명조·같은 날짜 대응 시험 (120명 × 36일 = 4,320일)"""
import json, pathlib
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent
V60 = HERE.parent / 'index.html'
V59 = HERE.parent.parent / 'v59' / 'index.html'
SET = json.loads((HERE / 'blind-ditianshui-new-119.json').read_text(encoding='utf-8'))[:120]
CODE = """(set)=>{ const out=[]; for (const c of set){ const ps=DL1.fromChars(c.pillars); if(!ps) continue; const L2=DL2.analyze(DL1.seal(ps,{gender:'M',source:'pillars'})); if(!L2||!L2.ok) continue; const P=L2.pillars; const a=Object.assign({},L2,{L2:L2,dStem:P[2].stem,dBranch:P[2].branch,mStem:P[1].stem,mBranch:P[1].branch,yStem:P[0].stem,yBranch:P[0].branch,hStem:P[3].stem,hBranch:P[3].branch,yongsinEl:L2.yongsin.adopted,huisinEl:L2.hui,gisinEl:L2.gi,johuYongsinEl:L2.yongsin.johu.el,daeunList:[],elCount:L2.power,gyeokStem:L2.gyeok.stem,gyeokgukName:L2.gyeok.name,strengthScore100:L2.strength.score}); const days=[]; for(let m=1;m<=12;m++){ for(const d of [3,13,23]){ const ev=evaluateDayFortune(a,2026,m,d); days.push([m,d,ev.score,ev.status]); } } out.push({key:c.key,yong:L2.yongsin.adopted,strength:L2.strength.level,special:(L2.special.typeAdopted&&L2.special.typeAdopted.name)||'',days:days}); } return out; }"""
with sync_playwright() as p:
    b = p.chromium.launch()
    pgs = {}
    for name, path in [('v59', V59), ('v60', V60)]:
        pg = b.new_page(); pg.goto('file://' + str(path)); pg.wait_for_timeout(900)
        pgs[name] = pg
    r59 = pgs['v59'].evaluate(CODE, SET)
    r60 = pgs['v60'].evaluate(CODE, SET)
    b.close()
key = lambda r: r['key']
m60 = {key(r): r for r in r60}
score_diff = status_diff = days = 0
max_abs = 0
by_chart = []
for r in r59:
    q = m60.get(r['key'])
    if not q: continue
    sd = 0
    for a, bb in zip(r['days'], q['days']):
        days += 1
        dscore = abs(bb[2] - a[2]); max_abs = max(max_abs, dscore)
        if dscore: score_diff += 1; sd += 1
        if bb[3] != a[3]: status_diff += 1
    by_chart.append({'key': r['key'], 'yong': [r['yong'], q['yong']], 'strength': [r['strength'], q['strength']], 'special': [r['special'], q['special']], 'dayScoreDiff': sd})
out = {
    'charts': len(by_chart), 'days': days,
    'scoreChangedDays': score_diff, 'scoreChangedPct': round(score_diff / days * 100, 1) if days else None,
    'statusChangedDays': status_diff, 'statusChangedPct': round(status_diff / days * 100, 1) if days else None,
    'maxAbsScoreDiff': max_abs,
    'yongChangedCharts': sum(1 for x in by_chart if x['yong'][0] != x['yong'][1]),
    'strengthChangedCharts': sum(1 for x in by_chart if x['strength'][0] != x['strength'][1]),
    'specialChangedCharts': sum(1 for x in by_chart if x['special'][0] != x['special'][1]),
    'examples': [x for x in by_chart if x['dayScoreDiff']][:10]
}
(HERE / 'results').mkdir(exist_ok=True)
(HERE / 'results' / 't25.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(out, ensure_ascii=False)[:1200])
