---
name: llm-wiki
description: 회의록·채팅·작업 카드 같은 사내 기록을 Karpathy LLM-Wiki 패턴(raw / wiki / schema, ingest·query·lint)으로 정리하는 사내 위키를 만들고 운영하도록 돕는다. "LLM 위키", "llm-wiki", "사내 위키", "회의록 위키에 반영", "위키 ingest", "위키 lint", "예전에 이거 왜 정했지", "사내 기억" 요청에 적용한다.
---

# 사내 LLM-wiki 도우미

카라멜팝콘 템플릿의 `llm-wiki/` 폴더 구조로 사내 위키를 만들고 운영한다.

## 현재 요청

`$ARGUMENTS`

## 먼저

1. 작업 저장소에 `llm-wiki/AGENTS.md`(schema)가 있으면 끝까지 읽는다. 없으면 템플릿 저장소의 `llm-wiki/`를 복사하자고 제안한다.
2. 요청이 어느 연산인지 정한다: **설정 / ingest / query / lint / verify**.
3. 공개 저장소에 실제 회의록을 넣으려 하면 멈추고 비공개 저장소를 권한다.

## 설정

- 원문 후보를 세 조건으로 판정한다: 날짜별 스냅샷이 자동으로 쌓이나 · 경로로 가리킬 수 있나 · 사적 기록과 분리됐나. 셋 다 아니면 ingest하지 않고 "가리키기만" 한다.
- `wiki/source-of-truth-map.md`에 정본 라우팅과 수집 사각지대를 먼저 적는다.

## ingest

`llm-wiki/prompts/ingest.md`를 따른다. 핵심:
- 한 번에 한 묶음. 부분 반영이면 진도를 올리지 않는다.
- "검토/다음에/안 준비"는 `decision_status: proposed`. 확정과 제안이 섞이면 페이지를 나눈다.
- 금액·연락처·자격증명은 `[민감]` + `canonical_source`.
- 끝나면 `python3 llm-wiki/tools/wiki_lint.py` 오류 0.

## query

`wiki/index.md`부터 읽는다. `proposed`·`dormant`를 답에 드러낸다. "지금" 질문은 정본을 다시 확인하라고 말한다. 위키에 없으면 "없었다"가 아니라 "위키에 없다".

## lint

도구를 돌리고 오류부터 고친다. 그다음 모순·낡은 주장·과장된 요약을 사람 판단 목록으로 낸다.

## 완료 보고

- 바꾼 페이지와 원문 범위
- lint 결과 (오류·경고 수)
- 확신이 낮은 부분, 사람 판단이 필요한 것
