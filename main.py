import argparse

from solenoid import Solenoid

def main():
    parser = argparse.ArgumentParser(description='runs the solenoid simulation')
    parser.add_argument('-sp', '--show_plot', metavar='show_plot', type=int, help='Show plot?', default=0)
    parser.add_argument('-wv', '--write_values', metavar='write_values', type=int, help='Write values to results/?', default=0)
    parser.add_argument('-sv', '--sim_value', metavar='sim_value', type=str, help='Enter value to simulate (sim_b, sim_fl, sim_r)', default='sim_b')
    parser.add_argument('-ts', '--start_t', metavar='start_t', type=int, help='Enter starting temp (kelvin)', default=1)
    parser.add_argument('-te', '--end_t', metavar='end_t', type=int, help='Enter ending temp (kelvin)', default=300)
    parser.add_argument('-v', '--voltage', metavar='voltage', type=int, help='Enter voltage (volts)', default=20)
    parser.add_argument('-br', '--base_r', metavar='base_r', type=str, help='Enter base resistances (ohms)', default='0')
    parser.add_argument('-c', '--coil', metavar='coil', type=str, help='Enter the coil name (in constants.json)', default='copper_solenoid_1')
    parser.add_argument('-z', '--plottwo', metavar='plottwo', type=int, help='Plot both resistivity and simulated field?', default=0)
    parser.add_argument(
        '-ns', '--name_scheme', metavar='name_scheme', type=str,
        help='Enter "br" for base resistance naming, or "time" for timestamp naming'
    )
    args = parser.parse_args()
    
    args.coil = Solenoid.initialize_solenoid(args.coil)
    args.base_r = list(map(float, args.base_r.split()))

    if args.plottwo:
        args.coil.plot_two_fields(
            args.start_t, args.end_t, args.voltage,
            args.base_r, write_values=args.write_values,
            show_plot=args.show_plot, name_scheme=args.name_scheme
        )
    elif args.sim_value == 'sim_r':
        args.coil.plot_resistivity(
            args.start_t, args.end_t, write_values=args.write_values, 
            show_plot=args.show_plot, name_scheme=args.name_scheme
        )
    elif args.sim_value == 'sim_fl':
        args.coil.plot_field_from_lit(
            args.start_t, args.end_t, args.voltage,
            args.base_r, write_values=args.write_values,
            show_plot=args.show_plot, name_scheme=args.name_scheme
        )
    elif args.sim_value == 'sim_b':
        args.coil.plot_simulated_field(
            args.start_t, args.end_t, args.voltage,
            args.base_r, write_values=args.write_values,
            show_plot=args.show_plot, name_scheme=args.name_scheme
        )

if __name__ == '__main__':
    main()
