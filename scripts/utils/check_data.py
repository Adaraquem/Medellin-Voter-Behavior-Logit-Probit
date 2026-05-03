import pandas as pd
import sys

try:
    dic_df = pd.read_excel('Diccionario-de-Datos-2025.xlsx')
except Exception as e:
    print(f"Error reading dictionary: {e}")
    sys.exit(1)

print("Dictionary Columns:", dic_df.columns.tolist())
print(dic_df.head(10).to_dict('records'))

try:
    df = pd.read_excel('ECV_2025.xlsx', nrows=5)
    print("Data Columns:", df.columns.tolist()[:20])
except Exception as e:
    print(f"Error reading data: {e}")
