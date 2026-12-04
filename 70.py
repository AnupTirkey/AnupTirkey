print("hello world")

import matplotlib.pyplot as plt
import numpy as np

x = np.array(["10","20","30"])
y = np.array(["nov","dec","jan"])

plt.plot(x,y)
plt.show()

#math
import math

print("cos30",math.cos(30))
print("sin30",math.sin(30))
print("tan30",math.tan(30))

#matrix

import numpy as np

x = np.array([
    [20,30,40],
    [25,30,40]
])

print(x)

#calculus

import sympy as sp

x = sp.Symbol('x')

f = 3*x**3 + 4*x**2

der = sp.diff(f,x)

int = sp.integrate(f,x)

print("diff",der)
print("integrate",int)