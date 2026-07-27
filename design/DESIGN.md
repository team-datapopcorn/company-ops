---
version: alpha
name: Caramel Popcorn
description: Warm caramel clarity for a practical, people-first operations company.
colors:
  primary: "#2B1B14"
  secondary: "#6E5548"
  accent: "#9C3D0C"
  background: "#FFF9F3"
  surface: "#FFFFFF"
  positive: "#1F6B4F"
  warning: "#8A4B00"
  danger: "#A02626"
  inverse: "#FFFFFF"
typography:
  h1:
    fontFamily: Pretendard, "Noto Sans KR", sans-serif
    fontSize: 2.5rem
    fontWeight: 800
    lineHeight: 1.15
    letterSpacing: "-0.03em"
  h2:
    fontFamily: Pretendard, "Noto Sans KR", sans-serif
    fontSize: 1.5rem
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: "-0.02em"
  body-md:
    fontFamily: Pretendard, "Noto Sans KR", sans-serif
    fontSize: 1rem
    fontWeight: 400
    lineHeight: 1.6
    letterSpacing: "0em"
  label-sm:
    fontFamily: Pretendard, "Noto Sans KR", sans-serif
    fontSize: 0.75rem
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: "0.04em"
rounded:
  sm: 6px
  md: 12px
  lg: 20px
spacing:
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 40px
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.inverse}"
    typography: "{typography.body-md}"
    rounded: "{rounded.md}"
    padding: 12px
  button-primary-hover:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.inverse}"
    typography: "{typography.body-md}"
    rounded: "{rounded.md}"
    padding: 12px
  button-secondary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.inverse}"
    typography: "{typography.body-md}"
    rounded: "{rounded.md}"
    padding: 12px
  card-default:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    rounded: "{rounded.lg}"
    padding: 24px
  badge-positive:
    backgroundColor: "{colors.positive}"
    textColor: "{colors.inverse}"
    typography: "{typography.label-sm}"
    rounded: "{rounded.sm}"
    padding: 4px
  badge-warning:
    backgroundColor: "{colors.warning}"
    textColor: "{colors.inverse}"
    typography: "{typography.label-sm}"
    rounded: "{rounded.sm}"
    padding: 4px
  badge-danger:
    backgroundColor: "{colors.danger}"
    textColor: "{colors.inverse}"
    typography: "{typography.label-sm}"
    rounded: "{rounded.sm}"
    padding: 4px
---

## Overview

카라멜팝콘은 따뜻하지만 흐리지 않은 운영 시스템을 지향한다. 밝은 크림 배경 위에 짙은 브라운 텍스트를 두고, 카라멜 오렌지는 한 화면의 가장 중요한 행동에만 사용한다.

## Colors

- **Primary:** 핵심 텍스트, 제목, 안정적인 배경.
- **Accent:** 한 화면의 최우선 CTA, 핵심 상태 강조. 장식용으로 남용하지 않는다.
- **Background / Surface:** 종이 같은 따뜻한 바탕과 읽기 쉬운 카드 대비.
- **Positive / Warning / Danger:** 상태의 의미를 전달할 때만 쓴다. 색상만으로 상태를 전달하지 않는다.

## Typography

한국어 우선 산세리프를 사용한다. 제목은 조밀하고 단단하게, 본문은 충분한 행간으로 읽기 쉽게 만든다. 본문 최소 크기는 16px이며, 숫자·코드·약어는 문맥을 설명한다.

## Layout

- 콘텐츠 최대 폭: 1120px
- 기본 페이지 여백: 모바일 16px, 데스크톱 40px
- 정보 블록 간 기본 간격: `{spacing.lg}`
- 한 화면에는 하나의 주요 행동만 `button-primary`로 표시한다.

## Elevation & Depth

카드는 얇은 테두리와 넓은 여백을 우선한다. 강한 그림자, 과도한 그라디언트, 입체 효과는 사용하지 않는다. 깊이는 계층이 아니라 정보 묶음을 구분하기 위한 최소한의 수단이다.

## Shapes

버튼은 `{rounded.md}`, 일반 카드는 `{rounded.lg}`를 사용한다. pill 형태는 상태·필터처럼 짧은 분류에만 사용한다.

## Components

- `button-primary`: 제출, 저장, 승인 요청처럼 되돌리기 어렵거나 가장 중요한 행동.
- `button-secondary`: 보조 행동, 이동, 상세 보기.
- `card-default`: 운영 지표, 문서 요약, 체크리스트 묶음.

## Do's and Don'ts

**Do**
- 한 화면에 하나의 시각적 우선순위를 만든다.
- 본문과 배경 대비를 유지한다.
- 아이콘에는 텍스트 라벨 또는 접근 가능한 이름을 붙인다.

**Don't**
- 오렌지 계열을 여러 행동에 동시에 쓰지 않는다.
- 색만으로 오류·성공을 구분하지 않는다.
- 작은 회색 텍스트로 핵심 정보를 숨기지 않는다.
