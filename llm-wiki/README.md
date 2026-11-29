# LLM-wiki — 카라멜팝콘 사내 기억

> 상태: 템플릿 (2026.12 기준) · 패턴 출처: Andrej Karpathy의 *LLM Wiki* 아이디어 (raw / wiki / schema, ingest · query · lint)

회사 기록(회의록, 채팅, 작업 카드)은 쌓이기만 하고 다시 읽히지 않는다. 에이전트에게 "예전에 이거 왜 이렇게 정했지?"를 물으면 매번 원문 수백 건을 다시 뒤진다.

LLM-wiki는 **에이전트가 원문을 한 번 읽고 정리해 두는 위키**다. 다음 질문부터는 정리된 페이지를 읽는다. 지식이 "질문할 때마다 다시 계산"되지 않고 "한 번 쌓고 계속 갱신"된다.

## 구조도

```mermaid
flowchart LR
  subgraph RAW["raw/ — 원본 잠금 (읽기만)"]
    M["회의록"]
    C["채팅 내보내기"]
    B["작업 보드 백업"]
  end
  subgraph WIKI["wiki/ — 에이전트가 쓴다"]
    I["index.md<br/>목록"]
    D["decisions/"]
    K["concepts/"]
    E["entities/"]
    P["projects/"]
    LOG["log.md<br/>추가만"]
  end
  S["AGENTS.md<br/>schema · 사람이 쓴다"]
  RAW -- "ingest" --> WIKI
  S -. 규칙 .-> WIKI
  Q["질문하는 에이전트<br/>(업무 에이전트, 사람)"] -- "query: index부터" --> I
  WIKI -- "lint: tools/wiki_lint.py" --> WIKI
  SOT["정본<br/>작업 보드 · 메일 · 일정 · 코드"]
  D -. "canonical_source<br/>(지금 상태는 여기서)" .-> SOT
  MS["metric-store/<br/>숫자의 정본"]
  D -. "metrics: 지표 id" .-> MS
  MS -. "decision: [[결정]]" .-> D
```

## 이 폴더에 있는 것

| 경로 | 내용 |
| --- | --- |
| [`AGENTS.md`](AGENTS.md) | schema. 페이지 종류, 프론트매터, 연산, 원칙 |
| [`raw/`](raw) | 가상의 카라멜팝콘 회의록 3건, 채팅 내보내기 2건 |
| [`wiki/`](wiki) | 위 원문에서 만든 예시 페이지 11개 + index · log · 정본 지도 |
| [`prompts/`](prompts) | ingest · query · lint 프롬프트 |
| [`tools/wiki_lint.py`](tools/wiki_lint.py) | 의존성 없는 검사 도구 (파이썬 표준 라이브러리만) |
| [`RUNBOOK.md`](RUNBOOK.md) | 실제 운영 주기, 무인 운영, 사내 공개 방법 |

## 15분 실습

```bash
cd llm-wiki
python3 tools/wiki_lint.py            # 1) 지금 상태: 통과해야 한다
# 2) raw/회의록/ 에 새 회의록 한 건을 넣는다 (가상 내용)
# 3) 에이전트에게: "prompts/ingest.md 대로 새 회의록을 위키에 반영해줘"
python3 tools/wiki_lint.py            # 4) 다시 통과시킨다
grep "^## \[" wiki/log.md | tail -5   # 5) 무엇이 바뀌었나
```

일부러 망가뜨려 보기: 결정 페이지에서 `decision_status` 줄을 지우고 lint를 돌리면 멈춘다. 그게 이 위키의 핵심이다. **타입은 장식이 아니라 읽는 규칙**이고, 검사기가 없으면 규칙은 7주 만에 썩는다.

## 메트릭스토어와의 관계

위키는 "**왜** 이 지표를 이렇게 정의했나"를, [`../metric-store/`](../metric-store)는 "**어떻게** 계산하고 **지금** 얼마인가"를 답한다.
위키 페이지는 숫자를 적는 대신 프론트매터 `metrics:`에 지표 id를 걸고, 지표 정의 파일은 `decision: "[[위키 결정]]"`으로 되돌아온다. 두 lint가 서로의 링크를 확인한다.
예시: [`wiki/decisions/전환율-정의-분리.md`](wiki/decisions/전환율-정의-분리.md) ↔ `metric-store/metrics/education/application_to_paid_rate.yaml`

## 언제 쓰고 언제 안 쓰나

| 쓴다 | 안 쓴다 |
| --- | --- |
| 원문이 수십~수백 건이고 계속 쌓인다 | 원문 몇 건 — 그냥 읽으면 된다 |
| "왜 그렇게 정했나"를 자주 묻는다 | "지금 몇 개 남았나" — 정본(DB·보드)에 묻는다 |
| 여러 에이전트가 같은 배경을 알아야 한다 | 원문이 매분 바뀐다 — 스냅샷이 없으면 인용이 썩는다 |

페이지가 수백 개를 넘어 `index.md`만으로 찾기 어려워지면 그때 검색 도구를 붙인다.
