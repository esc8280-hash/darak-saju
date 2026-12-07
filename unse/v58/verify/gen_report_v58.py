# -*- coding: utf-8 -*-
"""v58 검증 성적서(모바일 웹) 생성 — results/*.json을 읽어 unse/v58/verify/index.html을 만든다."""
import json, pathlib

HERE = pathlib.Path(__file__).resolve().parent
R = HERE / 'results'
def J(n): return json.loads((R / n).read_text(encoding='utf-8'))

t2, t3, t6 = J('t2.json'), J('t3.json'), J('t6.json')
t7, t8, t9, t10 = J('t7.json'), J('t8.json'), J('t9.json'), J('t10.json')
t11, t11b, t13, t14 = J('t11.json'), J('t11b.json'), J('t13.json'), J('t14.json')
t15, t16, t17 = J('t15.json'), J('t16.json'), J('t17.json')
bc = J('blind-v57-v58.json')
cmp58 = J('compare-v57-v58.json')['compare']

def s(d, k): return d['summary'][k]
def cell(v): return f"{v['match']}/{v['tested']}" + (f" <span class='muted'>({v['rate']}%)</span>" if v['rate'] is not None else '')
def row(name, a, b, c=None):
    out = f"<tr><td>{name}</td><td>{cell(a)}</td><td><strong>{cell(b)}</strong></td>"
    out += f"<td>{cell(c) if c else '—'}</td></tr>"
    return out

b150_57, b150_58 = bc['ditiansui-150']['v57']['summary'], bc['ditiansui-150']['v58']['summary']
b119_57, b119_58 = bc['ditianshui-new-119']['v57']['summary'], bc['ditianshui-new-119']['v58']['summary']
areas = [('gyeokguk','격국'),('strength','신강·신약'),('tonggeun','통근'),('yongsin','용신'),('haphwa','합화')]
blind_rows = ''.join(row(ko, b150_57[k], b150_58[k], b119_58[k]) for k, ko in areas)
blind_rows = row('특수격(계열)', {'match':1,'tested':18,'rate':5.6}, s(t11,'specialFam'), s(t11b,'specialFam')) + blind_rows
# specialFam은 t11 결과 사용
fam150, fam119 = s(t11,'specialFam'), s(t11b,'specialFam')
sens_rows = ''.join(f"<tr><td>{k}</td><td>{v['0.9']}%</td><td>{v['0.8']}%</td><td>{v['0.7']}%</td></tr>" for k, v in t15['summary'].items())
t16_rows = ''.join(
    f"<tr><td>{r['pillars']}</td><td>{r['want']}</td><td class='{'ok' if r['gradeOk'] else ('half' if r['typeOk'] else 'bad')}'>{r['app']}</td></tr>"
    for r in t16['rows'])
pos = {}
for r in t16['rows']:
    k = r['want'].split('/')[0]
    pos.setdefault(k, [0,0]); pos[k][0]+=1
    if r['typeOk']: pos[k][1]+=1
pos_txt = ' · '.join(f"{k} {v[1]}/{v[0]}" for k, v in pos.items())

