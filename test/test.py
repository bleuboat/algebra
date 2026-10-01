from algebra import Symbol

x = Symbol("x")
f = abs(x)
print(f)
print(f(x=-10).calc())
