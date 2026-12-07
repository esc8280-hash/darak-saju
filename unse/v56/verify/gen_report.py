import json, pathlib, hashlib

HERE = pathlib.Path(__file__).resolve().parent
R = lambda f: json.loads((HERE / 'results' / f).read_text(encoding='utf-8'))
t1, t2, t3, t4, t5, t6, t7, t8 = (R(f) for f in ['t1.json','t2.json','t3.json','t4.json','t5.json','t6.json','t7.json','t8.json'])
t9, t10, t11, t12, cmp = (R(f) for f in ['t9.json','t10.json','t11.json','t12.json','compare-v55-v56.json'])
sens = R('sensitivity.json')
SPECIAL = ['雜格','倒沖格','朝陽格','合祿格','井欄格','遙合格','刑合格']
sp_n = sum(t3['byCat'].get(k, {}).get('n', 0) for k in SPECIAL)
sp_ok = sum(t3['byCat'].get(k, {}).get('ok', 0) for k in SPECIAL)
ns_n, ns_ok = t3['evaluated'] - sp_n, t3['ok'] - sp_ok
ns_rate = round(ns_ok / ns_n * 1000) / 10
blind_rows = ''.join(
    f'<div class="bcard"><b>{name}</b><span>{'-' if t11["summary"][key]["rate"] is None else str(t11["summary"][key]["rate"])+"%"}</span>'
    f'<small>시험 {t11["summary"][key]["tested"]} · 일치 {t11["summary"][key]["match"]} · 불일치 {t11["summary"][key]["miss"]} · 유보 {t11["summary"][key]["reserved"]}</small></div>'
    for key, name in [('gyeokguk','① 격국'),('strength','② 신강·신약'),('tonggeun','③ 통근·투간'),('yongsin','④ 용신'),('huigi','⑤ 희신·기신'),('sangsin','⑥ 상신·구응'),('johu','⑦ 조후'),('special','⑧ 특수격'),('haphwa','⑨ 합화 성불성'),('daeun','⑩ 대운·세운'),('ilun','⑪ 월운·일운')])

model_rows = ''
for r in t10['rows'][:14]:
    model_rows += f"<tr><td>{r['model']}</td><td>±{r['cap']}</td><td>{r['changedPct']}%</td><td>{r['boundaryPct']}%</td><td>{r['maxAbsDelta']}</td><td>{'통과' if r['pass'] else '미달'}</td></tr>"

cat_rows = ''
for r in t3['byCat'].items():
    cat_rows += f"<tr><td>{r[0]}</td><td>{r[1]['n']}</td><td>{r[1]['ok']}</td><td>{round(r[1]['ok']/r[1]['n']*1000)/10}%</td></tr>"

