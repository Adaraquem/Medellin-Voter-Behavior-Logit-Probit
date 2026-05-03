# PROMPT PARA CLAUDE CODE
## Proyecto: Participación Electoral Medellín · ECV 2025 · Logit/Probit Survey-Weighted

---

## ROL Y CONTEXTO

Eres un econometrista computacional de nivel doctoral especializado en análisis de encuestas de hogares y modelos de variable dependiente binaria. Tu tarea es construir **dos scripts de Python independientes** de grado de investigación económica, usando la Encuesta de Calidad de Vida (ECV) de Medellín 2025 ya procesada.

### Estructura del repositorio

El proyecto tiene la siguiente estructura de carpetas. Debes respetarla estrictamente al leer datos y guardar outputs:

```
proyecto/
├── data/
│   └── ECV_2025_Clean_Logit.csv      <- archivo de datos (ya limpio y recodificado)
├── outputs/
│   └── Estadisticas/                 <- subcarpeta para gráficos descriptivos
├── scripts/
│   ├── 01_estadisticas_descriptivas.py
│   └── 02_estimacion_modelos.py
```

> **RESTRICCIÓN ABSOLUTA DE NOMENCLATURA**: Los nombres de las variables **NO deben ser renombrados** en ningún punto del script. Deben conservar su nombre exacto tal como aparecen en el CSV original (ej. `N.6_bin`, `B.6`, `E.6`, `H.18`, etc.), incluyendo el punto como parte del nombre. `df.rename()` está **PROHIBIDO**. Toda referencia a columnas debe usar el nombre original entre comillas, ej. `df["N.6_bin"]`.

> **DATOS YA PROCESADOS**: El archivo `ECV_2025_Clean_Logit.csv` ya tiene aplicadas todas las recodificaciones de base. La variable dependiente ya se llama `N.6_bin` (1 = Votó, 0 = No votó). Los valores especiales (-99, -98, -88) ya están tratados como NaN. **No recodifiques ni transformes la variable dependiente.**

---

## PASO 0 — ESQUEMA DE MAPEO (Chain-of-Thought OBLIGATORIO)

**Antes de escribir cualquier línea de código ejecutable en ambos scripts**, produce como bloque de comentarios de cabecera un "Esquema de Mapeo" completo que relacione cada término teórico de cada ecuación con el nombre exacto de la columna en el CSV. El esquema debe cubrir los 14 modelos.

Formato requerido al inicio de `02_estimacion_modelos.py`:

```python
# ============================================================
# ESQUEMA DE MAPEO — ECUACIONES TEÓRICAS -> VARIABLES ECV
# ============================================================
#
# MODELO 1 — Línea Base Sociodemográfica (Logit)
#   Y (dependiente) -> N.6_bin  (ya codificada: 1=Votó, 0=No votó)
#   Edad            -> B.6      (centrar: B.6_c = B.6 - mean(B.6))
#   Edad²           -> B.6_c2   (derivar: B.6_c ** 2)
#   Sexo/Mujer      -> B.2      (dummy: D_B2 = 1 si B.2==2)
#   Estado Civil    -> B.7      (dummies pd.get_dummies, ref.=Soltero)
#   Etnia           -> B.8      (dummies pd.get_dummies, ref.=Mestizo)
#   Estrato         -> A.10     (ordinal 1-6, usar continua)
#
# MODELO 2 — Capital Humano e Ingreso (Logit)
#   Educación       -> E.6      (último nivel aprobado, ordinal)
#   Ingreso         -> H.18     (transformar: H.18_log = ln(H.18 + 1))
#   [resto igual M1]
#
# ... [completar para M3 a M14 con el mismo nivel de detalle]
# ============================================================
```

---

## SCRIPT 1 — `01_estadisticas_descriptivas.py`

### Propósito

Generar un análisis exploratorio exhaustivo y de grado de publicación de todas las variables que entrarán en los modelos econométricos. Este script es **completamente independiente** del script de estimación. Produce únicamente estadísticas y gráficos; no estima ningún modelo.

### Carga de datos

```
RUTA: data/ECV_2025_Clean_Logit.csv
```

