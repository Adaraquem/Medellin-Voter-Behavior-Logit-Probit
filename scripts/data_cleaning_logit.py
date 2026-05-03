import pandas as pd


def clean_data_for_logit(data_path, dict_path, output_path):
    print("Leyendo el diccionario de datos...")
    # La fila 2 (0-indexada) contiene los encabezados reales ('Variable', 'Etiqueta', etc.)
    dic_df = pd.read_excel(dict_path, header=2)
    
    var_levels = {}
    for index, row in dic_df.iterrows():
        # Limpiar nombres de columnas y valores para evitar errores de espacios o codificación
        var_name = row.get('Variable')
        if pd.isna(var_name):
            continue
            
        # Buscar la columna 'Nivel de medición' de forma flexible
        col_nivel = [c for c in dic_df.columns if 'Nivel' in str(c)]
        level = row[col_nivel[0]] if col_nivel else 'unknown'
        var_levels[str(var_name).strip()] = str(level).strip().lower()


    print("Leyendo los microdatos...")
    df = pd.read_excel(data_path)
    
    transformed_vars = []
    unmodified_vars = []
    special_values_counts = {}
    
    special_vals = [-98, -99, -88]
    
    # Palabras clave para exclusión por naturaleza
    exclude_keywords = ['fev', 'feh', 'fep', 'fecha', 'ingreso']
    
    print("Procesando variables...")
    for col in df.columns:
        col_str = str(col).strip()
        level = var_levels.get(col_str, 'unknown')
        
        is_scale = 'escala' in level or 'unknown' in level
        is_nominal_or_ordinal = 'nominal' in level or 'ordinal' in level
        
        # Criterio de exclusión
        should_exclude = any(kw in col_str.lower() for kw in exclude_keywords)
                
        if is_scale or should_exclude:
            reason = "Variable de Escala" if is_scale else "Excluida por naturaleza (factor expansión/fecha/ingreso)"
            unmodified_vars.append({'var': col_str, 'reason': reason})
            continue

        if is_nominal_or_ordinal:
            # Conteo de valores raros
            counts = df[col].isin(special_vals).sum()
            if counts > 0:
                special_values_counts[col_str] = int(counts)
                
            # Máscara para ignorar NaN y valores especiales en la transformación
            mask = ~(df[col].isin(special_vals) | df[col].isna())
            
            if df[col][mask].dtype == object:
                unmodified_vars.append({'var': col_str, 'reason': "Tipo texto (string), requiere recodificación manual"})
                continue
                
            unique_vals = sorted(df[col][mask].dropna().unique())
            
            mapping = {}
            if len(unique_vals) == 2 and 1 in unique_vals and 2 in unique_vals:
                # Binaria 1 (Sí), 2 (No) -> 1, 0
                mapping = {1: 1, 2: 0}
            else:
                # Transformación Base Cero genérica
                for i, val in enumerate(unique_vals):
                    mapping[val] = i
                    
            if mapping:
                df.loc[mask, col] = df.loc[mask, col].map(mapping).fillna(df.loc[mask, col])
                transformed_vars.append(col_str)
            else:
                unmodified_vars.append({'var': col_str, 'reason': "Ya es base cero o está vacía"})

    print("Guardando base de datos transformada...")
    df.to_csv(output_path, index=False)
    
    print("\n--- REPORTE FINAL ---")
    print(f"\nVariables Transformadas a Base Cero ({len(transformed_vars)}):")
    print(", ".join(transformed_vars[:50]) + ("..." if len(transformed_vars) > 50 else ""))
    
    print("\nValores Raros detectados (-98, -99, -88):")
    for k, v in list(special_values_counts.items())[:20]:
        print(f" - {k}: {v} ocurrencias")
    if len(special_values_counts) > 20: print(" ... (mostrando los primeros 20)")
    
    print("\nVariables No Modificadas (Ejemplo):")
    for item in unmodified_vars[:20]:
        print(f" - {item['var']}: {item['reason']}")
    if len(unmodified_vars) > 20: print(" ... (mostrando las primeras 20)")
    print("\nProceso finalizado exitosamente.")

if __name__ == "__main__":
    import os
    
    # Intentar encontrar los archivos en la raíz o en data/raw/
    data_file = 'ECV_2025.xlsx'
    dict_file = 'Diccionario-de-Datos-2025.xlsx'
    
    if not os.path.exists(data_file):
        data_file = os.path.join('data', 'raw', data_file)
    
    if not os.path.exists(dict_file):
        dict_file = os.path.join('data', 'raw', dict_file)
        
    clean_data_for_logit(
        data_path=data_file,
        dict_path=dict_file,
        output_path='outputs/ECV_2025_Clean_Logit.csv'
    )

