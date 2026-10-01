from algebra import Symbol

x = Symbol("x")
f = x ** 2 + x * 2 + 1
print(f.d("x"))
