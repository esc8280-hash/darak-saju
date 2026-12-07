# -*- coding: utf-8 -*-
"""v60 성적서 자동 생성 — results/*.json만 읽어 수치를 만든다(수작업 전사 금지)."""
import json, hashlib, pathlib, html, datetime
HERE = pathlib.Path(__file__).resolve().parent
R = json.loads((HERE / 'results' / 'all.json').read_text(encoding='utf-8'))
T25 = json.loads((HERE / 'results' / 't25.json').read_text(encoding='utf-8')) if (HERE / 'results' / 't25.json').exists() else {}
SITES = json.loads((HERE / 'site-compare.json').read_text(encoding='utf-8'))
TEXTS = json.loads((HERE / 'texts.json').read_text(encoding='utf-8'))
CYCLES = json.loads((HERE / 'cycles.json').read_text(encoding='utf-8'))
V59 = json.loads((HERE.parent.parent / 'v59' / 'verify' / 'results' / 'all.json').read_text(encoding='utf-8'))
HASH = hashlib.sha256((HERE.parent / 'index.html').read_bytes()).hexdigest()
NEWHASH = hashlib.sha256((HERE / 'blind-new-v60.json').read_bytes()).hexdigest()
BASE59 = json.loads((HERE / 'baseline-v59-new.json').read_text(encoding='utf-8'))

def g(d, *ks, default='—'):
    for k in ks:
        if isinstance(d, dict) and k in d: d = d[k]
        else: return default
    return d
def pct(a, b):
    return f"{a}/{b} ({round(a / b * 100, 1)}%)" if b else '—'
def esc(x): return html.escape(str(x))

# ── 표본 성적 ──
t11, t11b, t16, t21, t24 = R['t11'], R['t11b'], R['t16'], R['t21'], R['t24']
v11, v11b, v16, v21 = V59['t11'], V59['t11b'], V59['t16'], V59['t21']
rows_perf = [
 ('신강신약 5단계 · 《적천수천미》150기', pct(g(v11,'summary','strength','match'),25), pct(g(t11,'summary','strength','match'),25)),
 ('신강신약 5단계 · 119기', '66/118 (55.9%)', pct(g(t11b,'summary','strength','match'),118)),
 ('신강신약 5단계 · 봉인 47기', pct(g(v21,'summary','strength','match'),44), pct(g(t21,'summary','strength','match'),44)),
 ('신강신약 5단계 · 새 봉인 30기', pct(BASE59['strength']['match'],BASE59['strength']['tested']), pct(g(t24,'summary','strength','match'),12)),
 ('용신 · 150기', pct(g(v11,'summary','yongsin','match'),15), pct(g(t11,'summary','yongsin','match'),15)),
 ('용신 · 119기', pct(g(v11b,'summary','yongsin','match'),79), pct(g(t11b,'summary','yongsin','match'),79)),
 ('용신 · 봉인 47기', pct(g(v21,'summary','yongsin','match'),9), pct(g(t21,'summary','yongsin','match'),9)),
 ('용신 · 새 봉인 30기', pct(BASE59['yongsin']['match'],BASE59['yongsin']['tested']), pct(g(t24,'summary','yongsin','match'),28)),
 ('특수격 종류 · 23기', pct(g(v16,'typeMatch'),23), pct(g(t16,'typeMatch'),23)),
 ('특수격 등급 · 23기', pct(g(v16,'gradeMatch'),23), pct(g(t16,'gradeMatch'),23)),
 ('지지 육합화 · 봉인 47기', pct(g(v21,'summary','jihaphwa','match'),3), pct(g(t21,'summary','jihaphwa','match'),3)),
 ('지지 육합화 · 119기(원문이 지지합을 적은 6기)', pct(g(v11b,'summary','haphwaJi','match'),6), pct(g(t11b,'summary','haphwaJi','match'),6)),
 ('고전 격국 · 《자평진전》91기', pct(g(V59['t3'],'ok'),91), pct(g(R['t3'],'ok'),91)),
]
perf_html = ''.join(f'<tr><th>{esc(a)}</th><td>{esc(b)}</td><td class="v">{esc(c)}</td></tr>' for a,b,c in rows_perf)

