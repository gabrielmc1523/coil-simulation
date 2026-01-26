from dataclasses import dataclass
import datetime
import json
from material import Material
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import integrate

import standard_formulas as physics


@dataclass
class Solenoid:
    '''Dataclass for simulating electromagnetic coils.

    Solenoid parameters:
    - mass in kg
    - length in meters
    - wire diameter in meters
    - temperature in kelvin
    - cylinder diameter in meters
    - the material should be of the Material class from material.py,
    and the material objects can be defined elsewhere
    '''
    mass: float
    length: float
    wire_diameter: float
    temperature: float
    cylinder_diameter: float
    name: str
    material: Material

    def __post_init__(self):
        self.cross_sect_area = physics.area_func(self.wire_diameter)
        self.gruneisen_constant = Solenoid.fit_C(self)

    @property
    def volume(self):
        return physics.volume_func(self.wire_diameter, self.length)
    
    @property
    def density(self):
        return self.mass / self.volume
    
    @property
    def n_atoms(self):
        return physics.n_atoms_func(
            self.density, self.volume, self.material.molar_mass
        )
    
    @property
    def debye_temp(self):
        return physics.debye_temp_func(
            self.material.speed_of_sound, self.n_atoms, self.volume
        )
    
    @property
    def n_turns(self):
        return physics.n_turns_func(self.length, self.cylinder_diameter)
    
    @property
    def height(self):
        return physics.height_func(self.wire_diameter, self.n_turns)
    
    @staticmethod
    def fit_C(
        coil: 'Solenoid', rho_target=1.68e-8, n=5, temp=300
    ) -> tuple[float, float, float]:
        '''Fits the bloch-gruneisen constant (C) for a material
        '''
        debye_temp = coil.debye_temp
        upper = debye_temp / temp
        upper_cap = min(upper, 200.0)
        integral, err = integrate.quad(
            physics._bloch_gruneisen_integrand, 
            0.0, upper_cap, args=(n,), limit=200
        )
        x = (temp / debye_temp) ** n
        C = (rho_target - coil.material.rho0) / (x * integral)
        return C

    def writeToJson(
            self, base_resistance: float, IV: list, 
            DV: list, file_label: str, data_type: str,
            name_scheme=None
        ) -> None:
        '''Writes new json file with the info in the results/ directory.
        '''
        now = datetime.datetime.now()
        timestamp = now.strftime("%Y%m%d_%H%M%S")
        results_directory = Path('results')
        results_directory.mkdir(exist_ok=True)
        if name_scheme == 'br':
            new_file = f'base{base_resistance}.json'
        elif name_scheme == 'time':
            new_file = f'{timestamp}.json'
        else:
            new_file = f'{file_label}_{timestamp}.json'
        filepath = results_directory / new_file
        with open(filepath, 'w') as results_file:
            results_data = {
                'time_data_added': timestamp,
                'data_type': data_type,
                'x_value': 'temperature',
                'solenoid_name': self.name,
                'material': self.material.material,
            }
            if base_resistance is not None:
                results_data.update({'base_resistance': base_resistance})
            results_data.update({'data': dict(zip(IV, DV))})
            json.dump(results_data, results_file, indent=4)

    def change_temp(self, new_T: float) -> None:
        '''Updates coil geometry for the new temperature.
        '''
        delta_T = new_T - self.temperature
        self.temperature += delta_T
        self.length += physics.linear_expansion(
            self.length, delta_T, self.material.expansion_coeff
        )
        self.cross_sect_area += physics.area_expansion(self.cross_sect_area, delta_T, self.material.expansion_coeff)
        self.wire_diameter = 2 * (np.sqrt(self.cross_sect_area / np.pi))

    def magnetic_field(self, voltage: float, base_resistance=0) -> float:
        '''Calculates magnetic flux density at the center of the 
        solenoid.
        '''
        resistivity = physics.bloch_gruneisen_func(
            self.temperature, self.material.rho0, self.gruneisen_constant, 
            self.material.scattering_N, self.debye_temp
        )
        resistance = physics.ohms_2nd_law(
            resistivity, self.length, self.cross_sect_area
        ) + base_resistance
        current = physics.ohms_1st_law(voltage, resistance)
        return physics.magnetic_flux_density_finite(
            self.n_turns, current, self.cylinder_diameter, self.height
        )
    
    def plot_two_fields(
            self, starting_temp: float, ending_temp: float, voltage: float, 
            base_resistances=None, ax=None, fig=None, write_values=False, show_plot=True,
            name_scheme=None
    ) -> None:
        '''Plots both simulated and literature fields
        '''
        if base_resistances is None: base_resistances = [0]
        if ax is None and fig is None:
            fig, ax = plt.subplots()

        for base_resistance in base_resistances:

            temperatures = []
            fields = []
            self.change_temp(starting_temp)
            
            for degree in range(int(starting_temp), int(ending_temp) + 1):
                magneticField = self.magnetic_field(voltage, base_resistance)
                temperatures.append(self.temperature)
                fields.append(magneticField)
                self.change_temp(degree)

            label = f'(Simulated) {base_resistance} Ohms base resistance'
            if base_resistances == [0]:
                label = 'Simulated'
            ax.plot(temperatures, fields, label=label)

            if write_values:
                self.writeToJson(
                    base_resistance, temperatures, fields, 
                    f'simulated_results_{self.name}_base_resistance_{base_resistance}',
                    'fields', name_scheme=name_scheme
                )

        resistivities = self.material.lit_resistivity
        if base_resistances is None: base_resistances = [0]
        for base_resistance in base_resistances:

            fields = []
            temperatures = []
            for resistivity in resistivities:
                if resistivity[0] >= starting_temp and resistivity[0] <= ending_temp:
                    self.change_temp(resistivity[0])
                    resistance = physics.ohms_2nd_law(
                        resistivity[1], self.length, 
                        self.cross_sect_area
                    ) + base_resistance
                    current = physics.ohms_1st_law(voltage, resistance)
                    temperatures.append(resistivity[0])
                    fields.append(physics.magnetic_flux_density_finite(
                        self.n_turns, current, 
                        self.cylinder_diameter, self.height)
                    )

            if write_values:
                self.writeToJson(
                    base_resistance, temperatures, fields, 
                    f'literature_results_{self.name}_base_resistance_{base_resistance}',
                    'fields', name_scheme=name_scheme
                )

            label = f'(From Lit) {base_resistance} Ohms base resistance'
            if base_resistances == [0]:
                label = 'From Literature'
            ax.plot(
                temperatures, fields, 
                label=label
            )

        ax.set_title(
            'Simulated Magnetic Field and Magnetic Field from Literature versus Temperature'
        )
        ax.set_ylabel('Magnetic Flux Density (Tesla)')
        ax.set_xlabel('Temperature (Kelvin)')
        ax.legend()
        if show_plot:
            plt.show()


    def plot_simulated_field(
            self, starting_temp: float, ending_temp: float, voltage: float, 
            base_resistances=None, ax=None, fig=None, write_values=False, show_plot=True,
            name_scheme=None
    ) -> None:
        '''Plots the simulated magnetic flux density of the solenoid on the y-axis
        and the temperature on the x-axis for a given range of temperatures.
        '''
        if base_resistances is None: base_resistances = [0]
        if ax is None and fig is None:
            fig, ax = plt.subplots()

        for base_resistance in base_resistances:

            temperatures = []
            fields = []
            self.change_temp(starting_temp)
            
            for degree in range(int(starting_temp), int(ending_temp) + 1):
                magneticField = self.magnetic_field(voltage, base_resistance)
                temperatures.append(self.temperature)
                fields.append(magneticField)
                self.change_temp(degree)

            ax.plot(temperatures, fields, label=f'{base_resistance} Ohms base resistance')

            if write_values:
                self.writeToJson(
                    base_resistance, temperatures, fields, 
                    f'simulated_results_{self.name}_base_resistance_{base_resistance}',
                    'fields', name_scheme=name_scheme
                )

        ax.set_title('Magnetic Field vs Temperature')
        ax.set_ylabel('Magnetic Flux Density (Tesla)')
        ax.set_xlabel('Temperature (Kelvin)')
        ax.legend()
        if show_plot:
            plt.show()

    def plot_field_from_lit(
            self, starting_temp: float, ending_temp: float, voltage: float, 
            base_resistances=None, ax=None, fig=None, write_values=False,
            show_plot=True, name_scheme=None
    ) -> None:
        '''Plots the simulated magnetic field strength of the solenoid on the y-axis
        and the temperature on the x-axis for a given range of temperatures. Resistivity
        data is taken from literature values in the constants.json file.
        '''
        resistivities = self.material.lit_resistivity
        if base_resistances is None: base_resistances = [0]
        if ax is None and fig is None:
            fig, ax = plt.subplots()
        for base_resistance in base_resistances:

            fields = []
            temperatures = []
            for resistivity in resistivities:
                if resistivity[0] >= starting_temp and resistivity[0] <= ending_temp:
                    self.change_temp(resistivity[0])
                    resistance = physics.ohms_2nd_law(
                        resistivity[1], self.length, 
                        self.cross_sect_area
                    ) + base_resistance
                    current = physics.ohms_1st_law(voltage, resistance)
                    temperatures.append(resistivity[0])
                    fields.append(physics.magnetic_flux_density_finite(
                        self.n_turns, current, 
                        self.cylinder_diameter, self.height)
                    )

            if write_values:
                self.writeToJson(
                    base_resistance, temperatures, fields, 
                    f'literature_results_{self.name}_base_resistance_{base_resistance}',
                    'fields', name_scheme=name_scheme
                )

            ax.plot(
                temperatures, fields, 
                label=str(base_resistance) + ' Ohms base resistance')

        ax.set_title(
            'Magnetic Field vs Temperature based on literature values'
        )
        ax.set_ylabel('Magnetic Flux Density (Tesla)')
        ax.set_xlabel('Temperature (Kelvin)')
        ax.legend()
        if show_plot:
            plt.show()
        
    def plot_resistivity(
            self, starting_temp: float, ending_temp: float, ax=None, fig=None, 
            write_values=False, show_plot=True, name_scheme=None
    ) -> None:
        '''Calculates resistivity of the material for all
        temperatures in the given range using the Bloch-Gruneisen 
        function, then writes them to new json files in the results/ 
        directory, and also plots the data.
        '''
        temperatures = []
        resistivities = []
        self.change_temp(starting_temp)
    
        for degree in range(int(starting_temp), int(ending_temp) + 1):
            resistivity = physics.bloch_gruneisen_func(
                self.temperature, self.material.rho0, self.gruneisen_constant, 
                self.material.scattering_N, self.debye_temp
            ).real
            temperatures.append(self.temperature)
            resistivities.append(resistivity)
            self.change_temp(degree)

        if write_values:
            self.writeToJson(
                None, temperatures, resistivities, 
                f'resistivity_results_{self.name}', 'resistivities',
                name_scheme=name_scheme
            )

        if ax is None and fig is None:
            fig, ax = plt.subplots()
        ax.plot(temperatures, resistivities)
        ax.set_title('Resistivity vs Temperature')
        ax.set_ylabel('Resistivity (Ohm Meters)')
        ax.set_xlabel('Temperature (Kelvin)')
        if show_plot:
            plt.show() 
    
    @staticmethod
    def initialize_solenoid(solenoid_name: str) -> 'Solenoid':
        '''Creates solenoid object from the solenoid data in 
        constants.json.
        '''
        with open('constants.json', 'r') as constants_file:
            coil_data = json.load(constants_file)['coils'][solenoid_name]
            return Solenoid(
                coil_data['mass'], coil_data['wire_length'], 
                coil_data['wire_diameter'], coil_data['room_temp'],
                coil_data['coil_diameter'], solenoid_name, 
                Material(coil_data['material'])
            )
