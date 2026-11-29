#!/usr/bin/env python3
"""LLM-wiki 검사 도구 — 파이썬 표준 라이브러리만 쓴다.

사용:
  python3 tools/wiki_lint.py              # llm-wiki/ 안에서 실행
  python3 tools/wiki_lint.py --root path  # 다른 위키 루트
  python3 tools/wiki_lint.py --strict     # 경고도 실패로

오류(exit 1): 프론트매터 · 필수 필드 · 끊긴 링크 · 없는 원문 경로 · index 누락 · log 형식 · 민감정보
            · metrics: 에 적은 지표 id 가 ../metric-store 에 없음
경고: 고아 페이지 · 누락 개념 후보 · 원문(raw/)의 민감정보
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

SPECIAL = {"index.md", "log.md"}  # 프론트매터 없이 두는 운영 파일
TYPES = {"decision", "concept", "entity", "project"}
STATUS = {"active", "stale", "superseded"}
DECISION_STATUS = {"confirmed", "proposed"}
LIFECYCLE = {"planned", "running", "paused", "dormant", "done", "cancelled"}
REQUIRED = {
    "decision": ["decision_status"],
    "project": ["lifecycle", "period"],
    "concept": [],
    "entity": [],
}
BASE_REQUIRED = ["title", "type", "status", "updated"]
TYPE_DIR = {"decision": "decisions", "concept": "concepts", "entity": "entities", "project": "projects"}

WIKILINK = re.compile(r"\[\[([^\[\]|#]+)(?:[|#][^\[\]]*)?\]\]")
LOG_LINE = re.compile(r"^## \[(\d{4}-\d{2}-\d{2})\] (ingest|query|lint|verify|schema) \| .+")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PERIOD = re.compile(r"^\d{4}-\d{2}-\d{2}(\.\.\d{4}-\d{2}-\d{2})?$")

SENSITIVE = [
    ("이메일", re.compile(r"[A-Za-z0-9._%+-]+@(?!example\.(?:com|org|net)\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("휴대폰번호", re.compile(r"\b01[016789][-. ]?\d{3,4}[-. ]?\d{4}\b")),
    ("주민등록번호", re.compile(r"\b\d{6}-[1-4]\d{6}\b")),
    ("API 키", re.compile(r"\b(?:sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|xox[abpr]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{30,})")),
    ("비밀번호 값", re.compile(r"(?i)\b(?:password|passwd|비밀번호)\s*[:=]\s*\S{4,}")),
]


def strip_code(text: str) -> str:
    """코드 블록과 인라인 코드는 링크·민감정보 검사에서 뺀다."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def parse_value(raw: str):
    raw = raw.strip()
    if raw.startswith("[["):
        raise ValueError("위키링크는 [\"[[a]]\", \"[[b]]\"] 처럼 인용한 리스트로 쓴다 (지금 값은 YAML이 아니다)")
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        if not inner:
            return []
        items, buf, quote = [], "", None
        for ch in inner:
            if quote:
                if ch == quote:
                    quote = None
                else:
                    buf += ch
            elif ch in "\"'":
                quote = ch
            elif ch == ",":
                items.append(buf.strip())
                buf = ""
            else:
                buf += ch
        if quote:
            raise ValueError("따옴표가 닫히지 않았다")
        items.append(buf.strip())
        for it in items:
            if it.startswith("[[") and not it.endswith("]]"):
                raise ValueError(f"위키링크 항목이 깨졌다: {it}")
        return [i for i in items if i]
    if raw[:1] in "\"'":
        if len(raw) < 2 or raw[-1] != raw[0]:
            raise ValueError("따옴표가 닫히지 않았다")
        return raw[1:-1]
    if " #" in raw:
        raw = raw.split(" #", 1)[0].strip()  # YAML 주석
    return raw