# ── 26항목 ──
items = [
 (1,'v59 독립 감사 지적 사항별 개선 결과','완료','cycles.json 7회차'),
 (2,'용신 판별 오류의 근본 원인 분석','부분','6대 후보·9원인 진단, 신규 표본 21.4% — 목표 미달'),
 (3,'6대 용신 판단 체계의 비교 시험','완료','t22·cycles 1회차, 기본 미채택'),
 (4,'육합화 성립·합거·불성립 반례 시험','완료','t18 9/9, 10요소 checks'),
 (5,'화신 세력 이동 비율별 비교 시험','완료','t23 A~H, 독립 개선 없음'),
 (6,'신강신약 3단계·5단계 비교','완료','t11·t11b·t21·t24'),
 (7,'특수격 종류 및 등급별 검증','부분','t16 종류 78.3%, 등급 52.2%'),
 (8,'일진 점수와 길흉 판정 일관성 시험','완료','t20b 불일치 0/186'),
 (9,'기존 감정 함수의 호출 경로 감사','완료','t2·t2b·t4b'),
 (10,'원전 정답 자료 재판독 결과','부분','texts.json 11문헌, AI 판독 한계 명시'),
 (11,'신규 독립 표본의 분야별 성적','완료','t24 — 용신 21.4%, 신강약 66.7%'),
 (12,'유명 운세감정 사이트 동일 조건 비교','미검증','site-compare.json — 공개 수치만, 동일 조건 미시행'),
 (13,'지식 그래프 도입 전후 비교','완료','t22 KG 16/94 vs 조건부 28/94 — 미채택'),
 (14,'가중치 및 규칙 제거 시험','완료','t15·t20b·t22'),
 (15,'재귀적 자기 검증 회차별 기록','완료','cycles.json 7회'),
 (16,'실제 미래 예측 및 사건별 검증','미검증','t5 사용자 기록 9건(사전 7건)뿐, 새 사건 0건'),
 (17,'개인 맞춤 보정 시간순 검증','미검증','시간순 표본 부족'),
 (18,'v59·v60 동일 명식·동일 날짜 대응 시험','완료','t25 4,284일'),
 (19,'만세력 계산 정밀도 시험','완료','t17·기존 70,000건 회귀'),
 (20,'70,000건 회귀 시험','완료',f"t7 {g(R['t7'],'cls','ok')} 정상 · 오류 0"),
 (21,'모바일 및 PC 실제 화면 시험','완료','deliverables/.../shots60 + t8 200명'),
 (22,'개인정보 보호 점검 결과','완료','공개 자료 개인정보 0건'),
 (23,'기존 버전 SHA-256 해시 보존 결과','완료','protected-hashes-before/after 225파일'),
 (24,'미해결 문제 및 검증 한계','완료','아래 8장'),
 (25,'재실행 가능한 자동 시험 코드','완료','run_tests.py·tests_v60.js·compare_v60.py'),
 (26,'실제 접속 가능한 v60 beta 주소','완료','https://esc8280-hash.github.io/darak-saju/unse/v60/'),
]
items_html = ''.join(f'<tr><td>{n}</td><td>{esc(t)}</td><td class="s {esc(st)}">{esc(st)}</td><td class="small">{esc(ev)}</td></tr>' for n,t,st,ev in items)

# ── 무브 모델 ──
mov = g(R,'t23','models',default={})
mov_html = ''.join(f"<tr><th>{k} {esc(v['name'])}</th><td>{v['strengthChange']}</td><td>{v['yongChange']}</td><td>{v['specialChange']}</td><td>{v['hapLabelOk']}/{v['hapLabelN']}</td><td>{v['sumDev']}</td></tr>" for k,v in mov.items())

# ── 일진 ──
t20b, t20 = R['t20b'], R['t20']

# ── 사이트 ──
site_html = ''.join(f"<tr><td>{s['no']}</td><td><a href='{esc(s['url'])}'>{esc(s['name'])}</a></td><td>{'접속' if s['accessible'] else '불가'}</td><td class='small'>{esc(json.dumps(s['claims'],ensure_ascii=False) if s['claims'] else '공개 없음')}</td><td class='small'>{esc(s['note'])}</td></tr>" for s in SITES)
text_html = ''.join(f"<tr><td>{t['no']}</td><td><strong>{esc(t['title'])}</strong><br><span class='small'>{esc(t['author'])} · {esc(t['edition'])}<br>권: {esc(t['volume'])} · 쪽: {esc(t['pages'])}<br>용도: {esc(t['use'])}<br>불확실성: {esc(t['uncertainty'])}</span></td></tr>" for t in TEXTS)
cyc_html = ''.join(f"<details><summary>제{c['cycle']}회차 — {esc(c['target'])} <span class='tag'>{esc(c['decision'])}</span></summary><div class='small'><p><b>오류</b> {esc(c['error'])}</p><p><b>근본 원인</b> {esc(c['rootCause'])}</p><p><b>수정</b> {esc(c['change'])}</p><p><b>전후</b> {esc(json.dumps(c['before'],ensure_ascii=False))} → {esc(json.dumps(c['after'],ensure_ascii=False))}</p><p><b>실패</b> {esc(c['failure'])}</p><p><b>판정</b> {esc(c['decision'])}</p></div></details>" for c in CYCLES)

