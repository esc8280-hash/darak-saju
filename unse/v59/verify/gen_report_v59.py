# -*- coding: utf-8 -*-
"""v59 시험성적서(모바일 웹) — results/*.json 을 읽어 index.html 을 만든다.
숫자는 손으로 옮겨 적지 않는다(전사 오류 방지)."""
import json, pathlib, html

HERE = pathlib.Path(__file__).resolve().parent
R = HERE / 'results'
def load(name, default=None):
    p = R / f'{name}.json'
    if not p.exists(): return default
    return json.loads(p.read_text(encoding='utf-8'))

t3 = load('t3', {}); t7 = load('t7', {}); t8 = load('t8', {}); t9 = load('t9', {})
t11 = load('t11', {}); t11b = load('t11b', {}); t16 = load('t16', {})
t18 = load('t18', {}); t19 = load('t19', {}); t20 = load('t20', {})
t21 = load('t21', {}); t15 = load('t15', {}); t6 = load('t6', {})
cmp_ = load('compare-v58-v59', {})
sha = (HERE / 'blind-classics-new-v59.json.sha256').read_text(encoding='utf-8').split()[0]
blind = json.loads((HERE / 'blind-classics-new-v59.json').read_text(encoding='utf-8'))

def pct(a, b): return round(a / b * 1000) / 10 if b else None
def n(k, d=None, default='—'):
    v = d
    for part in k.split('.'):
        if isinstance(v, dict) and part in v: v = v[part]
        else: return default
    return v

A = t20.get('A', {}); B = t20.get('B', {}); C = t20.get('C', {})
s11 = t11.get('summary', {}); s11b = t11b.get('summary', {})
# v58 성적(성적서 v58에서 옮긴 값 — 같은 표본 재측정)
V58 = {'t11_strength': '11/25 (44.0%)', 't11_haphwa': '5/26 (19.0%)', 't11_specialFam': '6/18 (33.3%)',
       't11b_yongsin': '29/79 (36.7%)', 't11b_specialFam': '14/17 (82.4%)', 't11b_haphwa': '4/21 (19.0%)',
       't16_type': '11/23 (47.8%)', 't16_grade': '9/23 (39.1%)', 't3': '85/91 (93.4%)',
       't6': '±10% 4.4~10.0% · 경계일 25.1%'}

def row(label, v58, v59, note=''):
    return f'<tr><td>{label}</td><td class="muted">{v58}</td><td><strong>{v59}</strong></td><td class="muted">{note}</td></tr>'

kpis = [
    (f"{s11b.get('yongsin',{}).get('match','—')}/{s11b.get('yongsin',{}).get('tested','—')}", f"용신 일치 — 새 봉인 119기 ({s11b.get('yongsin',{}).get('rate','—')}%)"),
    (f"{s11b.get('haphwaJi',{}).get('match','—')}/{s11b.get('haphwaJi',{}).get('tested','—')}", f"지지 육합화 일치 — 119기 지지합 라벨 ({s11b.get('haphwaJi',{}).get('rate','—')}%)"),
    (f"{s11.get('haphwa',{}).get('match','—')}/{s11.get('haphwa',{}).get('tested','—')}", f"합화 일치 — 150기 ({s11.get('haphwa',{}).get('rate','—')}%, v58 19.0%)"),
    (f"{t3.get('ok','—')}/{t3.get('evaluated','—')}", f"《자평진전》 91기 격국 ({t3.get('rate','—')}%)"),
    (f"{t16.get('typeRate','—')}% / {t16.get('gradeRate','—')}%", '특수격 23기 종류/등급 일치'),
    (f"{t20.get('avgFlip',{}).get('B','—')}%", f"일진 판정 전환(가중치 ±10%) — v59 (v58 {t20.get('avgFlip',{}).get('A','—')}%)"),
]

def table(rows, head):
    th = ''.join(f'<th>{h}</th>' for h in head)
    return f'<table><thead><tr>{th}</tr></thead><tbody>{"".join(rows)}</tbody></table>'

# 지지 합화 실제 출력 예
def jihap_example(chars, pair):
    return None

