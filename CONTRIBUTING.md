# 기여 가이드

교육·실습용 템플릿 품질을 높이는 기여를 환영한다.

## 원칙

- 실제 회사, 고객, 수강생, 계약, 계정 정보를 넣지 않는다.
- 문서는 재사용 가능한 규칙·체크리스트·가상 예시 중심으로 쓴다.
- 새 운영 규칙에는 담당, 검토 주기, 상태를 함께 적는다.
- `design/DESIGN.md` 변경은 lint를 통과해야 한다.
- `llm-wiki/` 변경은 `python3 llm-wiki/tools/wiki_lint.py --strict`를 통과해야 한다.
- `metric-store/` 변경은 `python3 metric-store/tools/metric_lint.py`를 통과해야 한다. 지표 정의를 바꾸면 `version`과 `changelog`를 같이 고친다.
- 하네스 문서의 사례는 가상으로 바꾼다. 실제 사고를 옮길 때도 회사·사람·계정·금액을 지운다.

## Pull Request

1. 관련 문서와 `README.md` 링크를 갱신한다.
2. `git diff --check`을 실행한다.
3. 비밀값/실제 고객 정보가 없는지 확인한다. (위키 lint의 민감정보 검사가 일부를 잡는다)
4. 변경 목적과 교육 활용 예시를 PR에 적는다.
