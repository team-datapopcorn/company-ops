# 지표 정의 파일 형식 (SPEC)

> `metrics/<영역>/<id>.yaml` 한 파일 = 지표 하나. 파일 이름과 `id`가 같아야 한다.
> 업계 도구(dbt MetricFlow, Cube, Snowflake semantic views 등)의 공통 개념을 교육용으로 줄인 형식이다.

## 공통 필드

| 필드 | 필수 | 뜻 | 예 |
| --- | --- | --- | --- |
| `id` | ✔ | 바뀌지 않는 이름. 영어 소문자·숫자·밑줄 | `application_to_paid_rate` |
| `name` | ✔ | 사람이 읽는 이름 (한국어) | 신청→결제 전환율 |
| `description` | ✔ | 무엇을 재는지 한두 문장. **무엇에 쓰는지**까지 | |
| `owner` | ✔ | 정의를 바꿀 책임자 (역할) | 교육 담당 |
| `status` | ✔ | `draft` / `certified` / `deprecated` | |
| `version` | ✔ | 정수. 정의가 바뀌면 올린다. 초안은 0 | 2 |
| `type` | ✔ | `simple` / `ratio` / `derived` / `custom` | |
| `unit` | ✔ | `count` / `percent` / `krw` / `days` / `hours` | |
| `grain` | ✔ | 집계 가능한 시간 단위 `day` `week` `month` `quarter` | `[week, month]` |
| `dimensions` | | 쪼개 볼 수 있는 축 (원천 컬럼) | `[channel]` |
| `sensitivity` | ✔ | `public` / `internal` / `restricted` | |
| `valid_range` | certified면 ✔ | 기대 범위 `min`, `max`. 감시·게이트가 쓴다 | |
| `decision` | certified면 ✔ | 이 정의를 정한 위키 결정 `"[[슬러그]]"` | |
| `caveats` | | 읽는 사람이 꼭 알아야 할 함정 | |
| `replaced_by` | deprecated면 ✔ | 대체 지표 id 목록 | |
| `updated` | ✔ | 마지막 수정일 | 2026-11-28 |
| `changelog` | ✔ | 최신이 맨 위. 첫 줄은 `v<현재 버전> ` 로 시작 | |

## 유형별 필드

### `simple` — 원천을 한 번 집계

| 필드 | 뜻 |
| --- | --- |
| `dataset` | `semantic/datasets.yaml`의 데이터셋 이름 |
| `measure.agg` | `count` / `count_distinct` / `sum` / `avg` / `min` / `max` |
| `measure.column` | 집계할 컬럼 |
| `time` | 기간을 자를 시간 컬럼. 데이터셋의 `time_columns` 중 하나 |
| `filters` | `"col == v"`, `"col != v"`, `"col in [a, b]"`, `"col not in [a, b]"` 목록 (AND) |

### `ratio` — 두 지표의 비율

`numerator`, `denominator`에 지표 id. 두 지표는 `dimensions`를 공유해야 한다(lint가 검사). 분모가 0이면 값은 비운다.

> 비율을 "평균의 평균"으로 계산하지 않는다. 주별 전환율을 평균 내는 것과 월 전체 분자÷분모는 다르다. 이 도구는 항상 기간마다 분자 합 ÷ 분모 합으로 계산한다.

### `derived` — 지표끼리의 식

`expr`에 지표 id와 `+ - * / ( )`만. 예: `"newsletter_new_subscribers - newsletter_unsubscribes"`

### `custom` — 도구로 계산하지 않음

사람 단위 코호트처럼 이 도구가 못 하는 계산. `definition_note`에 이유와 정본 위치를 쓴다. **custom은 인증할 수 없다**(계산 정의가 코드로 없으므로).

## 상태 흐름

```mermaid
stateDiagram-v2
  [*] --> draft: 정의 초안
  draft --> certified: owner 승인 + 위키 decision + lint 통과
  certified --> certified: 정의 변경 (version +1, 결정 필요)
  certified --> deprecated: 뜻이 바뀜 / 더 안 씀 (replaced_by)
  deprecated --> [*]
```

## 데이터셋 계약서 (`semantic/datasets.yaml`)

| 필드 | 뜻 |
| --- | --- |
| `file` | 원천 위치 (템플릿은 CSV, 실무는 웨어하우스 테이블) |
| `access` | `restricted`면 파일 없이 정의만 둔다 |
| `primary_key` | 한 행을 구별하는 키 |
| `time_columns` | 지표가 시간 기준으로 쓸 수 있는 컬럼 |
| `timezone` | 시간 컬럼의 기준 시간대. **비워 두지 않는다** |
| `owner`, `freshness` | 원천 담당과 갱신 주기 — 감시가 "어제 데이터가 들어왔나"를 본다 |
| `columns` | 컬럼 이름과 뜻 (지표가 쓰는 컬럼은 전부 여기 있어야 한다) |
