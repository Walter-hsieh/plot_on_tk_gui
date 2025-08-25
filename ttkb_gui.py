import pandas as pd
import matplotlib.colors as mcolors
import os
import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import ttkbootstrap as ttkb
from ttkbootstrap.constants import *

class PlotterApp(ttkb.Window):
    def __init__(self):
        super().__init__(themename="cosmo")
        self.title("Adsorption Isotherm Plotter")
        self.geometry("800x600")

        self.color_list = list(mcolors.TABLEAU_COLORS.values())
        self.files = list(filter(lambda x: 'xlsx' in x, os.listdir()))
        self.plot_title_default = 'This is your plot title'

        self._create_widgets()
        self._create_plot_area()

    def _create_widgets(self):
        # --- Paned Window for resizable layout ---
        paned_window = ttkb.PanedWindow(self, orient=HORIZONTAL)
        paned_window.pack(fill=BOTH, expand=True, padx=10, pady=10)

        # --- Control Panel (Left Pane) ---
        control_pane = ttkb.Frame(paned_window, padding=10)
        paned_window.add(control_pane, weight=1)

        # --- Plot Area (Right Pane) ---
        plot_pane = ttkb.Frame(paned_window, padding=10)
        paned_window.add(plot_pane, weight=3)

        self._create_control_panel(control_pane)
        self._create_plot_area(plot_pane)

        # --- Status Bar ---
        self.action_label = ttkb.Label(self, text="Ready", anchor=W)
        self.action_label.pack(side=BOTTOM, fill=X, padx=10, pady=(0, 5))

    def _create_control_panel(self, parent):
        # --- File Control ---
        file_frame = ttkb.Labelframe(parent, text="File Control", padding=10)
        file_frame.pack(fill=X, pady=5)

        file_label = ttkb.Label(file_frame, text="Select File:")
        file_label.grid(row=0, column=0, padx=5, pady=5, sticky=W)
        self.cb = ttkb.Combobox(file_frame, values=self.files, bootstyle="primary")
        self.cb.grid(row=0, column=1, padx=5, pady=5, sticky=EW)
        file_frame.grid_columnconfigure(1, weight=1)
        # The "Open file" button will be removed in the next step

        # --- Plot Settings ---
        plot_frame = ttkb.Labelframe(parent, text="Plot Settings", padding=10)
        plot_frame.pack(fill=X, pady=5)

        title_label = ttkb.Label(plot_frame, text="Plot Title:")
        title_label.grid(row=0, column=0, padx=5, pady=5, sticky=W)
        self.plot_title_inp = ttkb.Entry(plot_frame, bootstyle="primary")
        self.plot_title_inp.grid(row=0, column=1, padx=5, pady=5, sticky=EW)
        plot_frame.grid_columnconfigure(1, weight=1)
        # The "Set plot title" button will be removed in the next step

        # --- Export ---
        export_frame = ttkb.Labelframe(parent, text="Export", padding=10)
        export_frame.pack(fill=X, pady=5)

        save_label = ttkb.Label(export_frame, text="Save As:")
        save_label.grid(row=0, column=0, padx=5, pady=5, sticky=W)
        self.img_name = ttkb.Entry(export_frame, bootstyle="primary")
        self.img_name.grid(row=0, column=1, padx=5, pady=5, sticky=EW)
        save_fig_btn = ttkb.Button(export_frame, text='Save Plot', command=self.save_image, bootstyle="success")
        save_fig_btn.grid(row=1, column=0, columnspan=2, padx=5, pady=5, sticky=EW)
        export_frame.grid_columnconfigure(1, weight=1)

        self.cb.bind('<<ComboboxSelected>>', self.plot_data)
        self.plot_title_inp.bind('<KeyRelease>', self.update_plot_title)


        # --- Quit Button ---
        quit_button = ttkb.Button(parent, text='Quit', command=self.quit, bootstyle="danger")
        quit_button.pack(side=BOTTOM, fill=X, pady=20)


    def _create_plot_area(self, parent):
        self.figure = plt.Figure(figsize=(5, 4), dpi=100)
        self.figure.set_facecolor("#f0f0f0") # Match ttkbootstrap theme
        self.ax = self.figure.add_subplot(111)
        self.ax.set_title(self.plot_title_default)
        self.ax.set_xlabel("time_min")
        self.ax.set_ylabel("water uptake_wt.%")

        self.canvas = FigureCanvasTkAgg(self.figure, master=parent)
        self.canvas.get_tk_widget().pack(fill=BOTH, expand=True)
        self.canvas.draw()

    def update_plot_title(self, event=None):
        plot_title = self.plot_title_inp.get()
        self.ax.set_title(plot_title or self.plot_title_default)
        self.canvas.draw()
        self.action_label.configure(text='Plot title updated')

    def save_image(self):
        string = self.img_name.get()
        if string:
            self.figure.savefig(string, dpi=1000)
            self.action_label.configure(text=f'Image saved as {string}')
        else:
            self.action_label.configure(text='Please enter a name for the image.')

    def plot_data(self, event=None):
        filename = self.cb.get()
        if not filename:
            self.action_label.configure(text='Please select a file to plot.')
            return

        try:
            df = pd.read_excel(filename)
            colnames = df.columns
            columns = len(df.columns)

            self.ax.clear() # Clear previous plot

            for i in range(columns - 1):
                label = colnames[1::]
                markers = ["o", "v", "s", "p", "x"]
                df_new = df[[colnames[0], label[i]]].dropna()
                self.ax.plot(df_new[df.columns[0]], df_new[label[i]], label=label[i], color=self.color_list[i], marker=markers[i], linewidth=1)

            self.ax.legend(loc=7, fontsize=10)
            self.update_plot_title() # Use the new method to set title
            self.ax.set_xlabel("time_min")
            self.ax.set_ylabel("water uptake_wt.%")
            self.canvas.draw()
            self.action_label.configure(text=f'Successfully plotted {filename}')

        except Exception as e:
            self.action_label.configure(text=f'Error: {e}')

if __name__ == "__main__":
    app = PlotterApp()
    app.mainloop()
