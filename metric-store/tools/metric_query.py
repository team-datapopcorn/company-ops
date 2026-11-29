#!/usr/bin/env python3
"""메트릭스토어 조회 — 정의된 지표만 계산한다. 파이썬 표준 라이브러리만.

예:
  python3 tools/metric_query.py --list
  python3 tools/metric_query.py --explain application_to_paid_rate
  python3 tools/metric_query.py application_to_paid_rate --grain month
  python3 tools/metric_query.py landing_to_paid_rate --grain month --by channel --from 2026-10-01 --to 2026-11-30
  python3 tools/metric_query.py harness_gate_pass_rate --grain week --by job --json

출력 첫 줄의 「지표 id · 버전 · 상태 · 조회 시각」을 보고서에 같이 붙인다.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _store import Restricted, compute, load_datasets, load_metrics  # noqa: E402

KST = dt.timezone(dt.timedelta(hours=9))


def fmt(v, unit):
    if v is None:
        return "—"
    if unit == "percent":
        return f"{v * 100:.1f}%"
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return f"{v:,}" if isinstance(v, int) else f"{v:,.2f}"


def explain(m, metrics):
    t = m.get("type")
    lines = [f"{m['id']} — {m.get('name')} (v{m.get('version')}, {m.get('status')})", f"  {m.get('description', '')}", f"  담당: {m.get('owner')} · 단위: {m.get('unit')} · 민감도: {m.get('sensitivity')}"]
    if t == "simple":
        f = " AND ".join(m.get("filters") or []) or "(필터 없음)"
        lines.append(f"  계산: {m['measure']['agg']}({m['measure']['column']}) FROM {m['dataset']} WHERE {f}  · 시간 기준 {m['time']}")
    elif t == "ratio":
        lines.append(f"  계산: {m['numerator']} ÷ {m['denominator']}")
        for side in ("numerator", "denominator"):
            s = metrics[m[side]]
            if s.get("type") == "simple":
                lines.append(f"    {side}: {s['measure']['agg']}({s['measure']['column']}) FROM {s['dataset']} WHERE {' AND '.join(s.get('filters') or []) or '-'} · 시간 기준 {s['time']}")
    elif t == "derived":
        lines.append(f"  계산: {m['expr']}")
    else:
        lines.append(f"  계산: 이 도구로 계산하지 않음 — {m.get('definition_note', '')}")
    if m.get("valid_range"):
        lines.append(f"  기대 범위: {m['valid_range'].get('min')} ~ {m['valid_range'].get('max')}")
    for c in m.get("caveats") or []:
        lines.append(f"  주의: {c}")
    if m.get("replaced_by"):
        lines.append(f"  대체 지표: {', '.join(m['replaced_by'])}")
    if m.get("decision"):
        lines.append(f"  결정 맥락: 위키 {m['decision']}")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="metric store query")
    ap.add_argument("metric", nargs="?")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--explain")
    ap.add_argument("--grain", default="month", choices=["day", "week", "month", "quarter"])
    ap.add_argument("--by", help="차원 (정의의 dimensions 중 하나)")
    ap.add_argument("--from", dest="start")
    ap.add_argument("--to", dest="end")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--allow-draft", action="store_true", help="초안 지표도 계산 (탐색용 — 보고서에 쓰지 않는다)")
    a = ap.parse_args()

    metrics, datasets = load_metrics(), load_datasets()
    if a.list:
        for st in ("certified", "draft", "deprecated"):
            for mid, m in sorted(metrics.items()):
                if m.get("status") == st:
                    tag = {"certified": "✔", "draft": "✎", "deprecated": "✗"}[st]
                    print(f"{tag} {mid:34} v{m.get('version')}  {m.get('owner'):8}  {m.get('name')}")
        print("\n✔ 인증(보고서에 써도 됨)  ✎ 초안(쓰지 않음)  ✗ 폐기(대체 지표를 쓴다)")
        return 0
    if a.explain:
        if a.explain not in metrics:
            print(f"정의 없음: {a.explain} — 메트릭스토어에 없는 숫자는 계산하지 않는다", file=sys.stderr)
            return 2
        print(explain(metrics[a.explain], metrics))
        return 0
    if not a.metric:
        ap.print_help()
        return 1
    m = metrics.get(a.metric)
    if not m:
        print(f"정의 없음: {a.metric} — 메트릭스토어에 없는 숫자는 계산하지 않는다. 필요하면 초안 정의부터 만든다.", file=sys.stderr)
        return 2
    if m.get("status") == "deprecated":
        print(f"폐기된 지표다: {a.metric} → 대체: {', '.join(m.get('replaced_by') or [])}", file=sys.stderr)
        return 3
    if m.get("status") == "draft" and not a.allow_draft:
        print(f"초안 지표다: {a.metric} — 보고서에 쓰지 않는다. 탐색용이면 --allow-draft", file=sys.stderr)
        return 3
    if a.by and a.by not in (m.get("dimensions") or []):
        print(f"차원 '{a.by}' 은 {a.metric} 정의에 없다. 쓸 수 있는 차원: {m.get('dimensions')}", file=sys.stderr)
        return 2
    start = dt.date.fromisoformat(a.start) if a.start else None
    end = dt.date.fromisoformat(a.end) if a.end else None
    try:
        values, rows = compute(a.metric, metrics, datasets, a.grain, start, end, a.by)
    except Restricted as e:
        print(f"권한 제한: {e}", file=sys.stderr)
        return 4
    except ValueError as e:
        print(f"계산 안 함: {e}", file=sys.stderr)
        return 2
    now = dt.datetime.now(KST).strftime("%Y-%m-%d %H:%M KST")
    vr = m.get("valid_range") or {}
    out_rows, warns = [], []
    for (period, dim), v in sorted(values.items()):
        flag = ""
        if v is None:
            flag = "분모 0 — 값 없음"
        elif vr and not (vr.get("min", float("-inf")) <= v <= vr.get("max", float("inf"))):
            flag = "기대 범위 밖"
            warns.append(f"{period} {dim}".strip())
        out_rows.append({"period": period, a.by or "all": dim or "전체", "value": v, "flag": flag})
    header = f"{m['id']} v{m.get('version')} · {m.get('status')} · {m.get('name')} · 조회 {now} · 원천 행 {rows}"
    if a.json:
        print(json.dumps({"metric": m["id"], "version": m.get("version"), "status": m.get("status"), "computed_at": now, "grain": a.grain, "by": a.by, "rows": out_rows}, ensure_ascii=False, indent=2))
    else:
        print(header)
        if not out_rows:
            print("  결과 0행 — 0건은 성공이 아니다. 기간·필터·원천 신선도를 확인한다.")
        for r in out_rows:
            dim = "" if not a.by else f"{r[a.by]:<12}"
            print(f"  {r['period']:<9} {dim} {fmt(r['value'], m.get('unit')):>10}  {r['flag']}")
        for c in m.get("caveats") or []:
            print(f"  주의: {c}")
    if warns:
        print(f"⚠ 기대 범위({vr.get('min')}~{vr.get('max')}) 밖: {', '.join(warns)} — 게이트에서 멈추고 원인 확인", file=sys.stderr)
        return 5
    return 0


if __name__ == "__main__":
    sys.exit(main())
