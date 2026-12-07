# 다락 운세감정 v55 beta — 검증 자료 (재현용)

이 폴더는 외부 감사자(사람 또는 AI)가 v55의 계산 엔진·수정 사항을 **직접 다시 실행해 확인**할 수 있도록 시험 코드·데이터·결과 JSON을 함께 둔 곳입니다. 웹에서 읽는 성적서는 같은 폴더의 `index.html`입니다.

- 앱: `../index.html` (단일 HTML, 외부 라이브러리는 Tailwind CDN·구글 폰트뿐)
- 배포: https://esc8280-hash.github.io/darak-saju/unse/v55/
- 시험 환경: Python 3.12 + Playwright(Chromium headless) + ephem + korean_lunar_calendar
  ```bash
  pip install playwright ephem korean_lunar_calendar
  python -m playwright install chromium
  ```
  (이 저장소를 만든 환경에서는 Chromium 실행에 `LD_LIBRARY_PATH=/workspace/.local/sysroot/usr/lib/x86_64-linux-gnu`가 필요했습니다.)

## 0. 이 판에서 바뀐 핵심 7가지

| # | 과제 | v55에서 한 일 | 확인 파일 |
|---|---|---|---|
| ① | 오행 생극 방향 전수 교정 | `ELEM_GENERATES`·`ELEM_GENERATED_BY`·`ELEM_CONTROLS`·`ELEM_CONTROLLED_BY` 4상수로 분리. 상신(용신을 생하는 오행)·기신(용신을 극하는 오행)·식상 오행을 바로잡고 20방향 단위 시험 | `tests_v55.js` t1 → `results/t1.json` |
| ② | 단일 감정 엔진 | `evaluateDayFortune()` 하나로 통일. 안에서 신호 엔진 + A·B·C·D 모델을 한 번 계산해 점수에 반영(E안). v53=v54 총합 217,092점 동일 결함을 깨고 218,152점으로 실제 작동 | `tests_v55.js` t2, `compare.py` → `results/compare-v53-v54-v55.json` |
| ③ | 간지 8글자(Path B) | `v55PillarDate()` — 여덟 글자가 성립하는 표준 날짜를 앱 만세력으로 역산해 원국을 세움. 시두법이 맞지 않으면 불성립. 고전 91기 73기 복원·평가 | `tests_v55.js` t3 → `results/t3.json` |
| ④ | 4대 모델 독립·불일치 설명 | A 격국 / B 억부 / C 조후 독립 트리, D는 조건부 메타(증거 중복 금지). 불일치 원인 5종 자동 분류 | `tests_v55.js` t4 → `results/t4.json` |
| ⑤ | 비순환 혼동행렬 | `actualPos = (l.outcome==='hit')` 삭제. 실제는 '그 일이 있었는가 + 좋은 쪽/나쁜 쪽'으로 예측과 분리 입력. 복합 키(사용자+날짜+분야+사건ID) 중복 차단 | `tests_v55.js` t5 → `results/t5.json` |
| ⑥ | 엄격 시간순 검증 | `personalCalibrationTemporal()` — 대상 연도 이후 사건을 학습에서 완전히 제외. 사건 2건 미만은 '검증 불가' | `temporal.py` → `results/temporal.json` |
| ⑦ | 민감도·70,000건 회귀·신규 블라인드 | 같은 명식·날짜·시드·변동폭 3판 비교, 70,000건 오류 6분류, 《적천수천미》 별도 표본 6기 봉인 1회 | `sensitivity.py`, t6·t7, `blind_sealed.py` |

## 1. 실행

```bash
# 전체 자동 시험(약 85초, 70,000건 회귀 포함)
python run_tests.py all

# 개별: t1 오행방향 t2 단일엔진 t3 PathB·고전 t4 모델 t5 기록 t6 민감도 t7 70,000 t8 화면
python run_tests.py t1 t2

# 같은 120명×36일(4,320일)로 v53·v54·v55 점수 대응표
python compare.py

# v53·v54·v55 동일 조건 민감도
python sensitivity.py

# 실제 사연 시간순 검증 (입력은 비공개 · 아래 4절)
DARAK_PRIVATE_EVENTS=/path/to/events.json python temporal.py

# 신규 봉인 블라인드(《적천수천미》 八格篇 6기)
python blind_sealed.py
```

결과는 모두 `results/`에 JSON으로 다시 씁니다.

## 2. 결과 요약 (2026-12-07 실행)

