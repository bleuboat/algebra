from enum import IntEnum, auto

type Term = int | float | str


class Op(IntEnum):
    symbol = auto()
    add = auto()
    sub = auto()
    mul = auto()
    floordiv = auto()
    truediv = auto()
    mod = auto()
    pow = auto()
    neg = auto()
    pos = auto()
    abs = auto()


TEMPLATES = {
    Op.add: "({0} + {1})",
    Op.sub: "({0} - {1})",
    Op.mul: "({0} * {1})",
    Op.floordiv: "({0} // {1})",
    Op.truediv: "({0} / {1})",
    Op.mod: "({0} % {1})",
    Op.pow: "({0} ** {1})",
    Op.neg: "(-{0})",
    Op.pos: "(+{0})",
    Op.abs: "abs({0})",
}


class Calc:
    expr: Expr

    def __init__(self, expr: Expr) -> None:
        self.expr = expr

    def __getitem__(self, index: int) -> int | float:
        return self.expr.args[index].calc()

    def __call__(self) -> int | float:
        if isinstance(self.expr, Symbol):
            if isinstance(self.expr.value, int | float):
                return self.expr.value
            raise RuntimeError
        match self.expr.op:
            case Op.symbol: raise RuntimeError
            case Op.add: return self[0] + self[1]
            case Op.sub: return self[0] - self[1]
            case Op.mul: return self[0] * self[1]
            case Op.floordiv: return self[0] // self[1]
            case Op.truediv: return self[0] / self[1]
            case Op.mod: return self[0] % self[1]
            case Op.pow: return self[0] ** self[1]
            case Op.neg: return -self[0]
            case Op.pos: return +self[0]
            case Op.abs: return abs(self[0])


def op_one(op: Op):
    def _op(self: Expr):
        return Expr(op, self)
    return _op


def op_two(op: Op):
    def _op(self: Expr, other: Term | Expr):
        if not isinstance(other, Expr):
            other = Symbol(other)
        return Expr(op, self, other)
    def _rop(self: Expr, other: Term | Expr):
        if not isinstance(other, Expr):
            other = Symbol(other)
        return Expr(op, other, self)
    return _op, _rop


class Expr:
    op: Op
    args: tuple[Expr, ...]
    calc: Calc

    def __init__(self, op: Op, *args: Expr) -> None:
        self.op = op
        self.args = args
        self.calc = Calc(self)

    def __call__(
        self,
        default: Term | Expr | None = None,
        **kwargs: Term | Expr,
    ) -> Expr:
        default = default or self
        if isinstance(self, Symbol):
            if isinstance(self.value, str):
                value = kwargs.get(self.value, default)
                if not isinstance(value, Expr):
                    value = Symbol(value)
                return value
            return self
        return Expr(self.op, *(arg(default, **kwargs) for arg in self.args))

    def __repr__(self) -> str:
        if isinstance(self, Symbol):
            return f"{self.value}"
        return TEMPLATES[self.op].format(*self.args)

    __add__, __radd__ = op_two(Op.add)
    __sub__, __rsub__ = op_two(Op.sub)
    __mul__, __rmul__ = op_two(Op.mul)
    __floordiv__, __rfloordiv__ = op_two(Op.floordiv)
    __truediv__, __rtruediv__ = op_two(Op.truediv)
    __mod__, __rmod__ = op_two(Op.mod)
    __pow__, __rpow__ = op_two(Op.pow)
    __neg__ = op_one(Op.neg)
    __pos__ = op_one(Op.pos)
    __abs__ = op_one(Op.abs)


class Symbol(Expr):
    value: Term

    def __init__(self, value: Term) -> None:
        super().__init__(Op.symbol)
        self.value = value
