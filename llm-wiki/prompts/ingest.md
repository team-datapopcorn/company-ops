# Ingest 프롬프트

```text
llm-wiki/AGENTS.md 를 먼저 끝까지 읽어.

이번 범위: raw/<경로> (이 파일만)

1. 원문을 읽고 결정·개념·사람(역할)·프로젝트를 뽑아. 각 항목에 원문 문장을 그대로 하나씩 붙여.
2. wiki/index.md 를 보고 이미 있는 페이지면 갱신, 없으면 새로 만들어.
   - 결정이 "검토", "다음 주에", "안 준비" 같은 말이면 decision_status: proposed.
   - 확정과 제안이 한 안건에 섞이면 페이지를 나눠.
   - 멈춘 일은 lifecycle: dormant, 본문은 과거형.
3. 금액·연락처·계정은 옮기지 말고 [민감] + canonical_source.
4. 원문끼리 어긋나면 양쪽에 <!-- CONTRADICTION: ... --> 를 남겨.
5. wiki/index.md 갱신, wiki/log.md 맨 아래에 "## [오늘] ingest | 범위 → 바뀐 것" 한 줄.
6. python3 tools/wiki_lint.py 를 돌려 오류 0 이 될 때까지 고쳐.
7. 끝나면 바꾼 페이지 목록과 확신이 낮은 부분만 짧게 보고해.
```
