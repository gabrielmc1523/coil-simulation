from dataclasses import dataclass
import json

@dataclass
class Material:
    '''Dataclass for making data for materials in constants.json more
    usable in code.

    Material parameters:
    - molar mass in grams per mole
    - rho0 is the intrinsic resistivity at t -> 0°K in Ohm meters
    - speed of sound is the average speed of sound in the material, in
    meters per second
    - expansion coefficient is the coefficient of linear expansion of
    the material, in degrees celsius^-1 or degrees kelvin^-1
    - scattering N is the scattering constant of the material used in
    the Bloch-Gruneisen function, which is 5 for most metals
    - the gruneisen constant is C in the Bloch-Gruneisen formula,
    which can be fitted in the fit_C static method in solenoid.py
    - lit_resistivity is a list of literature values for the material's
    resistivity at varying temperatures, stored in constants.json
    '''
    material: str

    def __post_init__(self):
        with open('constants.json', 'r') as constants_file:
            constants_data = json.load(constants_file)
        self._data = constants_data['materials'][self.material]

    @property
    def name(self):
        return self._data['name']

    @property
    def molar_mass(self):
        return self._data['molar_mass']
        
    @property
    def rho0(self):
        return self._data['rho0']
    
    @property
    def speed_of_sound(self):
        return self._data['speed_of_sound']
        
    @property
    def expansion_coeff(self):
        return self._data['expansion_coeff']
        
    @property
    def scattering_N(self):
        return self._data['scattering_N']
        
    @property
    def lit_resistivity(self):
        return self._data['lit_resistivity']