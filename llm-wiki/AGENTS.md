# LLM-Wiki Schema — 유지보수 계약서

> 사람과 LLM 사이의 계약서다. 에이전트는 위키를 고치기 전에 이 파일을 끝까지 읽는다.
> Claude Code는 `CLAUDE.md`(이 파일을 불러옴)를, Codex 등은 이 `AGENTS.md`를 읽는다.
>
> - 담당(사람): 운영 담당 — 이 파일만 사람이 고친다
> - 담당(위키 본문): 위키 에이전트
> - 상태: 템플릿 (2026.12 기준)

## 1. 세 계층

| 계층 | 위치 | 누가 쓰나 | 바뀌나 |
| --- | --- | --- | --- |
| Raw sources | `raw/` (실무에서는 백업 저장소) | 사람·백업 봇 | **안 바뀐다.** 에이전트는 읽기만 한다 |
| Wiki | `wiki/` | 에이전트 | 새 원문이 오면 갱신한다 |
| Schema | `AGENTS.md` (이 파일) | 사람 | 드물게, 사고가 나면 |

위키의 모든 문장은 `raw/`의 어느 파일에서 왔는지 따라갈 수 있어야 한다.

## 2. 폴더

```text
llm-wiki/
├── AGENTS.md            # schema (이 파일)
├── CLAUDE.md            # @AGENTS.md 한 줄
├── raw/                 # 원본 잠금 — 회의록, 채팅 내보내기, 문서 스냅샷
└── wiki/
    ├── index.md         # 전체 페이지 목록 + 한 줄 요약. 질문이 오면 가장 먼저 읽는다
    ├── log.md           # 추가만 하는 작업 기록
    ├── source-of-truth-map.md  # "이 질문은 어느 정본으로"
    ├── decisions/       # 무엇을 정했나
    ├── concepts/        # 계속 참조되는 개념·영역
    ├── entities/        # 사람(역할)·조직·도구
    └── projects/        # 시작과 끝이 있는 일
```

## 3. 페이지 종류 — 타입은 "읽는 규칙"이다

| 타입 | 폴더 | 필수 필드 | 막으려는 오독 |
| --- | --- | --- | --- |
| `decision` | `decisions/` | `decision_status: confirmed \| proposed` | 제안을 확정으로 읽기 |
| `project` | `projects/` | `lifecycle`, `period` | 끝난 일을 현재형으로 읽기 |
| `concept` | `concepts/` | — | — |
| `entity` | `entities/` | — | — |

- 한 페이지에 확정과 제안이 섞이면 페이지는 약한 쪽(`proposed`)으로 두고 본문에서 항목별로 표시한다.
- `done`·`dormant`·`cancelled` 프로젝트는 본문을 과거형으로 쓴다.
- 사람 페이지는 **역할 중심**으로 쓴다. 연락처·이메일·메신저 ID는 넣지 않는다.

## 4. 프론트매터

```yaml
---
title: 워크숍 가격 동결
type: decision
status: active            # 문서 신선도: active | stale | superseded
decision_status: confirmed # decision만
lifecycle: running        # project만: planned | running | paused | dormant | done | cancelled
period: "2026-11-01..2027-01-31"  # project만
canonical_source: "작업 보드: 가격표 카드"  # 지금 상태를 볼 정본 (있으면)
sources: ["raw/회의록/2026-11-24-주간회의.md"]
metrics: [workshop_fill_rate]   # 관련 지표 id (선택) — 값은 적지 않는다
updated: 2026-11-29
links: ["[[2027-가격-인상-검토]]", "[[운영-담당]]"]
---
```

- **유효한 YAML이어야 한다.** 위키링크는 `["[[a]]", "[[b]]"]`처럼 큰따옴표로 감싼다. 값에 ` #`가 있으면 전체를 인용한다.
- `status`(문서가 신선한가)와 `decision_status`(결정이 확정됐나), `lifecycle`(일이 굴러가나)은 **서로 다른 질문**이다. 섞지 않는다.
- `sources`는 `raw/` 아래 실제 파일 경로다. 없는 경로는 lint가 막는다.
- `metrics`는 관련 지표 id 목록이다. `../metric-store/metrics/`에 없는 id는 lint가 막는다.

