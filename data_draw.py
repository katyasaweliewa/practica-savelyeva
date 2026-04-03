import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk, colorchooser
from datetime import datetime
import datatest

class DrawApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Визуализация с рисованием - Вариант С")
        self.root.geometry("1100x750")
        
        self.df = datatest.df
        
        self.numeric_cols = ['age', 'ejection_fraction_1', 'creatinine phosphokinase', 'ejection_fraction_2']
        self.categorical_cols = ['anaemia', 'diabetes', 'high bp']
        self.all_cols = self.numeric_cols + self.categorical_cols
        
        self.marker_style = '^'
        self.default_line_width = 6
        self.default_color = "#918716"
        
        self.current_cmap = 'GnBu'
        self.drawing_mode = False
        self.current_color = self.default_color
        self.current_width = self.default_line_width
        self.last_x = None
        self.last_y = None
        self.lines = []
        
        self.color_schemes = ['viridis', 'plasma', 'inferno', 'magma', 'cividis',
                              'Greys', 'Purples', 'Blues', 'Greens', 'Oranges',
                              'Reds', 'YlOrBr', 'YlOrRd', 'OrRd', 'PuRd',
                              'RdPu', 'BuPu', 'GnBu', 'PuBu', 'YlGnBu',
                              'PuBuGn', 'BuGn', 'YlGn', 'binary', 'gist_yarg',
                              'spring', 'summer', 'autumn', 'winter']
        
        self.create_widgets()
        self.update_plot()
        
        self.root.bind('<Control-z>', self.undo_last_line)
        self.root.bind('<Control-Z>', self.undo_last_line)
    
    def create_widgets(self):
        # Левая панель
        left_frame = tk.Frame(self.root, width=220)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        
        # Сохраняем left_frame в self для доступа из других методов
        self.left_frame = left_frame
        
        tk.Label(left_frame, text="Ось X:").pack(anchor=tk.W)
        self.x_var = tk.StringVar(value=self.all_cols[0])
        for col in self.all_cols:
            tk.Radiobutton(left_frame, text=col, variable=self.x_var, 
                          value=col, command=self.on_col_change).pack(anchor=tk.W)
        
        tk.Label(left_frame, text="").pack(pady=(10,0))
        tk.Label(left_frame, text="Ось Y:").pack(anchor=tk.W)
        self.y_var = tk.StringVar(value=self.all_cols[1])
        for col in self.all_cols:
            tk.Radiobutton(left_frame, text=col, variable=self.y_var, 
                          value=col, command=self.on_col_change).pack(anchor=tk.W)
        
        tk.Label(left_frame, text="").pack(pady=(10,0))
        tk.Label(left_frame, text="Цветовая схема:").pack(anchor=tk.W)
        self.cmap_var = tk.StringVar(value=self.current_cmap)
        cmap_menu = ttk.Combobox(left_frame, textvariable=self.cmap_var, 
                                  values=self.color_schemes, state='readonly')
        cmap_menu.pack(fill=tk.X, pady=5)
        cmap_menu.bind('<<ComboboxSelected>>', lambda e: self.update_plot())
        
        tk.Label(left_frame, text="").pack(pady=(10,0))
        tk.Label(left_frame, text="РИСОВАНИЕ:", font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        
        self.draw_btn = tk.Button(left_frame, text="✏️ Режим рисования", 
                                   command=self.toggle_drawing, relief=tk.RAISED)
        self.draw_btn.pack(fill=tk.X, pady=5)
        
        color_frame = tk.Frame(left_frame)
        color_frame.pack(fill=tk.X, pady=5)
        tk.Label(color_frame, text="Цвет:").pack(side=tk.LEFT)
        self.color_btn = tk.Button(color_frame, text="  ", bg=self.current_color,
                                    width=3, command=self.choose_color)
        self.color_btn.pack(side=tk.RIGHT)
        
        # Сохраняем ссылку на метку толщины для обновления
        self.thickness_label = tk.Label(left_frame, text=f"Толщина: {self.current_width}")
        self.thickness_label.pack(anchor=tk.W)
        
        self.width_slider = tk.Scale(left_frame, from_=1, to=20, orient=tk.HORIZONTAL,
                                      command=self.change_width)
        self.width_slider.set(self.current_width)
        self.width_slider.pack(fill=tk.X)
        
        # Нижняя панель
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
        
        for col in self.all_cols:
            tk.Button(bottom_frame, text=col, 
                     command=lambda c=col: self.set_x_from_bottom(c)).pack(side=tk.LEFT, padx=2)
        
        tk.Button(bottom_frame, text="Сохранить график", command=self.save_plot).pack(side=tk.RIGHT, padx=10)
        tk.Label(bottom_frame, text="  Ctrl+Z - отменить линию").pack(side=tk.RIGHT, padx=10)
        
        self.canvas_frame = tk.Frame(self.root)
        self.canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def set_x_from_bottom(self, col):
        self.x_var.set(col)
        self.on_col_change()
    
    def on_col_change(self):
        if self.drawing_mode:
            self.toggle_drawing()
        self.update_plot()
    
    def toggle_drawing(self):
        self.drawing_mode = not self.drawing_mode
        if self.drawing_mode:
            self.draw_btn.config(relief=tk.SUNKEN, text="✏️ Режим рисования (ВКЛ)")
            self.root.config(cursor="pencil")
        else:
            self.draw_btn.config(relief=tk.RAISED, text="✏️ Режим рисования")
            self.root.config(cursor="")
    
    def choose_color(self):
        color = colorchooser.askcolor(initialcolor=self.current_color)[1]
        if color:
            self.current_color = color
            self.color_btn.config(bg=color)
    
    def change_width(self, val):
        self.current_width = int(val)
        self.thickness_label.config(text=f"Толщина: {self.current_width}")
    
    def update_plot(self):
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
                ax.hist(self.df[x_col].dropna(), bins=10, edgecolor='black',
                       color=plt.colormaps.get_cmap(cmap_name)(0.5))
                ax.set_xlabel(x_col)
                ax.set_ylabel('Частота')
                ax.set_title(f'Гистограмма: {x_col}')
            else:
                sc = ax.scatter(self.df[x_col], self.df[y_col], alpha=0.6,
                               marker=self.marker_style, c=self.df[x_col], cmap=cmap_name)
                plt.colorbar(sc, ax=ax)
                ax.set_xlabel(x_col)
                ax.set_ylabel(y_col)
                ax.set_title(f'Точечная диаграмма: {x_col} vs {y_col}')
        elif not x_is_num and not y_is_num and x_col == y_col:
            counts = self.df[x_col].value_counts()
            labels = {0: 'нет', 1: 'да'}
            ax.pie(counts, labels=[labels.get(v, v) for v in counts.index], autopct='%1.1f%%',
                  colors=plt.colormaps.get_cmap(cmap_name)(range(len(counts))))
            ax.set_title(f'Круговая диаграмма: {x_col}')
        elif not x_is_num:
            counts = self.df[x_col].value_counts().sort_index()
            labels = {0: 'нет', 1: 'да'}
            ax.bar([labels.get(v, v) for v in counts.index], counts.values,
                  color=plt.colormaps.get_cmap(cmap_name)(range(len(counts))))
            ax.set_xlabel(x_col)
            ax.set_ylabel('Количество')
            ax.set_title(f'Столбчатая диаграмма: {x_col}')
        elif not y_is_num:
            categories = sorted(self.df[y_col].unique())
            labels = {0: 'нет', 1: 'да'}
            data_to_plot = [self.df[self.df[y_col] == cat][x_col].dropna() for cat in categories]
            bp = ax.boxplot(data_to_plot, labels=[labels.get(cat, cat) for cat in categories], patch_artist=True)
            colors = plt.colormaps.get_cmap(cmap_name)(range(len(categories)))
            for patch, color in zip(bp['boxes'], colors):
                patch.set_facecolor(color)
            ax.set_xlabel(y_col)
            ax.set_ylabel(x_col)
            ax.set_title(f'Коробочная диаграмма: {x_col} по категориям {y_col}')
        
        ax.grid(True, alpha=0.3)
        
        self.current_fig = fig
        self.current_ax = ax
        
        canvas = FigureCanvasTkAgg(fig, master=self.canvas_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        canvas.mpl_connect('button_press_event', self.on_press)
        canvas.mpl_connect('button_release_event', self.on_release)
        canvas.mpl_connect('motion_notify_event', self.on_motion)
        
        self.canvas = canvas
        self.current_line = None
    
    def on_press(self, event):
        if not self.drawing_mode:
            return
        if event.inaxes != self.current_ax:
            return
        if event.button == 1:
            self.last_x = event.xdata
            self.last_y = event.ydata
            self.current_line = None
        elif event.button == 3:
            if self.drawing_mode:
                self.toggle_drawing()
    
    def on_motion(self, event):
        if not self.drawing_mode:
            return
        if event.inaxes != self.current_ax:
            return
        if self.last_x is None or self.last_y is None:
            return
        
        x, y = event.xdata, event.ydata
        if x is None or y is None:
            return
        
        if self.current_line is None:
            self.current_line, = self.current_ax.plot([self.last_x, x], [self.last_y, y],
                                                       color=self.current_color, 
                                                       linewidth=self.current_width)
            self.canvas.draw()
        else:
            self.current_line.set_data([self.last_x, x], [self.last_y, y])
            self.canvas.draw()
    
    def on_release(self, event):
        if not self.drawing_mode:
            return
        if self.last_x is not None and self.current_line is not None:
            self.lines.append(self.current_line)
        self.last_x = None
        self.last_y = None
        self.current_line = None
    
    def undo_last_line(self, event=None):
        if self.lines:
            line = self.lines.pop()
            line.remove()
            self.canvas.draw()
    
    def save_plot(self):
        now = datetime.now()
        filename = f"graph{now.hour:02d}_{now.minute:02d}_{now.second:02d}.png"
        self.current_fig.savefig(filename, dpi=150)
        print(f"График сохранён как {filename}")

if __name__ == "__main__":
    root = tk.Tk()
    app = DrawApp(root)
    root.mainloop()