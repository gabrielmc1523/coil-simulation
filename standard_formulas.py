import logging

from scipy import constants
from scipy import integrate
import numpy as np
import math

logging.basicConfig(
    level=logging.INFO, format='[%(levelname)s] %(message)s'
)

def debye_temp_func(
        v_sound: float, n_atoms: int, volume: float
) -> float:
    '''Returns Debye temperature of the material.
    '''
    return (constants.hbar * v_sound / constants.k) * (6 * np.pi ** 2 * n_atoms / volume) ** (1 / 3)

def volume_func(wire_diameter: float, length: float) -> float:
    '''Returns cylinder volume.
    '''
    return np.pi * (wire_diameter / 2) ** 2 * length

def n_atoms_func(
        density: float, volume: float, molar_mass: float
) -> float:
    '''Returns number of atoms.
    '''
    molar_mass_kg = molar_mass / 1000.0
    n_moles = (density * volume) / molar_mass_kg
    return n_moles * constants.N_A

def _bloch_gruneisen_integrand(x: float, n: int) -> float:
    '''Integrand for Bloch_Gruneisen function.
    '''
    ex = np.exp(x)
    exm1 = np.expm1(x)
    if (exm1 ** 2) == 0:
        return 0
    else:
        return (x ** n * ex) / (exm1 ** 2)

def bloch_gruneisen_func(
        applied_T: float, rho0: float, 
        C: float, n: int, debye_temp: float
) -> float:
    '''Calculates resistivity using the Bloch-Gruneisen formula.
    '''
    return rho0 + C * (applied_T / debye_temp) ** n * \
        integrate.quad(
            _bloch_gruneisen_integrand, 0, debye_temp / applied_T, args=(n,)
        )[0]

def ohms_2nd_law(rho: float, length: float, area: float) -> float:
    '''Calculates resistance using Ohm's 2nd Law.
    '''
    return rho * length / area

def area_func(wire_diameter: float) -> float:
    '''Calculates the area of the circle with the given diameter.
    '''
    return np.pi * (wire_diameter / 2) ** 2

def n_turns_func(length: float, cylinder_diameter: float) -> float:
    '''Calculates number of turns the wire makes around the cylinder.
    '''
    return length / (np.pi * cylinder_diameter)

def ohms_1st_law(voltage: float, resistance: float) -> float:
    '''Calculates current using Ohm's 1st Law.
    '''
    if resistance > 0:
        return voltage / resistance
    else:
        logging.warning(f'''Divide by zero error in Ohm\'s Law, artificially
                        increased resistance to {resistance + 1}''')
        return voltage / (resistance + 1)

def magnetic_flux_density_finite(
        n_turns: float, I: float, cylinder_diameter: float, height: float
) -> float:
    '''Calculates magnetic field at the center of the 
    solenoid.
    '''
    return constants.mu_0 * n_turns * I * \
        math.cos(math.atan(cylinder_diameter / height)) / height

def magnetic_flux_density_infinite(
    n_turns: float, I: float, height: float 
) -> float:
    '''Calculates magnetic field strength at the center of an
    infinitely long solenoid, being a good approximation for
    the magnetic field strength of a solenoid whose length is 
    far larger than its radius
    '''
    return constants.mu_0 * n_turns * I / height

def magnetic_flux_density_short_solenoid(
    n_turns: float, I: float, cylinder_diameter: float
) -> float:
    '''Calculates approximate magnetic flux density at the center
    of a short solenoid
    '''
    radius = cylinder_diameter / 2
    return (constants.mu_0 * I * n_turns * (radius ** 2)) / (2 * math.cbrt(radius ** 2))

def linear_expansion(
        len0: float, delta_T: float, expansion_coeff: float
) -> float:
    '''Calculates linear thermal expansion of object.
    '''
    return len0 * delta_T * expansion_coeff

def area_expansion(
        area0: float, delta_T: float, expansion_coeff: float
) -> float:
    '''Calculates area thermal expansion of object.
    '''
    return area0 * delta_T * expansion_coeff * 2

def volume_expansion(
        volume0: float, delta_T: float, expansion_coeff: float
) -> float:
    '''Calculates volume thermal expansion of object.
    '''
    return volume0 * delta_T * expansion_coeff * 3

def height_func(wire_diameter: float, n_turns: float) -> float:
    '''Calculates height of the solenoid.
    '''
    return wire_diameter * n_turns

def percent_increase(start_value: float, end_value: float) -> float:
    '''Returns the percent increase (decrease if negative) fr om the 
    start value to the end value.
    '''
    return ((end_value - start_value) / start_value) * 100
