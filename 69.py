print("hello world")

import math

print("cos30",math.cos(30))
print("sin30",math.sin(30))

#matplotlib
import matplotlib.pyplot as plt
import numpy as np

x = np.array(["oct","nov","dec"])
y = np.array([200,300,400])

plt.plot(x,y)
plt.show()

#integration and differentiation

import sympy as sp

x =sp.Symbol('x')

f = x**3 + x**2 + 4*x

diff = sp.diff(f,x)

print("diff = ",diff)

#integrate

integrate = sp.integrate(f,x)

print("integrate = ",integrate)

#matplotlib
import matplotlib.pyplot as plt
import numpy as np

x = np.array(["nov","dec","jan"])
y = np.array([150,200,300])

plt.plot(x,y)
plt.show()

#matrix

import numpy as np

x = np.array([
    [1,2,3],
    [4,2,5]
])

y = np.array([
    [2,8,9],
    [5,6,7]
])

z = x+y
print("matrix =",z)

z1 = x*y
print("matrix multiply=",z1)

z2 = x**2 + y**2 + 2*x*y
print("matrix quadratic equation",z2)

#binomial expression

import sympy as sp

x, y = sp.symbols('x y')

expression = (x+y)**3
print(sp.expand(expression))

#polynomials
import sympy as sp

x = sp.symbols('x')

polynomial = 2*x**3 + 3*x**2 + 7

print("polynomial=", polynomial)

#newton second Law

mass = 10  #kg
acceleration = 3 #m/s2

force = mass * acceleration
print("force = ",force,"N")


#strength of materials

# Uniform bar under an axial tensile load
force = 10000          # N
area = 500e-6          # 500 mm² converted to m²
length = 2            # m
young_modulus = 200e9  # Pa (200 GPa)

stress = force / area
strain = stress / young_modulus
elongation = force * length / (area * young_modulus)

print("Stress =", stress / 1e6, "MPa")
print("Strain =", strain)
print("Elongation =", elongation * 1000, "mm")

#fluid Mechanics

import math

def density(mass, volume):
    return mass / volume

def hydrostatic_pressure(rho, depth, gravity=9.81):
    return rho * gravity * depth

def flow_rate(area, velocity):
    return area * velocity

def reynolds_number(rho, velocity, diameter, dynamic_viscosity):
    return rho * abs(velocity) * diameter / dynamic_viscosity

def outlet_velocity(area1, velocity1, area2):
    return area1 * velocity1 / area2


# Example inputs — use SI units
mass = 1000          # kg
volume = 1           # m³
depth = 3            # m
diameter1 = 0.05      # Inlet diameter, m
diameter2 = 0.025     # Outlet diameter, m
velocity1 = 2        # Inlet average velocity, m/s
viscosity = 0.001    # Dynamic viscosity, Pa·s

# Calculate density and circular pipe areas
rho = density(mass, volume)
area1 = math.pi * diameter1**2 / 4
area2 = math.pi * diameter2**2 / 4

# Call the functions
pressure = hydrostatic_pressure(rho, depth)
Q = flow_rate(area1, velocity1)
Re = reynolds_number(rho, velocity1, diameter1, viscosity)
velocity2 = outlet_velocity(area1, velocity1, area2)

# Display results
print(f"Density: {rho:.2f} kg/m³")
print(f"Gauge pressure at {depth:g} m: {pressure:.2f} Pa")
print(f"Volume flow rate: {Q:.6f} m³/s")
print(f"Inlet Reynolds number: {Re:.0f}")
print(f"Outlet velocity: {velocity2:.2f} m/s")