import math
from enum import IntEnum, auto

__all__ = ["Symbol"]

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

    # extras
    exp = auto()
    log = auto()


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
    Op.abs: "{0}.abs()",
    Op.exp: "{0}.exp()",
    Op.log: "{0}.log()",
}


class Calc:
    def __init__(self, expr: Expr) -> None:
        self.expr = expr

    def __getitem__(self, index: int) -> int | float:
        return self.expr.args[index].calc()

    def __call__(self) -> int | float:
        if isinstance(self.expr, Symbol):
            if isinstance(self.expr.value, str):
                raise RuntimeError  # noqa: TRY004
            return self.expr.value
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
            case Op.exp: return math.exp(self[0])
            case Op.log: return math.log(self[0])


class CalcD:
    def __init__(self, expr: Expr) -> None:
        self.expr = expr

    def __getitem__(self, index: int) -> Expr:
        return self.expr.args[index]

    def __call__(self, x: str | Symbol | None = None) -> Expr:
        if x is None:
            x = get_default_var(self.expr)
        elif isinstance(x, Symbol):
            value = x.value
            if not isinstance(value, str):
                raise RuntimeError
            x = value
        if isinstance(self.expr, Symbol):
            if isinstance(self.expr.value, str) and self.expr.value == x:
                return Symbol(1)
            return Symbol(0)
        match self.expr.op:
            case Op.symbol:
                raise RuntimeError
            case Op.add:
                return self[0].d(x) + self[1].d(x)
            case Op.sub:
                return self[0].d(x) - self[1].d(x)
            case Op.mul:
                return self[0].d(x) * self[1] + self[0] * self[1].d(x)
            case Op.floordiv:
                raise NotImplementedError
            case Op.truediv:
                return (self[0].d(x) * self[1] - self[0] * self[1].d(x)) / self[1] ** 2
            case Op.mod:
                raise NotImplementedError
            case Op.pow:
                return (self[1] * self[0].log()).exp().d(x)
            case Op.neg:
                return -self[0].d(x)
            case Op.pos:
                return +self[0].d(x)
            case Op.abs:
                return self[0].abs() / self[0]
            case Op.exp:
                return self[0].exp() * self[0].d(x)
            case Op.log:
                return self[0].d(x) / self[0]


def op_one(op: Op):
    def __op__(self: Expr):
        return Expr(op, self)
    return __op__


def op_two(op: Op):
    def __op__(self: Expr, other: Term | Expr):
        if not isinstance(other, Expr):
            other = Symbol(other)
        return Expr(op, self, other)
    def __rop__(self: Expr, other: Term | Expr):
        if not isinstance(other, Expr):
            other = Symbol(other)
        return Expr(op, other, self)
    return __op__, __rop__


def get_vars(self: Expr, memo: set[str]) -> set[str]:
    if isinstance(self, Symbol):
        if isinstance(self.value, str):
            memo.add(self.value)
        return memo
    for arg in self.args:
        get_vars(arg, memo)
    return memo


def get_default_var(self: Expr) -> str:
    vars = get_vars(self, set())
    if len(vars) > 1:
        raise RuntimeError
    return vars.pop()


class Expr:
    def __init__(self, op: Op, *args: Expr) -> None:
        self.op = op
        self.args = args
        self.calc = Calc(self)
        self.d = CalcD(self)

    def __call__(
        self,
        x: Term | Expr | None = None,
        /,
        **kwargs: Term | Expr,
    ) -> Expr:
        if x is not None:
            kwargs = { get_default_var(self): x }
        if isinstance(self, Symbol):
            if isinstance(self.value, str):
                value = kwargs.get(self.value, self)
                if not isinstance(value, Expr):
                    value = Symbol(value)
                return value
            return self
        return Expr(self.op, *(arg(**kwargs) for arg in self.args))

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

    abs = op_one(Op.abs)
    exp = op_one(Op.exp)
    log = op_one(Op.log)


class Symbol(Expr):
    def __init__(self, value: Term) -> None:
        super().__init__(Op.symbol)
        self.value = value
