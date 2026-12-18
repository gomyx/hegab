"""hegab: comment trail.

Walks a TOML file table by table, counts the comments that belong to each
table and reports constructs that are easy to misread.

>>> t = scan("# top\\n[a]\\nx = 1 # one\\n[b]\\n")
>>> [(h, c) for h, c, _ in t]
[('(root)', 1), ('a', 1), ('b', 0)]
>>> scan("[a]\\n[a]\\n")[1][2]
['a table cannot be defined twice, even with the same keys']
>>> scan("t = 2024-01-02T03:04:05\\n")[0][2][0][:20]
'local date-times car'
>>> scan("n = 99999999999999999999\\n")[0][2]
['integers are 64-bit, so larger values must be strings']
>>> scan("a.b = 1\\n[a]\\n")[-1][2]
["dotted keys and table headers can define the same table in conflicting ways: 'a'"]
>>> run([])
2
"""
import json
import re
import sys

VERSION = "0.3.6"


def strip_strings(line):
    """Blank out quoted strings so '#' and braces inside them are ignored."""
    return re.sub(r'"(?:[^"\\]|\\.)*"|\'[^\']*\'', '""', line)


def scan(text):
    """Return [(header, comment_count, [notes])] for the root and every table."""
    tables = [["(root)", 0, []]]
    seen, dotted, tpath = set(), set(), ""
    depth = 0
    for raw in text.splitlines():
        line = strip_strings(raw)
        cur = tables[-1]
        if depth:
            depth += line.count("{") - line.count("}")
            if depth <= 0:
                depth = 0
            continue
        body, hash_, comment = line.partition("#")
        if hash_:
            cur[1] += 1
        body = body.strip()
        if not body:
            continue
        h = re.fullmatch(r"(\[\[?)\s*([^\]]+?)\s*\]\]?", body)
        if h:
            name = re.sub(r"\s*\.\s*", ".", h.group(2))
            if h.group(1) == "[" and name in seen:
                note = "a table cannot be defined twice, even with the same keys"
            elif any(name == d or d.startswith(name + ".") for d in dotted):
                note = "dotted keys and table headers can define the same table in conflicting ways: %r" % name
            else:
                note = None
            seen.add(name)
            tables.append([name, 0, [note] if note else []])
            if hash_:
                tables[-1][1] = 1
            tpath = name
            continue
        k, eq, v = body.partition("=")
        if not eq:
            continue
        key = k.strip().strip('"')
        if "." in key:
            parts = key.split(".")
            for n in range(1, len(parts)):
                dotted.add(".".join(([tpath] if tpath else []) + parts[:n]))
        v = v.strip()
        if v.startswith("{") and v.count("{") > v.count("}"):
            cur[2].append("inline tables cannot span multiple lines in TOML 1.0")
            depth = v.count("{") - v.count("}")
        elif re.fullmatch(r"[+-]?\d[\d_]*", v) and not -2**63 <= int(v.replace("_", "")) < 2**63:
            cur[2].append("integers are 64-bit, so larger values must be strings")
        elif re.fullmatch(r"\d{4}-\d\d-\d\d[T ]\d\d:\d\d(:\d\d(\.\d+)?)?", v):
            cur[2].append("local date-times carry no offset and are easy to misread as UTC")
    if not tables[0][1] and len(tables) > 1 and not tables[0][2]:
        tables.pop(0)
    return [tuple(t) for t in tables]


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    limit, fail_fast, stdin, nd = None, False, False, False
    files, i = [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--limit":
            i += 1
            if i >= len(argv) or not argv[i].isdigit() or int(argv[i]) < 1:
                print("hegab: --limit needs a positive integer", file=sys.stderr)
                return 2
            limit = int(argv[i])
        elif a == "--fail-fast":
            fail_fast = True
        elif a == "-":
            stdin = True
        elif a == "--format":
            i += 1
            if i >= len(argv) or argv[i] != "ndjson":
                print("hegab: --format only supports ndjson", file=sys.stderr)
                return 2
            nd = True
        elif a.startswith("--"):
            print("hegab: unknown option " + a, file=sys.stderr)
            return 2
        else:
            files.append(a)
        i += 1
    if not files and not stdin:
        print("usage: hegab FILE", file=sys.stderr)
        return 2
    try:
        text = sys.stdin.read() if stdin else open(files[0], encoding="utf-8").read()
    except (OSError, UnicodeDecodeError):
        print("hegab: cannot read " + ("stdin" if stdin else files[0]), file=sys.stderr)
        return 2
    code = 0
    for n, (head, comments, notes) in enumerate(scan(text)[:limit], 1):
        status = "note" if notes else "pass"
        msg = "; ".join(notes) if notes else "%d comment%s" % (comments, "" if comments == 1 else "s")
        if nd:
            print(json.dumps({"table": n, "name": head, "status": status, "comments": comments, "note": msg}))
        else:
            print("hegab [%s] table #%d [%s]: %s" % (status, n, head, msg))
        if notes:
            code = 1
            if fail_fast:
                break
    return code


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
