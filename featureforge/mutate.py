"""Stage 4: mutation-test the *reference* implementation against the feature tests.
A task is only kept if its feature tests catch wrong behavior, not just missing behavior."""
import ast, copy, random

SWAP = {ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.Lt: ast.GtE, ast.GtE: ast.Lt, ast.Gt: ast.LtE,
        ast.LtE: ast.Gt, ast.Is: ast.IsNot, ast.IsNot: ast.Is, ast.In: ast.NotIn, ast.NotIn: ast.In}


class _M(ast.NodeTransformer):
    def __init__(self, target=-1):
        self.t, self.n, self.desc = target, 0, None

    def _hit(self, d):
        self.n += 1
        if self.n - 1 == self.t:
            self.desc = d
            return True
        return False

    def visit_Compare(self, node):
        self.generic_visit(node)
        if type(node.ops[0]) in SWAP and self._hit(f"L{node.lineno}: flip comparison"):
            node.ops[0] = SWAP[type(node.ops[0])]()
        return node

    def visit_BoolOp(self, node):
        self.generic_visit(node)
        if self._hit(f"L{node.lineno}: swap and/or"):
            node.op = ast.Or() if isinstance(node.op, ast.And) else ast.And()
        return node

    def visit_UnaryOp(self, node):
        self.generic_visit(node)
        if isinstance(node.op, ast.Not) and self._hit(f"L{node.lineno}: drop 'not'"):
            return node.operand
        return node

    def visit_Constant(self, node):
        if isinstance(node.value, bool) and self._hit(f"L{node.lineno}: flip bool"):
            return ast.copy_location(ast.Constant(not node.value), node)
        if type(node.value) is int and self._hit(f"L{node.lineno}: int+1"):
            return ast.copy_location(ast.Constant(node.value + 1), node)
        return node

    def visit_BinOp(self, node):
        self.generic_visit(node)
        if isinstance(node.op, (ast.Add, ast.Sub)) and self._hit(f"L{node.lineno}: swap +/-"):
            node.op = ast.Sub() if isinstance(node.op, ast.Add) else ast.Add()
        return node

    def visit_Return(self, node):
        self.generic_visit(node)
        if node.value is not None and not (isinstance(node.value, ast.Constant) and node.value.value is None) \
                and self._hit(f"L{node.lineno}: return None"):
            node.value = ast.Constant(None)
        return node

    def visit_If(self, node):
        self.generic_visit(node)
        if self._hit(f"L{node.lineno}: negate if"):
            node.test = ast.UnaryOp(ast.Not(), node.test)
        return node


def _find(tree, qualname):
    parts = qualname.split(".")
    body = tree.body
    for p in parts[:-1]:
        body = next(n for n in body if isinstance(n, ast.ClassDef) and n.name == p).body
    return next(n for n in body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == parts[-1])


def mutants(src: str, qualname: str, k=12, seed=1):
    """Yield (description, mutated_source) for up to k single-site mutants of the function."""
    tree = ast.parse(src)
    fn = _find(tree, qualname)
    probe = _M()
    for s in copy.deepcopy(fn.body[1:]):
        probe.visit(s)
    sites = list(range(probe.n))
    random.Random(seed).shuffle(sites)
    lines = src.splitlines(keepends=True)
    for site in sites[:k]:
        node = copy.deepcopy(fn)
        m = _M(site)
        node.body = [node.body[0]] + [m.visit(s) for s in node.body[1:]]
        node.decorator_list = []
        ast.fix_missing_locations(node)
        text = ast.unparse(node)
        pad = " " * fn.col_offset
        text = "".join(pad + l + "\n" for l in text.splitlines())
        new = "".join(lines[: fn.lineno - 1]) + text + "".join(lines[fn.end_lineno:])
        try:
            compile(new, "<mutant>", "exec")
        except SyntaxError:
            continue
        yield m.desc, new
