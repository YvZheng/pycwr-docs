"""Instrument a separate copy of a download to attribute successful public calls.

The unmodified run in check_examples.py is the execution test. This optional
second pass observes calls, data access and returned objects, including bound
methods, Cython functions and aliases. "present" records instance state seen
in a returned object's dictionary, separately from explicit attribute reads.
It never changes the installed library.
"""
import ast
import csv
import json
from pathlib import Path
import sys
from types import ModuleType

inventory, script, *arguments = sys.argv[1:]
sys.argv = [script, *arguments]
with Path(inventory).open(encoding="utf-8") as stream:
    symbols = {r["symbol"]: r for r in csv.DictReader(stream)}
aliases = {alias: name for name, row in symbols.items() for alias in row["aliases"].split()}
hits = {kind: set() for kind in ("called", "read", "returned", "entered", "raised", "present")}
exports = {}
output = Path("trace.json")


def canonical(path):
    if path in aliases:
        return aliases[path]
    owner, _, key = path.rpartition(".")
    return f"{aliases[owner]}.{key}" if owner in aliases else path


def qualified(obj):
    # Decorators, private implementation classes and shared bound methods
    # may report a different name from the actual public entry point.
    if id(obj) in exports:
        return exports[id(obj)][0]
    owner = getattr(obj, "__self__", None)
    if owner is not None and not isinstance(owner, ModuleType):
        cls = owner if isinstance(owner, type) else type(owner)
        method = f"{qualified(cls)}.{getattr(obj, '__name__', '')}"
        if method in symbols:
            return method
    return canonical(f"{getattr(obj, '__module__', '')}.{getattr(obj, '__qualname__', '')}")


def note(kind, name):
    if name in symbols:
        hits[kind].add(name)


def imported(value, name):
    name = canonical(name)
    kind = symbols.get(name, {}).get("kind")
    if kind == "data":
        note("read", name)
    elif kind in ("class", "function"):
        exports[id(value)] = (name, value)
    return value


def save():
    output.write_text(json.dumps({k: sorted(v) for k, v in hits.items()}, indent=2), encoding="utf-8")


def observed(obj, key):
    value = getattr(obj, key)
    if isinstance(obj, ModuleType):
        return imported(value, f"{obj.__name__}.{key}")
    else:
        name = f"{qualified(obj if isinstance(obj, type) else type(obj))}.{key}"
    name = canonical(name)
    if symbols.get(name, {}).get("kind") in ("data", "attribute"):
        note("read", name)
    return value


def invoke(func, /, *args, **kwargs):
    name = qualified(func)
    if name == "pycwr.GraphicalInterface.launch" or getattr(func, "__name__", "") == "run":
        # A blocking launch cannot return. The parent verifies the HTTP response.
        note("entered", name)
        save()
    try:
        result = func(*args, **kwargs)
    except Exception as exc:
        note("raised", qualified(type(exc)))
        raise
    note("called", name)
    cls = qualified(type(result))
    if symbols.get(cls, {}).get("kind") == "class":
        note("returned", cls)
        for key in getattr(result, "__dict__", ()):
            attr = f"{cls}.{key}"
            if symbols.get(attr, {}).get("kind") == "attribute":
                note("present", attr)
    if func is getattr and len(args) > 1:
        obj, key = args[:2]
        owner = obj.__name__ if isinstance(obj, ModuleType) else qualified(type(obj))
        attr = canonical(f"{owner}.{key}")
        if symbols.get(attr, {}).get("kind") == "attribute" and hasattr(obj, key):
            note("read", attr)
    return result


class Mark(ast.NodeTransformer):
    def __init__(self):
        self.imports = {}

    def visit_ImportFrom(self, node):
        if node.module and node.module.startswith("pycwr"):
            for item in node.names:
                self.imports[item.asname or item.name] = f"{node.module}.{item.name}"
        return node

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Load) and node.id in self.imports:
            return ast.copy_location(ast.Call(ast.Name("_imported", ast.Load()),
                                               [node, ast.Constant(self.imports[node.id])], []), node)
        return node

    def visit_Call(self, node):
        self.generic_visit(node)
        if isinstance(node.func, ast.Name) and node.func.id in {"locals", "globals", "super", "vars"}:
            return node
        return ast.copy_location(ast.Call(ast.Name("_invoke", ast.Load()), [node.func, *node.args], node.keywords), node)

    def visit_Attribute(self, node):
        self.generic_visit(node)
        if isinstance(node.ctx, ast.Load):
            return ast.copy_location(ast.Call(ast.Name("_observed", ast.Load()), [node.value, ast.Constant(node.attr)], []), node)
        return node


tree = Mark().visit(ast.parse(Path(script).read_text(encoding="utf-8"), filename=script))
scope = {"__name__": "__main__", "__file__": script, "_observed": observed,
         "_invoke": invoke, "_imported": imported}
exec(compile(ast.fix_missing_locations(tree), script, "exec"), scope)
save()
