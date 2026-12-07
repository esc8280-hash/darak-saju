# -*- coding: utf-8 -*-
"""v57 검증 성적서(모바일 웹) 생성 — results/*.json을 읽어 unse/v57/verify/index.html을 만든다."""
import json, pathlib, html, hashlib

HERE = pathlib.Path(__file__).resolve().parent
R = HERE / 'results'

def J(name):
    return json.loads((R / name).read_text(encoding='utf-8'))

t1 = J('t1.json'); t2 = J('t2.json'); t3 = J('t3.json'); t4 = J('t4.json')
t5 = J('t5.json'); t6 = J('t6.json'); t7 = J('t7.json'); t8 = J('t8.json')
t9 = J('t9.json'); t10 = J('t10.json'); t11 = J('t11.json'); t11b = J('t11b.json')
t12 = J('t12.json'); t13 = J('t13.json'); t14 = J('t14.json')
cmp57 = J('compare-v56-v57.json')
bc = J('blind-v56-v57.json')

def rate(x):
    return '—' if x is None else f"{x}%"

def kv_table(rows):
    return ''.join(f'<tr><th>{k}</th><td>{v}</td></tr>' for k, v in rows)

b150_56 = bc['ditiansui-150']['v56']['summary']
b150_57 = bc['ditiansui-150']['v57']['summary']
bnew_56 = bc['ditianshui-new-119']['v56']['summary']
bnew_57 = bc['ditianshui-new-119']['v57']['summary']

def blind_rows(s56, s57):
    names = [('yongsin', '용신'), ('strength', '신강·신약'), ('tonggeun', '통근'), ('gyeokguk', '격국'), ('special', '특수격'), ('haphwa', '합화')]
    out = ''
    for k, ko in names:
        a, b = s56.get(k, {}), s57.get(k, {})
        out += f"<tr><td>{ko}</td><td>{a.get('match',0)}/{a.get('tested',0)} <span class='muted'>({rate(a.get('rate'))})</span></td><td>{b.get('match',0)}/{b.get('tested',0)} <strong>({rate(b.get('rate'))})</strong></td></tr>"
    return out

t3rate = round(t3['ok'] / t3['total'] * 100, 1)
t3jeong = ''
try:
    jeong = sum(v['ok'] for k, v in t3['byCat'].items() if k in ('正官格','雜氣正官','財格','印格','食神格','偏官格','傷官格','陽刃格','建祿格'))
    jeongn = sum(v['n'] for k, v in t3['byCat'].items() if k in ('正官格','雜氣正官','財格','印格','食神格','偏官格','傷官格','陽刃格','建祿格'))
    t3jeong = f"{jeong}/{jeongn} = {round(jeong/jeongn*100,1)}%"
except Exception:
    t3jeong = '—'

t5pass = sum(1 for v in t5['checks'].values() if v)
c = cmp57['compare']
modes = t13['modes']
mode_txt = ' · '.join(f"{k} {v}" for k, v in modes.items())

