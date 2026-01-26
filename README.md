
<h1 align="center">
  <br>
  Magnetic Field Strength of a Solenoid Simulation
  <br>
</h1>

<h4 align="center">A simple python simulation of the magnetic field strength at the center of a solenoid as its temperature changes.</h4>

<p align="center">
  <a href="#simulation">Simulation</a> •
  <a href="#how-to-use">How To Use</a> •
  <a href="#download">Download</a> •
  <a href="#credits">Credits</a> •
  <a href="#license">License</a>
</p>

## Simulation

* Magnetic Field Strength
  - The primary purpose of this project is to make it very easy to simulate the magnetic field strength of any solenoid in an interactive graph. Currently it can simulate the magnetic field strength using literature resistivity values as well as simulated resistivity values, and it can also plot just the simulated resistivity values. In addition, it is possible to simulate the results with added resistances, if the goal is to simulate the solenoid in the context of a broader circuit with inherent resistance.
* Solenoids
  - There are a few pre-made solenoids (values in constants.json) to try, but it is also possible to add new ones by editing constants.json.
* [Jupyter](https://jupyter.org/)
  - This project was made to be run in a jupyter notebook, so that it can render interactive versions of matplotlib graphs, but it can also be run in pure python by running the main.py file, and inputting some commands, although this is not ideal.

## How To Use

This project was made in [Python](https://www.python.org/), and is best ran in a [Jupyter](https://jupyter.org/) notebook.

Alternatively, a pre-compiled interactive version of the application can be found at [this link](https://drive.google.com/file/d/1gnqlqrQ6tb63NMB2-b2yEjUcEQ6k7K3W/view?usp=sharing) (Note that this executable was compiled for x86-64 on Arch Linux, and may not work on ARM64 systems). This is preferrable if the goal is to simply use the application.

* Using Jupyter

![Jupyter Example](assets/jupyter_example.png)
- When the cell in simulation.ipynb is run, it will produce a graph like the one above. Starting and ending temperatures can be freely chosen between 1 and 500 Kelvin, and the voltage can be chosen between 0 and 200 Volts. Base resistances (in Ohms) can be added, and will each be plotted as a separate function on the graph. Different resistances should be separated by a space, and floats are allowed. If something is wrong, the STATUS label will indicate the problem. Standard matplotlib features like rectange zoom-in and saving the graph as a png are possible by hovering the cursor over the graph, and the Save Changes button will write the values to a .json file in the results/ directory (if there is no results/ directory, it will make one).
* Using the Command Line
- When running main.py, you are able to input commands to interface with the programs. The most basic inputs are --write_values (-wv) and --show_plot (-sp), which can be set to 1 or 0, to set them to true or false. For example:
```
python main.py -sp 1 -wv 0
```
will produce a graph, but won't write the data to the results/ directory. The allowed arguments are as follows:
```
--show_plot/-sp int    --> Whether or not to show the graph (default = 0)
--write_values/-wv int --> Whether or not to write the values to results/ (default = 0)
--sim_value/-sv str    --> What value to simulate, 'sim_b' plots using simulated resistivity, 'sim_fl' plots using literature resistivity, and 'sim_r' plots just the simulated resistivity (default = 'sim_b')
--start_t/-ts int      --> Starting temperature in kelvin (default = 1)
--end_t/-te int        --> Ending temperature in kelvin (default = 400)
--voltage/-v int       --> Applied voltage in volts (default = 20)
--base_r/-br str       --> Base resistances to be added, written as a string of numbers with spaces in between (default = '0')
--coil/-c str          --> Name of the coil from those in constants.json (default = 'copper_solenoid_1')
```
Here is an example command:
```
python main.py -sp 1 -sv 'sim_fl' -ts 200 -te 300 -v 50 -br '0 0.1 1'
```
And here is the result:

![Command Line Example](assets/example_command_line_result.png)

## Download

To use the project, download the coil_sim folder, which constains the simulation.ipynb and main.py files. Jupyter, [matplotlib](https://matplotlib.org/), [numpy](https://numpy.org/), and [scipy](https://scipy.org/) will need to be installed separately.

Alternatively, a pre-compiled interactive version of the application can be found at [this link](https://drive.google.com/file/d/1gnqlqrQ6tb63NMB2-b2yEjUcEQ6k7K3W/view?usp=sharing) (Note that this executable was compiled for x86-64 on Arch Linux, and may not work on ARM64 systems). This is preferrable if the goal is to simply use the application.

## Credits

This software uses the following open source programs/packages:

- [Python](https://www.python.org/)
- [Jupyter](https://jupyter.org/)
- [matplotlib](https://matplotlib.org/)
- [numpy](https://numpy.org/)
- [scipy](https://scipy.org/)

Made by Gabriel.

## License

MIT

