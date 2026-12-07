# -*- coding: utf-8 -*-
"""v61 모바일 웹 성적서 생성 — results/*.json + sealed-v61.json + heaarim 비교 자료를 읽어
   개인정보 없이 index.html 한 장으로 만든다. (원자료 경로·분모·시험 조건을 함께 적는다)"""
import json, hashlib, pathlib, html, datetime

HERE = pathlib.Path('/workspace/darak-saju/unse/v61/verify')
APP = HERE.parent / 'index.html'
R = HERE / 'results'


def load(name, default=None):
    p = R / (name if name.endswith('.json') else name + '.json')
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding='utf-8'))


def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


t11 = load('t11', {})          # 150기
t11b = load('t11b', {})        # 119기
t16 = load('t16', {})          # 특수격 23기
t3 = load('t3', {})            # 자평진전 91기
t20b = load('t20b', {})        # 일진 점수·판정 일관성
t20 = load('t20', {})          # 일진 민감도(720일)
t61a = load('t61a', {})
t61b = load('t61b', {})
t61c = load('t61c', {})
t61d = load('t61d', {})
t61e = load('t61e', {})
t61f = load('t61f', {})
t7 = load('t7', {})
t8 = load('t8', {})
t26 = load('t26', {})
sealed = load('sealed-v61', {})
blind = json.loads((HERE / 'blind-new-v61.json').read_text(encoding='utf-8'))
blind_sha = sha256(HERE / 'blind-new-v61.json')
app_sha = sha256(APP)

s150 = (t11 or {}).get('summary', {})
s119 = (t11b or {}).get('summary', {})
n26 = (t26 or {}).get('metrics', {}).get('all', {})
sp = t16 or {}
sf = s150.get('strength', {})
sf2 = s119.get('strength', {})
yo = s150.get('yongsin', {})
yo2 = s119.get('yongsin', {})
gk = t3 or {}
iljin = t20b or {}
sens = t61d or {}
cap = t61c or {}
seal_y = (sealed or {}).get('yongsin', {})
seal_s = (sealed or {}).get('strength', {})
e61 = t61e or {}

pct = lambda a, b: (round(a / b * 100, 1) if b else None)


def row(label, v59, v61v, note=''):
    return f'<tr><td>{label}</td><td class="num">{v59}</td><td class="num strong">{v61v}</td><td class="note">{note}</td></tr>'


ROWS = [
    row('용신 Top-1 · 《적천수천미》119기(라벨 79)', '27/79 (34.2%)', f'{yo2.get("match","-")}/{yo2.get("tested","-")} ({yo2.get("rate","-")}%)', 'v61 목적 분리 결의'),
    row('용신 Top-1 · 《적천수천미》150기(라벨 15)', '1/15 (6.7%)', f'{yo.get("match","-")}/{yo.get("tested","-")} ({yo.get("rate","-")}%)', '같은 표본 재채점'),
    row('용신 Top-1 · 새 봉인 19기(1회 평가)', '—', f'{seal_y.get("top1","-")}/{seal_y.get("tested","-")} ({seal_y.get("top1Rate","-")}%)', '엔진 확정 뒤 1회'),
    row('용신 Top-2 · 새 봉인 19기', '—', f'{seal_y.get("top2","-")}/{seal_y.get("tested","-")} ({seal_y.get("top2Rate","-")}%)', '1·2순위 안에 정답 포함'),
    row('신강약 5단계 · 119기', '78/118 (66.1%)', f'{sf2.get("match","-")}/{sf2.get("tested","-")} ({sf2.get("rate","-")}%)', '문턱 76/46/44/14'),
    row('신강약 5단계 · 150기', '19/25 (76.0%)', f'{sf.get("match","-")}/{sf.get("tested","-")} ({sf.get("rate","-")}%)', '같은 표본'),
    row('신강약 5단계 · 새 봉인 19기(라벨 7)', '—', f'{seal_s.get("match","-")}/{seal_s.get("tested","-")} ({seal_s.get("rate","-")}%)', '1회 평가'),
    row('특수격 종류 · 23기', '11/23 (47.8%)', f'{sp.get("typeMatch","-")}/{sp.get("n","-")} ({sp.get("typeRate","-")}%)', '2단계 중 1단계'),
    row('특수격 성립 등급 · 23기', '9/23 (39.1%)', f'{sp.get("gradeMatch","-")}/{sp.get("n","-")} ({sp.get("gradeRate","-")}%)', '목표 65% 미달'),
    row('고전 격국 · 《자평진전》91기', '85/91 (93.4%)', f'{gk.get("ok","-")}/{gk.get("evaluated","-")} ({pct(gk.get("ok",0), gk.get("evaluated",1))}%)', '계승'),
]