## 5. 연산

### Ingest — 원문을 위키로

1. `raw/`에서 이번에 읽을 범위를 정한다. 한 번에 한 묶음(한 채널·한 주).
2. 원문에서 결정·개념·사람·프로젝트를 뽑는다. 프롬프트: [`prompts/ingest.md`](prompts/ingest.md)
3. 기존 페이지를 갱신하거나 새로 만든다. 원문 한 건이 보통 3~10개 페이지를 건드린다.
4. 원문끼리 어긋나면 양쪽 페이지에 `<!-- CONTRADICTION: ... -->`를 남기고 약한 쪽으로 맞춘다.
5. `wiki/index.md`를 갱신하고 `wiki/log.md`에 한 줄 추가한다.
6. `python3 tools/wiki_lint.py`를 통과해야 커밋한다.

### Query — 위키에서 답하기

1. `wiki/index.md`로 후보를 고른다.
2. 페이지의 프론트매터를 먼저 읽는다. `proposed`면 "확정 아님", `dormant`면 "지금 안 함"이라고 답에 쓴다.
3. 답에는 위키 페이지와 원문 경로를 같이 단다.
4. 지금 상태를 묻는 질문이면 `source-of-truth-map.md`의 정본을 다시 확인한다.
5. 좋은 답은 새 페이지로 되돌려 넣는다(file back). `log.md`에 기록한다.

### Lint — 건강 점검

`python3 tools/wiki_lint.py` 가 잡는 것: 프론트매터 오류, 타입별 필수 필드, 끊긴 링크, 고아 페이지, index 누락, 없는 원문 경로, log 형식, 민감정보, 누락 개념 후보.
사람이 보는 것: 모순, 낡은 주장, 출처와 본문의 뉘앙스 차이.

### Verify — 확정도 올리기

`proposed` 결정을 모아 일정·작업 보드·보낸편지함 같은 정본에서 실제로 됐는지 확인한다. 됐으면 `confirmed`로 올리고 본문에 확인한 곳과 날짜를 적는다. 금액·연락처는 옮기지 않는다.

## 6. log 형식

```text
## [2026-11-29] ingest | 2026-11-24 주간회의 → 결정 1 · 프로젝트 1 갱신
```

동작은 `ingest | query | lint | verify | schema` 중 하나. 위에 추가하지 말고 **아래에 추가만** 한다.

## 7. 원칙

- **불변 스냅샷만 넣는다.** 넣을 원문의 조건: (1) 자동으로 날짜별 사본이 쌓인다, (2) 경로로 가리킬 수 있다, (3) 업무 기록과 사적 기록이 섞여 있지 않다. 살아 있는 API를 실시간으로 베끼지 않는다.
- **위키는 정본이 아니다.** 계약·일정·메일·코드의 지금 상태는 정본에 있다. 위키는 가리키기만 한다.
- **출처 없는 문장 금지.** 다시 쓰다 뉘앙스가 바뀌면 원문을 인용한다.
- **민감정보는 옮기지 않는다.** 금액·연락처·자격증명은 `[민감]`으로 쓰고 정본을 가리킨다. 원문에 비밀값이 있으면 위키에 옮기지 말고 회전 권고만 남긴다.
- **숫자는 메트릭스토어가 정본이다.** 위키에는 지표의 "지금 값"을 적지 않고 `metrics:`에 id를 건다. 결정 당시 보고된 값을 인용할 때는 기준 기간을 같이 쓰고, 지표 정의를 바꾸기로 한 결정은 `decision` 페이지로 남긴다 → [`../metric-store/`](../metric-store).
- **부분 반영이면 진도를 올리지 않는다.** 세 채널 중 하나만 읽었으면 그 하나만 기록한다.
- **"위키에 없다"는 "일어나지 않았다"가 아니다.** 수집하지 않는 범위를 `source-of-truth-map.md`에 밝힌다.
