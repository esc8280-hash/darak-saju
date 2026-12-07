# 다락 운세감정 v53 beta — 검증 자료 (재현용)

이 폴더는 ChatGPT 등 외부 감사자가 v53의 계산 엔진·수정 사항을 **직접 다시 실행해 확인**할 수 있도록 시험 코드와 시험 데이터(결과 JSON)를 함께 둔 곳입니다.

- 앱: `../index.html` (단일 HTML, 외부 라이브러리는 Tailwind CDN·구글 폰트뿐)
- 배포 주소: https://esc8280-hash.github.io/darak-saju/unse/v53/
- 시험 환경: Python 3.12 + Playwright(Chromium headless shell) + ephem + korean_lunar_calendar
  ```bash
  pip install playwright ephem korean_lunar_calendar
  python -m playwright install chromium
  ```

## 1. 무엇을 시험하나

| 파일 | 내용 | 결과 파일 |
|---|---|---|
| `tests.js` + `run_tests.py` | ① chungJudge 인수 오류 전후 비교 ② 범주 상한·합계 일치 ③ 계산 순서 독립성(앱 셔플 훅 + 합성 720순열) ④ 천간·지지 동시 기신 ⑤ 삼합·방합 단계 ⑥ 개인 보정 중복·시점·과적합 ⑦ 시간 함수 ⑧ 70,000명 회귀 ⑨ 가중치 ±10/20/30% 민감도 ⑩ 4대 모델 독립성 ⑪ 결정성 | `results/v53.json` |
| `tests_time.js` + `run_time.py` | 절입 경계 348건·시주 경계 120건·자시 6건·서머타임·출생지 미상·지역별 경도 | `results/time-boundaries.json` |
| `tests_refute.js` + `run_refute.py` | 명리 반례 1,964건(기신 삼합 깨짐·기신 충거·용신 충파 등) | `results/refutation.json` |
| `verify_astronomy.py` | 24절기 1,716건(ephem 독립 천문계산), 음양력 1,000+794건·일진 4,860건·연주 600건(korean_lunar_calendar=KASI 기반) | `results/astronomy.json` |
| `compare.py` | 같은 120명·4,320일로 v52와 v53의 점수 분포 비교 | `results/compare-v52-v53.json` |
| `bench_sites.py` | 6개 사이트 접속·공개 자료 수집 | `sitebench/sites.json` |

## 2. 실행

```bash
# 전체 자동 시험(약 80초, 70,000명 포함)
python run_tests.py all

# 경계·반례·천문 시험
python run_time.py
python run_refute.py
python verify_astronomy.py
```

결과는 `results/`에 JSON으로 다시 쓰입니다.

## 3. 알아둘 점

- 앱의 계산 함수는 `<script>` 최상위에 선언되어 브라우저 전역에서 호출할 수 있습니다. 시험은 `file://`로 페이지를 열고 `runSajuDiagnosis({quiet:true})`로 원국을 만든 뒤 내부 함수를 직접 부릅니다.
- 70,000명 회귀는 DOM 입력칸을 실제로 바꿔 가며 돌립니다(입력→원국→오행 합계 검사). 화면 렌더링은 하지 않습니다(`quiet`).
- `verify_astronomy.py`의 절기 대조는 **ephem의 겉보기 태양황경**(광행차 포함)을 씁니다. `ephem.Ecliptic(Sun(t), epoch=t)`만 쓰면 광행차가 빠져 약 8분 늦게 나오므로, 적경·적위를 거쳐 황도로 변환합니다.
- KASI 공식 OpenAPI는 서비스 키가 없어 직접 호출하지 못했습니다. 음양력·간지 대조에 쓴 `korean_lunar_calendar`는 KASI 음양력 데이터를 내장한 공개 패키지입니다.
- 이 폴더의 결과는 **실제 미래 사건 적중률**이 아닙니다. 적중률은 독립적인 사건 자료가 없어 미검증입니다.
