import math

import matplotlib.pyplot as plt

import solenoid
import standard_formulas as physics

current = []
angle_formula = []
infinite_formula = []

N = 70
height = 0.07
cyl_diam = 0.1
wire_length = 22.08850219
wire_diam = 0.001
I=20


for x in range(0, 1000):
    current.append(N)
    angle_formula.append(
        physics.magnetic_flux_density_finite(
            n_turns=N/wire_length, I=I, cylinder_diameter=cyl_diam,
            height=height
        )
    )
    infinite_formula.append(
        physics.magnetic_flux_density_infinite(
            n_turns=N/wire_length, I=I, height=height
        )
    )
    N += 1
    wire_length += (math.pi * cyl_diam)
    height += wire_diam

print(current)

fig, ax = plt.subplots()
ax.set_title("Magnetic Flux Density Formulae Comparison")
ax.set_xlabel("Number of turns")
ax.set_ylabel("Estimated Magnetic Flux Density (Tesla)")
ax.plot(current, angle_formula, label='Eq 4')
ax.plot(current, infinite_formula, label='Eq 3')
ax.legend()
plt.show()
