# AI 에이전트 운영

- Owner: Technical Lead / Operations Lead
- Review: 월 1회
- Status: draft

## 역할

AI 에이전트는 조사, 초안, 코드 보조, 문서 정리, 상태 요약을 돕는다. 사람의 판단·승인·대외 책임을 대체하지 않는다.

## 실행 등급

| 등급 | 예시 | 승인 |
| --- | --- | --- |
| Read | 검색, 파일 읽기, 분석 | 사전 승인 불필요 |
| Draft | 문서/메일/코드 초안 | 검토 필요 |
| Local write | 로컬 파일/브랜치 | 범위 확인 |
| External write | 메일 발송, push/PR, 배포 | 명시 승인 |
| Irreversible | 삭제, 결제, 주문 | 정확한 작업별 승인 |

## 로그

중요한 자동화는 입력, 산출물 위치, 실행자, 승인 여부, 실패/복구를 남긴다.