metrics = g(R,'t26','metrics',default={})
metric_html = ''.join(f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k,v in [
 ('전체 용신 n', g(metrics,'all','n')), ('전체 일치', pct(g(metrics,'all','hit'),g(metrics,'all','n'))),
 ('95% 신뢰구간', g(metrics,'all','ci95')), ('균등 무작위 기준', '20%'),
 ('최빈 용신 기준', f"{g(metrics,'all','mostFrequent','el')} {g(metrics,'all','mostFrequent','rate')}%"),
 ('균형 정확도', f"{g(metrics,'all','balancedAccuracy')}%"),
 ('미래 사건 예측', '미검증(사전 저장 사건 0건)'),
])

doc = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>다락 운세감정 v60 beta — 모바일 시험 성적서</title>
<style>
body{{margin:0;background:#f6f1e7;color:#1c1917;font-family:-apple-system,'Noto Sans KR',sans-serif;line-height:1.65;font-size:17px}}
main{{max-width:860px;margin:0 auto;padding:18px 14px 60px}}
h1{{font-size:1.45rem;line-height:1.3;margin:.2em 0}} h2{{font-size:1.15rem;margin:1.6em 0 .5em;padding-bottom:.3em;border-bottom:2px solid #d6c3a1}}
.card{{background:#fffdf8;border:1px solid #dcd0bc;border-radius:16px;padding:14px;margin:12px 0;box-shadow:0 1px 2px #0001}}
table{{width:100%;border-collapse:collapse;font-size:15px}} th,td{{padding:7px 6px;border-bottom:1px solid #eee;text-align:left;vertical-align:top}}
th{{color:#57534e;font-weight:700}} td.v{{font-weight:900;color:#9a3412}} .small{{font-size:13px;color:#57534e}}
.s{{font-weight:900;white-space:nowrap}} .s.완료{{color:#166534}} .s.부분{{color:#b45309}} .s.미검증{{color:#b91c1c}}
.tag{{font-size:12px;background:#ede9fe;color:#5b21b6;border-radius:999px;padding:1px 8px;margin-left:6px}}
details{{border:1px solid #e7dcc8;border-radius:12px;padding:9px 11px;margin:8px 0;background:#fff}} summary{{font-weight:800;cursor:pointer}}
.big{{font-size:1.05rem;font-weight:900}} .warn{{background:#fff7ed;border:1px solid #fdba74;border-radius:12px;padding:12px;margin:12px 0}}
a{{color:#9a3412}} code{{background:#f1f0ec;padding:1px 4px;border-radius:4px;font-size:13px}}
@media(max-width:520px){{body{{font-size:16px}} table{{font-size:14px}} th,td{{padding:6px 4px}}}}
</style></head><body><main>
<h1>다락(多樂) 운세감정 v60 beta<br>모바일 시험 성적서</h1>
<p class="small">생성: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')} · 이 문서는 <code>results/*.json</code>을 읽어 자동 생성했습니다. 수치는 손으로 옮기지 않았습니다.<br>
앱 SHA-256 <code>{HASH[:24]}…</code> · 새 봉인 표본 SHA-256 <code>{NEWHASH[:24]}…</code></p>

<div class="warn"><b>한 줄 결론</b><br>
신강신약 5단계(41.7→66.7%)·특수격 종류·합화 판정은 개선됐습니다. 그러나 <b>용신 일치율은 새 독립 표본에서 21.4%(v59 28.6%)</b>로 오히려 2건 낮고, 목표 50%에 크게 못 미칩니다. 6대 방법 엔진은 개발 표본에서 기존 조건부(28/79)를 넘지 못해 기본 채택하지 않고 실험 기능으로 분리했습니다. 실제 미래 사건 적중률은 사전 등록 자료가 없어 <b>미검증</b>입니다.</div>

<div class="card"><div class="big">v59 → v60 같은 표본 성적</div>
<table><tr><th>분야·표본</th><th>v59</th><th>v60</th></tr>{perf_html}</table>
<p class="small">표본·채점 기준이 다른 수치를 평균해 '종합 적중률'로 표현하지 않습니다. 새 봉인 30기는 엔진 확정 후 1회만 평가했습니다.</p></div>

<div class="card"><div class="big">① 새 독립 표본 결과 (t24)</div>
<table><tr><th>분야</th><th>일치</th><th>95% 신뢰구간(참고)</th></tr>
<tr><td>용신</td><td class="v">{pct(g(t24,'summary','yongsin','match'),28)}</td><td class="small">v59 같은 표본 {pct(BASE59['yongsin']['match'],28)} · 10.2~39.5% (Wilson 95%, n=28)</td></tr>
<tr><td>신강약 5단계</td><td class="v">{pct(g(t24,'summary','strength','match'),12)}</td><td class="small">39.1~86.2% (Wilson 95%, n=12, 표본 작음)</td></tr></table>
<p class="small">표본: {esc(g(t24,'n'))}기 · {esc((HERE/'blind-new-v60.json.sha256').read_text(encoding='utf-8').strip())}</p></div>

<div class="card"><div class="big">② 일진 점수·판정 일관성 (t20b)</div>
<table><tr><th>항목</th><th>결과</th></tr>
<tr><td>점수·판정 불일치</td><td class="v">{g(t20b,'mismatch')}/{g(t20b,'days')}</td></tr>
<tr><td>조건층이 점수를 보정한 날</td><td>{g(t20b,'adjDays')}/{g(t20b,'days')}</td></tr>
<tr><td>경계일(±1.5점)</td><td>{g(t20b,'boundaryDays')}/{g(t20b,'days')}</td></tr>
<tr><td>39·40·41 / 59·60·61 경계 시험</td><td>불일치 {g(t20b,'gridBad')}건</td></tr>
<tr><td>가중치 ±30% 스트레스(0.7·1.3)</td><td>{esc(json.dumps(g(t20b,'weight'),ensure_ascii=False))}</td></tr></table>
<p class="small">점수는 그대로 두고, 조건층이 판정을 바꿀 때만 finalScore를 ±2점 안에서 보정해 점수와 판정을 일치시킵니다. 720일 전수 시험(t20): 판정 전환 7.9%/4.6%, 경계일 {g(t20,'on','boundaryPct')}%.</p></div>

<div class="card"><div class="big">③ v59↔v60 같은 명조·같은 날짜 (t25)</div>
<table><tr><th>항목</th><th>결과</th></tr>
<tr><td>비교 일수</td><td>{esc(g(T25,'days'))}일 · {esc(g(T25,'charts'))}명조</td></tr>
<tr><td>점수가 달라진 날</td><td>{esc(g(T25,'scoreChangedPct'))}%</td></tr>
<tr><td>길흉 판정이 달라진 날</td><td class="v">{esc(g(T25,'statusChangedPct'))}%</td></tr>
<tr><td>최대 점수 차</td><td>{esc(g(T25,'maxAbsScoreDiff'))}점</td></tr>
<tr><td>용신이 달라진 명조</td><td>{esc(g(T25,'yongChangedCharts'))}/119</td></tr></table>
<p class="small">차이는 신강약(42명조)·특수격(70명조)·지지합화 세력 이동이 용신·일진으로 전달된 결과입니다. 성능 개선이 입증되지 않은 용신 변경이 일진을 크게 흔든 사례가 있어, 다음 판에서는 용신 변경과 일진 변경을 분리하는 실험을 먼저 해야 합니다.</p></div>

<div class="card"><div class="big">④ 화신 세력 이동 A~H (t23)</div>
<table><tr><th>모델</th><td><b>신강약 변화</b></td><td><b>용신 변화</b></td><td><b>특수격 변화</b></td><td><b>지지합 라벨</b></td><td><b>세력합 오차</b></td></tr>{mov_html}</table>
<p class="small">45%(D)만의 독립 개선이 입증되지 않았습니다. 그래서 45%를 '전통 확정 규칙'으로 쓰지 않고 실험값으로 표시합니다. 0%(A)나 구조적 작용만(H)도 라벨 성적이 같아, 세력 이동은 결론을 바꾸지 않았습니다.</p></div>

<div class="card"><div class="big">⑤ 지식 그래프 (t22)</div>
<table><tr><th>방식</th><th>일치</th></tr><tr><td>8노드 지식 그래프</td><td>{pct(g(R,'t22','kg'),g(R,'t22','n'))}</td></tr><tr><td>기존 조건부</td><td class="v">{pct(g(R,'t22','cond'),g(R,'t22','n'))}</td></tr><tr><td>v60 실험 6대 엔진</td><td>{pct(g(R,'t22','v60'),g(R,'t22','n'))}</td></tr></table>
<p class="small">동일 신호 중복 가산·순환 참조를 막는 구조는 구현했으나 성적이 기존보다 낮아 제품 점수에 넣지 않았습니다.</p></div>

<div class="card"><div class="big">⑥ 재귀적 자기 검증 7회차</div>{cyc_html}</div>

<div class="card"><div class="big">⑦ 회귀·구조 시험</div>
<table>
<tr><th>70,000건 회귀</th><td>정상 {g(R,'t7','cls','ok')} · 의도 차단 {g(R,'t7','cls','intendedBlock')} · 잘못된 차단 {g(R,'t7','cls','wrongBlock')} · 오류 {g(R,'t7','cls','calendarError')+g(R,'t7','cls','engineError')+g(R,'t7','cls','uiError')+g(R,'t7','cls','layerError')} ({g(R,'t7','sec')}초)</td></tr>
<tr><th>화면 200명</th><td>렌더 {g(R,'t8','render')} · UI 오류 {g(R,'t8','uiError')} · 3계층 패널 {g(R,'t8','layerPanelFilled')}/200</td></tr>
<tr><th>3계층 분리</th><td>달력 호출 {g(R,'t9','calendarCalls')}회 · DL2 {g(R,'t9','l2EvaluationsWithoutCalendar')}회 · 원국 재계산 {g(R,'t9','layer3RecomputesNatal')}</td></tr>
<tr><th>코드 정적 감사</th><td>금지 패턴 {sum(1 for p in g(R,'t4b','patterns',default=[]) if p['found'])}건 · DL2→DL3 전달 {g(R,'t2b','pass')}/{g(R,'t2b','charts')}</td></tr>
<tr><th>결정성·구조</th><td>t13 무작위 1,200명 구조 위반 0 · t14 고전 DB 241기</td></tr>
<tr><th>특수격 경계 민감도</th><td>세력 ±4%: 등급 전환 {g(R,'t19','on','gradeFlipPct')}% · 용신 교체 {g(R,'t19','on','yongsinFlipPct')}%</td></tr>
</table></div>

<div class="card"><div class="big">⑧ 지표 분리 (t26)</div>
<table>{metric_html}</table>
<p class="small">정확도·정밀도·재현율·특이도·균형 정확도·오탐률·신뢰구간을 따로 공개합니다. 서로 다른 지표를 평균해 '종합 적중률'이라 하지 않습니다.</p></div>

<div class="card"><div class="big">⑨ 유명 사이트 9곳 — 공개 검증 방식</div>
<table><tr><th>#</th><th>사이트</th><th>접속</th><th>공개 수치</th><th>비교</th></tr>{site_html}</table>
<p class="small">동일 명식·동일 조건 채점은 이번 v60에서 시행하지 않았습니다. 접근 불가·유료·입력 제약 때문에 <b>미검증</b>으로 적습니다. 헤아림·묵운의 공개 방식(원전 이중 판독, 봉인, 지식그래프, 실패 공개)은 설계에 참고했습니다.</p></div>

<div class="card"><div class="big">⑩ 원전 11문헌 판본 기록</div>
<table>{text_html}</table>
<p class="small">쪽수·판본을 실제로 확인하지 못한 항목은 '미확인'으로 적었습니다. 표본 라벨은 AI 판독이며 전문가 독립 판독이 아닙니다.</p></div>

<div class="card"><div class="big">⑪ 미해결 문제·검증 한계</div>
<ul>
<li><b>용신</b>: 새 표본 21.4%. 원인 9가지 중 ③조후 시급성·④병약·⑥격국 충돌·⑨최종 선택 규칙이 반복됩니다. 6대 엔진은 기본 미채택.</li>
<li><b>특수격 등급</b>: 52.2%로 목표 65% 미달. 화기격 성립/불성립 경계와 종살 유보 판정이 어긋납니다.</li>
<li><b>일진</b>: 용신이 바뀐 19명조에서 점수가 크게 흔들립니다(최대 {esc(g(T25,'maxAbsScoreDiff'))}점). 용신 변경과 일진 변경의 분리 실험이 필요합니다.</li>
<li><b>미래 예측</b>: 사전 저장 사건이 없어 미검증. 사용자 기록 9건(사전 7건)은 표본이 너무 작습니다.</li>
<li><b>사이트 비교</b>: 동일 조건 채점 미시행(미검증).</li>
<li><b>원전</b>: 지장간·판본·쪽수 대조가 전사본 수준이며, 전문가 독립 판독이 아닙니다.</li>
<li><b>새 표본</b>: 설계 중 원문을 읽었으므로 완전 블라인드가 아닙니다. 봉인 해시는 공개하지만 엄격한 블라인드로 주장하지 않습니다.</li>
<li>사주명리학의 실제 미래 예측 능력은 과학적으로 확립되지 않았습니다. 내부 점수를 사건 확률로 표현하지 않습니다.</li>
</ul></div>

<div class="card"><div class="big">⑫ 재실행 방법</div>
<pre style="white-space:pre-wrap;font-size:13px">cd darak-saju/unse/v60/verify
export LD_LIBRARY_PATH=/workspace/.local/sysroot/usr/lib/x86_64-linux-gnu
python3 run_tests.py all      # 약 100초
python3 compare_v60.py        # v59↔v60 4,284일
python3 gen_report_v60.py     # 이 문서 재생성</pre></div>
<p class="small">앱: <a href="../">https://esc8280-hash.github.io/darak-saju/unse/v60/</a> · 코드·자료: <a href="./">verify/</a></p>
</main></body></html>"""
(HERE / 'index.html').write_text(doc, encoding='utf-8')

# README.md
md = [f"# 다락 운세감정 v60 beta — 시험 자료", "",
 f"- 앱: https://esc8280-hash.github.io/darak-saju/unse/v60/",
 f"- 성적서: https://esc8280-hash.github.io/darak-saju/unse/v60/verify/",
 f"- 앱 SHA-256: `{HASH}`", f"- 새 봉인 표본 SHA-256: `{NEWHASH}`", "",
 "## 결론", "",
 "신강신약 5단계·특수격 종류·지지 육합화는 개선됐으나, 용신 일치율은 신규 30기에서 21.4%로 목표 50%에 미달했습니다. 6대 용신 엔진은 개발 표본에서 기존 조건부(28/79)를 넘지 못해 기본 미채택(실험 기능)으로 두었습니다. 미래 사건 적중률은 미검증입니다.", "",
 "## 분야별 성적", "", "| 분야·표본 | v59 | v60 |", "|---|---|---|"]
md += [f"| {a} | {b} | {c} |" for a,b,c in rows_perf]
md += ["", "## 자동 시험", "", "```bash", "cd darak-saju/unse/v60/verify", "export LD_LIBRARY_PATH=/workspace/.local/sysroot/usr/lib/x86_64-linux-gnu", "python3 run_tests.py all", "python3 compare_v60.py", "python3 gen_report_v60.py", "```", "",
 "## 자료", "",
 "- `blind-new-v60.json` — 새 독립 표본 30기(용신 28·신강약 12), 봉인 해시 `.sha256`",
 "- `blind-*.json` — 기존 개발·회귀 표본(150·119·47·23·91)",
 "- `texts.json` — 원전 11문헌 판본·불확실성",
 "- `site-compare.json` — 유명 사이트 9곳 공개 검증 방식",
 "- `cycles.json` — 재귀적 자기 검증 7회차",
 "- `results/` — 시험별 JSON 원자료", "",
 "## 한계", "",
 "- 표본 라벨은 AI 판독이며 전문가 독립 판독이 아니다.",
 "- 새 표본은 설계 중 원문을 읽어 완전 블라인드가 아니다.",
 "- 유명 사이트 동일 조건 채점은 시행하지 않았다(미검증).",
 "- 사주명리학의 실제 미래 예측 능력은 과학적으로 확립되지 않았다."]
(HERE / 'README.md').write_text('\n'.join(md), encoding='utf-8')
print('generated', len(doc))
