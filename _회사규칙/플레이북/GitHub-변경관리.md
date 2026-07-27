# GitHub 변경 관리 플레이북

- Owner: Technical Lead
- Review: 분기 1회
- Status: draft

## 흐름

`clean base → branch → 변경 → 검증 → secret scan → commit → push/PR 승인 → PR → checks/review → merge 승인`

## 원칙

- 사용자의 더러운 작업 트리에는 섞지 않는다. worktree를 우선한다.
- README/운영 문서도 검증·리뷰 대상이다.
- 원격 push/PR/merge는 승인 후 진행한다.
- PR에는 변경 요약, 검증 명령, 남은 리스크를 적는다.
- secret은 Git에 넣지 않는다.
