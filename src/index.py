import ast
from dataclasses import dataclass
from pathlib import Path

from ripple.state import FieldChange


@dataclass
class Symbol:
    id: str            # "credit.py::get_credit_limit"
    name: str
    kind: str          # "function" or "constant"
    file: str
    line: int
    source: str
    terms: set[str]    # lowercase identifiers, attributes, arguments, strings it uses
    refs: set[str]     # exact names it references or calls (used to build the graph)


def _make_symbol(node: ast.AST, rel: str, text: str, kind: str, name: str) -> Symbol:
    called, refs = set(), set()
    terms = {name.lower()}
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Name):
                called.add(f.id)
            elif isinstance(f, ast.Attribute):
                called.add(f.attr)
        if isinstance(n, ast.Name):
            refs.add(n.id)
            terms.add(n.id.lower())
        elif isinstance(n, ast.Attribute):
            terms.add(n.attr.lower())
        elif isinstance(n, ast.arg):
            terms.add(n.arg.lower())
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            terms.add(n.value.lower())
    refs |= called
    # Names it calls are dependencies, not evidence that it handles the field itself
    terms -= {c.lower() for c in called}
    return Symbol(
        id=f"{rel}::{name}", name=name, kind=kind, file=rel, line=node.lineno,
        source=ast.get_source_segment(text, node) or "", terms=terms, refs=refs,
    )


def index_repo(root) -> dict[str, Symbol]:
    """Parse every .py file and index its top-level functions and constants."""
    root = Path(root)
    symbols: dict[str, Symbol] = {}
    for path in sorted(root.rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        tree = ast.parse(text)
        rel = path.relative_to(root).as_posix()
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                sym = _make_symbol(node, rel, text, "function", node.name)
            elif isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
                sym = _make_symbol(node, rel, text, "constant", node.targets[0].id)
            else:
                continue
            symbols[sym.id] = sym
    return symbols


def needles_for(field: str, changes: list[FieldChange]) -> list[str]:
    """Search words for a changed field: its last name part, plus the old and new
    source columns when the mapping changed (customer.credit_limit -> credit_limit)."""
    needles = {field.split(".")[-1].lower()}
    for c in changes:
        if c.attribute == "source":
            for v in (c.old, c.new):
                if v:
                    needles.add(v.split(".")[-1].lower())
    return sorted(needles)


def find_seeds(symbols: dict[str, Symbol], needles: list[str]) -> list[str]:
    """Symbols that directly handle the field: a search word appears in a name,
    variable, or string they use."""
    return [s.id for s in symbols.values()
            if any(n in t for n in needles for t in s.terms)]


def impact_closure(symbols: dict[str, Symbol], seeds: list[str], max_depth: int = 3) -> dict[str, int]:
    """Walk the dependency graph upward: everything that uses a seed, then everything
    that uses those, up to max_depth. Returns {symbol_id: depth}; seeds are depth 0."""
    by_name: dict[str, list[str]] = {}
    for s in symbols.values():
        by_name.setdefault(s.name, []).append(s.id)

    dependents: dict[str, set[str]] = {}   # symbol id -> ids of symbols that use it
    for s in symbols.values():
        for ref in s.refs:
            for target in by_name.get(ref, []):
                if target != s.id:
                    dependents.setdefault(target, set()).add(s.id)

    depth = {sid: 0 for sid in seeds}
    frontier = list(seeds)
    for d in range(1, max_depth + 1):
        nxt = []
        for sid in frontier:
            for dep in dependents.get(sid, ()):
                if dep not in depth:
                    depth[dep] = d
                    nxt.append(dep)
        frontier = nxt
    return depth