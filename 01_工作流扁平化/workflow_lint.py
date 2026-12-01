# -*- coding: utf-8 -*-
"""API prompt 静态体检：引用完整性、环路、执行顺序与结构回归。

用法：
    python workflow_lint.py <workflow.json|目录>
    python workflow_lint.py <目录> --report report.json
    python workflow_lint.py <目录> --baseline baseline.json
    python workflow_lint.py <目录> --write-baseline baseline.json
"""
import argparse
import json
import os
import sys
import tempfile

SCHEMA_VERSION = 1


def _refs(node):
    """产出该节点 input 里的所有 [node_id, slot] 引用。"""
    for name, value in (node.get("inputs") or {}).items():
        if (isinstance(value, list) and len(value) == 2
                and isinstance(value[0], str) and isinstance(value[1], int)):
            yield name, value[0], value[1]


def lint_api(api):
    """返回 {ok, errors, warnings, order}；不修改入参。"""
    errors, warnings = [], []
    if not isinstance(api, dict):
        return {"ok": False, "errors": ["prompt 顶层不是对象"], "warnings": [], "order": []}
    ids = set(api)
    deps = {k: set() for k in api}
    rev = {k: set() for k in api}
    for node_id, node in api.items():
        if not isinstance(node, dict):
            errors.append("%s: 节点不是对象" % node_id)
            continue
        if not node.get("class_type"):
            errors.append("%s: 缺 class_type" % node_id)
        inputs = node.get("inputs") or {}
        if not isinstance(inputs, dict):
            errors.append("%s: inputs 不是对象" % node_id)
            continue
        for input_name, src, slot in _refs(node):
            if src not in ids:
                errors.append("%s.%s: 引用不存在的节点 %s" % (node_id, input_name, src))
                continue
            if slot < 0:
                errors.append("%s.%s: 负 slot %d" % (node_id, input_name, slot))
            if src == node_id:
                errors.append("%s.%s: 自引用" % (node_id, input_name))
                continue
            deps[node_id].add(src)
            rev[src].add(node_id)

    pending = {k: len(v) for k, v in deps.items()}
    ready = sorted(k for k, v in pending.items() if v == 0)
    order = []
    while ready:
        cur = ready.pop(0)
        order.append(cur)
        for other in sorted(rev.get(cur, ())):
            pending[other] -= 1
            if pending[other] == 0:
                ready.append(other)
        ready.sort()
    if len(order) != len(ids):
        stuck = sorted(ids - set(order))
        errors.append("检测到环或不可达依赖：%s" % ", ".join(stuck[:8]))
    return {"ok": not errors, "errors": errors, "warnings": warnings, "order": order}


def lint_file(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict) and "nodes" in data and "links" in data:
        return {"ok": False, "errors": ["这是 UI 工作流，请先经 flatten.py 转成 API prompt"],
                "warnings": [], "order": []}
    return lint_api(data)


def _load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _kind(data):
    if isinstance(data, dict) and "nodes" in data and "links" in data:
        return "ui"
    if isinstance(data, dict) and data and any(
            isinstance(v, dict) and "class_type" in v for v in data.values()):
        return "api"
    return "data"


def _signature(api, order):
    nodes = sorted(
        ({"id": str(k), "class_type": v.get("class_type")} for k, v in api.items()),
        key=lambda n: n["id"],
    )
    edges = []
    for target, node in api.items():
        for input_name, src, slot in _refs(node):
            edges.append([str(target), input_name, src, slot])
    edges.sort(key=lambda e: (e[0], e[1], e[2], e[3]))
    return {"nodes": nodes, "edges": edges, "order": list(order)}


def inspect_file(path, display_path=None):
    rec = {
        "path": display_path or path,
        "kind": "data",
        "ok": None,
        "errors": [],
        "warnings": [],
        "node_count": 0,
        "order": [],
        "signature": None,
    }
    try:
        data = _load_json(path)
    except (OSError, ValueError) as e:
        rec.update({"kind": "invalid", "ok": False, "errors": ["读取失败: %s" % e]})
        return rec

    kind = _kind(data)
    rec["kind"] = kind
    if kind == "data":
        return rec
    if kind == "ui":
        try:
            from flatten import flatten
            api, _applied = flatten(path)
        except Exception as e:
            rec.update({"ok": False, "errors": ["UI 工作流扁平化失败: %s" % e]})
            return rec
    else:
        api = data
    result = lint_api(api)
    rec.update({
        "ok": result["ok"],
        "errors": result["errors"],
        "warnings": result["warnings"],
        "node_count": len(api),
        "order": result["order"],
        "signature": _signature(api, result["order"]),
    })
    return rec


def discover_paths(target):
    if os.path.isdir(target):
        paths = []
        for root, dirs, files in os.walk(target):
            dirs.sort()
            for name in sorted(files):
                if name.lower().endswith(".json"):
                    paths.append(os.path.join(root, name))
        return paths
    if os.path.isfile(target):
        return [target]
    raise FileNotFoundError(target)


