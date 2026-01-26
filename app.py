import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk

from solenoid import Solenoid


class SimGUI:
    def __init__(self):
        # ---------------------------
        # Root window + global style
        # ---------------------------
        self.root = tk.Tk()
        self.root.title("Coil Simulation — Minimal")
        self.root.geometry("1000x560")
        self.root.minsize(1000, 560)

        # Global padding around everything
        self.root.configure(padx=16, pady=16, bg="#ffffff")

        # Set global font and some default options
        default_font = ("Segoe UI", 10)
        self.root.option_add("*Font", default_font)
        self.root.option_add("*Background", "#ffffff")
        self.root.option_add("*Foreground", "#111111")

        style = ttk.Style()
        style.theme_use("clam")  # stable, minimal theme

        # Minimal theme tweaks
        style.configure(".", background="#ffffff", foreground="#111111")
        style.configure("TLabel", background="#ffffff", foreground="#111111")
        style.configure("TFrame", background="#ffffff")
        style.configure("TCheckbutton", background="#ffffff", foreground="#111111")
        style.configure("TLabelframe", background="#ffffff", foreground="#111111")
        style.configure("TLabelframe.Label", font=("Segoe UI", 10, "bold"))
        style.configure("TButton",
                        padding=6,
                        relief="flat",
                        background="#f0f0f0")
        style.map("TButton", background=[("active", "#e6e6e6")])

        # ---------------------------
        # Title
        # ---------------------------
        title_label = ttk.Label(
            self.root, text="Coil Simulation", font=("Segoe UI", 18, "bold")
        )
        title_label.pack(pady=(2, 12))

        # ---------------------------
        # Main container (vertical)
        # ---------------------------
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill="both", expand=True)

        # We'll place two columns inside main_frame:
        # left_col for inputs (fixed width-ish), right_col for graph (expandable)
        left_col = ttk.Frame(main_frame)
        right_col = ttk.Frame(main_frame)

        left_col.pack(side="left", fill="y", anchor="n")
        right_col.pack(side="right", fill="both", expand=True)

        # ---------------------------
        # Parameters (LabelFrame)
        # ---------------------------
        params_lf = ttk.LabelFrame(left_col, text="Simulation Parameters")
        params_lf.pack(fill="x", padx=(0, 12), pady=(0, 12))

        # 2-column grid inside params_lf: labels in col0, widgets in col1; repeat rows
        pad_opts = {"padx": 8, "pady": 6, "sticky": "w"}

        # Start Temp
        ttk.Label(params_lf, text="Starting Temperature (K)").grid(row=0, column=0, **pad_opts)
        self.start_temp = tk.IntVar(value=200)
        self.start_spin = tk.Spinbox(
            params_lf, from_=1, to=2000, textvariable=self.start_temp, width=10,
            font=("Segoe UI", 10)
        )
        self.start_spin.grid(row=0, column=1, **pad_opts)

        # End Temp
        ttk.Label(params_lf, text="Ending Temperature (K)").grid(row=1, column=0, **pad_opts)
        self.end_temp = tk.IntVar(value=300)
        self.end_spin = tk.Spinbox(
            params_lf, from_=2, to=2000, textvariable=self.end_temp, width=10,
            font=("Segoe UI", 10)
        )
        self.end_spin.grid(row=1, column=1, **pad_opts)

        # Voltage
        ttk.Label(params_lf, text="Voltage (V)").grid(row=2, column=0, **pad_opts)
        self.voltage = tk.IntVar(value=20)
        self.voltage_spin = tk.Spinbox(
            params_lf, from_=1, to=10 ** 12, textvariable=self.voltage, width=12,
            font=("Segoe UI", 10)
        )
        self.voltage_spin.grid(row=2, column=1, **pad_opts)

        # Base resistances
        ttk.Label(params_lf, text="Base Resistances (Ω)").grid(row=3, column=0, **pad_opts)
        self.base_res = tk.StringVar(value="1 2 3")
        self.base_entry = ttk.Entry(params_lf, width=14, textvariable=self.base_res)
        self.base_entry.grid(row=3, column=1, **pad_opts)

        # Make the label column right-aligned
        params_lf.grid_columnconfigure(0, weight=0)
        params_lf.grid_columnconfigure(1, weight=1)

        # ---------------------------
        # Options (LabelFrame)
        # ---------------------------
        options_lf = ttk.LabelFrame(left_col, text="Options")
        options_lf.pack(fill="x", padx=(0, 12), pady=(0, 12))

        ttk.Label(options_lf, text="Value(s) to Simulate").grid(row=0, column=0, **pad_opts)
        ttk.Label(options_lf, text="Coil Selection").grid(row=2, column=0, **pad_opts)

        self.sim_options = [
            "Resistivity",
            "Simulated Field",
            "Field from Literature Values",
            "Simulated Field and Field from Literature Values",
        ]
        self.value_to_simulate = ttk.Combobox(options_lf, values=self.sim_options, width=28, state="readonly")
        self.value_to_simulate.set("Simulated Field")
        self.value_to_simulate.grid(row=0, column=1, **pad_opts)

        self.coil_options = ["Copper Solenoid #1"]
        self.select_coil = ttk.Combobox(options_lf, values=self.coil_options, width=28, state="readonly")
        self.select_coil.set("Copper Solenoid #1")
        self.select_coil.grid(row=2, column=1, **pad_opts)

        options_lf.grid_columnconfigure(0, weight=0)
        options_lf.grid_columnconfigure(1, weight=1)

        # ---------------------------
        # Actions (LabelFrame)
        # ---------------------------
        actions_lf = ttk.LabelFrame(left_col, text="Actions")
        actions_lf.pack(fill="x", padx=(0, 12), pady=(0, 12))

        self.write_values_state = tk.BooleanVar(value=False)
        self.popout_state = tk.BooleanVar(value=False)

        self.popout_cb = ttk.Checkbutton(actions_lf, text="Popout Graph", variable=self.popout_state)
        self.popout_cb.grid(row=0, column=0, padx=6, pady=8, sticky="w")

        self.update_btn = ttk.Button(actions_lf, text="Update Graph", command=self.update_graph)
        self.update_btn.grid(row=1, column=0, padx=6, pady=10, sticky="ew")

        actions_lf.grid_columnconfigure(0, weight=1)

        # Add a small "about" / status label at the bottom of left column
        self.status_label = ttk.Label(left_col, text="Ready", font=("Segoe UI", 9))
        self.status_label.pack(padx=(0, 12), pady=(6, 0), anchor="w")

        # ---------------------------
        # Graph area (right column)
        # ---------------------------
        graph_lf = ttk.LabelFrame(right_col, text="Graph")
        graph_lf.pack(fill="both", expand=True, padx=(12, 0))

        # This frame will contain and expand the matplotlib canvas
        self.graph_host = ttk.Frame(graph_lf)
        self.graph_host.pack(fill="both", expand=True, padx=6, pady=6)

        # Keep a reference for the canvas (None initially)
        self.graph = None

        # ---------------------------
        # Run the application
        # ---------------------------
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.mainloop()

    # ---------------------------
    # Helpers
    # ---------------------------
    def _safe_parse_base_resistances(self, text):
        """Return a list of floats parsed from a whitespace/comma-separated string.
        Returns an empty list on parse failure (and updates status)."""
        try:
            # allow commas and spaces
            normalized = text.replace(",", " ").strip()
            if not normalized:
                return []
            parts = normalized.split()
            numbers = [float(p) for p in parts]
            return numbers
        except Exception as e:
            self.status_label.config(text=f"Invalid base resistances: {e}")
            return []

    def _clear_graph(self):
        """Destroy any existing embedded graph and close Matplotlib figures."""
        if self.graph:
            widget = self.graph.get_tk_widget()
            # widget might have been destroyed already
            try:
                widget.destroy()
            except Exception:
                pass
            self.graph = None
        plt.close("all")

    def _on_close(self):
        # clean up matplotlib resources before quitting
        self._clear_graph()
        self.root.destroy()

    # ---------------------------
    # Main graph update
    # ---------------------------
    def update_graph(self):
        self.status_label.config(text="Updating...")
        self.root.update_idletasks()

        # clean previous graph (if any)
        self._clear_graph()

        popout = self.popout_state.get()

        # create figure and axes
        fig, ax = plt.subplots(figsize=(7.6, 4.4), dpi=100)
        fig.subplots_adjust(left=0.15)

        # parse inputs safely
        base_r = self._safe_parse_base_resistances(self.base_res.get())

        # load coil (wrap in try so UI doesn't crash)
        try:
            if self.select_coil.get() == "Copper Solenoid #1":
                self.coil = Solenoid.initialize_solenoid("copper_solenoid_1")
        except Exception as e:
            self.status_label.config(text=f"Error initializing coil: {e}")
            return

        sim_choice = self.value_to_simulate.get()
        start = self.start_temp.get()
        end = self.end_temp.get()
        voltage = self.voltage.get()

        try:
            if sim_choice == "Resistivity":
                self.coil.plot_resistivity(
                    start,
                    end,
                    write_values=self.write_values_state.get(),
                    show_plot=popout,
                    name_scheme="time",
                    fig=fig,
                    ax=ax,
                )
            elif sim_choice == "Field from Literature Values":
                self.coil.plot_field_from_lit(
                    start,
                    end,
                    voltage,
                    base_r,
                    write_values=self.write_values_state.get(),
                    show_plot=popout,
                    name_scheme="time",
                    fig=fig,
                    ax=ax,
                )
            elif sim_choice == "Simulated Field":
                self.coil.plot_simulated_field(
                    start,
                    end,
                    voltage,
                    base_r,
                    write_values=self.write_values_state.get(),
                    show_plot=popout,
                    name_scheme="time",
                    fig=fig,
                    ax=ax,
                )
            else:  # Simulated Field and Field from Literature Values
                self.coil.plot_two_fields(
                    start,
                    end,
                    voltage,
                    base_r,
                    write_values=self.write_values_state.get(),
                    show_plot=popout,
                    name_scheme="time",
                    fig=fig,
                    ax=ax,
                )
        except Exception as e:
            self.status_label.config(text=f"Error during simulation: {e}")
            return

        # show popout or embed
        if popout:
            # show as separate Matplotlib window
            try:
                plt.show()
            except Exception as e:
                self.status_label.config(text=f"Could not popout: {e}")
                return
            finally:
                # ensure we close figs after user closes the external window
                plt.close("all")
        else:
            # embed into GUI inside the graph_host frame
            try:
                self.graph = FigureCanvasTkAgg(fig, master=self.graph_host)
                self.graph.draw()
                widget = self.graph.get_tk_widget()
                widget.pack(fill="both", expand=True)
            except Exception as e:
                self.status_label.config(text=f"Embed failed: {e}")
                return

        self.status_label.config(text="Done")


if __name__ == "__main__":
    SimGUI()

