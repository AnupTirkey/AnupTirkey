print("hello world")

#math
import math
print("cos30",math.cos(30))
print("sin30",math.sin(30))
print("tan30",math.tan(30))

#calculus
import sympy as sp

x = sp.symbols('x')

f = 3*x**4 + 4*x**5

deriv= sp.diff(f,x)
print("derivative=",deriv)

integrate = sp.integrate(f,x)
print("integrate=",integrate)

result = sp.limit(f,x,2)
print("result=",result)

L = sp.Limit(f, x, 2)

sp.pprint(sp.Eq(L, L.doit()))

#matplotlib
import matplotlib.pyplot as plt
import numpy as np

x = np.array(["30","40","50"])
y = np.array(["oct","nov","dec"])

plt.plot(x,y)
plt.show()

#matplotlib2

import matplotlib.pyplot as plt
import numpy as np

x = np.array([40,50,60])
y = np.array(["nov","dec","jan"])

plt.plot(x,y)
plt.show()

#for loop

for i in range(3,100):
    print(i)

#mcp2

n = 10

a, b = 0, 1

for i in range(n):
    print(a, end=" ")
    a, b = b, a + b
     