Usar `pathlib.Path` para construir la ruta relativa desde la raíz del proyecto.

### Variables a analizar

El script debe cubrir todas las variables que aparecen en al menos uno de los 14 modelos econométricos:

**Variable dependiente:** `N.6_bin`

**Variables continuas/ordinales:** `B.6`, `E.6`, `H.18`, `A.10`, `C.9`, `A.14`, `N.5`, `N.7`, `N.8`, `N.9`, `N.10`, `N.11`, `N.1`, `P.12`, `Q.1`, `Q.2`, `R.3`, `U.3`, `U.1`, `U.7`, `V.2`, `V.4`, `H.33`

**Variables categóricas/dummies:** `B.2`, `B.7`, `B.8`, `C.1`, `S.5`, `S.1`, `S.2`, `D.1`, `D.2`, `D.3`

**Variable de estratificación geográfica:** `A.7` (comuna/corregimiento)

### Análisis requeridos

Claude Code debe diseñar e implementar **de forma autónoma** todos los análisis que considere estadísticamente relevantes para caracterizar la participación electoral. Como mínimo, el script debe producir los siguientes bloques:

---

#### BLOQUE 1 — Resumen general de la base

- Dimensiones del DataFrame (filas, columnas)
- Tabla de tasa de missing por variable ordenada de mayor a menor
- Distribución de `N.6_bin`: frecuencia absoluta, relativa y gráfico de barras
- Tabla de estadísticos descriptivos en dos paneles:
  - Panel A: variables continuas (N, media, mediana, DE, mín, p25, p75, máx, skewness, kurtosis)
  - Panel B: variables categóricas (N, frecuencias y porcentajes por categoría)

---

#### BLOQUE 2 — Análisis univariado de variables continuas

Para cada variable continua del modelo:

- Histograma con curva KDE superpuesta
- Boxplot
- Test de normalidad (Shapiro-Wilk o Kolmogorov-Smirnov): reportar estadístico y p-value en el título del gráfico
- Gráfico Q-Q

Guardar cada gráfico como PNG individual en `outputs/Estadisticas/univariados/`.

---

#### BLOQUE 3 — Análisis bivariado: todas las variables vs. `N.6_bin`

Para **cada variable del modelo**, producir una comparación entre `Votó (N.6_bin=1)` y `No Votó (N.6_bin=0)`:

**Para variables continuas:**
- Boxplot doble por grupo con notch=True y medias marcadas
- Violin plot o histograma superpuesto por grupo
- Test de diferencia de medias: t-test o Mann-Whitney U según normalidad; reportar estadístico, p-value y d de Cohen

**Para variables categóricas/dummies:**
- Gráfico de barras agrupadas (porcentaje de votantes por categoría)
- Tabla de contingencia con proporciones por fila
- Test chi-cuadrado; reportar estadístico, p-value y V de Cramér

Guardar todos los gráficos en `outputs/Estadisticas/bivariados/`.

---

#### BLOQUE 4 — Análisis territorial por `A.7` (comuna)

- Tasa de participación por comuna: barras horizontales ordenadas de mayor a menor con línea de promedio global
- Distribución de `E.6`, `A.10` y `H.18` por comuna: boxplots múltiples o heatmap de medias
- Heatmap de tasa de participación y variables clave por comuna: filas = comunas, columnas = variables, valores estandarizados (z-score)

Guardar en `outputs/Estadisticas/territorial/`.

---

#### BLOQUE 5 — Análisis de correlaciones

- Matriz de correlación de Pearson/Spearman para todas las variables continuas del modelo: heatmap anotado con valores, colormap divergente
- Tabla con los 10 pares de variables con mayor correlación absoluta
- Correlación punto-biserial de cada variable continua con `N.6_bin`: gráfico de barras horizontales ordenado por magnitud con IC 95%

Guardar en `outputs/Estadisticas/correlaciones/`.

---

#### BLOQUE 6 — Análisis del índice IAIC (Confianza Institucional)

