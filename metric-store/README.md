# 메트릭스토어 — 카라멜팝콘 숫자의 정본

> 상태: 템플릿 (2026.12 기준) · 모든 데이터와 숫자는 가상의 카라멜팝콘 것이다.

## 한 줄 정의

**메트릭스토어(metric store)** 는 회사가 쓰는 지표(KPI)를 **한 곳에서, 코드로, 한 번만 정의**해 두고
리포트·대시보드·AI 에이전트가 **모두 그 정의로 계산**하게 만드는 층이다. 업계에서는 시맨틱 레이어(semantic layer)라고도 부른다.

## 왜 필요한가 — 같은 날, 같은 이름, 다른 숫자

2026-11-27 카라멜팝콘 `#운영` 채널 (가상):

> 마케팅 담당: 10월 **전환율 5.0%** 입니다. 인스타 광고 줄여야 할 듯.
> 교육 담당: 네? 10월 **전환율 61.8%** 인데요. 역대 최고예요.

둘 다 맞았다. 마케팅은 `결제 ÷ 랜딩 방문`, 교육은 `결제 ÷ 신청서 제출`로 계산했다. 이름만 "전환율"로 같았다.
에이전트에게 "10월 전환율 알려줘"라고 하면 세 번째 숫자가 나온다. 매번 SQL을 새로 짜기 때문이다.

메트릭스토어는 이 질문에 이렇게 답한다.

```text
$ python3 tools/metric_query.py 전환율
정의 없음: 전환율 — 메트릭스토어에 없는 숫자는 계산하지 않는다.

$ python3 tools/metric_query.py workshop_signup_conversion
폐기된 지표다 → 대체: landing_to_paid_rate, application_to_paid_rate

$ python3 tools/metric_query.py application_to_paid_rate --grain month
application_to_paid_rate v2 · certified · 신청→결제 전환율 · 조회 2026-11-29 22:01 KST · 원천 행 277
  2026-09         61.4%
  2026-10         61.8%
  2026-11         42.7%
```

## 구조도

```mermaid
flowchart LR
  subgraph SRC["원천 데이터 (사실)"]
    D1["랜딩 방문"]
    D2["워크숍 신청"]
    D3["뉴스레터 발송"]
    D4["하네스 원장"]
    D5["위키 질문 로그"]
  end
  subgraph MS["메트릭스토어 (정의 = 코드)"]
    DS["semantic/datasets.yaml<br/>테이블 계약서"]
    MT["metrics/*.yaml<br/>지표 정의 · 버전 · 담당 · 기대 범위"]
    LINT["tools/metric_lint.py<br/>정의 검사"]
    Q["tools/metric_query.py<br/>계산 (정의된 것만)"]
  end
  subgraph USE["쓰는 곳"]
    R["주간·월간 리포트"]
    G["하네스 게이트·감시<br/>기대 범위 밖이면 멈춤"]
    A["AI 에이전트<br/>SQL 대신 지표 id로 질문"]
    W["LLM-wiki<br/>왜 이렇게 정의했나"]
  end
  SRC --> DS --> MT --> Q
  MT --> LINT
  Q --> R
  Q --> G
  Q --> A
  MT -. "decision: [[위키 결정]]" .-> W
  W -. "정의를 바꾸기로 한 결정" .-> MT
```

**세 층이 각자 다른 질문에 답한다.**

| 질문 | 어디서 답하나 |
| --- | --- |
| "이 숫자는 어떻게 계산하나? 지금 값은?" | **메트릭스토어** |
| "왜 이렇게 정의했나? 언제 바꿨나?" | **LLM-wiki** (`decision` 페이지) |
| "이 숫자를 보고서에 써도 되나? 이상하면 멈추나?" | **하네스** (게이트·감시) |

## 무엇이 메트릭스토어이고, 무엇이 아닌가

| | 하는 일 | 메트릭스토어와의 관계 |
| --- | --- | --- |
| 데이터 웨어하우스 / 스프레드시트 원본 | 사실(행)을 저장 | 메트릭스토어가 **읽는** 곳 |
| 대시보드 (Looker Studio, Tableau 등) | 숫자를 **보여 줌** | 메트릭스토어의 정의로 계산한 값을 **받아서** 보여 줘야 한다. 대시보드 안에서 따로 계산식을 만들면 그게 두 번째 정의가 된다 |
| 사내 위키 | 결정의 맥락 | 지표 정의를 **바꾸기로 한 결정**이 산다. 숫자 값은 옮기지 않는다 |
| 메트릭스토어 | 지표의 **정의**와 계산 | 정의의 정본 |

## 지표 정의 한 장 — 무엇을 적나