def build_report(target):
    paths = discover_paths(target)
    files = [inspect_file(p, os.path.relpath(p, target) if os.path.isdir(target) else p)
             for p in paths]
    workflows = [r for r in files if r["kind"] in ("api", "ui")]
    data = [r for r in files if r["kind"] == "data"]
    invalid = [r for r in files if r["kind"] == "invalid"]
    failures = [r for r in workflows if not r["ok"]]
    if not paths:
        status, message = "invalid_empty", "未发现 JSON 文件，拓扑校验未执行"
    elif not workflows:
        status, message = "invalid_empty", "未发现 API/UI 工作流；仅数据 JSON 不构成拓扑校验"
    elif failures or invalid:
        status, message = "fail", "工作流拓扑校验失败"
    else:
        status, message = "pass", "工作流拓扑校验通过"
    return {
        "schema_version": SCHEMA_VERSION,
        "target": os.path.abspath(target),
        "status": status,
        "message": message,
        "counts": {
            "json": len(files),
            "workflows": len(workflows),
            "data": len(data),
            "invalid": len(invalid),
            "failed": len(failures),
        },
        "files": files,
    }


def load_baseline(path):
    data = _load_json(path)
    if not isinstance(data, dict) or data.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("基线 schema_version 不支持")
    if not isinstance(data.get("files"), dict):
        raise ValueError("基线缺少 files 对象")
    return data


def diff_signatures(current_files, baseline_files):
    current = {r["path"]: r["signature"] for r in current_files
               if r["kind"] in ("api", "ui") and r.get("signature")}
    baseline = {k: v for k, v in baseline_files.items() if isinstance(v, dict)}
    added = sorted(set(current) - set(baseline))
    removed = sorted(set(baseline) - set(current))
    changed = []
    for path in sorted(set(current) & set(baseline)):
        cur, old = current[path], baseline[path]
        cur_nodes = {n["id"]: n["class_type"] for n in cur.get("nodes", [])}
        old_nodes = {n["id"]: n["class_type"] for n in old.get("nodes", [])}
        cur_edges = {tuple(e) for e in cur.get("edges", [])}
        old_edges = {tuple(e) for e in old.get("edges", [])}
        detail = {
            "path": path,
            "nodes_added": sorted(set(cur_nodes) - set(old_nodes)),
            "nodes_removed": sorted(set(old_nodes) - set(cur_nodes)),
            "class_changed": sorted(
                k for k in set(cur_nodes) & set(old_nodes) if cur_nodes[k] != old_nodes[k]),
            "edges_added": [list(e) for e in sorted(cur_edges - old_edges)],
            "edges_removed": [list(e) for e in sorted(old_edges - cur_edges)],
            "order_changed": cur.get("order") != old.get("order"),
        }
        if any(detail[k] for k in ("nodes_added", "nodes_removed", "class_changed",
                                   "edges_added", "edges_removed")) or detail["order_changed"]:
            changed.append(detail)
    return {
        "counts": {"added": len(added), "removed": len(removed),
                   "changed": len(changed), "total": len(added) + len(removed) + len(changed)},
        "added": added,
        "removed": removed,
        "changed": changed,
    }


def write_json_atomic(path, data):
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".workflow-lint-", suffix=".tmp", dir=parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _print_report(report):
    for rec in report["files"]:
        if rec["kind"] == "data":
            print("SKIP %s  (data JSON)" % rec["path"])
            continue
        status = "PASS" if rec["ok"] else "FAIL"
        print("%s %s  kind=%s nodes=%d" %
              (status, rec["path"], rec["kind"], rec["node_count"]))
        for err in rec["errors"][:5]:
            print("  - " + err)
    diff = report.get("diff")
    if diff:
        print("差异: 新增 %d / 删除 %d / 变更 %d" %
              (diff["counts"]["added"], diff["counts"]["removed"], diff["counts"]["changed"]))
        for path in diff["added"]:
            print("  + " + path)
        for path in diff["removed"]:
            print("  - " + path)
        for item in diff["changed"]:
            print("  ~ " + item["path"])
    c = report["counts"]
    print("%s: JSON %d，工作流 %d，数据 %d，失败 %d；%s" %
          (report["status"].upper(), c["json"], c["workflows"], c["data"],
           c["failed"], report["message"]))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    ap = argparse.ArgumentParser(description="API/UI 工作流拓扑体检与结构回归")
    ap.add_argument("target", nargs="?", default=".", help="工作流 JSON 或目录")
    ap.add_argument("--report", help="写入 JSON 报告")
    ap.add_argument("--baseline", help="与结构基线比较")
    ap.add_argument("--write-baseline", help="从当前工作流写入结构基线")
    args = ap.parse_args(argv)
    if args.baseline and args.write_baseline:
        ap.error("--baseline 与 --write-baseline 不能同时使用")
    try:
        report = build_report(args.target)
        if args.baseline:
            baseline = load_baseline(args.baseline)
            report["diff"] = diff_signatures(report["files"], baseline["files"])
            if report["status"] == "pass" and report["diff"]["counts"]["total"]:
                report["status"] = "diff"
                report["message"] = "工作流结构与基线存在差异"
        if args.write_baseline:
            if report["status"] == "invalid_empty" or report["counts"]["failed"]:
                _print_report(report)
                return 2 if report["status"] == "invalid_empty" else 1
            baseline = {
                "schema_version": SCHEMA_VERSION,
                "files": {r["path"]: r["signature"] for r in report["files"]
                          if r["kind"] in ("api", "ui")},
            }
            write_json_atomic(args.write_baseline, baseline)
            print("已写入基线:", args.write_baseline)
        if args.report:
            write_json_atomic(args.report, report)
        _print_report(report)
    except (OSError, ValueError, KeyError, TypeError) as e:
        print("ERROR: %s: %s" % (type(e).__name__, e), file=sys.stderr)
        return 2
    return {"pass": 0, "diff": 1, "fail": 1, "invalid_empty": 2}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
