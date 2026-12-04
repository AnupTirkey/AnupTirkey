print("hello world")

import matplotlib.pyplot as plt
import numpy as np

x = np.array(["30","40","50"])
y = np.array(["nov","dec","jan"])

plt.plot(x,y)
plt.show()

#matplob.

import matplotlib.pyplot as plt
import numpy as np

x = np.array(["dec","jan","feb"])
y = np.array([30,40,50])

plt.plot(x,y)
plt.show()

def greet():
    return "o i m anup kumar!!  Z"
print(greet())

def add():
    return "int(a+b = 6+10)"
print(add())

import math

print("cos60",math.cos(60))

print("tan30",math.tan(30))

import matplotlib.pyplot as plt
import numpy as np

x = [20000,30000,40000]
y = ["dec","jan","feb"]

plt.xlabel("sal")
plt.ylabel("months")

plt.plot(x,y)
plt.show()

#math
import math

print("cos45",math.cos(45))

print("sin45^2+ cos45^2=",math.sin(45)**2+ math.cos(45)**2)

print("pow(4,2)",math.pow(4,3))
print("sqrt256",math.sqrt(256))

#matplotlib

import matplotlib.pyplot as plt
import numpy as np

x = np.array([100,200,300])
y = np.array(["may","june","july"])

plt.plot(x,y)
plt.show()

#matrix

import numpy as np

matrix = np.array([
    [1,2],
    [3,4]
])

print(matrix)

x = np.array([
    [1,2,3],
    [5,6,7]
])

y = np.array([
    [3,8,9],
    [4,5,8]
])

z = x + y
print(z)

#differential funtions and integrate functions

import sympy as sp

x = sp.Symbol('x')

f = x**2 + x

derivative = sp.diff(f,x)
print(derivative)

#derivative funciton

import sympy as sp

x1 = sp.Symbol('x')

f = x1**3 + x1**2 + 7*x1

derivative = sp.diff(f,x1)
print("differentiation=",derivative)

#integrate

result = sp.integrate(f,x1)
print("integrate =",result)


#matplotlib.

import matplotlib.pyplot as plt
import numpy as np

x = np.array(["150","250"])
y = np.array(["nov","dec"])

plt.plot(x,y)
plt.show()