def parse_frontmatter(text: str):
    if not text.startswith("---\n"):
        return None, text, "프론트매터가 없다 (첫 줄이 --- 여야 한다)"
    end = text.find("\n---", 4)
    if end == -1:
        return None, text, "프론트매터가 닫히지 않았다"
    block = text[4:end]
    body = text[end + 4 :]
    data, key = {}, None
    for n, line in enumerate(block.splitlines(), start=2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("  - ") or line.startswith("- "):
            if key is None or not isinstance(data.get(key), list):
                return None, body, f"{n}행: 키 없는 리스트 항목"
            data[key].append(str(parse_value(line.split("- ", 1)[1])))
            continue
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):(.*)$", line)
        if not m:
            return None, body, f"{n}행: 'key: value' 형식이 아니다 → {line.strip()[:40]}"
        key, rest = m.group(1), m.group(2)
        try:
            data[key] = parse_value(rest) if rest.strip() else []
        except ValueError as e:
            return None, body, f"{n}행 {key}: {e}"
    return data, body, None


def main() -> int:
    ap = argparse.ArgumentParser(description="LLM-wiki lint")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--strict", action="store_true", help="경고도 실패로 본다")
    args = ap.parse_args()

    root = Path(args.root)
    wiki = root / "wiki"
    raw = root / "raw"
    errors, warnings = [], []

    pages = {}
    for p in sorted(wiki.rglob("*.md")):
        rel = p.relative_to(root).as_posix()
        if p.stem in pages:
            errors.append(f"[중복 슬러그] {rel} 와 {pages[p.stem]['rel']} 의 파일 이름이 같다")
        pages[p.stem] = {"path": p, "rel": rel, "text": p.read_text(encoding="utf-8")}

    if "index" not in pages:
        errors.append("[index] wiki/index.md 가 없다")
    if "log" not in pages:
        errors.append("[log] wiki/log.md 가 없다")

    ms = root.parent / "metric-store" / "metrics"
    metric_ids = {p.stem for p in ms.rglob("*.yaml")} if ms.exists() else None

    inbound = defaultdict(set)
    emphasis = defaultdict(set)
    for slug, pg in pages.items():
        text = pg["text"]
        if pg["path"].name in SPECIAL:
            body = text
            fm = None
        else:
            fm, body, err = parse_frontmatter(text)
            if err:
                errors.append(f"[프론트매터] {pg['rel']}: {err}")
                continue
            pg["fm"] = fm
            for f in BASE_REQUIRED:
                if not fm.get(f):
                    errors.append(f"[필수 필드] {pg['rel']}: '{f}' 가 없다")
            t = fm.get("type")
            if t not in TYPES:
                errors.append(f"[타입] {pg['rel']}: type '{t}' 는 {sorted(TYPES)} 중 하나여야 한다")
            else:
                for f in REQUIRED[t]:
                    if not fm.get(f):
                        errors.append(f"[필수 필드] {pg['rel']}: {t} 페이지는 '{f}' 가 있어야 한다")
                parent = pg["path"].parent.name
                if parent != "wiki" and parent != TYPE_DIR[t]:
                    errors.append(f"[폴더] {pg['rel']}: {t} 페이지는 wiki/{TYPE_DIR[t]}/ 에 둔다")
            if fm.get("status") and fm["status"] not in STATUS:
                errors.append(f"[값] {pg['rel']}: status '{fm['status']}'")
            if fm.get("decision_status") and fm["decision_status"] not in DECISION_STATUS:
                errors.append(f"[값] {pg['rel']}: decision_status '{fm['decision_status']}'")
            if fm.get("lifecycle") and fm["lifecycle"] not in LIFECYCLE:
                errors.append(f"[값] {pg['rel']}: lifecycle '{fm['lifecycle']}'")
            if fm.get("period") and not PERIOD.match(str(fm["period"])):
                errors.append(f"[값] {pg['rel']}: period 는 YYYY-MM-DD 또는 YYYY-MM-DD..YYYY-MM-DD")
            if fm.get("updated") and not DATE.match(str(fm["updated"])):
                errors.append(f"[값] {pg['rel']}: updated 는 YYYY-MM-DD")
            srcs = fm.get("sources") or []
            if not isinstance(srcs, list):
                srcs = [srcs]
            if not srcs:
                errors.append(f"[출처] {pg['rel']}: sources 가 비었다 — 출처 없는 문장 금지")
            for s in srcs:
                if s.startswith("raw/") and not (root / s).exists():
                    errors.append(f"[출처] {pg['rel']}: 없는 원문 경로 {s}")
            mets = fm.get("metrics") or []
            if not isinstance(mets, list):
                errors.append(f"[지표] {pg['rel']}: metrics 는 리스트여야 한다")
                mets = []
            if mets and metric_ids is None:
                warnings.append(f"[지표] {pg['rel']}: metrics 를 썼지만 ../metric-store 가 없어 대조하지 못했다")
            for mid in mets if metric_ids is not None else []:
                if mid not in metric_ids:
                    errors.append(f"[지표] {pg['rel']}: 메트릭스토어에 없는 지표 id '{mid}'")
            links = fm.get("links") or []
            if not isinstance(links, list):
                errors.append(f"[링크] {pg['rel']}: links 는 리스트여야 한다")
                links = []
            for l in links:
                m = re.fullmatch(r"\[\[([^\[\]]+)\]\]", l)
                if not m:
                    errors.append(f"[링크] {pg['rel']}: links 항목은 [[슬러그]] 하나만 → {l}")
                elif m.group(1) not in pages:
                    errors.append(f"[끊긴 링크] {pg['rel']}: frontmatter → [[{m.group(1)}]]")

        clean = strip_code(body)
        for target in WIKILINK.findall(clean):
            target = target.strip()
            if target not in pages:
                errors.append(f"[끊긴 링크] {pg['rel']}: 본문 → [[{target}]]")
            elif slug not in ("index",) and target != slug:
                inbound[target].add(slug)
        if pg["path"].name not in SPECIAL:
            for term in re.findall(r"\*\*([^*\n]{2,30})\*\*", clean):
                emphasis[term.strip()].add(slug)
        for label, rx in SENSITIVE:
            for m in rx.finditer(clean):
                errors.append(f"[민감정보] {pg['rel']}: {label} 의심 → {m.group(0)[:3]}…")

    content = [s for s, pg in pages.items() if pg["path"].name not in SPECIAL]
    index_text = pages.get("index", {}).get("text", "")
    listed = set(t.strip() for t in WIKILINK.findall(index_text))
    for s in content:
        if s not in listed:
            errors.append(f"[index 누락] {pages[s]['rel']} 가 index.md 에 없다")
        if not inbound.get(s):
            warnings.append(f"[고아] {pages[s]['rel']}: 다른 본문에서 들어오는 링크가 0 (index 는 링크로 치지 않는다)")

    if "log" in pages:
        for n, line in enumerate(pages["log"]["text"].splitlines(), 1):
            if line.startswith("## ") and not LOG_LINE.match(line):
                errors.append(f"[log 형식] wiki/log.md {n}행: '## [YYYY-MM-DD] 동작 | 내용' 이 아니다")
        dates = [m.group(1) for m in map(LOG_LINE.match, pages["log"]["text"].splitlines()) if m]
        if dates != sorted(dates):
            errors.append("[log 형식] wiki/log.md: 날짜가 거꾸로다 — 아래에 추가만 한다")

    titles = {pg.get("fm", {}).get("title", "") for pg in pages.values()}
    for term, where in sorted(emphasis.items()):
        if len(where) >= 3 and term not in pages and term not in titles:
            warnings.append(f"[누락 개념 후보] '{term}' 가 {len(where)}개 페이지에서 강조되는데 전용 페이지가 없다")

    if raw.exists():
        for p in sorted(raw.rglob("*")):
            if p.is_file() and p.suffix in {".md", ".txt"}:
                t = strip_code(p.read_text(encoding="utf-8", errors="ignore"))
                for label, rx in SENSITIVE:
                    if rx.search(t):
                        warnings.append(f"[원문 민감정보] {p.relative_to(root).as_posix()}: {label} 의심 — 위키로 옮기지 말고 회전 판단은 사람이")

    print(f"LLM-wiki lint · 페이지 {len(content)}개 · 오류 {len(errors)} · 경고 {len(warnings)}")
    for e in errors:
        print("  ✗", e)
    for w in warnings:
        print("  !", w)
    if errors or (args.strict and warnings):
        return 1
    print("  ✓ 통과")
    return 0


if __name__ == "__main__":
    sys.exit(main())
