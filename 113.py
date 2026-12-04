print("hello world")

for i in range(2,2000):
    print(i)

import math

print("cos30=", math.cos(math.radians(30))) 
print("sin30=",math.sin(math.radians(30)))
print("tan30=",math.tan(math.radians(30)))

import tkinter as tk

root = tk.Tk()

root.title("fifth application")
root.geometry("300x200")

label = tk.Label(root, text="hello world i m anup tirkey, mechanical engineer",bg="pink")
label.pack()

root.mainloop()

#matrix
import numpy as np

a = np.array([
    [2,5,6],
    [5,6,8],
    [3,4,7]
])
print("a=",a)

b = np.array([
    [3,5,6],
    [6,8,9],
    [1,6,9]
])
print("b=",b)

sum = a+b
print("sum",sum)

product = a*b
print("product",product)

#matplotlib

import matplotlib.pyplot as plt
import numpy as np

x = np.array([30,35,37])
y = np.array(["oct","nov","dec"])

plt.xlabel("temp")
plt.ylabel("months")
plt.plot(x,y)
plt.show()

#fibonacci
print("Fibonacci number")

a = 0
b = 1

j = int(input("Enter number: "))

for i in range(j):
    print(a, end=" ")
    sum = a + b
    a = b
    b = sum

#math

import math

print(" \n sqrt (81)= ",math.sqrt(81))
print("\n  cbrt(81) = ",math.cbrt(81))

#Calculus

import sympy as sp

x = sp.symbols('x')

f = 9*x**9 + 5*x**8 + 6*x**7 + 5*x**6

diff = sp.diff(f,x)
print("differentiation=",diff)

integrate = sp.integrate(f,x)
print("integrate=",integrate)

#fourth Loop
for j in range(4,2000):
    print(j)

#math

print("factorial of 9 =",math.factorial(9))    

#permutation and combination
print("6pr3=",math.perm(6,3))
print("7p5=",math.perm(7,5))
print("8c3=",math.comb(5,3))