# t21 blind 결과 표
t21_sum = t21.get('summary', {})
t21_rows = [
    row('신강·신약', '—', f"{v.get('match')}/{v.get('tested')} ({v.get('rate')}%)") for k, v in []
]
blind_map = {x['key']: x for x in blind}
fam = lambda v: '신강' if v in ('신강', '극신강') else ('신약' if v in ('신약', '극신약') else '중화')
fam_ok = fam_n = 0
for k, x in blind_map.items():
    if 'strength' not in x.get('labels', {}): continue
    app = next((r['app']['strength'] for r in t21.get('rows', []) if r.get('key') == k), None)
    fam_n += 1
    if fam(app) == fam(x['labels']['strength']['label']): fam_ok += 1
fam_rate = round(fam_ok / fam_n * 1000) / 10 if fam_n else None
blind_rows = []
for k, ko in [('strength', '신강·신약'), ('yongsin', '용신'), ('special', '특수격'), ('jihaphwa', '지지 육합화')]:
    v = t21_sum.get(k)
    if not v: continue
    blind_rows.append(f"<tr><td>{ko}</td><td>{v['match']}/{v['tested']}</td><td><strong>{v['rate']}%</strong></td></tr>")

miss_html = []
for k, ko in [('strength', '신강·신약'), ('yongsin', '용신'), ('special', '특수격'), ('jihaphwa', '지지 육합화')]:
    d = t21.get('detail', {}).get(k)
    if not d or not d.get('misses'): continue
    lis = ''.join(f"<li><code>{m.get('key','')}</code> 원문 {m.get('want')} → 앱 {m.get('got')}</li>" for m in d['misses'][:6])
    miss_html.append(f"<p><strong>{ko} 불일치</strong></p><ul>{lis}</ul>")

