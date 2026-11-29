"""아주 작은 YAML 부분집합 파서 — PyYAML이 있으면 그걸 쓴다.

지원: 들여쓰기(2칸) 중첩 맵, `- 값` 스칼라 리스트, `[a, b]` 인라인 리스트,
따옴표 문자열, 정수·실수·true/false/null, `#` 주석.
지원 안 함: 맵의 리스트, 앵커, 여러 줄 문자열. (이 템플릿의 정의 파일은 이 범위만 쓴다)
"""
from __future__ import annotations

import os
import re

try:  # 실무 환경
    import yaml as _yaml  # type: ignore
except Exception:  # 표준 라이브러리만
    _yaml = None
if os.environ.get("METRIC_STORE_NO_PYYAML"):  # 내장 파서로만 돌려 보기
    _yaml = None


def _scalar(s: str):
    s = s.strip()
    if s == "" or s in ("null", "~"):
        return None
    if s[0] in "\"'" and s[-1] == s[0] and len(s) >= 2:
        return s[1:-1]
    if s.startswith("[") and s.endswith("]"):
        inner = s[1:-1].strip()
        if not inner:
            return []
        out, buf, q = [], "", None
        for ch in inner:
            if q:
                buf += ch
                if ch == q:
                    q = None
            elif ch in "\"'":
                q = ch
                buf += ch
            elif ch == ",":
                out.append(_scalar(buf))
                buf = ""
            else:
                buf += ch
        out.append(_scalar(buf))
        return out
    if s in ("true", "True"):
        return True
    if s in ("false", "False"):
        return False
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    if re.fullmatch(r"-?\d+\.\d*", s):
        return float(s)
    return s


def _strip_comment(line: str) -> str:
    q = None
    for i, ch in enumerate(line):
        if q:
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
        elif ch == "#" and (i == 0 or line[i - 1] == " "):
            return line[:i].rstrip()
    return line.rstrip()


def loads(text: str):
    if _yaml is not None:
        return _yaml.safe_load(text)
    lines = []
    for n, raw in enumerate(text.splitlines(), 1):
        line = _strip_comment(raw)
        if line.strip():
            indent = len(line) - len(line.lstrip(" "))
            if indent % 2:
                raise ValueError(f"{n}행: 들여쓰기는 2칸 단위")
            lines.append((n, indent, line.strip()))
    root: dict = {}
    stack = [(-2, root)]  # (indent, container)
    pending = None  # (indent, parent_dict, key) 값이 다음 줄에 오는 키
    for n, indent, s in lines:
        while stack and indent <= stack[-1][0]:
            stack.pop()
        if pending is not None:
            p_indent, p_parent, p_key = pending
            if indent > p_indent:
                container = [] if s.startswith("- ") or s == "-" else {}
                p_parent[p_key] = container
                stack.append((p_indent, container))
            pending = None
        parent = stack[-1][1]
        if s.startswith("- "):
            if not isinstance(parent, list):
                raise ValueError(f"{n}행: 리스트 항목인데 위에 키가 없다")
            parent.append(_scalar(s[2:]))
            continue
        m = re.match(r"^([^:]+):(?:\s+(.*))?$", s)
        if not m:
            raise ValueError(f"{n}행: 'key: value' 형식이 아니다 → {s[:40]}")
        if not isinstance(parent, dict):
            raise ValueError(f"{n}행: 리스트 안에 맵은 이 파서가 지원하지 않는다")
        key, val = m.group(1).strip(), m.group(2)
        if val is None or val == "":
            parent[key] = None
            pending = (indent, parent, key)
        else:
            parent[key] = _scalar(val)
    return root


def load(path):
    with open(path, encoding="utf-8") as f:
        return loads(f.read())
