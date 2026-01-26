import argparse
import json
import logging
import os

import matplotlib.pyplot as plt
import numpy as np

import standard_formulas as physics

logging.basicConfig(
    level=logging.INFO, format='[%(levelname)s] %(message)s'
)

def remove_underscores(string: str) -> str:
    '''Replaces underscores with spaces
    '''
    new_str = ''
    list_str = list(string)
    for character in list_str:
        if character == '_':
            new_str += ' '
        else:
            new_str += character
    return new_str

def ratio_between_data(
        data1: dict, data2: dict, label1: str, label2: str,
    ) -> None:
    x = []
    y = []
    for _, key in enumerate(data1):
        x.append(int(key))
        y.append(data1[key] / data2[key])
    fig, ax = plt.subplots()
    ax.plot(x, y)
    ax.set_title(f'Ratio between {label1} and {label2}')
    ax.set_xlabel('Temperature')
    ax.legend()
    plt.show()

def plot_json(
        start: float, end: float, data_list: list, 
        ax=None, fig=None, show_plot=True, degree=None,
        compare=True, d_order=None, title=None, xlabel=None,
        ylabel=None, legend=None, dtitle=None
) -> None:
    '''Plots the data in the json file provided.
    '''
    if d_order is not None:
        derivatives = []

    if ax is None and fig is None:
        fig, ax = plt.subplots()
    if start > end:
        logging.error(
            'Requested start value is greater than requested end value.'
        )
        raise ValueError

    for i, data_file_name in enumerate(data_list):
        with open(data_file_name, 'r') as f:
            data_file = json.load(f)
            if int(list(data_file['data'].keys())[0]) > start:
                logging.warning(
                    'Requested start value is lower than lowest data point.'
                )
            if int(list(data_file['data'].keys())[-1]) < end:
                logging.warning(
                    'Requested start value is higher than highest data point.'
                )
            x = []
            y = []
            for j, key in enumerate(data_file['data']):
                if int(int(key)) >= start and int(key) <= end:
                    x.append(int(key))
                    y.append(data_file['data'][key])

            if (not bool(degree)) or (bool(degree) and compare):
                label=f'File {os.path.basename(data_file_name)[:5] + '.json'}'
                if not (legend is None):
                    label = remove_underscores(legend.strip().split()[i])
                ax.plot(
                    x, y, label=label
                )
            if bool(degree):
                polynomial = np.polynomial.polynomial.Polynomial.fit(
                    x, y, degree
                )
                if bool(degree):
                    x_fit = np.linspace(start, end, num=int(end - start + 1))
                    y_fit = polynomial(x_fit)
                    label=f'Best fit (deg={degree}) for File {os.path.basename(data_file_name)[:5] + '.json'}'
                    if not (legend is None):
                        label = remove_underscores(legend.strip().split()[i])
                    ax.plot(
                        x_fit, y_fit, label=label
                    )
                if bool(d_order):
                    deriv = polynomial.deriv(d_order)
                    x_fit = np.linspace(start, end, num=int(end - start + 1))
                    y_fit = deriv(x_fit)
                    derivatives.append(
                        {
                            'file': os.path.basename(data_file_name)[:5] + '.json',
                            'x_fit': x_fit,
                            'y_fit': y_fit
                        }
                    )

    if title is None:
        ax.set_title(f'Plot of {data_file['data_type']}')
    else:
        ax.set_title(title)
    if ylabel is None:
        ax.set_ylabel(data_file['data_type'].capitalize())
    else:
        ax.set_ylabel(ylabel)
    if xlabel is None:
        ax.set_xlabel(data_file['x_value'].capitalize())
    else:
        ax.set_xlabel(xlabel)
    ax.legend()
    if show_plot:
        plt.show()
    if d_order is not None:
        plt.close('all')
        fig, ax = plt.subplots()
        if dtitle is None:
            ax.set_title(f'Derivatives of data')
        else:
            ax.set_title(dtitle)
        ax.set_ylabel('dy/dx')
        if xlabel is None:
            ax.set_xlabel(data_file['x_value'].capitalize())
        else:
            ax.set_xlabel(xlabel)
        for i, derivative in enumerate(derivatives):
            label=f'Derivative of {derivative['file']}'
            if not (legend is None):
                label = remove_underscores(legend.strip().split()[i])
            ax.plot(
                derivative['x_fit'], derivative['y_fit'], 
                label=label
            )
        ax.legend()
        plt.show()

