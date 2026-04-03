import pandas as pd

df = pd.read_csv('dataset.csv')

# Переименовываем дублирующиеся колонки
df = df.rename(columns={'ejection fraction': 'ejection_fraction_1', 
                         'ejection fraction.1': 'ejection_fraction_2'})

def analyze_dataframe(df):
    lines = []
    
    lines.append(f"Размер датасета: {df.shape[0]} строк, {df.shape[1]} колонок")
    lines.append("")
    
    lines.append("Типы данных в колонках:")
    lines.append(str(df.dtypes))
    lines.append("")
    
    lines.append("Количество пропущенных значений в каждой колонке:")
    lines.append(str(df.isnull().sum()))
    lines.append("")
    
    numeric_cols = ['age', 'ejection_fraction_1', 'creatinine phosphokinase', 'ejection_fraction_2']
    
    lines.append("Статистика для числовых колонок:")
    lines.append("Колонка\t\t\tсреднее\t\tмедиана\t\tотклонение")
    for col in numeric_cols:
        mean_val = df[col].mean()
        median_val = df[col].median()
        std_val = df[col].std()
        lines.append(f"{col:25s}{mean_val:10.2f}\t\t{median_val:10.2f}\t\t{std_val:10.2f}")
    lines.append("")
    
    categorical_cols = ['anaemia', 'diabetes', 'high bp']
    
    for col in categorical_cols:
        lines.append(f"\nЧастота значений в колонке '{col}':")
        value_counts = df[col].value_counts().sort_index()
        for value, count in value_counts.items():
            label = "да" if value == 1 else "нет"
            lines.append(f"  {label}: {count}")
    
    return lines

if __name__ == "__main__":
    result_lines = analyze_dataframe(df)
    for line in result_lines:
        print(line)
    
    with open('report.txt', 'w', encoding='utf-8') as f:
        for line in result_lines:
            f.write(line + '\n')
    
    print("\nОтчёт сохранён в файл report.txt")