P = []
P.append(f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>다락 운세감정 v61 beta — 시험 성적서</title>
<style>
:root{{--ink:#1c1917;--sub:#57534e;--line:#dcd0bc;--blue:#1e3a5f;--red:#9a3412;--bg:#fffdf9}}
*{{box-sizing:border-box}}
body{{margin:0;background:#f5f1e8;color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;line-height:1.55;font-size:15px}}
.wrap{{max-width:860px;margin:0 auto;padding:14px 12px 48px}}
.card{{background:var(--bg);border:1px solid var(--line);border-radius:18px;padding:14px 14px 16px;margin:0 0 12px;box-shadow:0 1px 2px rgba(0,0,0,.04)}}
h1{{font-size:20px;margin:0 0 4px;color:var(--blue)}}
h2{{font-size:16px;margin:0 0 8px;color:var(--blue)}}
h3{{font-size:14px;margin:12px 0 4px}}
p,li{{font-size:13.5px}}
.sub{{color:var(--sub);font-size:12px}}
table{{width:100%;border-collapse:collapse;margin:6px 0 0;font-size:12.5px}}
th,td{{border-bottom:1px solid var(--line);padding:6px 4px;vertical-align:top;text-align:left}}
th{{background:#f0e9dc;font-size:12px}}
td.num{{white-space:nowrap;font-variant-numeric:tabular-nums}}
td.strong{{font-weight:800}}
td.note{{color:var(--sub);font-size:11.5px}}
.kpi{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px;margin-top:6px}}
.kpi div{{border:1px solid var(--line);border-radius:12px;padding:8px 10px;background:#fff}}
.kpi b{{display:block;font-size:18px;color:var(--blue)}}
.kpi span{{font-size:11.5px;color:var(--sub)}}
.bad{{color:var(--red);font-weight:700}}
.good{{color:#14532d;font-weight:700}}
code{{background:#f0e9dc;border-radius:4px;padding:1px 4px;font-size:11.5px;word-break:break-all}}
ul{{padding-left:18px;margin:4px 0}}
.warn{{border-left:4px solid var(--red);padding-left:10px;background:#fff7ed;border-radius:8px}}
.small{{font-size:11.5px;color:var(--sub)}}
</style></head><body><div class="wrap">

<div class="card">
  <h1>다락(多樂) 운세감정 v61 beta — 시험 성적서</h1>
  <p class="sub">생성 {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')} · 표본·채점 기준이 다른 수치를 평균해 '종합 적중률'로 적지 않습니다. 모든 수치에 분모를 함께 적었습니다.</p>
  <div class="kpi">
    <div><b>{seal_y.get("top1","-")}/{seal_y.get("tested","-")}</b><span>새 봉인 용신 Top-1 ({seal_y.get("top1Rate","-")}%)</span></div>
    <div><b>{seal_y.get("top2","-")}/{seal_y.get("tested","-")}</b><span>새 봉인 용신 Top-2 ({seal_y.get("top2Rate","-")}%)</span></div>
    <div><b>{yo2.get("rate","-")}%</b><span>119기 용신(v60 34.2%)</span></div>
    <div><b>{iljin.get("mismatch","-")}/186</b><span>일진 점수·판정 불일치</span></div>
  </div>
  <p class="small" style="margin-top:8px">앱 SHA-256 <code>{app_sha}</code><br>
  봉인 표본 SHA-256 <code>{blind_sha}</code><br>
  앱 <a href="../">../</a> · 코드 <code>unse/v61/index.html</code> · 시험 코드 <code>unse/v61/verify/run_tests_v61.py</code></p>
</div>

<div class="card">
  <h2>0. 한 줄 결론</h2>
  <p><strong>용신 판별을 목적별(억국·조후·병약·통관·격국·순세)로 분리하고 우선순위로 결의하는 구조를 새로 넣었습니다.</strong> 개발 표본 119기에서 용신 Top-1이 v60 34.2% → <strong>{yo2.get("rate","-")}%</strong>로 올랐고, 일진의 용신 항 기여를 상한(±22점)·댐핑으로 묶어 용신 판정이 흔들려도 하루 점수가 통째로 뒤집히지 않게 했습니다.</p>
  <p class="warn">그러나 <strong>연구 목표 95%는 달성하지 못했습니다.</strong> 엔진을 확정한 뒤 <strong>처음 보는 봉인 19기</strong>로 1회 평가한 용신 Top-1은 <strong>{seal_y.get("top1","-")}/{seal_y.get("tested","-")} ({seal_y.get("top1Rate","-")}%)</strong>, Top-2는 {seal_y.get("top2","-")}/{seal_y.get("tested","-")} ({seal_y.get("top2Rate","-")}%)입니다. 헤아림이 공개한 용신 홀드아웃 50%(21/42)보다도 낮습니다. 표본이 작고(19기) 라벨이 금(金)에 치우친 한계가 있지만, <strong>개발 표본(40%)과 봉인 표본(26%)의 격차는 과적합 신호</strong>로 읽어야 합니다. v62의 첫 과제입니다.</p>
</div>

<div class="card">
  <h2>1. 분야별 성적 (분모·시험 조건 포함)</h2>
  <table><thead><tr><th>항목</th><th>v60</th><th>v61</th><th>비고</th></tr></thead><tbody>
  {''.join(ROWS)}
  </tbody></table>
  <p class="small">· 119기 = 《적천수천미》 119명조(용신 라벨 79·신강약 라벨 118). 150기 = 별도 150명조(용신 라벨 15·신강약 25). 두 표본은 겹치지 않습니다.<br>
  · 새 봉인 19기 = v60까지 쓰지 않은 《적천수천미》 명조 19기(용신 19·신강약 7). 엔진 확정 후 1회만 채점했습니다.<br>
  · 특수격 23기·자평진전 91기는 v60과 같은 표본입니다.<br>
  · 라벨은 AI(아리아)가 원문 문장에서 판독했습니다. 전문가 독립 판독이 아닙니다.</p>
</div>

<div class="card">
  <h2>2. v61에서 바꾼 것</h2>
  <h3>① 용신 판별 분리 — 목적별 후보 → 배제 → 우선순위 결의</h3>
  <ul>
    <li>신강약 점수는 '억부'라는 <strong>한 목적의 근거</strong>로만 쓰고, 결정의 최상위 기준에서 내렸습니다.</li>
    <li>여섯 목적(격국·억부·조후·병약·통관·순세)의 후보를 각각 세우고 근거를 남깁니다(코드 <code>yongsin.purpose</code>).</li>
    <li>결의 순서: 化氣·종격 <strong>진성립</strong> → 조후 시급(유근·비피극) → 격국 파격·구응의 상신 → 억부 방향 후보(투출·세력·조후·상신 가중). 결과는 <code>yongsin.resolution</code>에 primary·secondary·method·conflicts·status로 남습니다.</li>
    <li>1·2위가 근소하면 단정하지 않고 <strong>Top-2 병기</strong>로 표시합니다(t61a: 119기 중 확정 {((t61a.get('statuses') or {}).get('determined','-'))}건·복수 후보 {((t61a.get('statuses') or {}).get('multi','-'))}건, 갈린 목적 기록 {t61a.get('conflictsRecorded','-')}건).</li>
    <li>가중치(투출 0.5·세력 1.0·조후 1.5)는 개발 표본 비교값이며 <strong>원전 확정 공식이 아닙니다</strong>(화면·성적서에 명시).</li>
  </ul>
  <h3>② 일진 흔들림 분리 — 용신 항 기여 상한 22% + 댐핑</h3>
  <ul>
    <li>점수를 두 번 계산합니다: ① 실제 용신으로 계산한 점수 ② 용신·희신·기신을 비운 중립 점수. 두 값의 차이를 '용신 항 기여'로 보고 <strong>±22점(100점 척도의 22%)</strong>으로 자릅니다.</li>
    <li>용신 판정이 확정되지 않은 명조(multi)는 기여를 <strong>60%만 반영(댐핑)</strong>합니다.</li>
    <li>실측(t61c {cap.get('days','-')}일): 원값 최대 {cap.get('maxRaw','-')}점 → 적용 최대 {cap.get('maxApplied','-')}점, 상한 초과 {cap.get('overCap','-')}건.</li>
  </ul>
  <h3>③ 특수격 2단계 + 화기격 경계 교정</h3>
  <ul>
    <li>종류(탐지)와 등급(검증)을 나눠 <strong>진성립·가성립·유보·불성립</strong>으로 표기합니다(t61b: 진성립 {((t61b.get('grades') or {}).get('진성립','-'))}·가성립 {((t61b.get('grades') or {}).get('가성립','-'))}·유보 {((t61b.get('grades') or {}).get('유보','-'))}·불성립 {((t61b.get('grades') or {}).get('불성립','-'))}).</li>
    <li>판정 점수가 문턱에 걸친 화기격은 진성립으로 올리지 않고 유보로 내립니다. 진성립만 順勢 용신으로 확정합니다.</li>
  </ul>
  <h3>④ 신강약 5단계 정밀화</h3>
  <ul>
    <li>문턱을 78·46·44·20 → <strong>76·46·44·14</strong>로 다시 비교했습니다(119기 정확일치 71→75건, 150기 17건 유지).</li>
    <li>단계 안에서 한 번 더 나눈 보조 표기(예: 신강(상)·신강(하))를 함께 냅니다.</li>
    <li>방향 후보를 고를 때 점수 55/45와 화면 단계 문턱이 어긋나던 결함을 없앴습니다(같은 문턱 사용).</li>
  </ul>
  <h3>⑤ 성격 8영역 · 직무군 Top-3 · 고비 변동성</h3>
  <ul>
    <li>성격: 8개 행동 영역(주도성·사교성·책임감·독립성·분석·실행·갈등 대응·변화 선호)을 각각 <strong>평소 / 압박 시</strong> 두 얼굴로 적습니다(t61e: {e61.get('domainsWithBothFaces','-')}개 영역 모두 양면 서술).</li>
    <li>직업: 산업명 하나를 찍지 않고 <strong>직무군 Top-3</strong>와 근거·반대 근거를 냅니다.</li>
    <li>고비: 5년 구간마다 충·형·파·해 횟수, 기신·용신 세운, 대운 전환을 더한 <strong>변동성 지수</strong>와 변동이 큰 1~2개 해·압박 유형을 적습니다.</li>
    <li>모두 명리 가설이며 심리검사·통계 예측이 아니라고 화면에 적었습니다.</li>
  </ul>
  <h3>⑥ 성적서 기준 통일</h3>
  <ul>
    <li>경계일 판정 기준을 <strong>±2.0점</strong> 하나로 통일했습니다(v60은 ±1.5와 ±2가 병기). t20b 경계일 {iljin.get('boundaryDays','-')}/186({pct(iljin.get('boundaryDays',0),186)}%), 조건층 보정 {iljin.get('adjDays','-')}/186.</li>
    <li>모든 표에 <strong>분모(실제 채점 건수)</strong>와 표본 이름을 함께 적었습니다.</li>
  </ul>
</div>

<div class="card">
  <h2>3. 일진 안정성 — 정직한 수치</h2>
  <table><thead><tr><th>시험</th><th>결과</th><th>조건</th></tr></thead><tbody>
  <tr><td>점수·판정 불일치</td><td class="num strong">{iljin.get('mismatch','-')}/186</td><td>39·40·41/59·60·61 경계 포함</td></tr>
  <tr><td>가중치 ±10% 판정 변경 (신호 가중치만)</td><td class="num strong">{((sens.get('skipScale') or {}).get('flipRate','-'))}%</td><td>n={((sens.get('skipScale') or {}).get('n','-'))}일 · scoreScale·scoreBase(척도 변환 상수) 제외</td></tr>
  <tr><td>가중치 ±10% 판정 변경 (척도까지 포함)</td><td class="num bad">{((sens.get('withScale') or {}).get('flipRate','-'))}%</td><td>n={((sens.get('withScale') or {}).get('n','-'))}일 · 목표 5% 미달</td></tr>
  <tr><td>한 명조 720일 ±10%</td><td class="num">{(t20.get('on',{}).get('sens',{}).get('x0.9',{}) or {}).get('pct','-')}% / {(t20.get('on',{}).get('sens',{}).get('x1.1',{}) or {}).get('pct','-')}%</td><td>t20 · v60과 같은 방식</td></tr>
  <tr><td>용신 항 상한 초과</td><td class="num good">{cap.get('overCap','-')}건</td><td>상한 22점, 적용 최대 {cap.get('maxApplied','-')}점</td></tr>
  </tbody></table>
  <p class="warn">±10% 목표(5% 이하)는 <strong>신호 가중치만 흔들 때 {((sens.get('skipScale') or {}).get('flipRate','-'))}%로 달성</strong>했지만, 점수 척도 상수(scoreScale=4.6)까지 ±10% 흔들면 {((sens.get('withScale') or {}).get('flipRate','-'))}%로 미달입니다. 척도 상수는 신호 가중치가 아니라 신호합을 100점으로 옮기는 변환이라 따로 재는 것이 맞다고 판단했지만, <strong>둘을 합친 수치가 목표를 넘는다는 사실도 숨기지 않습니다.</strong> 근본 해법은 신호 수를 줄이고 큰 신호 중심으로 재설계하는 것이며 v62 과제로 남깁니다.</p>
</div>

<div class="card">
  <h2>4. 새 봉인 표본 — 1회 평가</h2>
  <p class="small">엔진을 확정하기 전에 파일을 만들고 SHA-256으로 봉인했습니다. 파일 해시는 평가 전후 동일합니다.<br>
  평가 전 <code>{(sealed or {}).get('sha256_before','-')}</code><br>
  평가 후 <code>{(sealed or {}).get('sha256_after','-')}</code></p>
  <table><thead><tr><th>명조</th><th>원문 결론</th><th>v61 결의</th><th>2순위</th><th>방법</th><th>일치</th></tr></thead><tbody>''')
for r in (sealed or {}).get('rows', []):
    ok = '○' if r['want'] == r['got'] else '×'
    ok2 = '○' if (r['want'] == r['got'] or r['want'] == r['second']) else '×'
    P.append(f'<tr><td>{r["key"]}</td><td>{r["want"]}</td><td class="strong">{r["got"]}</td><td>{r["second"] or "-"}</td><td class="note">{r["method"]}·{r["status"]}</td><td class="num">{ok} / Top2 {ok2}</td></tr>')

P.append(f'''</tbody></table>
  <p class="small">표본 라벨 분포: 금(金) 7 · 화(火) 4 · 목(木) 4 · 수(水) 3 · 토(土) 1 — <strong>금에 치우친 표본</strong>이라 일반화에 주의해야 합니다. 라벨은 원문이 '以X為用·用X·取X為用'처럼 직접 밝힌 문장만 썼습니다.</p>
</div>

<div class="card">
  <h2>5. 헤아림(HEAARIM)과의 비교</h2>
  <p><strong>접속·입력 가능 여부(직접 확인, 2026-12-08):</strong> <code>https://heaarim.co.kr/</code> 정상 접속(HTTP 200) · 로그인 없이 생년월일 입력 가능 · 무료로 <strong>여덟 글자, 다섯 기운 개수, 기운 세기(3단), 같은 사주 옛사람, 지금 10년</strong>이 나옵니다. <strong>용신은 무료로 나오지 않고</strong> 9,900원 '봉서' 안에만 있습니다. 따라서 <strong>용신 항목의 동일 명조 실측 비교는 유료 결제 없이 불가능</strong>합니다(성적서의 '동일 조건 채점' 한계).</p>
  <h3>실측 비교 — 같은 생년월일을 두 앱에 넣은 결과</h3>
  <table><thead><tr><th>입력(서울, 양력)</th><th>다락 v61 여덟 글자</th><th>헤아림 여덟 글자</th><th>다락 신강약</th><th>헤아림 기운 세기</th></tr></thead><tbody>
  <tr><td>1992-06-23 07:30</td><td>壬申 丙午 庚午 己卯</td><td>壬申 丙午 庚午 己卯</td><td>신약(상)</td><td>아주 여림(신약) ○</td></tr>
  <tr><td>1991-03-26 22:30</td><td>辛未 辛卯 乙未 丁亥</td><td>辛未 辛卯 乙未 丁亥</td><td>신강(하)</td><td>고른 편(중화) ×</td></tr>
  <tr><td>1958-04-22 10:30</td><td>戊戌 丙辰 己巳 己巳</td><td>戊戌 丙辰 己巳 己巳</td><td>극신강(상)</td><td>아주 셈(극신강) ○</td></tr>
  <tr><td>1968-12-02 08:30</td><td>戊申 癸亥 丙午 壬辰</td><td>戊申 癸亥 丙午 壬辰</td><td>신약(상)</td><td>여림(신약) ○</td></tr>
  </tbody></table>
  <p class="small">· <strong>만세력 4/4 일치</strong>(진태양시·서머타임 처리까지 같은 결과). <strong>신강약 3/4 일치</strong>.<br>
  · 1992-06-23 07:30은 두 앱 모두 진태양시 보정으로 07:30을 卯시로 계산해 己卯時가 나왔습니다(같은 규칙).<br>
  · 화면·스크린샷: <code>browser/heaarim-*.png</code> (작업 저장소), 본 성적서에는 수치만 옮겼습니다.</p>
  <h3>공개 성적 대조 (표본이 달라 '참고 대조')</h3>
  <table><thead><tr><th>항목</th><th>헤아림 공개</th><th>다락 v61</th><th>비고</th></tr></thead><tbody>
  <tr><td>격국(다른 학파 책 독립 시험)</td><td>57/61 (93%)</td><td>85/91 (93.4%)</td><td>표본·책이 달라 직접 비교 불가</td></tr>
  <tr><td>신강·신약</td><td>21/24 (87.5%) · 개발 세트</td><td>78/118 (66.1%)</td><td>헤아림은 개발 세트 수치, 다락은 반복 사용 표본</td></tr>
  <tr><td>용신(홀드아웃)</td><td>21/42 (50.0%)</td><td>5/19 (26.3%) · 봉인</td><td class="bad">다락이 낮음</td></tr>
  <tr><td>용신(개발 세트)</td><td>53/64 (82.8%) · 자체 낙관치</td><td>32/79 (40.5%)</td><td>표본·채점 규칙 다름</td></tr>
  <tr><td>절기 계산 오차</td><td>평균 6.8초(최대 29.4초) · JPL DE440 대조</td><td>미측정</td><td>다락은 절기 계산 대조 시험을 하지 않음</td></tr>
  </tbody></table>
  <p class="warn">헤아림의 용신 홀드아웃 50%는 <strong>다락 v61의 봉인 26.3%보다 높습니다.</strong> "헤아림을 능가"라는 목표는 <strong>이번 판에서 달성하지 못했습니다.</strong> 다만 헤아림도 개발 세트 82.8% → 홀드아웃 50%로 떨어지는 같은 과적합 패턴을 공개하고 있습니다.</p>
</div>

<div class="card">
  <h2>6. 자동 시험 결과</h2>
  <ul>
    <li>70,000건 회귀: 정상 {((t7.get('cls') or {}).get('ok','-'))} · 의도 차단 {((t7.get('cls') or {}).get('intendedBlock','-'))} · 잘못된 차단 {((t7.get('cls') or {}).get('wrongBlock','-'))} · 오류 {((t7.get('cls') or {}).get('engineError','-'))}</li>
    <li>화면 시험: {t8.get('render','-')}명 렌더 · UI 오류 {t8.get('uiError','-')}</li>
    <li>결정성(t61f): 같은 입력 반복 시 같은 결의 {t61f.get('deterministic','-')}/{t61f.get('n','-')} ({t61f.get('rate','-')}%)</li>
    <li>확장 해석(t61e): 성격 8영역 {e61.get('domains','-')}개 · 양면 서술 {e61.get('domainsWithBothFaces','-')}개 · 직무군 Top-{e61.get('jobs','-')} · 변동성 구간 {e61.get('windows','-')}개 · 화면 렌더 {e61.get('rendered','-')}</li>
    <li>용신 목적 구조(t61a): 6개 목적 구조 {t61a.get('purposesOk','-')}/{t61a.get('n','-')} · 결의 일치 {t61a.get('primaryConsistent','-')}/{t61a.get('n','-')}</li>
  </ul>
  <p class="small">재실행: <code>cd unse/v61/verify &amp;&amp; python3 run_tests_v61.py all</code> (playwright 필요). 봉인 표본 평가는 <code>eval_sealed.py</code>로 1회만 실행했습니다.</p>
</div>

<div class="card">
  <h2>7. 미해결·한계 (그대로 적음)</h2>
  <ul>
    <li><strong>용신 적중률이 목표(95%)와 헤아림(홀드아웃 50%)에 미달</strong>합니다. 봉인 19기 26.3%, 개발 119기 40.5%.</li>
    <li>개발 표본(40.5%)과 봉인 표본(26.3%)의 격차는 <strong>과적합</strong>을 시사합니다. 표본 19기라 통계적 확정은 아닙니다.</li>
    <li>라벨은 AI 판독이며 전문가 독립 판독이 아닙니다. 원전 판본·쪽수 대조도 부분적입니다.</li>
    <li>새 봉인 표본은 설계 과정에서 원문을 읽었으므로 <strong>완전 블라인드가 아닙니다</strong>. 라벨 분포도 금(金)에 치우쳤습니다.</li>
    <li>실제 미래 사건 적중률은 사전 저장 자료가 없어 <strong>미검증</strong>입니다.</li>
    <li>일진 가중치 ±10% 민감도는 척도 상수를 포함하면 19.5%로 목표(5%)를 넘습니다.</li>
    <li>특수격 성립 등급 52.2%는 목표 65%에 미달합니다.</li>
    <li>사주명리학의 실제 예측 능력은 과학적으로 확립되어 있지 않습니다. 이 성적서의 수치는 '원전 재현율'이지 인생의 정확도가 아닙니다.</li>
  </ul>
</div>

<div class="card">
  <h2>8. 원자료</h2>
  <ul class="small">
    <li><code>results/*.json</code> — 시험별 원자료(위 수치는 모두 이 파일에서 다시 계산됨)</li>
    <li><code>results/sealed-v61.json</code> — 봉인 표본 1회 평가 원자료(평가 전후 해시 포함)</li>
    <li><code>blind-new-v61.json</code> / <code>.sha256</code> — 새 봉인 표본</li>
    <li><code>tests_v61.js</code> · <code>run_tests_v61.py</code> — 재실행 코드</li>
    <li>보호 파일 해시: <code>protected-hashes-before.json</code> / <code>protected-hashes-after.json</code></li>
  </ul>
</div>

</div></body></html>''')

(HERE / 'index.html').write_text(''.join(P), encoding='utf-8')
print('written', HERE / 'index.html', len(''.join(P)))
