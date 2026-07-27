# 카라멜팝콘 Company Ops Template

가상의 회사 **카라멜팝콘**을 예시로 만든 공개 회사 운영 Markdown 템플릿. 강의·워크숍·사내 운영 시스템 설계 실습용이다.

> 실제 회사명, 고객 정보, 계약, 가격, 계정, 비밀값을 포함하지 않는다.

## Claude Code 플러그인 설치

이 저장소는 Claude Code marketplace로 등록할 수 있다. 아래 명령을 Claude Code 세션에서 실행한다.

```text
/plugin marketplace add team-datapopcorn/company-ops
/plugin install caramel-popcorn-company-ops@company-ops
```

설치 뒤에는 아래처럼 운영체계 실습을 시작한다.

```text
/caramel-popcorn-company-ops:company-ops 우리 팀의 주간 운영 리뷰와 역할 문서를 시작해줘
```

> Plugin은 운영체계 설정을 안내한다. 실제 Markdown 템플릿을 쓰려면 이 저장소를 Fork 또는 Template으로 복제한다.

## 시작하기

1. 이 저장소를 Fork 또는 Template으로 복제한다.
2. `카라멜팝콘`을 자신의 조직명으로 바꾼다.
3. `TEMPLATE-GUIDE.md` 순서대로 실제 운영 정본과 담당자를 연결한다.
4. 확정되지 않은 값은 `draft` 또는 `확인 필요`로 남긴다.

## 구조

- `_회사규칙/` — 가격 · 도구 · 브랜드 · 소통 · 전략 · 조직 · 플레이북
- `_온보딩/` — 새 팀원/협업자 시작 문서
- `_전사룰/` — 정본, 보안, 개인정보, 외부발송 공통 규칙
- `_리포트/` — 일일·주간·월간·사고 보고 템플릿
- `_프로젝트/` — 프로젝트 시작·종료·문서 변경 템플릿
- `_정리함/` — 폐기 전 참고 자료
- `design/` — `DESIGN.md` 원본 및 Tailwind/DTCG 토큰 export
- `company-ops-skill/` — marketplace 설치용 Claude Code plugin

## 운영 원칙

`전략 → 프로젝트 판단 → 작업 보드 → 산출물 저장소 → 보고 → 회고 → 규칙 갱신`

작업 상태는 하나의 작업 보드, 코드/문서는 하나의 버전 관리 저장소, 대용량 파일은 하나의 파일 저장소를 정본으로 정해 중복을 줄인다.

## 라이선스

[MIT](./LICENSE). 교육·상업 프로젝트에 자유롭게 사용 가능. 상표·실제 고객 정보는 포함하지 않는다.