- Construir `IAIC` = media de z-scores de `N.5`, `N.7`, `N.8`, `N.9`
- Alpha de Cronbach del índice (reportar en consola y en el gráfico)
- Distribución de IAIC por grupo de `N.6_bin`
- Correlación entre cada componente y el índice total
- Gráfico de coordenadas paralelas de las cuatro dimensiones coloreado por `N.6_bin`

Guardar en `outputs/Estadisticas/indices/`.

---

#### BLOQUE 7 — Análisis de la variable Edad (`B.6`)

- Distribución de edad por grupo `N.6_bin`
- Tasa de participación por tramos de edad (bins de 5 años): línea con barras de error (IC 95%)
- Scatter suavizado LOWESS de la relación edad-participación para explorar no-linealidad
- Curva polinómica de grado 2 superpuesta (hipótesis de U-invertida)

Guardar en `outputs/Estadisticas/edad/`.

---

#### BLOQUE 8 — Análisis socioeconómico integrado

- Tasa de participación por estrato `A.10`: línea con puntos e IC 95%
- Tasa de participación por nivel educativo `E.6`: barras con IC 95%
- Heatmap: eje X = estrato, eje Y = nivel educativo, color = proporción de votantes
- Si `H.18` tiene suficientes observaciones: tasa de participación por quintil de ingreso

Guardar en `outputs/Estadisticas/socioeconomico/`.

---

#### BLOQUE 9 — Dashboard resumen (figura publicable)

Figura multi-panel de alta resolución (300 dpi, A4 landscape) con 6 paneles que consolide los hallazgos principales:

- Panel 1 (sup. izq.): distribución de `N.6_bin`
- Panel 2 (sup. der.): tasa de participación por estrato
- Panel 3 (med. izq.): tasa de participación por edad (LOWESS)
- Panel 4 (med. der.): correlaciones punto-biserial con `N.6_bin` (top 10)
- Panel 5 (inf. izq.): distribución IAIC por grupo
- Panel 6 (inf. der.): tasa de participación por comuna (top/bottom 5)

Guardar como `outputs/Estadisticas/dashboard_descriptivo.png` y `outputs/Estadisticas/dashboard_descriptivo.pdf`.

---

### Requerimientos técnicos del Script 1

- Librerías: `matplotlib`, `seaborn`, `scipy.stats`, `pandas`, `numpy`
- Definir al inicio dos colores institucionales (`COLOR_VOTO`, `COLOR_NO_VOTO`) y usarlos de forma consistente en todos los gráficos bivariados
- Todos los gráficos deben tener: título descriptivo, etiquetas de ejes con el nombre de variable ECV, pie de figura con `"Fuente: ECV Medellín 2025"`
- Resolución: 150 dpi para gráficos individuales, 300 dpi para el dashboard
- Crear todas las subcarpetas automáticamente con `Path.mkdir(parents=True, exist_ok=True)` antes de guardar
- Fijar `matplotlib.rcParams` al inicio para estilo académico uniforme
- El script debe ejecutarse sin errores aunque alguna variable tenga alto porcentaje de missing

### Salida en consola al finalizar

```
[BLOQUE 1] Resumen general completado
[BLOQUE 2] XX graficos univariados  -> outputs/Estadisticas/univariados/
[BLOQUE 3] XX graficos bivariados   -> outputs/Estadisticas/bivariados/
[BLOQUE 4] XX graficos territoriales-> outputs/Estadisticas/territorial/
[BLOQUE 5] Correlaciones            -> outputs/Estadisticas/correlaciones/
[BLOQUE 6] Analisis IAIC (a=X.XX)  -> outputs/Estadisticas/indices/
[BLOQUE 7] Analisis edad            -> outputs/Estadisticas/edad/
[BLOQUE 8] Analisis socioeconomico  -> outputs/Estadisticas/socioeconomico/
[BLOQUE 9] Dashboard generado       -> outputs/Estadisticas/dashboard_descriptivo.png
[COMPLETADO] Total de archivos generados: XX
```

---

## SCRIPT 2 — `02_estimacion_modelos.py`

### Propósito

Estimar los 14 modelos Logit/Probit, calcular efectos marginales y exportar todos los resultados a un archivo Excel con formato de publicación académica en `outputs/`.

### Carga de datos