HTML = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
<title>다락 운세감정 v57 beta — 시험성적서</title>
<style>
  :root {{ --ink:#1c1917; --sub:#57534e; --line:#e2d6bf; --paper:#fffdf9; --accent:#7c2d12; --green:#14532d; --red:#991b1b; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:#f3ece0; color:var(--ink); font-family:-apple-system,BlinkMacSystemFont,"Malgun Gothic","Apple SD Gothic Neo",sans-serif; line-height:1.65; font-size:16px; }}
  header {{ background:#102a2e; color:#fbe7a1; padding:18px 16px 14px; }}
  header .kicker {{ font-size:12.5px; font-weight:800; letter-spacing:.04em; opacity:.9; }}
  header h1 {{ margin:4px 0 6px; font-size:21px; line-height:1.35; }}
  header p {{ margin:0; font-size:13px; color:#d9cfae; }}
  main {{ max-width:760px; margin:0 auto; padding:14px 12px 48px; }}
  section {{ background:var(--paper); border:1px solid var(--line); border-radius:18px; padding:16px 14px; margin:12px 0; box-shadow:0 1px 2px rgba(0,0,0,.03); }}
  h2 {{ font-size:17.5px; margin:0 0 8px; color:var(--accent); }}
  h3 {{ font-size:15.5px; margin:14px 0 6px; }}
  p, li {{ font-size:14.5px; }}
  .big {{ font-size:20px; font-weight:900; }}
  .muted {{ color:var(--sub); font-weight:600; }}
  .pill {{ display:inline-block; font-size:12px; font-weight:900; padding:3px 10px; border-radius:999px; background:#efe2c6; color:var(--accent); margin:0 4px 4px 0; }}
  .ok {{ background:#f0fdf4; border-color:#86efac; }}
  .warn {{ background:#fffbeb; border-color:#fcd34d; }}
  table {{ width:100%; border-collapse:collapse; font-size:13.5px; }}
  th, td {{ text-align:left; padding:7px 6px; border-bottom:1px solid #eee5d2; vertical-align:top; }}
  th {{ color:var(--sub); font-weight:800; width:38%; }}
  tr:last-child td, tr:last-child th {{ border-bottom:0; }}
  .num {{ text-align:right; font-variant-numeric:tabular-nums; }}
  code {{ background:#f3ece0; padding:1px 5px; border-radius:5px; font-size:12.5px; }}
  .card {{ background:#fff; border:1px solid #e2e8f0; border-radius:14px; padding:11px 12px; margin:8px 0; }}
  .card .head {{ font-weight:900; font-size:14px; margin-bottom:3px; }}
  .chip {{ display:inline-block; font-size:12px; font-weight:900; padding:2px 8px; border-radius:999px; margin:2px 4px 2px 0; }}
  .chip.drop {{ background:#fef2f2; color:var(--red); border:1px solid #fca5a5; }}
  .chip.keep {{ background:#f0fdf4; color:var(--green); border:1px solid #86efac; }}
  .legend {{ font-size:12.5px; color:var(--sub); }}
  ul {{ padding-left:18px; margin:6px 0; }}
  .foot {{ text-align:center; font-size:12px; color:var(--sub); margin-top:18px; }}
</style>
</head>
<body>
<header>
  <div class="kicker">다락(多樂) 운세감정 · R&amp;D 시험성적서</div>
  <h1>v57 beta — 『적천수천미』 소거법(消去法) 용신 벤치마킹</h1>
  <p>2026-12-07 · 배포 <strong>esc8280-hash.github.io/darak-saju/unse/v57/</strong></p>
</header>
<main>

<section class="ok">
  <h2>0. 결론부터</h2>
  <p><strong>소거법 엔진을 제2계층(DL2)에 넣었습니다.</strong> 일간 세기를 정하고 → 쓸 수 없는 기운을 지우고 → 남은 후보를 투출·통근·조후·병약·통관으로 채점해, <strong>무엇을 왜 지웠는지 화면에 그대로</strong> 보여 줍니다. A(격국)·B(소거법)·C(조후)·D(조건부 종합)를 나란히 두고, 앱의 중심 용신은 D로 통일했습니다.</p>
  <table>
    <tr><th>봉인 150기 용신 일치</th><td>{b150_56['yongsin']['match']}/{b150_56['yongsin']['tested']} ({rate(b150_56['yongsin']['rate'])}) → <strong>{b150_57['yongsin']['match']}/{b150_57['yongsin']['tested']} ({rate(b150_57['yongsin']['rate'])})</strong></td></tr>
    <tr><th>새 봉인 119기 용신 일치</th><td>v56 {bnew_56['yongsin']['match']}/{bnew_56['yongsin']['tested']} ({rate(bnew_56['yongsin']['rate'])}) → v57 <strong>{bnew_57['yongsin']['match']}/{bnew_57['yongsin']['tested']} ({rate(bnew_57['yongsin']['rate'])})</strong></td></tr>
    <tr><th>나머지 영역</th><td>신강약·통근·격국·특수격·합화는 <strong>두 판이 완전히 같음</strong>(회귀 없음)</td></tr>
    <tr><th>70,000건 회귀</th><td>정상 {t7['cls']['ok']:,} · 잘못된 차단 <strong>{t7['cls']['wrongBlock']}</strong> · 엔진 {t7['cls']['engineError']} · 화면 {t7['cls']['uiError']} · 계층 {t7['cls']['layerError']}</td></tr>
    <tr><th>화면 200명</th><td>UI 오류 <strong>{t8['uiError']}</strong> · 3계층 패널 {t8['layerPanelFilled']}/200</td></tr>
    <tr><th>솔직한 한계</th><td>용신 일치율은 여전히 <strong>13~25%</strong>입니다. 특수격은 새 표본에서 <strong>0/17</strong>(화기격 미구현). 아래 Ⅴ장에 그대로 적었습니다.</td></tr>
  </table>
</section>

<section>
  <h2>Ⅰ. 이번 판의 본체 — 소거법 용신 엔진</h2>
  <p>《적천수천미》의 판단 순서를 그대로 옮겼습니다. 특정 명조를 위한 예외 <code>if</code>는 없고, 역할 관계표와 세력 비율만 씁니다.</p>
  <div class="card">
    <div class="head">① 일간 세기 확정</div>
    <p class="muted">신약·중화·신강·극신강 + 전왕·종격. 100점 세력과 ‘거스를 기운이 있는가’로 가릅니다.</p>
  </div>
  <div class="card">
    <div class="head">② 쓸 수 없는 기운을 순서대로 소거</div>
    <ul>
      <li><strong>신약</strong> — 나를 극하는 <strong>관살</strong>, 힘을 빼앗는 <strong>재성</strong>, 설기하는 <strong>식상</strong>을 차례로 지움. 단 관살이 강하고 인성이 쓸 만하면 <strong>관인상생(官印相生)</strong>으로 남김.</li>
      <li><strong>신강</strong> — 나를 더 돕는 <strong>인성·비겁</strong>을 지움. 단 관살이 강하면 인성의 <strong>화살(化殺)</strong>을 남김.</li>
      <li><strong>전왕·종격</strong> — 기세를 거스르는 기운과 그를 돕는 통로를 지우고 <strong>순세(順勢)</strong>.</li>
      <li><strong>중화</strong> — 한 오행이 32% 이상으로 치우치면 그 기운을 <strong>병(病)</strong>으로 보고 지움.</li>
    </ul>
  </div>
  <div class="card">
    <div class="head">③ 남은 후보 채점</div>
    <p class="muted">천간 투출 · 지지 통근 · 계절 조후(시급/보통) · 병약(病藥) · 통관(通關) · 득령 · 합화 · 억부 적합. 점수와 사유를 후보마다 함께 남깁니다.</p>
  </div>
  <div class="card">
    <div class="head">④ D 조건부 종합</div>
    <p class="muted">소거법 1위(B)를 채택하되, <strong>판정이 근소할 때만</strong> 조건을 얹습니다 — 한난이 시급하면 조후(C), 격국이 파격이면 상신. 전왕·종격은 조후로 뒤집지 않습니다(순세가 원칙).</p>
  </div>

  <h3>실제 출력 예 — 《자평진전》 JP084와 같은 명조 (庚申 庚辰 戊辰 戊午)</h3>
  <p class="legend">공개 고전 명조입니다. 개인 정보가 아닙니다.</p>
  <div class="card">
    <div><strong>세기</strong> 55점 → 신강 · 식신격</div>
    <div style="margin-top:6px">
      <span class="chip drop">지움 · 火</span><span class="chip drop">지움 · 土</span>
      <span class="chip keep">남김 · 木</span><span class="chip keep">남김 · 水</span><span class="chip keep">남김 · 金</span>
    </div>
    <table style="margin-top:8px">
      <tr><th>왜 지웠나</th><td>이미 강한 일간을 더 돕는 인성(火)·비겁(土)은 넘침을 키워 소거</td></tr>
      <tr><th>후보 1위</th><td>木 25.7점 — 병(病)인 土를 눌러 주는 약(藥), 억부 적합</td></tr>
      <tr><th>2위·3위</th><td>水 23.9점(통근·조후) · 金 20.2점(투출 2자, 다만 병을 더 키움 −6)</td></tr>
      <tr><th>A / B / C / D</th><td>水(격국 상신) / <strong>木(소거법)</strong> / 水(조후) / <strong>木(종합)</strong></td></tr>
    </table>
  </div>
</section>

<section>
  <h2>Ⅱ. 내 사주와 닮은 고전 명조</h2>
  <p>공개 고전 명조 <strong>{t14['total']}기</strong>(《자평진전》 91기 + 《적천수천미》 150기)를 DB로 넣고, 일주·월령·격국·오행 분포를 견주어 가장 닮은 3기를 원문 근거와 함께 보여 줍니다.</p>
  <table>
    <tr><th>DB 무결성</th><td>{t14['total']}기 · 중복 {t14['total']-t14['unique']} · 간지 형식 오류 {t14['badPillars']} · 출처 없는 항목 {t14['noSource']}</td></tr>
    <tr><th>개인정보 점검</th><td>전화·이메일·주민번호 패턴 <strong>{t14['privateHits']}건</strong> (공개 원전 명조만 수록)</td></tr>
    <tr><th>예시(庚申 庚辰 戊辰 戊午)</th><td>{' → '.join(m['id'] + '(' + str(m['score']) + '점)' for m in t14['samples'][0]['matches'])}</td></tr>
  </table>
</section>

<section>
  <h2>Ⅲ. 성적 — v56과 v57</h2>
  <h3>가. 봉인 150기 (v56이 봉인한 《적천수천미》 표본)</h3>
  <table>
    <thead><tr><th>영역</th><th>v56</th><th>v57</th></tr></thead>
    <tbody>{blind_rows(b150_56, b150_57)}</tbody>
  </table>
  <h3>나. 새 봉인 119기 (v57에서 처음 공개·평가)</h3>
  <table>
    <thead><tr><th>영역</th><th>v56</th><th>v57</th></tr></thead>
    <tbody>{blind_rows(bnew_56, bnew_57)}</tbody>
  </table>
  <p class="legend">새 표본은 《적천수천미》 원문에서 v56의 150기와 겹치지 않는 119기를 골라, <strong>원문을 읽어 라벨을 확정하고 엔진 개발 전에 SHA-256으로 봉인</strong>했습니다(파일 <code>blind-ditianshui-new-119.json</code>, 해시 <code>1957d3ab…93558b</code>). 자동 추출 라벨의 잡음을 줄이려고 사람이 원문을 읽어 고쳤고, 그 근거 문장을 <code>basis</code>에 남겼습니다.</p>
  <h3>다. 같은 4,320일의 점수 변화</h3>
  <table>
    <tr><th>비교 일수</th><td>{c['days']:,}일 (120명 × 36일)</td></tr>
    <tr><th>점수가 달라진 날</th><td>{c['scoreChanged']:,}일 ({c['scoreChangedPct']}%)</td></tr>
    <tr><th>길일·주의일 판정이 바뀐 날</th><td>{c['statusChanged']:,}일 ({c['statusChangedPct']}%)</td></tr>
    <tr><th>평균 점수 차</th><td>{c['meanDelta']}점 (최소 {c['minDelta']} · 최대 {c['maxDelta']})</td></tr>
  </table>
  <p class="legend">중심 용신이 D로 바뀌었으므로 일진 점수가 크게 달라지는 것이 당연합니다. <strong>이 변화가 더 맞는지는 아직 검증되지 않았습니다.</strong> v57은 시험판이고, 운영판 v49는 그대로입니다.</p>
</section>

<section>
  <h2>Ⅳ. 회귀·구조 시험</h2>
  <table>
    <tr><th>t1 오행 4방향</th><td>{t1['elem']['total']}/{t1['elem']['total']} · 방향 회귀 {t1['elem']['roundTripPass']}/5</td></tr>
    <tr><th>t2 계층 결선</th><td>L1·L2 부착 · 렌더 중 엔진 {t2['callsDuringRender']}회 · 구형 {t2['legacyCallsDuringRender']}회 · <strong>L2 재계산 {t2['l2RecalcDuringRender']}회</strong> · 결정성 {t2['deterministic']}</td></tr>
    <tr><th>t3 고전 91기</th><td>91/91 판정 · 격국 {t3['ok']}/{t3['total']} = {t3rate}% (정격 계열 {t3jeong})</td></tr>
    <tr><th>t4 4대 모델 독립</th><td>320일 · 일치 {t4['agree']['일치']} · 부분 {t4['agree']['부분 불일치']} · 불일치 {t4['agree']['불일치']} · 결합식에 D항 없음</td></tr>
    <tr><th>t5 기록</th><td>혼동행렬 {t5pass}/13 항목 통과 · 정확도 {t5['cm']['accuracy']}% (N={t5['cm']['N']})</td></tr>
    <tr><th>t6 민감도</th><td>신호 ±10% 판정 전환 {t6['signal']['x0.9']['pct']}~{t6['signal']['x1.1']['pct']}% · 경계일 {t6['boundaryPct']}%</td></tr>
    <tr><th>t7 70,000건</th><td>정상 {t7['cls']['ok']:,} · 의도 차단 {t7['cls']['intendedBlock']} · <strong>잘못된 차단 {t7['cls']['wrongBlock']}</strong> · 만세력 {t7['cls']['calendarError']} · 엔진 {t7['cls']['engineError']} · 화면 {t7['cls']['uiError']} · 계층 {t7['cls']['layerError']} ({round(t7['sec'],1)}초)</td></tr>
    <tr><th>t8 화면</th><td>200명 렌더 · UI 오류 {t8['uiError']} · 3계층 패널 {t8['layerPanelFilled']}/200</td></tr>
    <tr><th>t9 계층 분리</th><td>달력 함수 차단 후 DL2 {t9['l2EvaluationsWithoutCalendar']}회 전부 판정 · 달력 호출 {t9['calendarCalls']} · L3 원국 재계산 {t9['layer3RecomputesNatal']} · 통과 {t9['pass']}</td></tr>
    <tr><th>t10 결합 모델</th><td>28조합 실험 · 사전 기준 충족 조합 없음 · 최소 안정 E안 ±{t10['adopted']['cap']}점 (판정 전환 {t10['best']['changedPct']}%)</td></tr>
    <tr><th>t12 미래 예측</th><td>버튼 클릭 · {t12['days']}일 저장 · 오류 {len(t12['errors'])}</td></tr>
    <tr><th>t13 소거법 구조</th><td>무작위 {t13['n']:,}명 판정 · 구조 위반 <strong>{t13['issueCount']}</strong> · 결정성 {t13['deterministic']} · 모드 분포 {mode_txt}</td></tr>
    <tr><th>t14 고전 DB</th><td>{t14['total']}기 · 형식 오류 {t14['badPillars']} · 개인정보 {t14['privateHits']} · 결정성 {t14['deterministic']}</td></tr>
  </table>
</section>

<section class="warn">
  <h2>Ⅴ. 한계 — 좋아진 것과 여전히 못 맞힌 것</h2>
  <ul>
    <li><strong>용신 일치율이 여전히 낮습니다.</strong> 150기 {rate(b150_57['yongsin']['rate'])}, 새 119기 {rate(bnew_57['yongsin']['rate'])}. 원전은 격국 상신보다 병약·통관·조후를 먼저 보는 경우가 많고, 라벨도 원문 문장에서 뽑은 것이라 잡음이 있습니다.</li>
    <li><strong>특수격 0/17.</strong> 새 표본의 특수격 라벨 17건 중 맞힌 것이 없습니다. 대부분 <strong>화기격(化氣格)</strong>인데 이 엔진에는 화기격 판정이 없습니다. 다음 판 과제입니다.</li>
    <li><strong>신강약 44~55%.</strong> 세력 100점 경계(45·55점)에서 원전의 ‘설기·극’ 판단과 갈립니다. 예: 庚申 庚辰 戊辰 戊午는 원문이 ‘日主過泄, 中和’로 보는데 앱은 55점 신강으로 봅니다.</li>
    <li><strong>일진 점수의 큰 변동.</strong> 중심 용신이 바뀌어 4,320일 중 {c['scoreChangedPct']}%의 점수와 {c['statusChangedPct']}%의 판정이 달라졌습니다. 더 맞는지는 별도 검증이 필요합니다.</li>
    <li><strong>실제 사건 적중률은 검증하지 않았습니다.</strong> 이 성적서의 숫자는 격국·용신 분류 일치율이지 미래 사건 적중률이 아닙니다.</li>
  </ul>
</section>

<section>
  <h2>Ⅵ. 보존 — 운영판·이전 판 무변경</h2>
  <p>운영판 <code>/unse/</code>(v49)과 시험판 v50~v56의 파일은 <strong>한 바이트도 고치지 않았습니다.</strong> 작업 전·후 SHA-256을 모두 기록해 두었고, <code>protected-hashes-before.json</code>·<code>protected-hashes-after.json</code>이 같습니다.</p>
  <table>
    <tr><th>v49 운영판</th><td><code>6fc16582e08235b9…</code></td></tr>
    <tr><th>v56 직전 판</th><td><code>7a2c7bcb46dee442…</code> (백업: <code>downloads/다락운세감정-2026-12-07-v56_백업.html</code>, 같은 해시)</td></tr>
    <tr><th>v57 이번 판</th><td>새 경로 <code>/unse/v57/</code>에만 기록</td></tr>
  </table>
</section>

<section>
  <h2>Ⅶ. 다시 실행하기</h2>
  <p>같은 폴더의 <code>README.md</code>에 명령이 있습니다. 요약하면:</p>
  <ul>
    <li><code>python run_tests.py all</code> — 전체 자동 시험(70,000건 포함)</li>
    <li><code>python blind_compare.py</code> — v56·v57에 같은 표본을 넣어 영역별 일치율</li>
    <li><code>python compare.py</code> — 같은 4,320일 점수 대조</li>
  </ul>
  <p class="legend">시험은 <code>file://</code>로 페이지를 열어 내부 함수를 직접 부릅니다. 데이터·결과 JSON은 모두 <code>results/</code>에 있습니다.</p>
</section>

<p class="foot">다락(多樂) 운세감정 v57 beta · 2026-12-07 · 제작 · 다락 조을상<br/>이 성적서는 실제로 실행한 시험만 적었습니다.</p>
</main>
</body>
</html>
"""
(HERE / 'index.html').write_text(HTML, encoding='utf-8')
print('written', len(HTML))
