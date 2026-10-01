from enum import IntEnum, auto


class Operator(IntEnum):
    number = auto()
    variable = auto()
    add = auto()
    sub = auto()
    mul = auto()
    floordiv = auto()
    truediv = auto()
    mod = auto()
    pow = auto()
    neg = auto()
    pos = auto()


def op_one(operator: Operator):
    def _op(self: Expression):
        return Expression(operator, self)
    return _op


def op_two(operator: Operator):
    def _op(self: Expression, other: int | float | Expression):
        if not isinstance(other, Expression):
            other = Number(other)
        return Expression(operator, self, other)
    def _rop(self: Expression, other: int | float | Expression):
        if not isinstance(other, Expression):
            other = Number(other)
        return Expression(operator, other, self)
    return _op, _rop


class Expression:
    operator: Operator
    args: tuple[Expression, ...]

    def __new__(
        cls,
        operator: Operator,
        *args: Expression,
    ):
        out = super().__new__(cls)
        out.operator = operator
        out.args = args
        return out

    __add__, __radd__ = op_two(Operator.add)
    __sub__, __rsub__ = op_two(Operator.sub)
    __mul__, __rmul__ = op_two(Operator.mul)
    __floordiv__, __rfloordiv__ = op_two(Operator.floordiv)
    __truediv__, __rtruediv__ = op_two(Operator.truediv)
    __mod__, __rmod__ = op_two(Operator.mod)
    __pow__, __rpow__ = op_two(Operator.pow)
    __neg__ = op_one(Operator.neg)
    __pos__ = op_one(Operator.pos)

    def __call__(self, **kwargs: int | float | Expression):
        if isinstance(self, Number | Variable):
            return self
        args: list[Expression] = []
        for arg in self.args:
            if isinstance(arg, Variable):
                value = kwargs.get(arg.value, arg)
                if not isinstance(value, Expression):
                    value = Number(value)
                args.append(value)
            else:
                args.append(arg(**kwargs))
        return Expression(self.operator, *args)

    def __repr__(self):
        if isinstance(self, Number | Variable):
            return f"{self.value}"
        match self.operator:
            case Operator.number | Operator.variable:
                raise RuntimeError
            case Operator.add:
                return f"{self.args[0]} + {self.args[1]}"
            case Operator.sub:
                return f"{self.args[0]} - {self.args[1]}"
            case Operator.mul:
                return f"{self.args[0]} * {self.args[1]}"
            case Operator.floordiv:
                return f"{self.args[0]} // {self.args[1]}"
            case Operator.truediv:
                return f"{self.args[0]} / {self.args[1]}"
            case Operator.mod:
                return f"{self.args[0]} % {self.args[1]}"
            case Operator.pow:
                return f"{self.args[0]} ** {self.args[1]}"
            case Operator.neg:
                return f"-{self.args[0]}"
            case Operator.pos:
                return f"+{self.args[0]}"

    def calc(self) -> int | float:
        if isinstance(self, Number):
            return self.value
        if isinstance(self, Variable):
            raise RuntimeError  # noqa: TRY004
        match self.operator:
            case Operator.number | Operator.variable:
                raise RuntimeError
            case Operator.add:
                return self.args[0].calc() + self.args[1].calc()
            case Operator.sub:
                return self.args[0].calc() - self.args[1].calc()
            case Operator.mul:
                return self.args[0].calc() * self.args[1].calc()
            case Operator.floordiv:
                return self.args[0].calc() // self.args[1].calc()
            case Operator.truediv:
                return self.args[0].calc() / self.args[1].calc()
            case Operator.mod:
                return self.args[0].calc() % self.args[1].calc()
            case Operator.pow:
                return self.args[0].calc() ** self.args[1].calc()
            case Operator.neg:
                return -self.args[0].calc()
            case Operator.pos:
                return +self.args[0].calc()


class Number(Expression):
    value: int | float

    def __new__(cls, value: int | float):
        out = super().__new__(cls, Operator.number)
        out.value = value
        return out


class Variable(Expression):
    value: str

    def __new__(cls, value: str):
        out = super().__new__(cls, Operator.variable)
        out.value = value
        return out