```
RUTA: data/ECV_2025_Clean_Logit.csv
```

---

## PASO 1 — MÓDULO DE EXTRACCIÓN DE ECUACIONES

Los modelos a estimar son los siguientes. Los códigos son los nombres de columna exactos en el CSV.

---

### BLOQUE A — MODELOS SOCIODEMOGRÁFICOS Y SES

#### M1 · Logit — Línea Base Sociodemográfica

```
P(N.6_bin = 1) = L( b0
                  + b1·B.6_c
                  + b2·B.6_c2
                  + b3·D_B2
                  + b4·dummies(B.7)
                  + b5·dummies(B.8)
                  + b6·A.10
                  + e )
```

Variables: `B.6` (centrada -> `B.6_c`), `B.2` (dummy -> `D_B2`), `B.7` (dummies), `B.8` (dummies), `A.10`

---

#### M2 · Logit — Capital Humano e Ingreso

```
P(N.6_bin = 1) = L( b0
                  + b1·B.6_c
                  + b2·B.6_c2
                  + b3·D_B2
                  + b4·E.6
                  + b5·H.18_log
                  + b6·dummies(B.7)
                  + b7·A.10
                  + e )
```

Variables: `B.6` (centrada), `B.2`, `E.6`, `H.18` -> `H.18_log = ln(H.18+1)`, `B.7` (dummies), `A.10`

---

#### M7 · Probit — Arraigo Territorial y Ciclo de Vida

```
P(N.6_bin = 1) = F( b0
                  + b1·B.6_c
                  + b2·B.6_c2
                  + b3·C.9
                  + b4·D_C1
                  + b5·dummies(B.7)
                  + b6·A.14
                  + b7·E.6
                  + b8·A.10
                  + e )
```

Variables: `B.6` (centrada), `C.9`, `C.1` (dummy -> `D_C1`), `B.7` (dummies), `A.14`, `E.6`, `A.10`

---

### BLOQUE B — CONFIANZA INSTITUCIONAL Y CAPITAL SOCIAL

#### M3 · Probit — Confianza Institucional y Eficacia Política Externa

```
P(N.6_bin = 1) = F( b0
                  + b1·N.5
                  + b2·N.7
                  + b3·N.8
                  + b4·N.9
                  + b5·V.4
                  + b6·B.6_c
                  + b7·B.6_c2
                  + b8·E.6
                  + e )
```

Variables: `N.5`, `N.7`, `N.8`, `N.9`, `V.4`, `B.6` (centrada), `E.6`

---

#### M4 · Probit — Capital Social de Putnam (Redes Civiles)

```
P(N.6_bin = 1) = F( b0
                  + b1·D_D12
                  + b2·U.3
                  + b3·U.1
                  + b4·U.7
                  + b5·B.6_c
                  + b6·B.6_c2
                  + b7·E.6
                  + b8·dummies(B.7)
                  + e )
```

Variables: `D.1`/`D.2` -> dummy `D_D12` (1 si participó en alguna org.), `U.3`, `U.1`, `U.7`, `B.6` (centrada), `E.6`, `B.7` (dummies)

---

#### M9 · Logit — Civic Voluntarism Model (CVM)

```
P(N.6_bin = 1) = L( b0
                  + b1·D_D3
                  + b2·D_D12
                  + b3·H.18_log
                  + b4·E.6
                  + b5·H.33
                  + b6·B.6_c
                  + b7·D_B2
                  + b8·dummies(B.7)
                  + e )
```

> **Advertencia:** `D.3` es potencialmente endógena con `N.6_bin`. Reportar dos versiones: con y sin `D_D3`. Marcar claramente en la tabla de resultados.

Variables: `D.3` -> `D_D3`, `D_D12`, `H.18_log`, `E.6`, `H.33`, `B.6` (centrada), `D_B2`, `B.7` (dummies)

---

### BLOQUE C — SEGURIDAD, SATISFACCIÓN Y LIBERTAD

#### M5 · Logit — Percepción de Seguridad y Costos de Transacción del Voto

