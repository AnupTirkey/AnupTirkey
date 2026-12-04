print("hello world")

#math
import math

print("cos30",math.cos(30))
print("sine30",math.sin(30))

#Calculus

import sympy as sp

x = sp.symbols('x')

f = 3*x**7 + 4*x**5 + 2*x**3

diff = sp.diff(f,x)
int =  sp.integrate(f,x)

print("diff=",diff)
print("integrate=",int)

#matplotlib

import matplotlib.pyplot as plt
import numpy as np

x = np.array(["30","40","50","60"])
y = np.array(["nov","dec","jan","feb"])

plt.plot(x,y)
plt.show()

#LOOP

for i in range(1,400):
    print(i)