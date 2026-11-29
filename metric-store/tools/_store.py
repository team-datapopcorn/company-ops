"""메트릭스토어 공용 — 정의 읽기, 데이터 읽기, 계산."""
from __future__ import annotations

import csv
import datetime as dt
import re
from pathlib import Path

from _yamlish import load

ROOT = Path(__file__).resolve().parent.parent
STATUSES = {"draft", "certified", "deprecated"}
TYPES = {"simple", "ratio", "derived", "custom"}
AGGS = {"count", "count_distinct", "sum", "avg", "min", "max"}
UNITS = {"count", "percent", "krw", "days", "hours"}
GRAINS = {"day", "week", "month", "quarter"}
SENS = {"public", "internal", "restricted"}
FILTER = re.compile(r"^\s*(\w+)\s*(==|!=|not in|in)\s*(.+?)\s*$")
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def load_datasets(root: Path = ROOT) -> dict:
    return (load(root / "semantic" / "datasets.yaml") or {}).get("datasets", {})


def load_metrics(root: Path = ROOT) -> dict:
    out = {}
    for p in sorted((root / "metrics").rglob("*.yaml")):
        d = load(p) or {}
        d["_path"] = p
        out[d.get("id") or p.stem] = d
    return out


def parse_filter(expr: str):
    m = FILTER.match(expr)
    if not m:
        raise ValueError(f"필터 형식: 'col == v' / 'col != v' / 'col in [a, b]' → {expr}")
    col, op, val = m.groups()
    if op in ("in", "not in"):
        val = val.strip()
        if not (val.startswith("[") and val.endswith("]")):
            raise ValueError(f"in 은 [a, b] 리스트가 필요 → {expr}")
        vals = [v.strip().strip("\"'") for v in val[1:-1].split(",") if v.strip()]
        return col, op, vals
    return col, op, val.strip().strip("\"'")


def _match(row, filters):
    for col, op, val in filters:
        x = str(row.get(col, "")).strip()
        if op == "==" and x.lower() != str(val).lower():
            return False
        if op == "!=" and x.lower() == str(val).lower():
            return False
        if op == "in" and x not in val:
            return False
        if op == "not in" and x in val:
            return False
    return True


def parse_time(s: str) -> dt.date:
    s = s.strip()
    if "T" in s:
        return dt.datetime.fromisoformat(s).date()  # 원천이 KST 로 기록돼 있다는 계약(datasets.yaml timezone)
    return dt.date.fromisoformat(s)


def period_key(d: dt.date, grain: str) -> str:
    if grain == "day":
        return d.isoformat()
    if grain == "week":
        y, w, _ = d.isocalendar()
        return f"{y}-W{w:02d}"
    if grain == "month":
        return f"{d.year}-{d.month:02d}"
    if grain == "quarter":
        return f"{d.year}-Q{(d.month - 1) // 3 + 1}"
    raise ValueError(grain)


class Restricted(Exception):
    pass


def compute(mid, metrics, datasets, grain, start=None, end=None, by=None, root: Path = ROOT, _seen=None):
    """{(period, dim): value} 와 원천 행 수를 돌려준다."""
    _seen = _seen or set()
    if mid in _seen:
        raise ValueError(f"순환 참조: {mid}")
    _seen = _seen | {mid}
    m = metrics[mid]
    t = m.get("type")
    if t == "simple":
        ds = datasets[m["dataset"]]
        if ds.get("access") == "restricted" or m.get("sensitivity") == "restricted":
            raise Restricted(f"{mid}: 권한 제한 지표다. 정본({ds.get('owner')})에서만 계산한다")
        filters = [parse_filter(f) for f in (m.get("filters") or [])]
        agg = m["measure"]["agg"]
        col = m["measure"]["column"]
        buckets, rows_used = {}, 0
        with open(root / ds["file"], encoding="utf-8") as f:
            for row in csv.DictReader(f):
                d = parse_time(row[m["time"]])
                if (start and d < start) or (end and d > end):
                    continue
                if not _match(row, filters):
                    continue
                rows_used += 1
                key = (period_key(d, grain), row.get(by, "") if by else "")
                buckets.setdefault(key, []).append(row.get(col))
        out = {}
        for k, vals in buckets.items():
            if agg == "count":
                out[k] = len(vals)
            elif agg == "count_distinct":
                out[k] = len(set(vals))
            else:
                nums = [float(v) for v in vals if v not in (None, "")]
                out[k] = {"sum": sum, "min": min, "max": max}.get(agg, lambda x: sum(x) / len(x))(nums) if nums else None
        return out, rows_used
    if t == "ratio":
        num, rn = compute(m["numerator"], metrics, datasets, grain, start, end, by, root, _seen)
        den, rd = compute(m["denominator"], metrics, datasets, grain, start, end, by, root, _seen)
        out = {}
        for k in sorted(set(num) | set(den)):
            n, d = num.get(k, 0) or 0, den.get(k, 0) or 0
            out[k] = (n / d) if d else None
        return out, rn + rd
    if t == "derived":
        names = sorted(set(IDENT.findall(m["expr"])))
        parts, rows = {}, 0
        for nm in names:
            parts[nm], r = compute(nm, metrics, datasets, grain, start, end, by, root, _seen)
            rows += r
        keys = sorted(set().union(*[set(v) for v in parts.values()])) if parts else []
        out = {}
        for k in keys:
            env = {nm: (parts[nm].get(k) or 0) for nm in names}
            out[k] = eval(m["expr"], {"__builtins__": {}}, env)  # 식은 지표 이름과 + - * / 만 (lint 가 검사)
        return out, rows
    raise ValueError(f"{mid}: type '{t}' 는 이 도구로 계산하지 않는다 ({m.get('definition_note', '정의 메모 없음')})")
