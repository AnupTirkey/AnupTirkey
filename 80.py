print("hello world")

import math

print("sin30",math.sin(30))

for i in range(1,500):
    print(i)
    #calculus

import sympy as sp

x = sp.symbols('x')

f = x**3 + 4*x**2

diff = sp.diff(f,x)
print("diff",diff)

int = sp.integrate(f,x)
print("int =",int)