# 다락 운세감정 v54 beta — 검증 자료 (재현용)

이 폴더는 외부 감사자(사람 또는 AI)가 v54의 계산 엔진·수정 사항을 **직접 다시 실행해 확인**할 수 있도록 시험 코드와 시험 데이터, 결과 JSON을 함께 둔 곳입니다.

- 앱: `../index.html` (단일 HTML, 외부 라이브러리는 Tailwind CDN·구글 폰트뿐)
- 배포: https://esc8280-hash.github.io/darak-saju/unse/v54/
- 시험 환경: Python 3.12 + Playwright(Chromium headless) + ephem + korean_lunar_calendar
  ```bash
  pip install playwright ephem korean_lunar_calendar
  python -m playwright install chromium
  ```

## 1. 무엇을 시험하나

| 파일 | 내용 | 결과 파일 |
|---|---|---|
| `tests_v54.js` + `run_tests.py` | ① 음양력 1909 경계·왕복·윤달·범위 ② 절입 1초/1분/5분/30분 경계 ⑦ 4대 모델 독립 판별·불일치 5종 분류 ⑫ 기록 격리·최초 예측 원본·혼동행렬 ② 입력 구분·출생 이전 차단 ⑤ 7종 민감도 ⑧ 70,000명 회귀 ⑨ 결정성·불변식 ⑪ 고전 원전 3분할 대조 | `results/v54*.json`, `results/classics.json` |
| `run_time.py` + `tests_v54.js(t3)` | 시주 경계 1,836건 — Python `zoneinfo`(IANA tzdata Asia/Seoul)의 표준시·서머타임을 독립 기준으로 대조 | `results/time-boundaries-v54.json` |
| `verify_astronomy.py` | 24절기 1,716건(ephem 독립 천문계산), 음양력 1,000+794건, 일진 4,860건, 연주 600건(korean_lunar_calendar=KASI 기반) | `results/astronomy.json` |
| `loocv.py` | 실제 사연이 확인된 사람(본인 10건, 지인 4명 각 1건)으로 개인 보정 A/B/C 사건 단위 LOO | `results/loocv.json` |
| `compare.py` | 같은 120명·4,320일로 v53과 v54의 점수·판정 분포 비교 | `results/compare-v53-v54.json` |
| `classics-japyeong.json` | 『자평진전』 부집명례(원전 수록 명조) 91기 — 인물·간지·원전 격국 분류 | `results/classics.json` |

## 2. 실행

```bash
# 전체 자동 시험(약 70초, 70,000명 포함)
python run_tests.py all

# 시주 경계(외부 tzdata 기준)
python run_time.py

# 천문·음양력 대조
python verify_astronomy.py

# 개인 보정 LOO
python loocv.py

# v53 vs v54 분포 비교
python compare.py
```

결과는 `results/`에 JSON으로 다시 쓰입니다. 일부 시험(t10)은 `classics-japyeong.json`을 인수로 받습니다(아래 3절).

## 3. 고전 원전 대조 시험(t10) 실행 예

```python
import json, pathlib
from playwright.sync_api import sync_playwright
BASE = pathlib.Path('unse/v54')
charts = json.load(open(BASE/'verify/classics-japyeong.json'))
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    pg.goto('file://'+str((BASE/'index.html').resolve())); pg.wait_for_timeout(700)
    pg.evaluate('window.__T = ' + (BASE/'verify/tests_v54.js').read_text(encoding='utf-8'))
    print(pg.evaluate('(cs)=>__T.t10(cs)', charts))
```

## 4. 알아둘 점

- 앱의 계산 함수는 `<script>` 최상위에 선언되어 브라우저 전역에서 호출할 수 있습니다. 시험은 `file://`로 페이지를 열고 `runSajuDiagnosis({quiet:true})`로 원국을 만든 뒤 내부 함수를 직접 부릅니다.
- 70,000명 회귀는 DOM 입력칸을 실제로 바꿔 가며 돌립니다(입력→원국→오행 합계·일진 점수 검사). 화면 렌더링은 하지 않습니다.
- `verify_astronomy.py`의 절기 대조는 **ephem의 겉보기 태양황경**(광행차 포함)을 씁니다. KASI 공식 OpenAPI는 서비스 키가 없어 직접 호출하지 못했습니다. 음양력·간지 대조에 쓴 `korean_lunar_calendar`는 KASI 음양력 데이터를 내장한 공개 패키지입니다.
- 앱의 절입표는 **분 단위**입니다. 그래서 '절입 1초 전'은 '1분 전'과 같은 판정이 됩니다(초 단위 정밀도는 표에 없음 — 한계로 성적서에 적었습니다).
- 고전 명조는 생년월일이 아니라 간지 8자만 원전에 있습니다. t10은 그 간지가 성립하는 실제 날짜를 앱의 만세력으로 역산해 넣습니다(간지가 같으면 원국이 같음).
- 이 폴더의 결과는 **실제 미래 사건 적중률이 아닙니다.** 독립적인 사건 자료가 없어 적중률은 미검증입니다.
