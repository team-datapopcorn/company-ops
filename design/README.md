# Design System

`DESIGN.md` is the normative Caramel Popcorn visual-system specification for coding agents.

## Files

- `DESIGN.md` — source tokens, component rules, rationale, and accessibility guidance
- `tailwind.theme.json` — generated Tailwind-oriented token export
- `tokens.json` — generated W3C DTCG token export

## Validate

```bash
npx -y @google/design.md lint design/DESIGN.md
```

## Regenerate exports

```bash
npx -y @google/design.md export --format tailwind design/DESIGN.md > design/tailwind.theme.json
npx -y @google/design.md export --format dtcg design/DESIGN.md > design/tokens.json
```

Update the source `DESIGN.md` first. Generated JSON is an export, not the design-system source of truth.
