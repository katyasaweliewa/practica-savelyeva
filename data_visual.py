import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk
from datetime import datetime
import datatest

class VisualApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Улучшенная визуализация - Вариант С")
        self.root.geometry("1000x700")
        
        self.df = datatest.df
        self.numeric_cols = ['age', 'ejection_fraction_1', 
                             'creatinine phosphokinase', 'ejection_fraction_2']
        self.categorical_cols = ['anaemia', 'diabetes', 'high bp']
        self.all_cols = self.numeric_cols + self.categorical_cols
        
        self.color_schemes = ['viridis', 'plasma', 'inferno', 'magma', 'cividis',
                              'Greys', 'Purples', 'Blues', 'Greens', 'Oranges',
                              'Reds', 'YlOrBr', 'YlOrRd', 'OrRd', 'PuRd',
                              'RdPu', 'BuPu', 'GnBu', 'PuBu', 'YlGnBu',
                              'PuBuGn', 'BuGn', 'YlGn', 'binary', 'gist_yarg',
                              'spring', 'summer', 'autumn', 'winter']
        
        # ИНДИВИДУАЛЬНЫЙ ПАРАМЕТР
        self.marker_style = 'o'
        self.current_cmap = 'GnBu'  # для буквы С
        
        self.create_widgets()
        self.update_plot()
        
        # Обработчик закрытия окна
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def on_closing(self):
        self.root.destroy()
        self.root.quit()
    
    def create_widgets(self):
        left_frame = tk.Frame(self.root, width=200)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        
        tk.Label(left_frame, text="Ось X:").pack(anchor=tk.W)
        self.x_var = tk.StringVar(value=self.all_cols[0])
        for col in self.all_cols:
            tk.Radiobutton(left_frame, text=col, variable=self.x_var, 
                          value=col, command=self.update_plot).pack(anchor=tk.W)
        
        tk.Label(left_frame, text="").pack(pady=(10,0))
        tk.Label(left_frame, text="Ось Y:").pack(anchor=tk.W)
        self.y_var = tk.StringVar(value=self.all_cols[1])
        for col in self.all_cols:
            tk.Radiobutton(left_frame, text=col, variable=self.y_var, 
                          value=col, command=self.update_plot).pack(anchor=tk.W)
        
        tk.Label(left_frame, text="").pack(pady=(10,0))
        tk.Label(left_frame, text="Цветовая схема:").pack(anchor=tk.W)
        self.cmap_var = tk.StringVar(value=self.current_cmap)
        cmap_menu = ttk.Combobox(left_frame, textvariable=self.cmap_var, 
                                  values=self.color_schemes, state='readonly')
        cmap_menu.pack(fill=tk.X, pady=5)
        cmap_menu.bind('<<ComboboxSelected>>', lambda e: self.update_plot())
        
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
        
        for col in self.all_cols:
            tk.Button(bottom_frame, text=col, 
                     command=lambda c=col: self.set_x_from_bottom(c)).pack(side=tk.LEFT, padx=2)
        
        tk.Button(bottom_frame, text="Сохранить график", command=self.save_plot).pack(side=tk.RIGHT, padx=10)
        
        self.canvas_frame = tk.Frame(self.root)
        self.canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def set_x_from_bottom(self, col):
        self.x_var.set(col)
        self.update_plot()
    
    def update_plot(self):
        # Очистка старого графика
        for widget in self.canvas_frame.winfo_children():
            widget.destroy()
        
        x_col = self.x_var.get()
        y_col = self.y_var.get()
        cmap_name = self.cmap_var.get()
        
        fig, ax = plt.subplots(figsize=(7, 5))
        
        x_is_num = x_col in self.numeric_cols
        y_is_num = y_col in self.numeric_cols
        
        if x_is_num and y_is_num:
            if x_col == y_col:
                #  ГИСТОГРАММА 
                cmap = plt.colormaps.get_cmap(cmap_name)
                color = cmap(0.5)
                ax.hist(self.df[x_col].dropna(), bins=10, edgecolor='black',
                       color=color)
                ax.set_xlabel(x_col)
                ax.set_ylabel('Частота')
                ax.set_title(f'Гистограмма: {x_col}')
            else:
                # ТОЧЕЧНАЯ ДИАГРАММА
                sc = ax.scatter(self.df[x_col], self.df[y_col], alpha=0.6,
                               marker=self.marker_style, c=self.df[x_col], cmap=cmap_name)
                plt.colorbar(sc, ax=ax)
                ax.set_xlabel(x_col)
                ax.set_ylabel(y_col)
                ax.set_title(f'Точечная диаграмма: {x_col} vs {y_col}')
        
        elif not x_is_num and not y_is_num and x_col == y_col:
            # ✅ КРУГОВАЯ ДИАГРАММА 
            counts = self.df[x_col].value_counts()
            labels = {0: 'нет', 1: 'да'}
            cmap = plt.colormaps.get_cmap(cmap_name)
            colors = [cmap(i/len(counts)) for i in range(len(counts))]
            ax.pie(counts, labels=[labels.get(v, v) for v in counts.index], autopct='%1.1f%%',
                  colors=colors)
            ax.set_title(f'Круговая диаграмма: {x_col}')
        
        elif not x_is_num:
            #  СТОЛБЧАТАЯ ДИАГРАММА 
            counts = self.df[x_col].value_counts().sort_index()
            labels = {0: 'нет', 1: 'да'}
            cmap = plt.colormaps.get_cmap(cmap_name)
            colors = [cmap(i/len(counts)) for i in range(len(counts))]
            ax.bar([labels.get(v, v) for v in counts.index], counts.values,
                  color=colors)
            ax.set_xlabel(x_col)
            ax.set_ylabel('Количество')
            ax.set_title(f'Столбчатая диаграмма: {x_col}')
        
        elif not y_is_num:
            #  КОРОБОЧНАЯ ДИАГРАММА 
            categories = sorted(self.df[y_col].unique())
            labels = {0: 'нет', 1: 'да'}
            data_to_plot = [self.df[self.df[y_col] == cat][x_col].dropna() for cat in categories]
            bp = ax.boxplot(data_to_plot, labels=[labels.get(cat, cat) for cat in categories], patch_artist=True)
            cmap = plt.colormaps.get_cmap(cmap_name)
            colors = [cmap(i/len(categories)) for i in range(len(categories))]
            for patch, color in zip(bp['boxes'], colors):
                patch.set_facecolor(color)
            ax.set_xlabel(y_col)
            ax.set_ylabel(x_col)
            ax.set_title(f'Коробочная диаграмма: {x_col} по категориям {y_col}')
        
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
    app = VisualApp(root)
    root.mainloop()