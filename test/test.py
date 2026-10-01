from algebra import Variable

x = Variable("x")
f = x ** 2 + 2 * x + 1
y = f(x=2)
print(y)
print(y.calc())
