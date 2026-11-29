#!/usr/bin/env python3
"""메트릭스토어 정의 검사 — 파이썬 표준 라이브러리만.

  python3 tools/metric_lint.py            # metric-store/ 안에서
  python3 tools/metric_lint.py --strict   # 경고도 실패로

오류: 필수 필드 · 파일명=id · 값 범위 · 참조(데이터셋·컬럼·지표) · 순환 · 인증 조건 · 폐기 조건 · 위키 결정 링크
경고: 초안 지표 · 정의는 있는데 데이터 파일이 없음 · 기대 범위 없음
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _store import (AGGS, GRAINS, IDENT, ROOT, SENS, STATUSES, TYPES, UNITS,  # noqa: E402
                    load_datasets, load_metrics, parse_filter)

BASE = ["id", "name", "description", "owner", "status", "version", "type", "unit", "grain", "sensitivity", "updated", "changelog"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    root = Path(a.root)
    errors, warns = [], []
    try:
        datasets = load_datasets(root)
    except Exception as e:  # noqa: BLE001
        print(f"✗ semantic/datasets.yaml 을 읽을 수 없다: {e}")
        return 1
    headers = {}
    for name, ds in datasets.items():
        for f in ("description", "primary_key", "time_columns", "owner", "columns"):
            if not ds.get(f):
                errors.append(f"[데이터셋] {name}: '{f}' 가 없다")
        if ds.get("access") == "restricted":
            continue
        p = root / str(ds.get("file"))
        if not ds.get("file") or not p.exists():
            warns.append(f"[데이터셋] {name}: 데이터 파일이 없다 ({ds.get('file')})")
            continue
        with open(p, encoding="utf-8") as fh:
            headers[name] = next(csv.reader(fh))
        for c in ds.get("columns") or {}:
            if c not in headers[name]:
                errors.append(f"[데이터셋] {name}: 정의한 컬럼 '{c}' 가 파일 헤더에 없다")

    try:
        metrics = load_metrics(root)
    except Exception as e:  # noqa: BLE001
        print(f"✗ 지표 정의를 읽을 수 없다: {e}")
        return 1
    wiki = root.parent / "llm-wiki" / "wiki"
    wiki_slugs = {p.stem for p in wiki.rglob("*.md")} if wiki.exists() else None

    for mid, m in metrics.items():
        rel = m["_path"].relative_to(root).as_posix()
        for f in BASE:
            if m.get(f) in (None, "", []) and not (f == "version" and m.get(f) == 0):
                errors.append(f"[필수] {rel}: '{f}' 가 없다")
        if m.get("id") != m["_path"].stem:
            errors.append(f"[id] {rel}: 파일 이름과 id 가 다르다")
        if m.get("id") and not re.fullmatch(r"[a-z][a-z0-9_]*", m["id"]):
            errors.append(f"[id] {rel}: id 는 영어 소문자·숫자·밑줄 (지표 이름은 name 에 한국어로)")
        st, t = m.get("status"), m.get("type")
        if st not in STATUSES:
            errors.append(f"[값] {rel}: status '{st}'")
        if t not in TYPES:
            errors.append(f"[값] {rel}: type '{t}'")
        if m.get("unit") not in UNITS:
            errors.append(f"[값] {rel}: unit '{m.get('unit')}' (허용 {sorted(UNITS)})")
        if m.get("sensitivity") not in SENS:
            errors.append(f"[값] {rel}: sensitivity '{m.get('sensitivity')}'")
        for g in m.get("grain") or []:
            if g not in GRAINS:
                errors.append(f"[값] {rel}: grain '{g}'")
        cl = m.get("changelog") or []
        if cl and not str(cl[0]).startswith(f"v{m.get('version')} "):
            errors.append(f"[변경 이력] {rel}: changelog 첫 줄이 현재 버전 v{m.get('version')} 로 시작하지 않는다 — 정의를 바꾸면 버전도 올린다")

        if t == "simple":
            ds = m.get("dataset")
            if ds not in datasets:
                errors.append(f"[참조] {rel}: 없는 데이터셋 '{ds}'")
            else:
                d = datasets[ds]
                meas = m.get("measure") or {}
                if meas.get("agg") not in AGGS:
                    errors.append(f"[값] {rel}: measure.agg '{meas.get('agg')}'")
                cols = set((d.get("columns") or {}).keys())
                if meas.get("column") not in cols:
                    errors.append(f"[참조] {rel}: measure.column '{meas.get('column')}' 이 {ds} 에 없다")
                if m.get("time") not in (d.get("time_columns") or []):
                    errors.append(f"[참조] {rel}: time '{m.get('time')}' 은 {ds} 의 time_columns 가 아니다")
                for flt in m.get("filters") or []:
                    try:
                        col, _, _ = parse_filter(flt)
                        if col not in cols:
                            errors.append(f"[참조] {rel}: 필터 컬럼 '{col}' 이 {ds} 에 없다")
                    except ValueError as e:
                        errors.append(f"[필터] {rel}: {e}")
                for dim in m.get("dimensions") or []:
                    if dim not in cols:
                        errors.append(f"[참조] {rel}: 차원 '{dim}' 이 {ds} 에 없다")
                if d.get("access") == "restricted" and m.get("sensitivity") != "restricted":
                    errors.append(f"[민감도] {rel}: 권한 제한 데이터셋을 읽는데 sensitivity 가 restricted 가 아니다")
        elif t == "ratio":
            for side in ("numerator", "denominator"):
                ref = m.get(side)
                if ref not in metrics:
                    errors.append(f"[참조] {rel}: {side} '{ref}' 지표가 없다")
                    continue
                if metrics[ref].get("status") == "deprecated" and st != "deprecated":
                    errors.append(f"[참조] {rel}: {side} 가 폐기된 지표 '{ref}' 를 쓴다")
                missing = set(m.get("dimensions") or []) - set(metrics[ref].get("dimensions") or [])
                if missing:
                    errors.append(f"[차원] {rel}: 차원 {sorted(missing)} 이 {side} '{ref}' 에 없다 — 비율은 양쪽이 같은 차원을 가져야 한다")
            if m.get("numerator") == m.get("denominator"):
                errors.append(f"[참조] {rel}: 분자와 분모가 같다")
        elif t == "derived":
            expr = str(m.get("expr") or "")
            if not re.fullmatch(r"[A-Za-z0-9_\s+\-*/().]+", expr):
                errors.append(f"[식] {rel}: expr 에는 지표 이름과 + - * / ( ) 만 쓴다")
            for nm in set(IDENT.findall(expr)):
                if nm not in metrics:
                    errors.append(f"[참조] {rel}: expr 의 '{nm}' 지표가 없다")
        elif t == "custom":
            if st == "certified":
                errors.append(f"[인증] {rel}: custom 지표는 계산 정의가 없어 인증할 수 없다")
            if not m.get("definition_note"):
                errors.append(f"[필수] {rel}: custom 지표는 definition_note 가 필요하다")

        if st == "certified":
            if not m.get("valid_range"):
                errors.append(f"[인증] {rel}: certified 는 valid_range(기대 범위)가 필요하다 — 감시·게이트가 쓴다")
            if not m.get("decision"):
                errors.append(f"[인증] {rel}: certified 는 위키 결정 링크(decision)가 필요하다")
            if (m.get("version") or 0) < 1:
                errors.append(f"[인증] {rel}: certified 는 version 1 이상")
        if st == "deprecated":
            rb = m.get("replaced_by") or []
            if not rb:
                errors.append(f"[폐기] {rel}: deprecated 는 replaced_by 가 필요하다")
            for r in rb:
                if r not in metrics:
                    errors.append(f"[폐기] {rel}: replaced_by '{r}' 지표가 없다")
        if st == "draft":
            warns.append(f"[초안] {rel}: 보고서·게시물에 쓰지 않는다")
        dec = m.get("decision")
        if dec and wiki_slugs is not None:
            mm = re.fullmatch(r"\[\[([^\[\]]+)\]\]", str(dec))
            if not mm:
                errors.append(f"[위키] {rel}: decision 은 \"[[위키-슬러그]]\" 형식")
            elif mm.group(1) not in wiki_slugs:
                errors.append(f"[위키] {rel}: 위키에 '{mm.group(1)}' 페이지가 없다")
        rng = m.get("valid_range") or {}
        if rng and rng.get("min") is not None and rng.get("max") is not None and rng["min"] > rng["max"]:
            errors.append(f"[값] {rel}: valid_range min > max")

    # 순환 참조
    def deps(mid):
        m = metrics.get(mid) or {}
        if m.get("type") == "ratio":
            return [m.get("numerator"), m.get("denominator")]
        if m.get("type") == "derived":
            return IDENT.findall(str(m.get("expr") or ""))
        return []

    def visit(mid, path):
        if mid in path:
            errors.append(f"[순환] {' → '.join(path + [mid])}")
            return
        for d in deps(mid):
            if d in metrics:
                visit(d, path + [mid])

    for mid in metrics:
        visit(mid, [])

    cert = sum(1 for m in metrics.values() if m.get("status") == "certified")
    print(f"metric-store lint · 지표 {len(metrics)}개 (인증 {cert}) · 데이터셋 {len(datasets)}개 · 오류 {len(errors)} · 경고 {len(warns)}")
    for e in errors:
        print("  ✗", e)
    for w in warns:
        print("  !", w)
    if errors or (a.strict and warns):
        return 1
    print("  ✓ 통과")
    return 0


if __name__ == "__main__":
    sys.exit(main())
