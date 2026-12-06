"""Stage 2: find feature-sized, documented, test-covered functions that can be ablated."""
import ast, hashlib, random
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Candidate:
    file: str
    qualname: str
    def_line: int
    doc_end: int
    end_line: int
    indent: int
    n_lines: int
    branches: int
    doc: str
    signature: str
    tests: set = field(default_factory=set)

    @property
    def id(self):
        return f"{Path(self.file).stem}.{self.qualname}"


def _is_excluded(fn):
    for d in fn.decorator_list:
        s = ast.unparse(d)
        if "overload" in s or "abstractmethod" in s or ".setter" in s or "deleter" in s:
            return True
    return False


def find(repo: Path, cov, min_lines=5, min_doc_words=12, test_range=(3, 150)):
    out = []
    for py in sorted((repo / "src" / "click").glob("*.py")):
        if py.name.startswith("__"):
            continue
        rel = py.relative_to(repo).as_posix()
        src = py.read_text()
        lines = src.splitlines()
        tree = ast.parse(src)

        def visit(body, prefix):
            for n in body:
                if isinstance(n, ast.ClassDef):
                    visit(n.body, prefix + n.name + ".")
                elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    consider(n, prefix + n.name)

        def consider(fn, qual):
            if _is_excluded(fn) or fn.name.startswith("__"):
                return
            doc = ast.get_docstring(fn)
            if not doc or len(doc.split()) < min_doc_words or len(fn.body) < 2:
                return
            first = fn.body[0]
            if not (isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant)):
                return
            body_start, end = fn.body[1].lineno, fn.end_lineno
            if end - first.end_lineno < min_lines:
                return
            tests = set()
            for ln in range(body_start, end + 1):
                tests |= cov.get(rel, {}).get(ln, set())
            if not (test_range[0] <= len(tests) <= test_range[1]):
                return
            sig = "\n".join(lines[fn.lineno - 1: first.lineno - 1]).rstrip()
            branches = sum(isinstance(x, (ast.If, ast.For, ast.While, ast.Try, ast.BoolOp, ast.IfExp,
                                          ast.comprehension)) for x in ast.walk(fn))
            out.append(Candidate(rel, qual, fn.lineno, first.end_lineno, end, fn.body[1].col_offset,
                                 end - first.end_lineno, branches, doc, sig, tests))

        visit(tree.body, "")
    return out


def sample(cands, per_module=5, total=30, seed=7):
    rnd = random.Random(seed)
    by = {}
    for c in cands:
        by.setdefault(c.file, []).append(c)
    picked = []
    for f, cs in sorted(by.items()):
        rnd.shuffle(cs)
        picked += cs[:per_module]
    rnd.shuffle(picked)
    return picked[:total]


def tier(c):
    return "easy" if c.n_lines < 12 else ("medium" if c.n_lines < 35 else "hard")
