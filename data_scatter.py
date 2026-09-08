import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from datetime import datetime
import datatest

class ScatterPlotApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Точечная диаграмма")
        self.root.geometry("800x600")
        
        self.df = datatest.df
        self.numeric_columns = ['age', 'ejection_fraction_1', 
                                'creatinine phosphokinase', 'ejection_fraction_2']
        
        # ИНДИВИДУАЛЬНЫЙ ПАРАМЕТР: для суммы 3 - КРУГ
        self.marker_style = 'o'  # ← ИСПРАВЛЕНО: был '^', стал 'o'
        
        self.create_widgets()
        self.update_plot()
        
        # Обработчик закрытия окна
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def on_closing(self):
        """Корректное закрытие окна"""
        self.root.destroy()
        self.root.quit()
    
    def create_widgets(self):
        left_frame = tk.Frame(self.root, width=150)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        
        tk.Label(left_frame, text="Ось X:").pack(anchor=tk.W)
        self.x_var = tk.StringVar(value=self.numeric_columns[0])
        for col in self.numeric_columns:
            tk.Radiobutton(left_frame, text=col, variable=self.x_var, 
                          value=col, command=self.update_plot).pack(anchor=tk.W)
        
        tk.Label(left_frame, text="").pack(pady=(10,0))
        tk.Label(left_frame, text="Ось Y:").pack(anchor=tk.W)
        self.y_var = tk.StringVar(value=self.numeric_columns[1])
        for col in self.numeric_columns:
            tk.Radiobutton(left_frame, text=col, variable=self.y_var, 
                          value=col, command=self.update_plot).pack(anchor=tk.W)
        
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
        
        for col in self.numeric_columns:
            tk.Button(bottom_frame, text=col, 
                     command=lambda c=col: self.set_x_from_bottom(c)).pack(side=tk.LEFT, padx=2)
        
        tk.Button(bottom_frame, text="Сохранить график", command=self.save_plot).pack(side=tk.RIGHT, padx=10)
        
        self.canvas_frame = tk.Frame(self.root)
        self.canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def set_x_from_bottom(self, col):
        self.x_var.set(col)
        self.update_plot()
    
    def update_plot(self):
        for widget in self.canvas_frame.winfo_children():
            widget.destroy()
        
        x_col = self.x_var.get()
        y_col = self.y_var.get()
        
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.scatter(self.df[x_col], self.df[y_col], alpha=0.6, 
                   marker=self.marker_style, color='steelblue')
        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)
        ax.set_title(f'Точечная диаграмма: {x_col} vs {y_col}')
        ax.grid(True, alpha=0.3)
        
        canvas = FigureCanvasTkAgg(fig, master=self.canvas_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self.current_canvas = canvas
    
    def save_plot(self):
        now = datetime.now()
        filename = f"graph{now.hour:02d}_{now.minute:02d}_{now.second:02d}.png"
        if hasattr(self, 'current_canvas'):
            self.current_canvas.figure.savefig(filename, dpi=150)
            print(f"График сохранён как {filename}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ScatterPlotApp(root)
    root.mainloop()