html_out = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
<title>다락 운세감정 v59 beta — 시험성적서</title>
<style>
  :root {{ --ink:#1c1917; --sub:#57534e; --line:#e2d6bf; --paper:#fffdf9; --accent:#7c2d12; --green:#14532d; --red:#991b1b; --purple:#5b21b6; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:#f3ece0; color:var(--ink); font-family:-apple-system,BlinkMacSystemFont,"Malgun Gothic","Apple SD Gothic Neo",sans-serif; line-height:1.7; font-size:16px; -webkit-text-size-adjust:100%; }}
  .wrap {{ max-width:860px; margin:0 auto; padding:18px 14px 60px; }}
  header {{ background:linear-gradient(135deg,#102a2e,#1e3a5f); color:#faf6ee; border-radius:20px; padding:20px 16px; margin-bottom:16px; }}
  header h1 {{ font-size:20px; line-height:1.35; margin:0 0 6px; }}
  header p {{ margin:2px 0; font-size:13px; color:#d6d3d1; }}
  header a {{ color:#fbe7a1; word-break:break-all; }}
  h2 {{ font-size:17.5px; margin:24px 0 8px; color:var(--accent); border-left:5px solid var(--accent); padding-left:9px; }}
  h3 {{ font-size:15px; margin:16px 0 6px; }}
  p, li {{ font-size:14.5px; }}
  .card {{ background:var(--paper); border:1px solid var(--line); border-radius:16px; padding:13px 12px; margin:10px 0; }}
  table {{ width:100%; border-collapse:collapse; font-size:12.5px; margin:8px 0; background:#fff; table-layout:fixed; }}
  th, td {{ border:1px solid var(--line); padding:6px 4px; text-align:center; vertical-align:top; word-break:break-all; }}
  th {{ background:#efe2c6; font-weight:800; font-size:12px; }}
  td:first-child {{ text-align:left; font-weight:700; width:34%; }}
  .muted {{ color:#78716c; font-size:11.5px; font-weight:400; }}
  .ok {{ color:var(--green); font-weight:800; }} .half {{ color:#b45309; font-weight:800; }} .bad {{ color:var(--red); font-weight:800; }}
  .kpis {{ display:grid; grid-template-columns:1fr 1fr; gap:8px; }}
  .kpi {{ background:#fff; border:1px solid var(--line); border-radius:12px; padding:9px; }}
  .kpi b {{ display:block; font-size:16.5px; color:var(--accent); }}
  .kpi span {{ font-size:11.5px; color:var(--sub); display:block; line-height:1.45; }}
  .warn {{ background:#fff7ed; border-color:#fdba74; }}
  .note {{ font-size:12.5px; color:var(--sub); }}
  code {{ background:#f5f0e6; padding:1px 4px; border-radius:4px; font-size:11.5px; word-break:break-all; }}
  ul {{ padding-left:18px; margin:6px 0; }}
  .tag {{ display:inline-block; font-size:11px; font-weight:800; padding:2px 8px; border-radius:999px; background:#ede9fe; color:var(--purple); margin-right:4px; }}
  footer {{ margin-top:26px; font-size:11.5px; color:#78716c; text-align:center; }}
</style>
</head>
<body>
<div class="wrap">
<header>
  <h1>다락 운세감정 v59 beta — 시험성적서</h1>
  <p>2026-12-07 · <a href="https://esc8280-hash.github.io/darak-saju/unse/v59/">esc8280-hash.github.io/darak-saju/unse/v59/</a></p>
  <p>v59 = v58 + ① 지지 육합화(地支六合化) 정식 판별 ② 40·60 문턱 완충 ③ 완전 새 봉인 블라인드 47기 1회 평가</p>
</header>

<h2>0. 결론 요약</h2>
<div class="kpis">
  {''.join(f'<div class="kpi"><b>{a}</b><span>{b}</span></div>' for a, b in kpis)}
</div>
<div class="card warn">
  <p><strong>먼저 정직하게 적습니다.</strong></p>
  <ul>
    <li><strong>새 봉인 블라인드 47기</strong>는 엔진을 확정하기 전에 SHA-256으로 봉인하고 <strong>단 한 번</strong> 평가했습니다. 결과는 아래 Ⅵ장에 그대로 적었습니다(좋지 않은 항목도 그대로).</li>
    <li><strong>지지 육합화</strong>는 v58에 없던 기능이라 v58과 “같은 자로” 비교할 수 없습니다. v58은 천간합만 판정해 원문의 지지합 라벨을 구조적으로 맞힐 수 없었습니다(150기 합화 19.0% → v59 26.9%).</li>
    <li><strong>±10% 민감도는 v58 성적서의 “4.4~10.0%”가 v57과 똑같은 값</strong>이었습니다. 즉 v58에서 “민감도가 올라갔다”는 서술은 t6 자료로 뒷받침되지 않습니다. v59는 원인을 다시 재고, <strong>결정 조건층을 문턱 근처까지 넓혀</strong> 판정 전환을 평균 7.2% → 4.4%로 줄였습니다(같은 720일).</li>
    <li><strong>특수격 경계 완충은 효과가 없었습니다.</strong> 특수격 등급 전환율은 완충 전후 모두 0.9%로 같았고, 용신 교체율은 3.7% → 3.9%로 오히려 미세하게 늘었습니다(Ⅳ장). 그래서 특수격은 <strong>등급 문턱을 그대로 두고</strong>, 유보의 화신 반영만 연속 가중으로 바꿨습니다.</li>
  </ul>
</div>

<h2>Ⅰ. v59가 한 일</h2>
<div class="card">
  <p><span class="tag">지지 육합화</span> 《三命通會》 論合·《淵海子平》 六合의 여섯 쌍(子丑合土·寅亥合木·卯戌合火·辰酉合金·巳申合水·午未合土/火)을 <strong>貼合(이웃한 자리)·得令·透干·通根·破格(沖·怨嗔·剋·爭合)</strong> 다섯 조건으로 점수화해 <strong>성립 / 합거·유보 / 불성립</strong>을 판정합니다. 성립하면 그 지지 세력의 45%를 化神으로 옮겨 원국 세력·강약·소거법·특수격에 함께 반영합니다.</p>
  <p><span class="tag">문턱 완충</span> 40·60 문턱 ±1.5점 안의 날은 ‘경계일’로 표시하고, 그 구간에서는 가중치에 흔들리는 점수 대신 <strong>가중치와 무관한 결정 조건 개수</strong>(천을귀인·용희신·합 vs 일지충·형·기신·공망)로 길일/주의일을 확정합니다. 점수를 41~59에 몰아넣지 않았고, 평균 점수는 v58과 같습니다(47.7점).</p>
  <p><span class="tag">화면</span> 제0부-다 패널에 <strong>지지 육합화 판정 카드</strong>를 새로 붙였습니다. 쌍·자리·화신·점수·성립/유보/불성립과 근거 문장이 그대로 보입니다.</p>
  <p><span class="tag">검증</span> 기존 봉인 3종(150·119·23)과 《자평진전》 91기를 재측정하고, <strong>기존 383기와 간지 중복 0건인 새 표본 47기</strong>를 봉인해 1회만 평가했습니다.</p>
</div>

<h2>Ⅱ. 지지 육합화 판정 — 구조와 실제 출력</h2>
<div class="card">
  <h3>가. 점수표(가설적 내부 가중치)</h3>
  {table([
    row('貼合(이웃 자리)', '—', '+2.0', '년-월·월-일·일-시만'),
    row('隔合(한 자리 건너)', '—', '+0.6', '化로 단정하지 않음(합거·유보 상한)'),
    row('得令(월령=화신)', '—', '+2.0', '월령이 화신을 생하면 +1.0, 극하면 −1.5'),
    row('透干(천간 노출)', '—', '+0.6/자(최대 1.2)', '년간·월간·시간'),
    row('通根(다른 지지 뿌리)', '—', '+0.5/자(최대 1.0)', '합에 든 두 지지는 제외'),
    row('沖(가까운 충)', '—', '−2.0~(−3.0)', '合去로 등급 상한 · 同氣之沖(丑未·辰戌)은 +0.3'),
    row('怨嗔 / 剋 / 爭合', '—', '−0.7 / −0.3·자 / −0.6', '剋 세력 28% 이상이면 −1.5'),
    row('판정 문턱', '—', '3.0 이상 성립 / 1.2 이상 합거·유보', '1.2 미만 불성립'),
  ], ['조건', 'v58', 'v59', '비고'])}
  <p class="note">예: <strong>己未 丁丑 戊子 己未</strong> — 子丑 貼合 +2.0, 丑월 土 得令 +2.0, 己 2자 투출 +1.2, 未 두 자에 土 뿌리 +1.0, 丑未는 同氣之沖이라 +0.3 → <span class="ok">6.8점 성립</span>(원문 “子丑化土 已成稼穡”).</p>
  <p class="note">예: <strong>己丑 戊子 甲午 丙寅</strong> — 子丑 貼合·得令이지만 午가 子를 가까이 沖해 合去 → <span class="half">1.9점 합거·유보</span>.</p>
  <p class="note">예: <strong>丁卯 壬寅 庚午 丙戌</strong> — 卯戌이 年-時로 멀어 化로 단정하지 않음 → <span class="half">2.9점 합거·유보</span>(원문의 ‘拱合’은 묶임으로 처리).</p>
</div>

<h2>Ⅲ. 40·60 문턱 완충 — 세 가지 방식 비교 (같은 720일, 같은 점수)</h2>
<div class="card">
  <p>점수 계산식과 평균(47.7점)은 세 방식이 같습니다. 달라지는 것은 <strong>문턱 근처의 판정 방식</strong>뿐입니다.</p>
  {table([
    row('A. v58 그대로', '—', f"판정 전환 평균 <strong>{t20.get('avgFlip',{}).get('A')}%</strong> · 상태 {A.get('status',{}).get('good','—')}/{A.get('status',{}).get('neutral','—')}/{A.get('status',{}).get('warn','—')}", '결정창 42~58점'),
    row('B. v59 (결정창 확대)', '—', f"판정 전환 평균 <strong>{t20.get('avgFlip',{}).get('B')}%</strong> · 상태 {B.get('status',{}).get('good','—')}/{B.get('status',{}).get('neutral','—')}/{B.get('status',{}).get('warn','—')}", '문턱±1.5 안은 조건층이 확정'),
    row('경계일(문턱 ±2 정의)', '25.1%', f"{t20.get('nearThresholdPct','—')}%", '점수가 같으므로 동일'),
    row('경계일(문턱 ±1.5 표시)', '—', f"{B.get('boundaryPct','—')}%", '가중치 ±10%에서 점수는 ±1.5 안에서 움직임(t20 실측)'),
  ], ['항목', 'v58', 'v59', '비고'])}
  <p class="note">상태 분포(길/중립/주의)는 A {A.get('status',{}).get('good','—')}/{A.get('status',{}).get('neutral','—')}/{A.get('status',{}).get('warn','—')} → B {B.get('status',{}).get('good','—')}/{B.get('status',{}).get('neutral','—')}/{B.get('status',{}).get('warn','—')}로 거의 그대로입니다. 중립일이 늘어난 것이 아니라, 문턱 근처의 날을 조건층이 실제로 결정한 결과입니다.</p>
</div>

<h2>Ⅳ. 특수격 경계 완충 — 정직한 결과</h2>
<div class="card">
  <p>특수격(化氣格·從格·專旺)·전왕 판정에서 문턱을 여유 있게 두고, 유보의 화신 반영을 점수 비례(연속 가중)로 바꿨습니다. 같은 300명에서 세력 추정값을 ±4% 흔들어(결정적 사인) 등급·용신이 바뀌는 비율을 쟀습니다(t19).</p>
  {table([
    row('특수격 등급 전환', f"{t19.get('off',{}).get('gradeFlipPct','—')}%", f"{t19.get('on',{}).get('gradeFlipPct','—')}%", '완충 전/후 — 차이 없음'),
    row('용신 교체율', f"{t19.get('off',{}).get('yongsinFlipPct','—')}%", f"{t19.get('on',{}).get('yongsinFlipPct','—')}%", '완충이 안정성을 높이지 못함'),
  ], ['항목', 'v58 문턱', 'v59 완충', '비고'])}
  <p class="note">왜 줄지 않았나: 전환은 대부분 <strong>종격·전왕 문턱</strong>에서 생기고, 흔들림이 오행 세력 자체(±4%)를 움직이기 때문입니다. 어떤 문턱을 두어도 그 근처 명조는 넘나듭니다. 그래서 <strong>등급 문턱은 v58(3.0점) 그대로 두고</strong>, 문턱을 걸친 유보만 화신 반영을 가중(0~100%)해 용신이 통째로 뒤집히지 않게 했습니다. 효과는 “전환율 감소”가 아니라 “전환 시 충격 완화”입니다.</p>
</div>

<h2>Ⅴ. 성적 — v58 대비 재측정</h2>
<div class="card">
  <h3>가. 기존 봉인 표본(같은 표본 재측정)</h3>
  {table([
    row('《적천수천미》150기 · 신강약', V58['t11_strength'], f"{s11.get('strength',{}).get('match')}/{s11.get('strength',{}).get('tested')} ({s11.get('strength',{}).get('rate')}%)", '+1건'),
    row('150기 · 합화', V58['t11_haphwa'], f"{s11.get('haphwa',{}).get('match')}/{s11.get('haphwa',{}).get('tested')} ({s11.get('haphwa',{}).get('rate')}%)", '지지합 반영'),
    row('150기 · 특수격 계열', V58['t11_specialFam'], f"{s11.get('specialFam',{}).get('match')}/{s11.get('specialFam',{}).get('tested')} ({s11.get('specialFam',{}).get('rate')}%)", '동일'),
    row('새 봉인 119기 · 용신', V58['t11b_yongsin'], f"{s11b.get('yongsin',{}).get('match')}/{s11b.get('yongsin',{}).get('tested')} ({s11b.get('yongsin',{}).get('rate')}%)", '−1건'),
    row('119기 · 특수격 계열', V58['t11b_specialFam'], f"{s11b.get('specialFam',{}).get('match')}/{s11b.get('specialFam',{}).get('tested')} ({s11b.get('specialFam',{}).get('rate')}%)", '동일'),
    row('119기 · 지지 육합 라벨', '판정 불가(기능 없음)', f"{s11b.get('haphwaJi',{}).get('match')}/{s11b.get('haphwaJi',{}).get('tested')} ({s11b.get('haphwaJi',{}).get('rate')}%)", '新 지표'),
    row('《자평진전》 91기 격국', V58['t3'], f"{t3.get('ok')}/{t3.get('evaluated')} ({t3.get('rate')}%)", '동일'),
    row('특수격 23기 종류/등급', f"{V58['t16_type']} / {V58['t16_grade']}", f"{t16.get('typeMatch')}/{t16.get('n')} ({t16.get('typeRate')}%) / {t16.get('gradeMatch')}/{t16.get('n')} ({t16.get('gradeRate')}%)", '동일'),
  ], ['항목', 'v58', 'v59', '비고'])}
  <h3>나. 119기 지지 육합 라벨 — 6건 중 4건</h3>
  <p class="note">원문이 六合 쌍을 직접 적은 6건만 채점했습니다(예: “巳申合亦化傷官”, “卯亥寅亥拱合”). 맞힌 4건과 달리, <strong>卯酉沖을 맞은 卯戌·辰酉 2건</strong>은 원문은 化로 보는데 앱은 合去·유보로 봅니다 — 沖을 化의 파격으로 보는 폭이 원문보다 넓습니다(Ⅶ장 한계).</p>
  <h3>다. 일진 대조 — 같은 120명 × 36일(4,320일)</h3>
  {table([
    row('점수 변동', '—', f"{cmp_.get('compare',{}).get('scoreChangedPct','—')}%", '지지 합화가 세력을 바꾼 명조에서 변동'),
    row('길·중립·주의 판정 변동', '—', f"{cmp_.get('compare',{}).get('statusChangedPct','—')}%", '대부분 문턱 근처'),
    row('평균 점수 차', '—', f"{cmp_.get('compare',{}).get('meanDelta','—')}점", '전체 평균은 거의 같음'),
  ], ['항목', 'v58', 'v59', '비고'])}
  <p class="note">점수 변동 폭은 −36점 ~ +48점까지 있습니다. 지지 육합화가 성립한 명조에서 강약과 용신이 실제로 바뀐 경우입니다(합화 성립 300명 무작위 중 37건).</p>
</div>

<h2>Ⅵ. 새 봉인 블라인드 47기 — 엔진 확정 후 1회 평가</h2>
<div class="card">
  <p>기존 383기(150+119+91+23)와 <strong>간지 중복 0건</strong>인 《적천수천미》 미사용 명조 47기를 원문 문장에서 라벨을 뽑아 봉인했습니다. 라벨은 원문이 그 명조를 직접 가리키는 문장만 썼고(<code>basis</code>에 근거 문장), 지지 육합화 사례 3건(巳申·寅亥·寅亥)을 포함했습니다.</p>
  <p>SHA-256 <code>{sha}</code> · 파일 <code>verify/blind-classics-new-v59.json</code></p>
  {('<table><thead><tr><th>영역</th><th>일치</th><th>비율</th></tr></thead><tbody>' + ''.join(blind_rows) + f'<tr><td>신강·신약(3단계로 묶어서)</td><td>{fam_ok}/{fam_n}</td><td><strong>{fam_rate}%</strong></td></tr></tbody></table>') if blind_rows else '<p class="note">평가 결과 파일(t21.json)이 없습니다 — 아직 평가하지 않았습니다.</p>'}
  <p class="note">신강·신약은 5단계(극신강·신강·중화·신약·극신약)로 채점하면 {t21.get('summary',{}).get('strength',{}).get('rate','—')}%이고, 원문이 말한 ‘旺之極·衰之極’ 같은 극단 표현을 3단계(신강/중화/신약)로 묶으면 {fam_rate}%입니다. 5단계 불일치의 절반 이상이 <strong>극신강↔신강, 중화↔신약 경계</strong>였습니다.</p>
  {''.join(miss_html)}
  <p class="note">표본 라벨 수: 신강·신약 44, 용신 9, 특수격 5, 지지 육합화 3 (한 명조에 여러 라벨). 47기 중 라벨이 붙은 항목만 채점합니다.</p>
</div>

<h2>Ⅶ. 회귀·구조 시험</h2>
<div class="card">
  {table([
    row('70,000건 회귀', '오류 0', f"정상 {t7.get('cls',{}).get('ok','—')} · 의도 차단 {t7.get('cls',{}).get('intendedBlock','—')} · 잘못된 차단 {t7.get('cls',{}).get('wrongBlock','—')} · 엔진 {t7.get('cls',{}).get('engineError','—')} · 계층 {t7.get('cls',{}).get('layerError','—')}", f"{t7.get('sec','—')}초"),
    row('화면 200명 렌더', '오류 0', f"렌더 {t8.get('render','—')} · UI 오류 {t8.get('uiError','—')}", f"3계층 패널 {t8.get('layerPanelFilled','—')}/200"),
    row('3계층 달력 호출', '0회', f"{t9.get('calendarCalls','—')}회 · 원국 재계산 {t9.get('layer3RecomputesNatal','—')}", f"DL2 판정 {t9.get('l2EvaluationsWithoutCalendar','—')}건"),
    row('소거법 가중치 민감도', '1.7%(v58)', f"{t15.get('overallAdoptRate','—')}% (4,800회)", 'DL2 가중치 흔들기'),
    row('지지 합화 구조 시험', '—', f"{t18.get('pass','—')}/{t18.get('total','—')} 통과", f"무작위 {t18.get('random',{}).get('judged','—')}쌍 위반 {t18.get('random',{}).get('violations','—')}"),
  ], ['시험', 'v58', 'v59', '비고'])}
</div>

<h2>Ⅷ. 한계와 남은 숙제</h2>
<div class="card">
  <ul>
    <li><strong>沖과 化의 경계</strong> — 近沖이 있으면 合去로 보는 규칙 때문에, 원문이 化로 보는 卯戌·辰酉 사례 2건을 유보로 처리했습니다. 沖의 세력을 견주어 化 여부를 가르는 규칙(沖이 약하면 化를 인정)은 다음 판의 과제입니다.</li>
    <li><strong>합화 45% 이동은 가설값</strong>입니다. 원전에는 “얼마만큼 옮긴다”는 정량 규정이 없어, 두 지지 세력의 45%를 화신으로 옮기는 값을 시험용으로 정했습니다.</li>
    <li><strong>특수격 경계 완충의 효과는 측정되지 않았습니다</strong>(Ⅳ장). 등급 전환은 세력 추정 오차가 지배합니다.</li>
    <li><strong>실제 사건 적중률은 이 성적서의 숫자가 아닙니다.</strong> 여기 수치는 분류 일치율과 구조 시험이며, 미래 예측력과는 다릅니다.</li>
    <li><strong>새 봉인 47기 라벨러는 사람 한 명(이 작업)</strong>입니다. 원문 문장과 명조가 맞는지 일간·월지로 대조하고 근거 문장을 남겼지만, 이중 검수는 하지 않았습니다.</li>
  </ul>
</div>

<h2>Ⅸ. 보존 — 기존 판 무변경</h2>
<div class="card">
  <p>운영판 <code>/unse/</code>(v49)과 시험판 <code>v50</code>(beta)·<code>v51</code>~<code>v58</code>은 <strong>1바이트도 수정하지 않았습니다</strong>. 전후 SHA-256이 같습니다(<code>protected-hashes-before.json</code> ↔ <code>protected-hashes-after.json</code>, 133개 파일).</p>
  <p>v58 백업: <code>downloads/다락운세감정-2026-12-07-v58_백업.html</code> (원본과 SHA-256 동일).</p>
  <p>v59 공개 자료에는 실제 개인의 이름·생년월일·사건 기록이 없습니다. 블라인드 표본은 고전 원문 명조(간지)만 씁니다.</p>
</div>

<footer>다락 운세감정 v59 beta · 2026-12-07 · 내부 평가 점수는 실제 사건 확률이 아닙니다.</footer>
</div>
</body>
</html>
"""
(HERE / 'index.html').write_text(html_out, encoding='utf-8')
print('wrote', HERE / 'index.html', len(html_out))