html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>다락(多樂) 운세감정 v56 beta — 시험 성적서</title>
<style>
  :root {{ --ink:#1c1917; --brown:#7c2d12; --red:#b71c1c; --green:#14532d; --navy:#1e3a5f; --paper:#fffdf9; --line:#d9cdb8; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:#f3ece0; color:var(--ink); font-family:"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif; font-size:18px; line-height:1.78; -webkit-text-size-adjust:100%; }}
  .wrap {{ max-width:980px; margin:0 auto; padding:14px 12px 64px; }}
  header {{ background:linear-gradient(180deg,#102a2e,#164e46); color:#fdf6e3; border-radius:22px; padding:20px 16px; margin-bottom:14px; box-shadow:0 4px 14px rgba(0,0,0,.15); }}
  header h1 {{ margin:0 0 6px; font-size:24px; line-height:1.4; letter-spacing:-.5px; }}
  header p {{ margin:4px 0; font-size:15px; color:#e7dcc0; }}
  .seal {{ display:inline-block; background:#0f3b3a; border:2px solid #c9a227; color:#f5d67b; border-radius:10px; padding:2px 10px; font-weight:900; letter-spacing:2px; margin-right:8px; }}
  section {{ background:var(--paper); border:1px solid var(--line); border-radius:18px; padding:15px 13px; margin:12px 0; box-shadow:0 1px 3px rgba(0,0,0,.05); }}
  h2 {{ font-size:20px; color:var(--red); margin:2px 0 10px; }}
  h3 {{ font-size:17.5px; color:var(--brown); margin:16px 0 6px; }}
  p, li {{ font-size:16.5px; }}
  .cards {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:9px; margin:10px 0; }}
  .card {{ background:#fbf4e4; border:1px solid #e4cfa2; border-radius:14px; padding:9px 11px; }}
  .card b {{ display:block; font-size:13.5px; color:#57534e; }}
  .card span {{ font-size:21px; font-weight:900; color:var(--brown); }}
  .card small {{ display:block; font-size:12.5px; color:#57534e; line-height:1.5; }}
  .scroll {{ overflow-x:auto; -webkit-overflow-scrolling:touch; }}
  table {{ width:100%; border-collapse:collapse; font-size:15px; margin:8px 0; min-width:520px; }}
  th, td {{ border:1px solid #e0d5c2; padding:7px 8px; text-align:left; vertical-align:top; }}
  th {{ background:#f4ead6; font-size:14.5px; white-space:nowrap; }}
  .ok {{ color:#166534; font-weight:900; }}
  .no {{ color:#991b1b; font-weight:900; }}
  .warn {{ background:#fff7e0; border-left:6px solid #d97706; padding:10px 12px; border-radius:10px; font-size:16px; }}
  .danger {{ background:#fef2f2; border-left:6px solid #b91c1c; padding:10px 12px; border-radius:10px; font-size:16px; }}
  .info {{ background:#eff6ff; border-left:6px solid #1d4ed8; padding:10px 12px; border-radius:10px; font-size:16px; }}
  code {{ background:#f1ebe0; padding:1px 5px; border-radius:6px; font-size:14.5px; word-break:break-all; }}
  .foot {{ text-align:center; color:#57534e; font-size:13.5px; margin-top:18px; }}
  .big {{ font-size:19px; font-weight:900; color:var(--red); }}
  .toc a {{ color:var(--navy); font-weight:800; text-decoration:none; }}
  .toc li {{ margin:3px 0; }}
  .bgrid {{ display:grid; grid-template-columns:1fr 1fr; gap:8px; margin:10px 0; }}
  .bcard {{ background:#fbf4e4; border:1px solid #e4cfa2; border-radius:12px; padding:8px 10px; }}
  .bcard b {{ display:block; font-size:14px; color:#57534e; }}
  .bcard span {{ font-size:20px; font-weight:900; color:var(--brown); }}
  .bcard small {{ display:block; font-size:12px; color:#57534e; line-height:1.5; }}
</style>
</head>
<body>
<div class="wrap">
<header>
  <h1><span class="seal">多樂</span>다락 운세감정 v56 beta — 시험 성적서</h1>
  <p>2026년 12월 7일 · 제7차 감사 12개 항목 · 시험판 <strong>https://esc8280-hash.github.io/darak-saju/unse/v56/</strong></p>
  <p>이 문서는 <strong>실제로 실행한 시험만</strong> 적었습니다. 하지 못한 것·입증되지 않은 것은 '미검증'으로 적었습니다.</p>
</header>

<section class="toc">
  <h2>차례</h2>
  <ol>
    <li><a href="#s0">한눈에 보기</a></li>
    <li><a href="#s1">3계층 엔진 — 이번 판의 본체</a></li>
    <li><a href="#s2">제7차 감사 12개 항목 대응표</a></li>
    <li><a href="#s3">v55 → v56 함수 변경 로그</a></li>
    <li><a href="#s4">시험 결과 t1~t12</a></li>
    <li><a href="#s5">결합 모델 A~G 실험</a></li>
    <li><a href="#s6">11개 영역 성적 · 신규 봉인 블라인드 150기</a></li>
    <li><a href="#s7">국내 9개 사이트 비교</a></li>
    <li><a href="#s8">개인정보 전수 점검</a></li>
    <li><a href="#s9">v49~v55 SHA-256 무변경 증빙</a></li>
    <li><a href="#s10">한계 · 미검증</a></li>
    <li><a href="#s11">다시 실행하는 방법</a></li>
  </ol>
</section>

<section id="s0">
  <h2>한눈에 보기</h2>
  <div class="cards">
    <div class="card"><b>고전 91기 판정</b><span>91/91</span><small>v55는 날짜 역산 실패로 73기만 평가</small></div>
    <div class="card"><b>격국 일치(정격 계열)</b><span>{ns_rate}%</span><small>{ns_ok}/{ns_n} · 특수격 포함 전체 {t3['rate']}%</small></div>
    <div class="card"><b>70,000건 회귀</b><span>0 오류</span><small>계층 오류 0 포함</small></div>
    <div class="card"><b>달력 함수 차단 시험</b><span>205/205</span><small>제2계층이 달력 없이 판정</small></div>
    <div class="card"><b>봉인 블라인드</b><span>150기</span><small>격국 5/10 · 용신 1/15 — 낮음</small></div>
    <div class="card"><b>실제 사건 적중률</b><span>미검증</span><small>독립 미래 사건 자료 없음</small></div>
  </div>
  <div class="info"><b>이번 판의 핵심:</b> 여덟 글자만 받아 원국을 판정하는 <b>제2계층(DL2)</b>을 새로 세우고, Path B의 날짜 역산·문자열 '파격' 검사·명조별 예외를 없앴습니다. 다만 <b>실제 사건을 더 잘 맞히는지는 입증되지 않았습니다.</b></div>
</section>

<section id="s1">
  <h2>3계층 엔진 — 이번 판의 본체</h2>
  <div class="scroll"><table>
    <tr><th>계층</th><th>입력</th><th>하는 일</th><th>금지</th></tr>
    <tr><td><b>DL1 만세력</b></td><td>생년월일시·경도·진태양시·서머타임·야자시</td><td>간지 8글자·절입·대운 배열 산출 후 <b>봉인</b></td><td>없음(원래 달력 계산층)</td></tr>
    <tr><td><b>DL2 순수 원국</b></td><td><b>간지 8글자 + 성별</b></td><td>월령·통근·투간·격국·용신·성패·구응·상신·희기신·특수격·합화</td><td>달력 함수·생년월일 참조 금지</td></tr>
    <tr><td><b>DL3 시공간</b></td><td>DL2 결과 + 날짜</td><td>대운·세운·월운·일운 점수</td><td>원국 재판정 금지</td></tr>
  </table></div>
  <p><b>증명(t9):</b> <code>getMonthPillarForDate</code>·<code>getDayPillar</code>·<code>getSolarTermInfo</code>·<code>lunarToSolarDate</code> 등 7개 달력 함수를 예외로 막아 두고 DL2를 205회 돌렸습니다 — 호출 0회, 판정 205회. 제3계층이 원국을 다시 계산한 횟수도 0회였습니다.</p>
  <h3>없앤 우회 3종</h3>
  <ul>
    <li><b>날짜 역산</b> <code>v55PillarDate()</code> 삭제. Path B는 날짜를 만들지 않고 DL2가 직접 판정합니다.</li>
    <li><b>문자열 파격 검사</b> <code>indexOf('파격') &lt; 0</code> 삭제. v55에서는 격국명에 '파격'이 들어간 적이 없어 <b>항상 성립</b>을 돌려주는 죽은 코드였습니다. 이제 <code>L2.gyeok.status/factors/rescue</code>만 봅니다.</li>
    <li><b>명조별 예외 if</b> 없음 — 판정은 규칙표와 세력 비율로만 합니다.</li>
  </ul>
  <h3>고전 91기 복원 — 5분류</h3>
  <ul>
    <li>유효 원국: <b>{t3['lawOk']}기</b> (오호둔·오서둔 통과) — 날짜 없이 전부 DL2로 판정</li>
    <li>간지 불성립(오호둔·오서둔 위반): <b>{t3['lawBad']}기</b> — 한 규칙만 어긋나 <b>원전 전사 오류 의심</b>으로 분류(예: 戊戌 乙卯 丙午 乙亥 → 오서둔 기대 己亥)</li>
    <li>범위 외·역법 차이·정보 부족: <b>0기</b> (이번 표본에는 해당 없음)</li>
    <li>v55에서 날짜를 찾지 못해 평가하지 못한 <b>18기</b>가 모두 판정 대상에 들어왔습니다.</li>
  </ul>
</section>

<section id="s2">
  <h2>제7차 감사 12개 항목 대응표</h2>
  <p>지시문의 12개 지적을 7개 묶음으로 정리해 대응했습니다(①3계층 ②학파 ③구조판정 ④결합모델 ⑤예측·혼동행렬 ⑥시간순·민감도 ⑦11영역·블라인드).</p>
  <div class="scroll"><table>
    <tr><th>#</th><th>지적</th><th>v56에서 한 일</th><th>증거</th></tr>
    <tr><td>1</td><td>3계층 완전 분리</td><td>DL1 봉인 → DL2(8글자만) → DL3(날짜 결합). Path B 역산 제거, 고전 18기 복원</td><td>t3, t9</td></tr>
    <tr><td>2</td><td>학파별 판단 체계 분리</td><td>자평진전(격국·상신·성패)·적천수(억부·통근)·궁통보감(조후)·삼명통회(특수격)를 따로 계산하고 '원리 일치/부분 일치/원리 충돌'로 구분해 화면에 표시</td><td>3계층 패널, t11</td></tr>
    <tr><td>3</td><td>구조적 성패·구응·상신 판별기</td><td>후보→성립→파격 요인→구응→상신 유효성→최종 판정을 객체로. 문자열 검색 폐기</td><td>t1, t2, 화면</td></tr>
    <tr><td>4</td><td>4대 모델 결합 A~G·중복 가산 방지</td><td>7모델×한도 5종=35조합 실험. D는 별도 가점 없음(D 미사용 확인). 최종 E안 ±4점 채택</td><td>t4, t10</td></tr>
    <tr><td>5</td><td>미래 날짜 예측 DOM 회귀·긍정·부정 분리</td><td>오늘·내일·7일·이번 달·특정일 버튼 신설, 실제 클릭 시험. 혼동행렬을 A긍정/B부정/C무사건/D동시발생으로 분리</td><td>t12, t5</td></tr>
    <tr><td>6</td><td>시간순 재검증·가중치 민감도 분리</td><td>민감도 신호/전체 분리 측정(v55·v56 동일 조건). 시간순 검증은 입력 비공개로 미실행</td><td>t6, sensitivity.json</td></tr>
    <tr><td>7</td><td>11개 세부 영역 성적·신규 고전 100기+</td><td>11개 영역 표 + 《적천수천미》 150기 봉인 1회 평가(중복 0)</td><td>t11</td></tr>
  </table></div>
  <p class="warn">7개 항목 모두 코드·시험은 넣었지만, <b>7번의 성적은 좋지 않습니다</b>(용신 1/15, 특수격 1/18). 숨기지 않고 아래 Ⅵ장에 그대로 적었습니다.</p>
</section>

<section id="s3">
  <h2>v55 → v56 함수 변경 로그</h2>
  <div class="scroll"><table>
    <tr><th>함수·데이터</th><th>변경</th><th>이유</th></tr>
    <tr><td><code>DL1</code> (신규)</td><td>seal·fromChars·pillarLawCheck(오호둔·오서둔)</td><td>제1계층 출력 봉인</td></tr>
    <tr><td><code>DL2</code> (신규)</td><td>analyze: 세력·통근·투간·격국·성패·구응·상신·희기신·특수격·종격·합화·학파 결론·11영역</td><td>날짜 없는 순수 원국 엔진</td></tr>
    <tr><td><code>DL3</code> (신규)</td><td>day/seun/daeun 래퍼</td><td>계층 경계 명시</td></tr>
    <tr><td><code>v55PillarDate</code></td><td><b>삭제</b></td><td>날짜 역산 우회 제거</td></tr>
    <tr><td><code>runPathBAnalysis</code></td><td>DL1→DL2 직접 판정, 날짜·대운 미계산</td><td>Path B 정공법화</td></tr>
    <tr><td><code>runSajuDiagnosis</code></td><td><code>fromPillars</code> 경로 제거, L1/L2/gyeokStatus/layerLaw 부착</td><td>Path B가 본류를 오염시키지 않게</td></tr>
    <tr><td><code>modelATree</code></td><td>격국 성립을 구조 객체로, 원국 파격의 상시 −2 제거</td><td>죽은 코드 제거·상시 편향 제거</td></tr>
    <tr><td><code>v56BlendScore</code>·<code>V56_ADOPTED</code>·<code>V56_TUNE</code> (신규)</td><td>A~G 결합, 한도, 시험용 손잡이</td><td>모델 실험·중복 가산 방지</td></tr>
    <tr><td><code>recConfusionABCD</code> (신규)</td><td>긍정·부정·무사건·동시발생 분리 행렬 + Wilson 구간</td><td>주의일이 부정 사건을 맞혔는지 채점</td></tr>
    <tr><td><code>recSavePredictionFor</code>·<code>recSaveFuturePredictions</code> (신규)</td><td>내일·7일·이번 달·특정일 저장, 최초 예측 불변</td><td>미래 사전 예측</td></tr>
    <tr><td><code>renderLayerPanel</code>·<code>renderLayer2ReportHTML</code> (신규)</td><td>3계층 흐름·격국 사슬·학파 결론·11영역 패널</td><td>판정 근거를 화면에서 확인</td></tr>
    <tr><td><code>SIP_HANJA</code> (신규)</td><td>격국 한자 표기 교정(정관格 → 正官格)</td><td>표기 오류</td></tr>
    <tr><td><code>APP_BUILD_VERSION</code></td><td>v56 beta (2026-12-07)</td><td>판 식별</td></tr>
  </table></div>
  <p><b>바뀌지 않은 것</b>: 공식 명칭 <b>다락(多樂) 운세감정</b>, 청옥 팔괘 <b>多樂</b> 옥새, 황금 <b>乙相</b> 월계수 엠블럼, 입장코드(4653/2465), 시니어 큰 글씨·접이식 옵션, 기본 점수 기준(🔵 60+ / 🔴 40− / 41~59 + ⚠️ 경계일), 의료·투자 면책.</p>
</section>

<section id="s4">
  <h2>시험 결과 t1~t12</h2>
  <div class="scroll"><table>
    <tr><th>시험</th><th>결과</th></tr>
    <tr><td>t1 오행 4방향</td><td>20/20 · 방향 회귀 {t1['direction']['pass']}/{t1['direction']['total']}</td></tr>
    <tr><td>t2 단일 엔진·계층</td><td>L1·L2 부착, 화면 렌더 중 엔진 {t2['callsDuringRender']}회, 구형 {t2['legacyCallsDuringRender']}회, L2 재계산 {t2['l2RecalcDuringRender']}회, 결정성 {t2['deterministic']}, 결합 {t2['blendModel']}안 ±{t2['blendCap']}</td></tr>
    <tr><td>t3 고전 91기</td><td>91/91 판정 · 격국 {t3['ok']}/91 = {t3['rate']}% · 정격 계열 {ns_ok}/{ns_n} = {ns_rate}% · 오호둔 거부 {t3['lawRejectCase']}</td></tr>
    <tr><td>t4 모델 독립</td><td>320일 용신 동일 {t4['sameYongPct']}% · 일치 {t4['agree'].get('일치',0)} / 부분 {t4['agree'].get('부분 불일치',0)} / 불일치 {t4['agree'].get('불일치',0)} · D 미사용 {str(t4['blendUsesD']).lower()}</td></tr>
    <tr><td>t5 기록 행렬</td><td>비순환·엄격 사전·중복 차단 + A/B/C/D 분리 {sum(1 for v in t5['checks'].values() if v)}/{len(t5['checks'])} 통과 (긍정 50% · 부정 100% · 무사건 오탐 50% — 설계값)</td></tr>
    <tr><td>t6 민감도</td><td>신호 ±10% {t6['signal']['x0.9']['pct']}~{t6['signal']['x1.1']['pct']}% · ±30% {t6['signal']['x1.3']['pct']}% · 전체 ±10% {t6['all']['x0.9']['pct']}~{t6['all']['x1.1']['pct']}% · 경계일 {t6['boundaryPct']}%</td></tr>
    <tr><td>t7 70,000건</td><td>정상 {t7['cls']['ok']:,} · 의도 차단 {t7['cls']['intendedBlock']} · 잘못된 차단 {t7['cls']['wrongBlock']} · 만세력 {t7['cls']['calendarError']} · 엔진 {t7['cls']['engineError']} · 계층 {t7['cls']['layerError']} ({t7['sec']}초)</td></tr>
    <tr><td>t8 화면</td><td>{t8['render']}명 렌더 · UI 오류 {t8['uiError']} · 3계층 패널 {t8['layerPanelFilled']}/{t8['render']}</td></tr>
    <tr><td>t9 계층 분리</td><td>달력 함수 {len(t9['frozenCalendar'])}개 차단 · 호출 {t9['calendarCalls']}회 · DL2 {t9['l2EvaluationsWithoutCalendar']}회 판정 · L3 원국 재계산 {t9['layer3RecomputesNatal']}회 → <b class="ok">{'통과' if t9['pass'] else '실패'}</b></td></tr>
    <tr><td>t10 결합 모델</td><td>35조합 · 최적 {t10['best']['model']}안 ±{t10['best']['cap']} · 판정 전환 {t10['best']['changedPct']}% · 경계일 {t10['best']['boundaryPct']}%</td></tr>
    <tr><td>t11 봉인 블라인드</td><td>150기 · 아래 Ⅵ장</td></tr>
    <tr><td>t12 미래 예측 DOM</td><td>버튼 5종 클릭 · {t12['days']}일 저장 · 최초 예측 불변 {str(t12['firstAllImmutable']).lower()} · 사후 {t12['posthoc']}건 분리</td></tr>
  </table></div>
  <h3>고전 91기 — 분류별</h3>
  <div class="scroll"><table><tr><th>원전 분류</th><th>n</th><th>일치</th><th>일치율</th></tr>{cat_rows}</table></div>
  <p>특수격(합록·정란·요합·형합·조양·도충)은 앱이 격명으로 채택하지 않아 13기 중 1기만 일치합니다. 정격 계열만 보면 {ns_ok}/{ns_n} = <b>{ns_rate}%</b>입니다.</p>
  <h3>v55 ↔ v56 같은 날짜 대조 (4,320일)</h3>
  <p>총합 v55 217,902 → v56 218,096 · 점수 변동 {cmp['compare']['scoreChanged']}일({cmp['compare']['scoreChangedPct']}%) · 판정 변동 {cmp['compare']['statusChanged']}일({cmp['compare']['statusChangedPct']}%) · 평균 차 {cmp['compare']['meanDelta']}점</p>
</section>

<section id="s5">
  <h2>결합 모델 A~G 실험</h2>
  <p>개발 표본 30명×24일=720일에서 7모델×보정한도(0·±2·±4·±6·±8) 35조합을 비교했습니다. <b>사전 기준</b>: ① 판정 전환 2~20% ② 최대 보정이 한도 이내 ③ 경계일 비율 최소.</p>
  <div class="scroll"><table><tr><th>모델</th><th>한도</th><th>판정 전환</th><th>경계일</th><th>최대 보정</th><th>기준</th></tr>{model_rows}</table></div>
  <p class="danger"><b>정직한 결과:</b> 원국 파격의 상시 −2를 없앤 뒤에는 <b>어떤 조합도 판정 전환 2%를 넘지 못했습니다</b>(최대 1.9%). 그래서 '기준 충족' 조합은 없고, 안정성이 가장 좋은 <b>E(충돌 해결형) ±4점</b>을 채택했습니다. 모델층은 판정을 크게 바꾸지 않고 경계에서만 손을 봅니다.</p>
  <p>부수 발견: 억부(B) 모델은 전왕·종격 같은 극단 명식에서만 조건이 서므로, C(억부 중심) 모델은 720일 전부 보정 0이었습니다. '일진의 억부 작용'을 점수에 반영하는 신호가 아직 없다는 뜻입니다 — 다음 판 과제입니다.</p>
</section>

<section id="s6">
  <h2>11개 영역 성적 · 신규 봉인 블라인드 150기</h2>
  <p>표본: 《滴天髓闡微》(任鐵樵 疏) 위키문원 원문의 명조 150기. 개발 표본(자평진전 91기)·v55 봉인 6기와 간지 중복 0. SHA-256 <code>3262a88e…58a3e49</code>. 규칙 확정 후 1회 평가했고, 결과를 보고 규칙을 고치지 않았습니다. (결합 모델 상수 변경 뒤 같은 결과가 재현되는지 재실행해 동일함을 확인 — 재평가가 아니라 재현 확인)</p>
  <div class="bgrid">{blind_rows}</div>
  <p class="warn"><b>낮은 수치를 그대로 적습니다.</b> ① 원문 라벨을 자동 추출했으므로 잡음이 섞입니다(예: '通根'이 일간이 아닌 다른 천간을 가리키는 문장). ② 《적천수》 계열은 用神 기준으로 격·용신을 부르는데 앱은 월령 본기·격국 상신 기준이라 이름과 선택이 다릅니다. ③ 특히 <b>용신 1/15(6.7%)</b>는 앱의 채택 규칙(조후 긴급 → 상신 → 격국용신)이 원전의 병약·통관 우선과 어긋난다는 신호로 읽습니다. ④ 조후·희기신·상신·대운·월운은 원문에서 자동 라벨을 얻지 못해 전부 '유보'입니다.</p>
  <p>라벨 표본 검증: 원문의 '以水為用'·'用火敵寒'·'用金制殺' 같은 문장은 실제 용신 진술로 확인했습니다(15건 중 육안 확인 8건). 즉 불일치는 라벨 잡음만이 아니라 <b>원리 차이</b>를 포함합니다.</p>
</section>

<section id="s7">
  <h2>국내 9개 사이트 비교</h2>
  <p>이번 판에서 실제로 잰 것은 '접속·공개 기능 확인'과 2026-12-06 블라인드 6명 채점(다락 v42)입니다. <b>그 6명은 다락 개발에도 쓰인 표본이라 독립 검증이 아닙니다.</b> v56으로 재측정하지 않았습니다.</p>
  <div class="scroll"><table>
    <tr><th>사이트</th><th>이번에 확인한 것</th><th>정확도 실측</th></tr>
    <tr><td>사주몽서</td><td>접속 200 · 만세력·오행·십신·용신·대운 표시</td><td>블라인드 6명 70.8%</td></tr>
    <tr><td>플러스만세력</td><td>접속 200 · 만세력·신강·용신 표시</td><td>미검증</td></tr>
    <tr><td>포스텔러</td><td>접속 200 · 서머타임·지역 시차 보정 명시</td><td>미검증</td></tr>
    <tr><td>신한라이프 무료운세(브리프)</td><td>접속 200</td><td>블라인드 6명 26.7%</td></tr>
    <tr><td>신한라이프 무인비서(기존)</td><td>접속 200 · 같은 엔진</td><td>위와 동일 엔진</td></tr>
    <tr><td>묵운 사주</td><td>접속 200 · 정확도 안내 페이지</td><td>미검증</td></tr>
    <tr><td>운세연구소</td><td>접속 200 · 방법론 페이지</td><td>미검증</td></tr>
    <tr><td>운세의신</td><td>공개 화면</td><td>블라인드 6명 44.4%</td></tr>
    <tr><td>아시아경제 정통사주</td><td>공개 화면</td><td>블라인드 6명 43.3%</td></tr>
    <tr><td><b>다락 v56</b></td><td>3계층 엔진·고전 91기·봉인 150기</td><td>같은 6명 v42 45.8% · <b>v56 재측정 안 함</b></td></tr>
  </table></div>
  <p class="warn">이 표로 다락이 다른 사이트보다 낫다고 주장하지 않습니다. 표본·측정 시점·명명 기준이 다릅니다.</p>
</section>

<section id="s8">
  <h2>개인정보 전수 점검</h2>
  <p>지시대로 <b>기존 판은 한 바이트도 고치지 않고</b> 발견 사실만 적습니다. 이 저장소는 GitHub Pages로 공개되어 있습니다.</p>
  <div class="scroll"><table>
    <tr><th>파일</th><th>노출 내용</th><th>Git 이력</th></tr>
    <tr><td><code>unse/v54/verify/results/loocv.json</code></td><td>본인 이름 + 생년월일(값은 이 문서에 옮기지 않음), 지인 4명 생년월일, 사건 연도 10건</td><td>커밋 9deeaab</td></tr>
    <tr><td><code>unse/v54/verify/loocv.py</code></td><td>같은 정보 + 질병·사별 등 사건 메모 문구</td><td>9deeaab</td></tr>
    <tr><td><code>unse/v53/verify/REPORT.md</code></td><td>본인 생년월일 3회(이름·사건 없음)</td><td>6183625 등</td></tr>
    <tr><td><code>unse/v55/verify/sensitivity.py</code> · <code>results/sensitivity.json</code></td><td>본인 생년월일(시험 명식 설명)</td><td>v55 커밋</td></tr>
    <tr><td><code>unse/v55/verify/index.html</code></td><td>v54 보고를 인용하며 이름·생년월일·질병명 재수록</td><td>v55 커밋</td></tr>
  </table></div>
  <h3>비식별화 방안 (승인 후 실행)</h3>
  <ol>
    <li>v53·v54·v55의 위 파일에서 이름·생년월일을 합성값으로 치환하고 결과 JSON은 해시·건수만 남긴다.</li>
    <li>이미 공개된 Git 이력은 파일 수정으로 지워지지 않는다. 완전 삭제는 이력 재작성(force push)이 필요하고, 이는 저장소·Pages·다른 기기 복제본에 영향을 준다 — <b>운영자 승인 없이 하지 않는다</b>.</li>
    <li>대안: 해당 판 폴더를 Pages 공개 범위에서 내리거나(저장소는 유지), 저장소를 비공개로 전환. 어느 쪽이든 사용자 결정이 필요하다.</li>
    <li>v56 공개 자료는 실제 개인정보 0건 — 고전 명조·합성 명식·해시 집계만 싣는다(이 문서 포함).</li>
  </ol>
  <div class="danger">이번 작업에서도 v53·v54·v55 파일은 수정하지 않았습니다. 지시 1항(기존 버전 불변)과 4항(승인 전 무단 수정 금지)을 지켰습니다.</div>
</section>

<section id="s9">
  <h2>v49~v55 SHA-256 무변경 증빙</h2>
  <div class="scroll"><table>
    <tr><th>판</th><th>경로</th><th>SHA-256 (작업 전 = 작업 후)</th></tr>
    <tr><td>v49 운영</td><td>/unse/</td><td><code>6fc16582e08235b96031e9e8480a65bdfd1b737afcb901884af49eaaddc21b0a</code></td></tr>
    <tr><td>v50 beta</td><td>/unse/beta/</td><td><code>b4dd9c65bd3d2d527085189fc834dc03b43efd3af101274e85d83ae9edaee737</code></td></tr>
    <tr><td>v51</td><td>/unse/v51/</td><td><code>f78ae2de688e734a7fcdc71216d92b50029329ecc47f4cfb3662bc77257ae3ec</code></td></tr>
    <tr><td>v52</td><td>/unse/v52/</td><td><code>397e2b20e575c6a970c1d966ee94f71dfa6be8016dbeceba241d1a990a8f3b75</code></td></tr>
    <tr><td>v53</td><td>/unse/v53/</td><td><code>013763b0b3a5aa892f20e5085d6997ccb537eb0701a7186711c4b481b8f62487</code></td></tr>
    <tr><td>v54</td><td>/unse/v54/</td><td><code>06e13c6dd3d45902e20fa025a316b446751e1243c5e774d19a0a1c702ef0af86</code></td></tr>
    <tr><td>v55</td><td>/unse/v55/</td><td><code>1706312ab99ef4c99c0f8949d8e559fb77566970dacad12f924eae969b2c3353</code></td></tr>
    <tr><td><b>v56 (이번)</b></td><td>/unse/v56/</td><td><code>7a2c7bcb46dee44227127b051ead1a48a28471d7f97622abd843fbc0d75f863d</code></td></tr>
  </table></div>
  <p>백업: <code>downloads/다락운세감정-2026-12-07-v55_백업.html</code> (916,541바이트, v55와 MD5 <code>6eb6562bd485423dfb5be59b2d7cbccf</code> 동일).</p>
  <p>작업 전·후 값을 같은 명령(<code>sha256sum</code>)으로 두 번 재어 위 표가 동일함을 확인했습니다. v56은 별도 폴더에만 추가했습니다.</p>
</section>

<section id="s10">
  <h2>한계 · 미검증</h2>
  <ol>
    <li><b>실제 사건 적중률은 미검증.</b> 격국 일치율·블라인드 일치율은 사건 적중률이 아니다. 독립적인 미래 사건 자료가 없다.</li>
    <li><b>봉인 블라인드 성적이 낮다</b>(용신 1/15, 특수격 1/18). 라벨 잡음과 원리 차이가 섞여 있고, 원전 用神 기준과 앱 규칙이 다르다.</li>
    <li><b>모델층 효과가 작다</b> — E안 ±4점으로 판정 전환 1.9%. 사전 기준(2~20%) 미달.</li>
    <li><b>억부(B) 일진 신호 부재</b> — 전왕·종격이 아닌 명식에서는 B 모델이 늘 0이다.</li>
    <li>시간순 개인 보정 검증은 실제 사연 입력이 비공개라 <b>미실행</b>(not-run).</li>
    <li>절입표가 분 단위라 ±1초 경계는 ±1분과 같은 판정이다.</li>
    <li>KASI OpenAPI 직접 대조 미실시(서비스 키 없음).</li>
    <li>고전 표본의 판본·쪽수는 확인하지 못했다(위키문원 원문 URL만).</li>
    <li>특수격 중 화기격·합록·정란·요합·형합은 DL2가 격명으로 채택하지 않는다 — 원전과 이름이 다른 이유다.</li>
  </ol>
</section>

<section id="s11">
  <h2>다시 실행하는 방법</h2>
  <pre style="white-space:pre-wrap;background:#f1ebe0;padding:10px;border-radius:10px;font-size:14px;">cd unse/v56/verify
pip install playwright ephem korean_lunar_calendar && python -m playwright install chromium
python run_tests.py all      # t1~t12, 약 110초
python compare.py            # 4,320일 v55·v56 대조
python sensitivity.py        # v55·v56 민감도
DARAK_PRIVATE_EVENTS=/path/events.json python temporal.py   # 시간순 검증(입력 비공개)</pre>
  <p>결과는 <code>results/</code>에 다시 쓰입니다. 시험 코드는 <code>tests_v56.js</code>, 봉인 표본은 <code>blind-ditiansui-150.json</code>입니다.</p>
</section>

<p class="foot">다락(多樂) 운세감정 v56 beta · 2026-12-07 · 제작 표시 乙相 · 이 문서는 시험 결과 기록이며 의료·투자 판단의 근거가 아닙니다.</p>
</div>
</body>
</html>
"""
(HERE / 'index.html').write_text(html, encoding='utf-8')
print('written', len(html))