```
P(N.6_bin = 1) = L( b0
                  + b1·D_S5
                  + b2·N.10
                  + b3·D_S1
                  + b4·D_S2
                  + b5·B.6_c
                  + b6·D_B2
                  + b7·A.10
                  + e )
```

Variables: `S.5` -> `D_S5`, `N.10`, `S.1` -> `D_S1`, `S.2` -> `D_S2`, `B.6` (centrada), `D_B2`, `A.10`

---

#### M6 · Logit — Evaluación Retrospectiva del Entorno Local

```
P(N.6_bin = 1) = L( b0
                  + b1·N.1
                  + b2·P.12
                  + b3·Q.1
                  + b4·Q.2
                  + b5·R.3
                  + b6·B.6_c
                  + b7·E.6
                  + b8·A.10
                  + e )
```

Variables: `N.1`, `P.12`, `Q.1`, `Q.2`, `R.3`, `B.6` (centrada), `E.6`, `A.10`

---

#### M10 · Probit — Libertad, Autonomía y Eficacia Política Interna

```
P(N.6_bin = 1) = F( b0
                  + b1·N.11
                  + b2·N.10
                  + b3·V.2
                  + b4·U.3
                  + b5·E.6
                  + b6·B.6_c
                  + b7·A.10
                  + e )
```

Variables: `N.11`, `N.10`, `V.2`, `U.3`, `E.6`, `B.6` (centrada), `A.10`

---

### BLOQUE D — MODELOS AVANZADOS CON INTERACCIONES Y EFECTOS FIJOS

#### M12 · Logit — Interacción Educación x Confianza (Movilización Cognitiva)

Construcción previa obligatoria:

```
IAIC        = media de z-scores de (N.5, N.7, N.8, N.9)
IAIC_c      = IAIC - mean(IAIC)
E.6_c       = E.6 - mean(E.6)
E6c_x_IAICc = E.6_c * IAIC_c
```

Ecuación:

```
P(N.6_bin = 1) = L( b0
                  + b1·E.6_c
                  + b2·IAIC_c
                  + b3·E6c_x_IAICc
                  + b4·H.18_log
                  + b5·D_S5
                  + b6·B.6_c
                  + b7·B.6_c2
                  + b8·D_B2
                  + e )
```

---

#### M13 · Logit — Heterogeneidad Territorial con Efectos Fijos de Comuna

```
P(N.6_bin_ic = 1) = L( b0
                      + b1·B.6_c
                      + b2·B.6_c2
                      + b3·E.6
                      + b4·H.18_log
                      + b5·IAIC_c
                      + b6·D_S5
                      + b7·D_D12
                      + mu_c            <- dummies de A.7
                      + e_ic )
```

`mu_c` = dummies de `A.7` via `pd.get_dummies(df["A.7"], prefix="A.7", drop_first=True)`

---

#### M14 · Logit — Género x Seguridad x Educación (Interseccionalidad)

Términos de interacción a construir:

```
D_B2_x_E6c  = D_B2 * E.6_c
D_B2_x_D_S5 = D_B2 * D_S5
```

Ecuación:

```
P(N.6_bin = 1) = L( b0
                  + b1·D_B2
                  + b2·E.6_c
                  + b3·D_B2_x_E6c
                  + b4·H.18_log
                  + b5·D_B2_x_D_S5
                  + b6·B.6_c
                  + b7·B.6_c2
                  + b8·IAIC_c
                  + e )
```

---

## PASO 2 — MÓDULO DE DESARROLLO PYTHON

Claude Code debe diseñar e implementar autónomamente la arquitectura del script. Las instrucciones siguientes definen **qué** debe hacer el código, no cómo escribirlo.

### 2.1 · Preprocesamiento (solo transformaciones, no recodificaciones)

El CSV ya está limpio. Las únicas transformaciones permitidas son:

| Transformación | Variable origen | Variable destino | Descripción |
|---|---|---|---|
| Centrado | `B.6` | `B.6_c` | `B.6 - mean(B.6)` (muestra >= 18 años) |
| Cuadrático | `B.6_c` | `B.6_c2` | `B.6_c ** 2` |
| Logarítmica | `H.18` | `H.18_log` | `ln(H.18 + 1)` ; NaN permanece NaN |
| Índice IAIC | `N.5, N.7, N.8, N.9` | `IAIC`, `IAIC_c` | media z-scores; centrar |
| Centrado | `E.6` | `E.6_c` | `E.6 - mean(E.6)` |
| Dummy | `B.2` | `D_B2` | 1 si `B.2 == 2` |
| Dummy | `C.1` | `D_C1` | 1 si `C.1 == 1` |
| Dummy | `S.5` | `D_S5` | 1 si `S.5 == 1` |
| Dummy | `S.1` | `D_S1` | 1 si `S.1 == 1` |
| Dummy | `S.2` | `D_S2` | 1 si `S.2 == 1` |
| Dummy org. | `D.1`, `D.2` | `D_D12` | 1 si alguna > 0 |
| Dummy | `D.3` | `D_D3` | 1 si `D.3 == 1` |
| Interacción | `E.6_c`, `IAIC_c` | `E6c_x_IAICc` | producto |
| Interacción | `D_B2`, `E.6_c` | `D_B2_x_E6c` | producto |
| Interacción | `D_B2`, `D_S5` | `D_B2_x_D_S5` | producto |
| Dummies grupo | `B.7` | cols `B.7_*` | `pd.get_dummies`, drop_first=True |
| Dummies grupo | `B.8` | cols `B.8_*` | `pd.get_dummies`, drop_first=True |
| Dummies grupo | `A.7` | cols `A.7_*` | `pd.get_dummies`, drop_first=True (solo M13) |

### 2.2 · Función de estimación

Implementar una función `estimar_modelo()` reutilizable que:

- Reciba: nombre del modelo, lista de variables X, tipo (`"logit"` o `"probit"`), DataFrame, columna de pesos (`"FEP"`)
- Estime con `statsmodels` usando pesos de expansión `FEP` si la columna existe
- Calcule efectos marginales promedio (AME) con `.get_margeff(at="mean")`
- Retorne un diccionario con: resultado del modelo, AME, N observaciones, Pseudo R², AIC, BIC, log-verosimilitud, bandera de convergencia
- Maneje excepciones registrando fallos en `scripts/convergencia_log.txt` y continúe sin interrumpir el script
- Imprima en consola el estado al completarse: `[M1] OK | N=XXXX | Pseudo-R²=0.XXXX | AIC=XXXX.X`

### 2.3 · Diagnóstico VIF

Para cada modelo que converja, calcular el VIF de sus variables predictoras. Si alguna variable tiene VIF > 10, emitir `warnings.warn()` y registrar en `scripts/vif_reporte.txt`.

### 2.4 · Especificación de modelos

Definir un diccionario `MODELOS` con las listas de variables X de cada modelo y ejecutar `estimar_modelo()` en loop secuencial. Los nombres de variables en las listas X deben ser **exactamente** los nombres de columna post-preprocesamiento.

---

## PASO 3 — MÓDULO DE EXPORTACIÓN EXCEL

### Archivo de salida

```
RUTA: outputs/resultados_participacion_electoral_MDE.xlsx
```

Usar `pd.ExcelWriter` con motor `openpyxl`. El archivo debe contener **exactamente dos hojas**.

---

### Hoja 1: `"Resultados_Modelos"`

Estructura: filas = variables predictoras + estadísticos de ajuste; columnas = un modelo por columna.

| Variable | M1_Logit_Base | M2_Logit_CapHumano | ... | M14_Logit_Genero |
|---|---|---|---|---|
| const | `0.XXX***` `(0.XXX)` | ... | ... | ... |
| B.6_c | `0.XXX**` `(0.XXX)` | ... | ... | ... |
| E.6 | -- | `0.XXX***` `(0.XXX)` | ... | -- |
| N Obs. | 9999 | ... | ... | ... |
| Pseudo R² | 0.XXXX | ... | ... | ... |
| AIC | XXXX.X | ... | ... | ... |
| BIC | XXXX.X | ... | ... | ... |
| Log-Lik. | -XXXX.X | ... | ... | ... |

