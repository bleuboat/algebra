from enum import IntEnum, auto

type Term = int | float | str


class Operator(IntEnum):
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
    Operator.add: "({0} + {1})",
    Operator.sub: "({0} - {1})",
    Operator.mul: "({0} * {1})",
    Operator.floordiv: "({0} // {1})",
    Operator.truediv: "({0} / {1})",
    Operator.mod: "({0} % {1})",
    Operator.pow: "({0} ** {1})",
    Operator.neg: "(-{0})",
    Operator.pos: "(+{0})",
    Operator.abs: "abs({0})",
}


class Calc:
    expression: Expression

    def __init__(self, expression: Expression) -> None:
        self.expression = expression

    def __getitem__(self, index: int) -> int | float:
        return self.expression.args[index].calc()

    def __call__(self) -> int | float:
        if isinstance(self.expression, Symbol):
            if isinstance(self.expression.value, int | float):
                return self.expression.value
            raise RuntimeError
        match self.expression.operator:
            case Operator.symbol: raise RuntimeError
            case Operator.add: return self[0] + self[1]
            case Operator.sub: return self[0] - self[1]
            case Operator.mul: return self[0] * self[1]
            case Operator.floordiv: return self[0] // self[1]
            case Operator.truediv: return self[0] / self[1]
            case Operator.mod: return self[0] % self[1]
            case Operator.pow: return self[0] ** self[1]
            case Operator.neg: return -self[0]
            case Operator.pos: return +self[0]
            case Operator.abs: return abs(self[0])


def op_one(operator: Operator):
    def _op(self: Expression):
        return Expression(operator, self)
    return _op


def op_two(operator: Operator):
    def _op(self: Expression, other: Term | Expression):
        if not isinstance(other, Expression):
            other = Symbol(other)
        return Expression(operator, self, other)
    def _rop(self: Expression, other: Term | Expression):
        if not isinstance(other, Expression):
            other = Symbol(other)
        return Expression(operator, other, self)
    return _op, _rop


class Expression:
    operator: Operator
    args: tuple[Expression, ...]
    calc: Calc

    def __init__(self, operator: Operator, *args: Expression) -> None:
        self.operator = operator
        self.args = args
        self.calc = Calc(self)

    def __call__(self, **kwargs: Term | Expression) -> Expression:
        if isinstance(self, Symbol):
            if isinstance(self.value, str):
                value = kwargs.get(self.value, self)
                if not isinstance(value, Expression):
                    value = Symbol(value)
                return value
            return self
        return Expression(self.operator, *(arg(**kwargs) for arg in self.args))

    def __repr__(self) -> str:
        if isinstance(self, Symbol):
            return f"{self.value}"
        return TEMPLATES[self.operator].format(*self.args)

    __add__, __radd__ = op_two(Operator.add)
    __sub__, __rsub__ = op_two(Operator.sub)
    __mul__, __rmul__ = op_two(Operator.mul)
    __floordiv__, __rfloordiv__ = op_two(Operator.floordiv)
    __truediv__, __rtruediv__ = op_two(Operator.truediv)
    __mod__, __rmod__ = op_two(Operator.mod)
    __pow__, __rpow__ = op_two(Operator.pow)
    __neg__ = op_one(Operator.neg)
    __pos__ = op_one(Operator.pos)
    __abs__ = op_one(Operator.abs)


class Symbol(Expression):
    value: Term

    def __init__(self, value: Term) -> None:
        super().__init__(Operator.symbol)
        self.value = value
