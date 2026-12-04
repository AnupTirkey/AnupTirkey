print("hello world")

#matrix

import numpy as np

x = np.array([
    [2,3,4],
    [2,7,8]
])

print("matrix = ",x)

#matplotlib
import matplotlib.pyplot as plt
import numpy as np

x = np.array(["nov","dec","jan"])
y = np.array(["oct","nov","dec"])

plt.plot(x,y)
plt.show()

#integrate and differntiate

import sympy as sp

x = sp.Symbol('x')

f = x**4 + x**2

diff = sp.diff(f,x)
print("differentiate = ",diff)

#integrate

integrate = sp.integrate(f,x)
print("integrate =",integrate)

#matrix

import numpy as np

x1 = np.array([
    [4,5,7],
    [6,8,8]
])

x2 = np.array([
    [3,8,9],
    [4,4,2]
])

x3 = x1 + x2
print("matrix =",x3)

x4 = x1*x2
print("mulitiply matrix =",x4)