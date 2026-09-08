import pandas as pd
import io

# Загружаем датасет и переименовываем дублирующиеся колонки
df = pd.read_csv('dataset.csv')
df = df.rename(columns={'ejection fraction': 'ejection_fraction_1',
                        'ejection fraction.1': 'ejection_fraction_2'})

def analyze_dataframe(df):
    lines = []
    
    # 1. Размер как кортеж
    lines.append(str(df.shape))
    lines.append("")
    
    # 2. Полный df.info()
    buffer = io.StringIO()
    df.info(buf=buffer)
    lines.append(buffer.getvalue())
    lines.append("")
    
    # 3. Количество пропусков
    lines.append("Количество пропущенных значений в каждой колонке:")
    lines.append(str(df.isnull().sum()))
    lines.append("")
    
    # 4. Числовые колонки – формат "Колонка> среднее; медиана; отклонение"
    numeric_cols = ['age', 'ejection_fraction_1', 'creatinine phosphokinase', 'ejection_fraction_2']
    lines.append("Колонка> среднее; медиана; отклонение")
    for col in numeric_cols:
        mean_val = df[col].mean()
        median_val = df[col].median()
        std_val = df[col].std()
        lines.append(f"{col}> {mean_val:.2f}; {median_val:.2f}; {std_val:.2f}")
    lines.append("")
    
    # 5. Категориальные – уникальные значения и частоты
    categorical_cols = ['anaemia', 'diabetes', 'high bp']
    for col in categorical_cols:
        lines.append(f"Уникальные значения в колонке '{col}': {df[col].unique().tolist()}")
        lines.append(f"Частота значений:")
        lines.append(str(df[col].value_counts().sort_index()))
        lines.append("")
    
    return lines

if __name__ == "__main__":
    result_lines = analyze_dataframe(df)
    for line in result_lines:
        print(line)
    
    with open('report.txt', 'w', encoding='utf-8') as f:
        for line in result_lines:
            f.write(line + '\n')
    
    print("\nОтчёт сохранён в файл report.txt")