print("hello world")

import matplotlib.pyplot as plt
import numpy as np

x = np.array([10,20,30])
y = np.array(["oct","nov","dec"])

plt.plot(x,y)
plt.show()

import math
print("cos30",math.cos(math.radians(30)))   

import numpy as np

a = np.array([
    [1,2,3],
    [5,6,7],
    [6,4,5]
])

b = np.array([
    [5,8,9],
    [6,7,9],
    [1,3,4]
])

sum = a+b
print("sum",sum)

print("sin30",math.sin(math.radians(30)))

for i in range(3,3000):
    print(i)

import tkinter as tk

root = tk.Tk()

root.title("my forth application")
root.geometry("300x200")
label = tk.Label(root, text="hello world i m anup tirkey, mechanical engr",
                 font=("Arial", 40), bg="blue")
label.pack()


root.mainloop()