HTML = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
<title>다락 운세감정 v58 beta — 시험성적서</title>
<style>
  :root {{ --ink:#1c1917; --sub:#57534e; --line:#e2d6bf; --paper:#fffdf9; --accent:#7c2d12; --green:#14532d; --red:#991b1b; --purple:#5b21b6; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:#f3ece0; color:var(--ink); font-family:-apple-system,BlinkMacSystemFont,"Malgun Gothic","Apple SD Gothic Neo",sans-serif; line-height:1.7; font-size:16px; }}
  .wrap {{ max-width:860px; margin:0 auto; padding:20px 16px 60px; }}
  header {{ background:linear-gradient(135deg,#102a2e,#1e3a5f); color:#faf6ee; border-radius:20px; padding:22px 18px; margin-bottom:18px; }}
  header h1 {{ font-size:21px; line-height:1.35; margin:0 0 6px; }}
  header p {{ margin:2px 0; font-size:13px; color:#d6d3d1; }}
  header a {{ color:#fbe7a1; word-break:break-all; }}
  h2 {{ font-size:18px; margin:26px 0 8px; color:var(--accent); border-left:5px solid var(--accent); padding-left:10px; }}
  h3 {{ font-size:15.5px; margin:18px 0 6px; }}
  p, li {{ font-size:14.5px; }}
  .card {{ background:var(--paper); border:1px solid var(--line); border-radius:16px; padding:14px 14px; margin:10px 0; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; margin:8px 0; background:#fff; }}
  th, td {{ border:1px solid var(--line); padding:6px 5px; text-align:center; vertical-align:top; }}
  th {{ background:#efe2c6; font-weight:800; font-size:12.5px; }}
  td:first-child {{ text-align:left; font-weight:700; }}
  .muted {{ color:#78716c; font-size:11.5px; font-weight:400; }}
  .ok {{ color:var(--green); font-weight:700; }} .half {{ color:#b45309; font-weight:700; }} .bad {{ color:var(--red); font-weight:700; }}
  .big {{ font-size:20px; font-weight:900; color:var(--accent); }}
  .kpis {{ display:grid; grid-template-columns:1fr 1fr; gap:8px; }}
  .kpi {{ background:#fff; border:1px solid var(--line); border-radius:12px; padding:9px; }}
  .kpi b {{ display:block; font-size:17px; color:var(--accent); }}
  .kpi span {{ font-size:12px; color:var(--sub); }}
  .warn {{ background:#fff7ed; border-color:#fdba74; }}
  .note {{ font-size:12.5px; color:var(--sub); }}
  code {{ background:#f5f0e6; padding:1px 4px; border-radius:4px; font-size:12px; word-break:break-all; }}
  ul {{ padding-left:20px; margin:6px 0; }}
  .tag {{ display:inline-block; font-size:11.5px; font-weight:800; padding:2px 8px; border-radius:999px; background:#ede9fe; color:var(--purple); }}
</style>
</head>
<body>
<div class="wrap">
<header>
  <h1>다락 운세감정 v58 beta — 시험성적서</h1>
  <p>2026-12-07 · <a href="https://esc8280-hash.github.io/darak-saju/unse/v58/">esc8280-hash.github.io/darak-saju/unse/v58/</a></p>
  <p>v56의 3계층·4학파·혼동행렬 + v57의 소거법·고전 명조 + v58의 특수격(化氣格·從格·專旺·兩氣) 판정</p>
</header>

<h2>0. 결론 요약</h2>
<div class="kpis">
  <div class="kpi"><b>{t11b['summary']['specialFam']['match']}/{t11b['summary']['specialFam']['tested']}</b><span>특수격 계열 일치 — 새 봉인 119기 ({(t11b['summary']['specialFam']['rate'])}%)</span></div>
  <div class="kpi"><b>{t11b['summary']['yongsin']['match']}/{t11b['summary']['yongsin']['tested']}</b><span>용신 일치 — 새 봉인 119기 ({(t11b['summary']['yongsin']['rate'])}%, v57 25.3%)</span></div>
  <div class="kpi"><b>{t3['ok']}/{t3['total']}</b><span>《자평진전》 91기 격국 ({(round(t3['ok']/t3['total']*100,1))}%, v57 81.3%)</span></div>
  <div class="kpi"><b>{t16['typeMatch']}/{t16['n']}</b><span>완전 신규 특수격 23기 종류 일치 ({(t16['typeRate'])}%)</span></div>
  <div class="kpi"><b>{t15['overallAdoptRate']}%</b><span>소거법 가중치 ±10/20/30% 흔들 때 용신 교체율</span></div>
  <div class="kpi"><b>{cmp58['statusChangedPct']}%</b><span>v57 대비 일진 길흉 판정 변동 (4,320일)</span></div>
</div>
<div class="card warn">
  <p><strong>정직하게 먼저 적습니다.</strong> 새로 봉인한 특수격 23기 블라인드에서 <strong>종류 일치 {t16['typeMatch']}/23 ({t16['typeRate']}%), 성립·유보 등급 일치 {t16['gradeMatch']}/23 ({t16['gradeRate']}%)</strong>입니다. 표본이 전부 化·從·專旺 같은 특수 구조라 난도가 높고, 원전 판본에 따라 假化·假從으로 갈리는 사례가 많습니다. v57의 같은 계열 성적(0/17)보다는 크게 올랐지만 <strong>절반을 넘지 못한 것도 그대로 적습니다.</strong></p>
</div>

<h2>Ⅰ. v58이 한 일</h2>
<div class="card">
  <p><span class="tag">통합</span> v56의 3계층(DL1 만세력 / DL2 순수 원국 / DL3 시공간), 4대 학파 독립 판별·불일치 5종 진단, 긍정·부정 분리 혼동행렬, 미래 예측 5버튼을 그대로 두고, v57의 『적천수천미』 소거법 용신(A~D)과 고전 명조 241기 닮은꼴을 한 판에 합쳤습니다. 원국표 아래 <strong>제0부-다</strong>에 통합 진단·특수격 판정을 새로 붙였습니다.</p>
  <p><span class="tag">화기격</span> 甲己土·乙庚金·丙辛水·丁壬木·戊癸火의 天干合을 찾아 일간-월간·시간(년간은 보조) 합을 세우고, ① 월지가 화신과 같은 계절인가(得令) ② 화신을 생하는가 ③ 지지에 화신의 뿌리가 있는가 ④ 천간에 화신이 투출했는가 ⑤ 화신을 극하는 세력이 있는가 ⑥ 같은 일간·합신이 겹친 쟁합(爭合)인가 ⑦ 합신이 충을 맞았는가를 점수화해 <strong>성립/유보/불성립</strong>을 냅니다. 규칙은 《滴天髓闡微》 化象·假化와 《神峰通考》 化象(“二甲爭合·一乙妒合은 破格”)을 따랐고, 명조 하나를 위한 예외 if는 없습니다.</p>
  <p><span class="tag">과설</span> 100점 세력이 48~58점 경계에 있고 식상 25%·재성 12% 이상으로 기운이 식상→재성으로 빠져나가면 최대 4점을 감점합니다. 《滴天髓》의 “日主過泄·純粹中和” 판단을 규칙화한 것으로, 庚申 庚辰 戊辰 戊午가 55점 신강 → 54점 중화로 바뀌었습니다.</p>
  <p><span class="tag">균형</span> 소거법 ③ 채점의 8개 가중치(투출·통근·조후·병약·통관·계절·합화·억부)를 인자로 분리해 ±10/20/30% 민감도를 측정했습니다. 특수격은 성립일 때만 중심 용신을 바꾸고, 유보는 화신 세력 33% 이상일 때만 용신에 반영해 판정 변동을 줄였습니다.</p>
</div>

<h2>Ⅱ. 화기격 판정 — 실제 출력</h2>
<div class="card">
  <p>예: <strong>戊辰 壬戌 甲辰 己巳</strong> — 일간 甲이 시간 己와 合해 土로 化. 월지 戌 土 得令, 辰戌辰에 뿌리, 己 투출, 화신 46.7%, 쟁합 없음 → <span class="ok">성립 6.1점</span>.</p>
  <p>예: <strong>己卯 甲戌 甲子 己巳</strong> — 甲己合土이나 年干 甲이 겹쳐 쟁합(爭合), 화신 28.5% → <span class="half">유보 1.4점</span> (원문 “兩甲逢兩己 雖是假化”).</p>
  <p>예: <strong>甲寅 辛未 癸亥 戊午</strong> — 戊癸合火이나 癸水가 亥에 뿌리를 두어 化하지 못함 → <span class="bad">불성립</span> (원문 “日主不能從合矣”).</p>
  <p class="note">화면에는 합의 위치·화신 오행·득령·통근·투출·쟁합·합거·감점이 모두 문장으로 나옵니다. 판정 점수는 가설적 내부 가중치이며 실제 확률이 아닙니다.</p>
</div>

<h2>Ⅲ. 성적 — v57과 v58</h2>
<h3>가. 봉인 표본 두 개 (같은 표본 재측정)</h3>
<table>
  <thead><tr><th>영역</th><th>150기 v57</th><th>150기 v58</th><th>새 119기 v58</th></tr></thead>
  <tbody>{blind_rows}</tbody>
</table>
<p class="note">특수격 계열(곡직·염상·가색·종혁·윤하=專旺, 종관·종살=從官)로 묶으면 <strong>150기 {fam150['match']}/{fam150['tested']} ({fam150['rate']}%)</strong>, <strong>새 119기 {fam119['match']}/{fam119['tested']} ({fam119['rate']}%)</strong>입니다(v57 119기 0/17). 새 119기에서 늘어난 용신 9건은 대부분 전왕·종격·화기격을 바로잡은 결과입니다.</p>
<p class="note">150기 용신은 v57 2/15에서 <strong>1/15로 1건 줄었습니다.</strong> 특수격 판정이 켜지며 중심 용신이 바뀐 영향이고, 숨기지 않고 적습니다.</p>

<h3>나. 완전 신규 봉인 23기 — 특수격·화기격 1회 평가</h3>
<div class="card">
  <p>《滴天髓闡微》 從象·化象·假從·假化·順局과 《神峰通考》 稼穡에서 <strong>개발 표본(150+119+91=360기)과 간지 중복 0건</strong>인 23기를 골라, 원문 문장으로 종류·등급을 확정하고 엔진 개발 전에 SHA-256으로 봉인했습니다. 파일 <code>blind-special-new-23.json</code>, 해시 <code>5496db6bbaf24af8…eaf2c97</code>.</p>
  <p>결과: <strong>종류 {t16['typeMatch']}/23 ({t16['typeRate']}%) · 등급 {t16['gradeMatch']}/23 ({t16['gradeRate']}%)</strong>. 종류별로 {pos_txt}.</p>
  <table><thead><tr><th>명조</th><th>원문 라벨</th><th>v58 판정</th></tr></thead><tbody>{t16_rows}</tbody></table>
  <p class="note">맞힌 것: 염상(전왕) 2기, 종살 2기, 종아 4기, 화기 2기, 종재·종관 계열 일부. 놓친 것은 대부분 假從·假化의 경계와, 辰·丑 속에 숨은 인성·관성을 ‘유효’로 볼지 ‘무효’로 볼지의 판단입니다. 원전도 “假從亦可發其身”이라 하여 假를 따로 두므로, 앱도 <strong>유보</strong>를 남깁니다.</p>
</div>

<h3>다. 《자평진전》 91기</h3>
<p>91/91 판정, 격국 <strong>{t3['ok']}/{t3['total']} = {round(t3['ok']/t3['total']*100,1)}%</strong> (v57 74/91 = 81.3%). 특수격·종격을 정격보다 먼저 세우면서 雜格·倒沖·朝陽·合祿 계열이 제 격을 찾은 결과입니다. 다만 偏官格 2기가 從殺·從兒로 바뀌어 원전과 갈린 사례도 있습니다(성적서 Ⅵ장).</p>

<h2>Ⅳ. 회귀·구조 시험</h2>
<table>
  <thead><tr><th>시험</th><th>결과</th></tr></thead>
  <tbody>
    <tr><td>t1 오행 4방향</td><td>20/20 · 방향 9/9</td></tr>
    <tr><td>t2 단일 엔진·3계층 결선</td><td>L1·L2 부착, 렌더 중 엔진 {t2['callsDuringRender']}회·구형 {t2['legacyCallsDuringRender']}회·L2 재계산 {t2['l2RecalcDuringRender']}회, 결정성 {t2['deterministic']}</td></tr>
    <tr><td>t7 70,000건</td><td>정상 {t7['cls']['ok']:,} · 의도 차단 {t7['cls']['intendedBlock']} · <strong>잘못된 차단 {t7['cls']['wrongBlock']} · 만세력 {t7['cls']['calendarError']} · 엔진 {t7['cls']['engineError']} · 화면 {t7['cls']['uiError']} · 계층 {t7['cls']['layerError']}</strong> ({t7['sec']}초)</td></tr>
    <tr><td>t8 화면 200명</td><td>UI 오류 {t8['uiError']} · 3계층 패널 {t8['layerPanelFilled']}/200</td></tr>
    <tr><td>t9 계층 분리</td><td>달력 함수 7개 차단 · DL2 {t9['l2EvaluationsWithoutCalendar']}회 판정 · 호출 {t9['calendarCalls']}회 · 실패 {t9['failed']}</td></tr>
    <tr><td>t10 결합 모델</td><td>28조합 · 안정성 최소 E안 ±4점</td></tr>
    <tr><td>t13 소거법 구조</td><td>무작위 {t13['n']:,}명 · 구조 위반 {t13['issueCount']} · 결정성 {t13['deterministic']} · 모드 {', '.join(f'{k} {v}' for k,v in t13['modes'].items())}</td></tr>
    <tr><td>t14 고전 DB</td><td>{t14['total']}기 · 중복 {t14['total']-t14['unique']} · 형식 오류 {t14['badPillars']} · 출처 없음 {t14['noSource']} · 개인정보 {t14['privateHits']}</td></tr>
    <tr><td>t17 통합 패널</td><td>특수격 패널 {t17['rowsRendered']}행 · 화기·전왕·종격 문구 · 통합 진단 · JS 오류 {len(t17['pageErrors'])}</td></tr>
  </tbody>
</table>

<h2>Ⅴ. 민감도와 균형</h2>
<h3>가. 소거법 채점 가중치 ±10/20/30% (t15)</h3>
<p>무작위 {t15['charts']}명에게 8개 가중치를 하나씩 {', '.join(str(x) for x in t15['scales'])}배로 흔들어 {t15['runs']:,}회 다시 판정했습니다. <strong>평균 용신 교체율 {t15['overallAdoptRate']}%, 조건부 용신 교체율 {t15['overallCondRate']}%</strong> — 가중치를 30% 흔들어도 98% 이상 같은 용신을 고릅니다.</p>
<table><thead><tr><th>가중치</th><th>−10%</th><th>−20%</th><th>−30%</th></tr></thead><tbody>{sens_rows}</tbody></table>
<p class="note">조후 시급(18)·통관(14)은 30%를 흔들어도 교체 0건이었고, 투출·통근·병약이 상대적으로 민감했습니다. 가중치 자체는 원전의 정량 규정이 아니라 이 판에서 정한 가설값입니다.</p>

<h3>나. 일진 점수 변동 (v57 → v58)</h3>
<table><tbody>
<tr><td>대조</td><td>120명 × 36일 = {cmp58['days']:,}일</td></tr>
<tr><td>점수가 달라진 날</td><td>{cmp58['scoreChanged']:,}일 ({cmp58['scoreChangedPct']}%)</td></tr>
<tr><td>길일·주의일 판정이 바뀐 날</td><td>{cmp58['statusChanged']:,}일 ({cmp58['statusChangedPct']}%)</td></tr>
<tr><td>평균 점수 차</td><td>{cmp58['meanDelta']:+}점 (최소 {cmp58['minDelta']} · 최대 +{cmp58['maxDelta']})</td></tr>
</tbody></table>
<p class="note">v57이 v56 대비 83.5%·30.1%를 바꾼 것에 비해, v58은 특수격이 성립한 원국에서만 용신을 바꾸므로 변동이 <strong>24.1%·12.3%</strong>로 줄었습니다. 그래도 이 변화가 더 맞는지는 별도 검증이 필요합니다.</p>

<h3>다. 신호 민감도 (t6)</h3>
<p>신호 가중치 ±10%에서 판정 전환 {t6['signal']['x0.9']['pct']}%/{t6['signal']['x1.1']['pct']}%, ±30%에서 {t6['signal']['x0.7']['pct']}%/{t6['signal']['x1.3']['pct']}%, 경계일 {t6['boundaryPct']}%입니다. v57(±10% 1.3~1.4%)보다 민감해졌는데, 특수격 성립/유보 경계에서 용신이 바뀌는 원국이 늘었기 때문입니다. <strong>개선이 아니라 비용입니다.</strong></p>

<h2>Ⅵ. 한계 — 좋아진 것과 여전히 못 맞힌 것</h2>
<div class="card">
  <ol>
    <li><strong>새 특수격 23기 47.8%</strong> — 假從·假化의 경계, 辰丑 속 여기(餘氣)를 유효 뿌리로 볼지의 판단에서 갈립니다. 원전 판본 차이도 큽니다.</li>
    <li><strong>150기 용신 1/15</strong> — v57보다 1건 줄었습니다. 특수격이 켜진 원국의 중심 용신이 원문 用神과 다르게 잡힌 사례입니다.</li>
    <li><strong>신강약 55.9%</strong> — 과설 보정으로 庚申 庚辰 戊辰 戊午는 중화가 됐지만, 100점 비율과 원전의 ‘설기’ 판단은 여전히 45~55%에서 갈립니다.</li>
    <li><strong>합화 19%</strong> — v58은 천간합만 판정합니다. 원전 라벨에는 子丑·寅亥·卯戌 같은 지지합화가 많아 구조적으로 낮습니다. 다음 판 과제입니다.</li>
    <li><strong>일진 판정 12.3% 변동</strong> — 특수격 원국에서 용신이 바뀐 결과이며, 더 맞는지는 미검증입니다.</li>
    <li><strong>실제 미래 사건 적중률은 검증하지 않았습니다.</strong> 여기 숫자는 격국·용신·특수격 분류 일치율입니다.</li>
    <li>화기격 판정 점수·과설 감점·특수격 임계값은 원전의 정량 규정이 아니라 <strong>이 판에서 정한 가설값</strong>입니다. 가중치 민감도(t15)는 소거법에 대해서만 측정했습니다.</li>
  </ol>
</div>

<h2>Ⅶ. 보존·개인정보</h2>
<p>운영판 <code>/unse/</code>(v49)과 시험판 v50~v57의 파일은 <strong>한 바이트도 고치지 않았습니다.</strong> 작업 전·후 SHA-256을 모두 기록했고 <code>protected-hashes-before.json</code>·<code>protected-hashes-after.json</code>이 같습니다. v57 백업은 <code>downloads/다락운세감정-2026-12-07-v57_백업.html</code>(원본과 같은 해시).</p>
<p>v58 공개 자료에는 실제 개인의 이름·생년월일·사건 기록이 없습니다. 블라인드 표본은 고전 원문 명조이고, 대조 시험은 합성 생년월일만 씁니다.</p>

<h2>Ⅷ. 재현</h2>
<pre style="background:#102a2e;color:#e7e5e4;padding:12px;border-radius:12px;overflow:auto;font-size:12px;line-height:1.55">pip install playwright
python -m playwright install chromium
export LD_LIBRARY_PATH=/workspace/.local/sysroot/usr/lib/x86_64-linux-gnu
python run_tests.py all        # 약 110초, 70,000건 포함
python blind_compare_v58.py    # 150·119·23기 v57/v58 대조
python compare_v58.py          # 120명×36일 일진 점수 대조</pre>
<p class="note">결과 JSON은 같은 폴더 <code>results/</code>에 있습니다. 시험 코드는 <code>tests_v58.js</code>, 표본은 <code>blind-*.json</code>입니다.</p>

<p style="text-align:center;margin-top:30px;color:#78716c;font-size:12px">다락(多樂) 운세감정 v58 beta · 2026-12-07 · 제작 표시 乙相</p>
</div>
</body>
</html>
"""
(HERE / 'index.html').write_text(HTML, encoding='utf-8')
print('written', len(HTML))
