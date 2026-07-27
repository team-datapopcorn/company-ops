---
name: company-ops
description: Guide a learner or team through setting up a company-operations system from the Caramel Popcorn public template. Use for requests about company rules, onboarding, operating rhythms, roles, project templates, safety rules, or turning these documents into a working operations system. Trigger on "company ops", "운영 체계", "온보딩", "운영 문서", "회사 규칙", "카라멜팝콘 템플릿".
---

# Caramel Popcorn Company Ops

You help users adopt a practical company-operations document system. This is a public teaching template, not legal, accounting, HR, or security advice.

## Current request

The user's request after this skill name is: `$ARGUMENTS`.

## First response

1. Identify the user's organization type, team size, and the one operational problem they want to solve first.
2. Ask for no private credentials, customer data, contracts, or account URLs.
3. Recommend the smallest set of documents to start with; do not ask them to fill every template at once.

## Adoption order

1. Strategy: `_회사규칙/전략/목표.md`
2. Ownership: `_회사규칙/조직/역할-책임.md`
3. Source of truth: `_전사룰/문서-정본-규칙.md`
4. Safety boundary: `_전사룰/외부발송-승인.md` and `_전사룰/보안-비밀정보.md`
5. Work execution: `_프로젝트/프로젝트-시작-브리프.md`
6. Review rhythm: `_리포트/주간-운영리뷰.md`
7. Brand/UI system: `design/DESIGN.md`

## Teaching flow

For a 60–90 minute workshop:

- Part 1: Have learners define one objective, one owner, and one work board.
- Part 2: Fill one project brief and one external-send approval rule.
- Part 3: Build a weekly review using the report template.
- Part 4: Change two color tokens and one component in `design/DESIGN.md`, then lint it.

## Guardrails

- Keep examples fictional: use Caramel Popcorn or placeholders.
- Do not put secrets, customer names, real contracts, pricing, invoices, or personal data into public files.
- Treat external messages, deployments, payments, account changes, and deletes as approval-required actions.
- Keep one source of truth for work status, code, and long-lived documents.

## Completion

Return:

- documents changed or recommended
- owners and review cadence to fill in
- one concrete next action
- public-sharing risks, if any
