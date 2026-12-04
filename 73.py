print("hello world")

#matplotlib

import matplotlib.pyplot as plt
import numpy as np

x = np.array([30,40,50])
y = np.array(["oct","nov","dec"])

plt.plot(x,y)
plt.show()

#calculus

import sympy as sp

x = sp.Symbol('x')

f = 3*x**4 + 4*x**2

diff = sp.diff(f,x)
print("diff=",diff)

integrate = sp.integrate(f,x)
print("integrate=",integrate)

#loop

for i in range(1,700):
    print(i)