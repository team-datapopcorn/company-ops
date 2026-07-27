# 디자인 시스템

`DESIGN.md`는 코딩 에이전트가 읽는 카라멜팝콘 시각 시스템의 정본 규격이다.

## 파일

- `DESIGN.md` — 원본 토큰, 컴포넌트 규칙, 사용 이유, 접근성 가이드
- `tailwind.theme.json` — 생성된 Tailwind용 토큰 내보내기
- `tokens.json` — 생성된 W3C DTCG 토큰 내보내기

## 검사

```bash
npx -y @google/design.md lint design/DESIGN.md
```

## 내보내기 다시 만들기

```bash
npx -y @google/design.md export --format tailwind design/DESIGN.md > design/tailwind.theme.json
npx -y @google/design.md export --format dtcg design/DESIGN.md > design/tokens.json
```

먼저 원본 `DESIGN.md`를 수정한다. 생성된 JSON은 내보내기 결과이며 디자인 시스템의 정본이 아니다.