```yaml
id: application_to_paid_rate        # 바뀌지 않는 영어 id. 사람 이름은 name 에
name: 신청→결제 전환율
owner: 교육 담당                     # 정의를 바꿀 권한과 책임
status: certified                   # draft → certified → deprecated
version: 2                          # 정의가 바뀌면 올린다
type: ratio
numerator: workshop_paid_applications
denominator: workshop_applications_submitted   # ← "전환율" 싸움의 원인이 여기였다
unit: percent
grain: [week, month]
dimensions: [channel, session_id]   # 쪼개 볼 수 있는 축
valid_range: {min: 0.3, max: 0.95}  # 밖이면 감시·게이트가 멈춘다
decision: "[[전환율-정의-분리]]"     # 왜 이렇게 정했는지 → 위키
caveats:
  - 최근 1주는 확정치가 아니다
```

필드 사전은 [`SPEC.md`](SPEC.md). 정의를 잘 쓰는 법과 흔한 함정 12가지는 [`docs/정의-작성-가이드.md`](docs/정의-작성-가이드.md).

## 이 폴더에 있는 것

| 경로 | 내용 |
| --- | --- |
| [`AGENTS.md`](AGENTS.md) | 에이전트가 숫자를 다룰 때 지키는 규칙 (`CLAUDE.md`는 불러오기만) |
| [`SPEC.md`](SPEC.md) | 정의 파일 형식 — 필드 사전, 상태, 유형 |
| [`semantic/datasets.yaml`](semantic/datasets.yaml) | 원천 데이터셋 8개의 계약서 (컬럼, 시간 기준, 담당, 신선도) |
| [`metrics/`](metrics) | 지표 23개 — 교육 11 · 마케팅 6 · 운영(하네스·위키) 6. 인증 21, 초안 1, 폐기 1 |
| [`data/`](data) | 가상 원천 데이터 (2026-09-01 ~ 11-28) |
| [`tools/metric_lint.py`](tools/metric_lint.py) | 정의 검사 — 참조, 차원, 순환, 인증 조건, 위키 결정 링크까지 |
| [`tools/metric_query.py`](tools/metric_query.py) | 정의된 지표만 계산. 초안·폐기·권한 제한·정의 없음은 거절 |
| [`docs/`](docs) | 정의 작성 가이드, 변경 관리, 도구 선택(2026.12), 에이전트 연결(MCP) |

도구는 파이썬 표준 라이브러리만 쓴다. PyYAML이 깔려 있으면 그걸 쓰고, 없으면 내장된 작은 파서를 쓴다.

## 20분 실습

```bash
cd metric-store
python3 tools/metric_lint.py                         # 1) 정의가 건강한가
python3 tools/metric_query.py --list                 # 2) 어떤 숫자를 써도 되나
python3 tools/metric_query.py --explain landing_to_paid_rate   # 3) 이 숫자는 어떻게 계산되나
python3 tools/metric_query.py landing_to_paid_rate --by channel  # 4) 채널별로
python3 tools/metric_query.py harness_gate_pass_rate --by job    # 5) ⚠ 기대 범위 밖 1건 — 왜?
python3 tools/metric_query.py wiki_answer_coverage               # 6) ⚠ 9월이 낮다 — 왜?
```

5)와 6)의 답은 위키에 있다. 9월은 뉴스레터가 아직 승인 운영 단계였고, 위키는 막 만들어져 질문 대부분을 원문으로 답했다.
**숫자(메트릭스토어) → 이상 감지(하네스) → 이유(위키)** 가 한 바퀴 도는 것을 확인하는 실습이다.

일부러 망가뜨려 보기:

- `application_to_paid_rate.yaml`의 `denominator`를 없는 지표 이름으로 바꾸고 lint → 멈춘다.
- `workshop_fill_rate.yaml`의 `dimensions`에 `channel`을 넣고 lint → 분모(정원)에 채널이 없어서 멈춘다. **비율은 양쪽이 같은 축으로 쪼개져야 한다.**
- 정의를 고치고 `version`을 안 올리고 lint → changelog와 버전이 안 맞아 멈춘다.

## 언제 도입하나

| 신호 | 단계 |
| --- | --- |
| 회의에서 "그 숫자 어디서 나왔어요?"가 나온다 | 지표 정의표(스프레드시트)부터. id·이름·분자·분모·담당 5칸이면 충분 |
| 같은 지표를 두 사람이 다르게 계산한 적이 있다 | **이 폴더 수준** — 정의를 Git에 YAML로, lint로 검사 |
| 에이전트·봇이 숫자를 답하기 시작했다 | 에이전트는 SQL 대신 메트릭스토어를 호출하게 → [`docs/에이전트-연결.md`](docs/에이전트-연결.md) |
| 데이터 웨어하우스·dbt가 있다 | 전용 시맨틱 레이어 도구로 옮긴다 → [`docs/도구-선택-2026.md`](docs/도구-선택-2026.md) |

작게 시작한다. 지표 5개를 제대로 정의하는 것이 50개를 대충 정의하는 것보다 낫다.