| 시험 | 결과 | 파일 |
|---|---|---|
| t1 오행 4방향 | 20/20 통과, 방향 회귀 9/9 통과 | `results/t1.json` |
| t2 단일 엔진 | 화면 렌더 시 엔진 호출 37회(일운 탭 포함), 구형 `evaluateDayModel` 호출 0회, 결정성 통과, 보정 ±8점 이내 | `results/t2.json` |
| t3 Path B·고전 91기 | 91기 중 73기 날짜 복원(18기 미복원 사유 기록), 격국 일치 **61/73 = 83.6%** (정격 계열 57/65 = 87.7%) | `results/t3.json` |
| t4 모델 독립성 | 320일 중 용신 동일 0일, 판정 일치 105·부분 204·불일치 11. 불일치 원인 4종 집계. 결합식에 D 항 없음 | `results/t4.json` |
| t5 기록 | TP1·FP1·FN1·TN1, 판단불가 1, 중복 1, 당일 1, 사후 1, 구 스키마 1 제외, 정확도·균형정확도 50% (설계값과 일치) | `results/t5.json` |
| t6 민감도 | 신호만 ±10% 1.3~1.4% · ±30% 5.7~8.3% 판정 전환. v53 방식(기본값까지) ±10% 15~21.5% | `results/t6.json` |
| t7 70,000건 | 정상 69,300 · 의도된 차단 700 · 잘못된 차단 0 · 만세력 오류 0 · 엔진 오류 0 · 81.5초 | `results/t7.json` |
| t8 화면 | 200명 실제 렌더, UI 오류 0 | `results/t8.json` |
| 3판 비교 | 총합 v53 217,092 = v54 217,092 → **v55 218,152**, 점수 변동 1,984/4,320일(45.9%), 판정 변동 137일(3.2%) | `results/compare-v53-v54-v55.json`, `compare-table-4320.json` |
| 민감도 3판 | v53/v54/v55 거의 동일(±10% 신호 1.4/1.4/1.4%, x1.1 3.2/4.0/1.3) | `results/sensitivity.json` |
| 시간순 검증 | 없음 12.5% · v53 25% · v54 25% · v55 25% (2/8) → **보정 우수성 미입증**, Opt-in 유지 | `results/temporal.json` |
| 봉인 블라인드 | 6기 중 2기 일치(33.3%). 원전이 用神 기준으로 부른 격명과 월령 본기 기준이 달라 불일치 | `results/blind-sealed-first.json`(봉인 1회), `blind-sealed-after.json`(규칙 수정 후 참고) |

## 3. 알아둘 점 (한계)

- 앱의 계산 함수는 `<script>` 최상위에 선언되어 브라우저 전역에서 호출할 수 있습니다. 시험은 `file://`로 페이지를 열고 `runSajuDiagnosis({quiet:true})`로 원국을 만든 뒤 내부 함수를 직접 부릅니다.
- **격국 이름은 월령(태어난 달) 본기 기준**(자평진전 방식)입니다. 《적천수》 계열 원전은 用神 기준으로 격을 부르므로 같은 명조라도 이름이 다를 수 있습니다. 봉인 표본의 불일치 4건은 대부분 이 명명 기준 차이입니다.
- 외격(朝陽·倒沖)은 판정 근거만 화면에 남기고 격국 이름으로 채택하지 않습니다. 봉인 블라인드에서 丙午日 3午를 倒沖格으로 채택한 것이 원전(傷官生財格)과 어긋나 드러난 뒤 고쳤습니다(수정 전 봉인 결과는 `blind-sealed-first.json`에 그대로 보존).
- 고전 명조는 간지 8자만 원전에 있습니다. Path B는 그 간지가 성립하는 날짜를 1900~2040년에서 역산합니다. 18기는 그 범위에 성립하는 날짜가 없거나 시두법이 맞지 않아 평가하지 못했습니다(사유를 `t3.json`에 적음).
- Path B의 대운 시작 나이(대운수)는 원전에 없어 **미확정**입니다. 화면에도 그렇게 적습니다.
- 70,000건 회귀는 입력→원국→오행 합계→일진 점수까지 검사합니다. 200명은 화면 렌더까지 검사했습니다.
- 절입표가 분 단위라 '±1초' 경계는 '±1분'과 같은 판정입니다(v54에서 확인한 한계 그대로).
- **실제 미래 사건 적중률은 검증되지 않았습니다.** 이 폴더의 숫자는 격국 분류 일치·오류율·민감도이지 사건 적중률이 아닙니다.

## 4. 개인정보 — 공개 자료 원칙

- 이 저장소는 공개(GitHub Pages)입니다. v55 공개 자료에는 **실제 개인의 이름·생년월일·사건 기록을 넣지 않았습니다.**
  - 시간순 검증(`temporal.py`) 결과에는 해시 앞 6자리·사건 수·모델별 적중 수만 담습니다.
  - 실제 사연 입력 파일은 저장소 밖에 두고 `DARAK_PRIVATE_EVENTS` 환경변수로만 읽습니다. 입력이 없으면 `results/temporal.json`에 `not-run`과 사유를 적습니다.
- v54의 `verify/results/loocv.json`에는 본인 이름·생년월일과 지인 생년월일·사건 메모가 남아 있었습니다. **v54는 지시대로 한 바이트도 고치지 않았고**, 이 사실은 `../v55/verify/index.html`과 성적서 Ⅶ장에 보고했습니다(운영자 판단 필요).