**Convenciones de formato:**
- Cada celda de coeficiente: valor con asteriscos en línea 1, error estándar entre paréntesis en línea 2
- Asteriscos: `*** p<0.01  ** p<0.05  * p<0.10`
- Variable no incluida en el modelo: celda con `--`
- Modelo que no convergió: columna marcada con `[NO CONVERGIÓ]`

---

### Hoja 2: `"Efectos_Marginales"`

Misma estructura que Hoja 1 pero con los **efectos marginales promedio (AME)** en lugar de coeficientes brutos. Incluir error estándar del AME con la misma codificación de asteriscos.

---

### Formato del archivo Excel

- Ajustar ancho de columnas automáticamente
- Agregar fila de leyenda al final de cada hoja: `"Nota: *** p<0.01  ** p<0.05  * p<0.10. Errores estándar entre paréntesis. Modelos estimados con pesos de expansión FEP."`
- Congelar la primera fila (encabezados) en ambas hojas
- Aplicar color de fondo gris claro a las filas de estadísticos de ajuste (N Obs., Pseudo R², AIC, BIC, Log-Lik.)

---

## PASO 4 — REQUERIMIENTOS TÉCNICOS GENERALES

Aplicables a **ambos scripts**:

| # | Requerimiento | Especificación |
|---|---|---|
| 1 | **Rutas relativas** | Usar `pathlib.Path` para todas las rutas. Nunca rutas absolutas. Relativas a la raíz del proyecto. |
| 2 | **Creación de carpetas** | `Path.mkdir(parents=True, exist_ok=True)` antes de guardar cualquier archivo. |
| 3 | **Missings por modelo** | `df[vars_modelo].dropna()` antes de cada estimación. Nunca `df.dropna()` global. |
| 4 | **Reproducibilidad** | Fijar `np.random.seed(42)` al inicio de cada script. |
| 5 | **Docstring** | Cada script comienza con docstring que incluye: propósito, fuente de datos, autor (placeholder), fecha, librerías principales. |
| 6 | **Imports** | Todos los imports al inicio: `pandas`, `numpy`, `statsmodels`, `sklearn`, `scipy`, `matplotlib`, `seaborn`, `openpyxl`, `pathlib`, `warnings`. |
| 7 | **Progreso en consola** | Cada bloque/modelo imprime su estado al completarse. |
| 8 | **Valores especiales residuales** | Al cargar el CSV, reemplazar `[-99, -98, -88]` con `np.nan` por precaución, antes de cualquier operación. |

---

## ENTREGABLES FINALES

### Script 1: `scripts/01_estadisticas_descriptivas.py`

- [ ] Ejecutable con `python scripts/01_estadisticas_descriptivas.py` desde la raíz del proyecto
- [ ] Crea automáticamente todas las subcarpetas en `outputs/Estadisticas/`
- [ ] Produce mínimo 40 gráficos individuales en los bloques 2 al 8
- [ ] Genera el dashboard de 6 paneles en `outputs/Estadisticas/dashboard_descriptivo.png`
- [ ] Calcula y reporta el alpha de Cronbach del IAIC
- [ ] No falla si alguna variable tiene alto porcentaje de missing

### Script 2: `scripts/02_estimacion_modelos.py`

- [ ] Ejecutable con `python scripts/02_estimacion_modelos.py` desde la raíz del proyecto
- [ ] Genera `outputs/resultados_participacion_electoral_MDE.xlsx` con las dos hojas requeridas
- [ ] Contiene el Esquema de Mapeo completo en comentarios al inicio (Paso 0)
- [ ] Conserva todos los nombres de variables ECV originales con punto incluido
- [ ] Aplica las transformaciones definidas en §2.1 (centrado, log, IAIC, interacciones)
- [ ] **No recodifica** `N.6_bin` (ya viene procesada en el CSV)
- [ ] Estima los 14 modelos con pesos de expansión `FEP`
- [ ] Calcula VIF y efectos marginales para cada modelo
- [ ] Exporta resultados de **todos** los modelos al Excel en `outputs/`
- [ ] Es robusto a fallos de convergencia individuales
- [ ] Es de grado de publicación académica

---

*Prompt generado para Claude Code · Proyecto: Participación Electoral Medellín ECV 2025*
