# Query 프롬프트

```text
llm-wiki/wiki/index.md 부터 읽고 이 질문에 답해: <질문>

- 답의 근거 페이지와 원문 경로(raw/...)를 같이 적어.
- decision_status: proposed 면 "확정 아님", lifecycle 이 dormant/done 이면 "지금은 안 함"을 답에 넣어.
- "지금" 상태를 묻는 질문이면 wiki/source-of-truth-map.md 의 정본을 다시 확인하라고 말해. 위키 값만으로 단정하지 마.
- 위키에 없으면 "위키에 없다"고 답하고, 수집 사각지대에 해당하는지 확인해. "없었다"고 하지 마.
- 이 답이 다시 쓰일 만하면 새 페이지로 넣고 log.md 에 query 한 줄을 추가해.
```