def main():
    parser = argparse.ArgumentParser(description='analyzes json data')
    parser.add_argument('-f', '--set_file', metavar='set_file', type=str)
    parser.add_argument('-fs', '--set_files', metavar='set_files', type=str)
    parser.add_argument('-t', '--time_added', metavar='time_added', type=int, default=0)
    parser.add_argument('-dt', '--data_type', metavar='data_type', type=int, default=0)
    parser.add_argument('-n', '--name', metavar='name', type=int, default=0)
    parser.add_argument('-m', '--material', metavar='material', type=int, default=0)
    parser.add_argument('-br', '--base_r', metavar='base_r', type=int, default=0)
    parser.add_argument('-va', '--value_at', metavar='value_at', type=str)
    parser.add_argument('-di', '--difference', metavar='difference', type=str)
    parser.add_argument('-dp', '--increase', metavar='increase', type=str)
    parser.add_argument('-sv', '--start_value', metavar='start_value', type=int)
    parser.add_argument('-ev', '--end_value', metavar='end_value', type=int)
    parser.add_argument('-dgr', '--degree', metavar='degree', type=int)
    parser.add_argument('-cmpr', '--compare_best_fit', metavar='compare_best_fit', type=int)
    parser.add_argument('-derv', '--deriv_order', metavar='deriv_order', type=int)
    parser.add_argument('--title', metavar='title', type=str)
    parser.add_argument('--legend', metavar='legend', type=str)
    parser.add_argument('--xlabel', metavar='xlabel', type=str)
    parser.add_argument('--ylabel', metavar='ylabel', type=str)
    parser.add_argument('--dtitle', metavar='dtitle', type=str)
    args = parser.parse_args()

    if args.set_file is not None and args.set_files is None:
        with open(f'results/{args.set_file}.json', 'r') as f:
            data = json.load(f)
            if args.time_added: logging.info(data['time_data_added'])
            if args.data_type: logging.info(f'X value: {data['x_value']} Y value: {data['data_type']}')
            if args.name: logging.info(data['solenoid_name'])
            if args.material: logging.info(data['material'])
            if args.base_r: logging.info(data['base_resistance'])

            if args.value_at is not None:
                logging.info(f'Value at {args.value_at}, {data['x_value']} : {data['data'][args.value_at]}')

            if args.difference is not None:
                args.difference = list(args.difference.split())
                logging.info(f'''Difference from {args.difference[0]} to {args.difference[1]}: 
                            {data['data'][args.difference[1]] - data['data'][args.difference[0]]}''')

            if args.increase is not None:
                args.increase = list(args.increase.split())
                start_val = data['data'][args.increase[0]]
                end_val = data['data'][args.increase[1]]
                range_val = data['data'][max(data['data'].keys(), key=int)] - data['data'][min(data['data'].keys(), key=int)]

                percent_inc = physics.percent_increase(start_val, end_val)
                normalized = (end_val - start_val) / range_val

                logging.info(f'''Percent Increase from {args.increase[0]} to {args.increase[1]}:
                    {percent_inc}, normalized (divided by {range_val}): {normalized}
                ''')

                
    if args.set_file is None and args.set_files is not None:
        files = args.set_files.split()
        plot_json(
            args.start_value, args.end_value, files, show_plot=True, 
            compare=args.compare_best_fit, degree=args.degree,
            d_order=args.deriv_order, legend=args.legend, title=args.title,
            dtitle=args.dtitle, xlabel=args.xlabel, ylabel=args.ylabel
        )

    else:
        logging.error('No file selected.')


if __name__ == '__main__':
    main()
