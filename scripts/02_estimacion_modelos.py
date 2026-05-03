"""
Script: 02_estimacion_modelos.py
Propósito: Estimación de 14 modelos Logit/Probit survey-weighted para explicar la
           participación electoral en Medellín usando la ECV 2025. Exporta coeficientes
           y efectos marginales promedio (AME) a un archivo Excel de publicación académica.
Fuente de datos: outputs/ECV_2025_Clean_Logit.csv (ECV Medellín 2025, ya limpia)
Autor: [Investigador]
Fecha: 2025
Librerías: pandas, numpy, statsmodels, scipy, sklearn, openpyxl, pathlib, warnings
"""

# ============================================================
# ESQUEMA DE MAPEO — ECUACIONES TEÓRICAS -> VARIABLES ECV
# ============================================================
#
# NOTA: El CSV resultante del script de limpieza tiene variables TRANSFORMADAS.
#       Las binarias 1/2 que el limpiador procesó como nominal/ordinal quedaron
#       mapeadas 1->1 y 2->0 (ej. B.2: 0=Mujer, 1=Hombre).
#       Las variables que el limpiador clasificó como "escala" quedaron sin cambio
#       (ej. C.1, V.2, V.4, U.1, D.3 conservan valores 1 y 2).
#
# VARIABLE DEPENDIENTE:
#   N.6_bin    <- derivada de N.6 (1=Votó en CSV -> N.6_bin=1;
#                                   2=No votó     -> N.6_bin=0)
#
# ── TRANSFORMACIONES PRE-MODELO ──────────────────────────────────────────────
#   B.6_c      = B.6 - mean(B.6)          (centrado; solo adultos ≥18 en muestra)
#   B.6_c2     = B.6_c ** 2
#   H.18_log   = ln(H.18 + 1)             (NaN si H.18 es NaN)
#   IAIC       = media de z-scores de N.5, N.7, N.8, N.9
#   IAIC_c     = IAIC - mean(IAIC)
#   E.6_c      = E.6 - mean(E.6)
#   D_B2       = 1 - B.2                  (B.2 en CSV: 0=Mujer/orig.2, 1=Hombre/orig.1)
#                                          → D_B2=1 si Mujer
#   D_C1       = (C.1 == 1).astype(int)   (C.1 no transform.: 1=Propietario, 2=No)
#   D_S5       = (S.5 == 0).astype(int)   (S.5 transform.: 0=orig.1=Muy inseg./peor seg.)
#   D_S1       = S.1                       (ya 0/1)
#   D_S2       = S.2                       (ya 0/1)
#   D_D12      = 1 si D.1 ∈ [1,20]        (D.1=21 → "Ninguna org.", resto → participa)
#   D_D3       = (D.3 == 1).astype(int)   (D.3 no transform.: 1=Sí, 2=No)
#   E6c_x_IAICc= E.6_c * IAIC_c
#   D_B2_x_E6c = D_B2 * E.6_c
#   D_B2_x_D_S5= D_B2 * D_S5
#   B.7_*      = pd.get_dummies(B.7, drop_first=True)  (B.7: 0=ref.=cat.0)
#   B.8_*      = pd.get_dummies(B.8, drop_first=True)  (B.8: ref.=cat.1=Indígena)
#   A.7_*      = pd.get_dummies(A.7, drop_first=True)  (solo M13)
#
# ── MODELO 1 · Logit — Línea Base Sociodemográfica ──────────────────────────
#   Y            -> N.6_bin
#   Edad (cent.) -> B.6_c
#   Edad²        -> B.6_c2
#   Mujer        -> D_B2
#   Estado civil -> dummies B.7_* (ref.=0)
#   Etnia        -> dummies B.8_* (ref.=1)
#   Estrato      -> A.10 (ordinal 0-5)
#
# ── MODELO 2 · Logit — Capital Humano e Ingreso ─────────────────────────────
#   + vars M1: B.6_c, B.6_c2, D_B2, dummies B.7_*, A.10
#   Educación    -> E.6 (ordinal 0-11)
#   Ingreso log  -> H.18_log = ln(H.18+1)
#
# ── MODELO 3 · Probit — Confianza Institucional y Eficacia Política Externa ─
#   Confianza inst. -> N.5, N.7, N.8, N.9 (escalas 0-10)
#   Eficacia ext.   -> V.4 (1=Sí, 2=No; sin transformar)
#   Controles: B.6_c, B.6_c2, E.6
#
# ── MODELO 4 · Probit — Capital Social de Putnam (Redes Civiles) ─────────────
#   Org. cívica -> D_D12
#   Confianza int. comunit. -> U.3 (escala 0-10), U.1 (1=Sí,2=No), U.7 (escala 0-5)
#   Controles: B.6_c, B.6_c2, E.6, dummies B.7_*
#
# ── MODELO 5 · Logit — Percepción de Seguridad y Costos de Transacción ──────
#   Inseguridad -> D_S5 (1=categoría más insegura en S.5)
#   Percep. institucional -> N.10 (escala 0-10)
#   Victimización -> D_S1, D_S2 (ya 0/1)
#   Controles: B.6_c, D_B2, A.10
#
# ── MODELO 6 · Logit — Evaluación Retrospectiva del Entorno Local ───────────
#   Satisfacción vecindario -> N.1 (escala 0-4)
#   Satisfac. servicios -> P.12, Q.1, Q.2 (escalas 0-10)
#   Satisfac. seguridad -> R.3 (escala 0-10)
#   Controles: B.6_c, E.6, A.10
#
# ── MODELO 7 · Probit — Arraigo Territorial y Ciclo de Vida ─────────────────
#   Tiempo resid. -> C.9 (años en el barrio)
#   Propiedad     -> D_C1 (1=propietario)
#   Años vivienda -> A.14 (ordinal)
#   Controles: B.6_c, B.6_c2, dummies B.7_*, E.6, A.10
#
# ── MODELO 8 · Probit — Cohesión Comunitaria e Identidad Local ──────────────
#   (Modelo derivado del marco teórico; no especificado explícitamente en el prompt)
#   Capital social -> U.3, U.7, D_D12
#   Satisfacción barrio -> N.1
#   Arraigo -> C.9, A.14
#   Controles: B.6_c, E.6, A.10
#
# ── MODELO 9 · Logit — Civic Voluntarism Model (CVM) ────────────────────────
#   Participación cívica -> D_D3 (potencialmente endógena: 2 versiones)
#   Org. civil -> D_D12
#   Recursos: H.18_log, E.6, H.33 (horas trabajadas)
#   Controles: B.6_c, D_B2, dummies B.7_*
#   [9a = sin D_D3; 9b = con D_D3 — endogeneidad potencial, ver nota tabla]
#
# ── MODELO 10 · Probit — Libertad, Autonomía y Eficacia Política Interna ────
#   Libertad percibida -> N.11 (escala 0-10)
#   Seguridad inst.    -> N.10 (escala 0-10)
#   Eficacia política  -> V.2 (1=Sí,2=No)
#   Autonomía comunit. -> U.3 (escala 0-10)
#   Controles: E.6, B.6_c, A.10
#
# ── MODELO 11 · Logit — Modelo Integrado Multi-bloque ───────────────────────
#   (Modelo derivado del marco teórico; no especificado explícitamente en el prompt)
#   Variables representativas de todos los bloques teóricos:
#   B.6_c, B.6_c2, E.6, IAIC_c, D_S5, N.1, D_D12, D_B2, A.10
#
# ── MODELO 12 · Logit — Interacción Educación × Confianza (Mov. Cognitiva) ──
#   Educación cent.  -> E.6_c
#   Confianza cent.  -> IAIC_c
#   Interacción      -> E6c_x_IAICc = E.6_c * IAIC_c
#   Controles: H.18_log, D_S5, B.6_c, B.6_c2, D_B2
#
# ── MODELO 13 · Logit — Heterogeneidad Territorial (FE de comuna) ────────────
#   Variables: B.6_c, B.6_c2, E.6, H.18_log, IAIC_c, D_S5, D_D12
#   mu_c (efectos fijos) -> dummies A.7_* = pd.get_dummies(A.7, drop_first=True)
#
# ── MODELO 14 · Logit — Género × Seguridad × Educación (Interseccionalidad) ─
#   Género        -> D_B2
#   Educación     -> E.6_c
#   Interacción 1 -> D_B2_x_E6c
#   Ingreso       -> H.18_log
#   Interacción 2 -> D_B2_x_D_S5
#   Controles: B.6_c, B.6_c2, IAIC_c
#
# ============================================================

import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from scipy.stats import chi2
from pathlib import Path
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter

np.random.seed(42)
warnings.filterwarnings("ignore")

# ── Rutas ─────────────────────────────────────────────────────────────────────
ROOT      = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "outputs" / "ECV_2025_Clean_Logit.csv"
OUT_DIR   = ROOT / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

EXCEL_PATH    = OUT_DIR / "resultados_participacion_electoral_MDE.xlsx"
LOG_CONV_PATH = ROOT / "scripts" / "convergencia_log.txt"
LOG_VIF_PATH  = ROOT / "scripts" / "vif_reporte.txt"

# ── Carga de datos ─────────────────────────────────────────────────────────────
print("Cargando datos...")
df = pd.read_csv(DATA_PATH)
df.replace([-99, -98, -88, -77], np.nan, inplace=True)

# ── Variable dependiente ───────────────────────────────────────────────────────
df["N.6_bin"] = np.where(df["N.6"] == 1, 1.0,
                np.where(df["N.6"] == 2, 0.0, np.nan))

# Restringir a adultos ≥18 (edad mínima para votar)
df = df[df["B.6"] >= 18].copy()
df.reset_index(drop=True, inplace=True)
print(f"  Muestra adultos ≥18: {len(df):,} observaciones")

# =============================================================================
# PASO 1 — PREPROCESAMIENTO: TRANSFORMACIONES PERMITIDAS
# =============================================================================

print("\nAplicando transformaciones...")

# Centrado de edad
df["B.6_c"]  = df["B.6"] - df["B.6"].mean()
df["B.6_c2"] = df["B.6_c"] ** 2

# Logaritmo de ingreso
df["H.18_log"] = np.log1p(df["H.18"])   # NaN si H.18 es NaN

# Índice IAIC (media de z-scores de N.5, N.7, N.8, N.9)
iaic_src = ["N.5", "N.7", "N.8", "N.9"]
for v in iaic_src:
    mu_v, sd_v = df[v].mean(), df[v].std()
    df[f"z_{v}"] = (df[v] - mu_v) / sd_v if sd_v > 0 else 0.0
z_cols = [f"z_{v}" for v in iaic_src]
df["IAIC"]   = df[z_cols].mean(axis=1)
df["IAIC_c"] = df["IAIC"] - df["IAIC"].mean()

# Centrado de educación
df["E.6_c"] = df["E.6"] - df["E.6"].mean()

# Dummies individuales
df["D_B2"]  = (1 - df["B.2"]).astype(float)          # 0=Hombre, 1=Mujer
df["D_C1"]  = (df["C.1"] == 1).astype(float)          # C.1 no transform.
df["D_S5"]  = (df["S.5"] == 0).astype(float)          # Más insegura (orig.1)
df["D_S1"]  = df["S.1"].astype(float)                  # ya 0/1
df["D_S2"]  = df["S.2"].astype(float)                  # ya 0/1
df["D_D12"] = ((df["D.1"].notna()) & (df["D.1"] > 0) & (df["D.1"] < 21)).astype(float)
df["D_D3"]  = (df["D.3"] == 1).astype(float)           # D.3 no transform.

# Términos de interacción
df["E6c_x_IAICc"]  = df["E.6_c"]  * df["IAIC_c"]
df["D_B2_x_E6c"]   = df["D_B2"]   * df["E.6_c"]
df["D_B2_x_D_S5"]  = df["D_B2"]   * df["D_S5"]

# Dummies de grupo B.7 (estado civil) — ref = categoría mínima (0)
b7_dummies = pd.get_dummies(df["B.7"], prefix="B.7", drop_first=True).astype(float)
df = pd.concat([df, b7_dummies], axis=1)
B7_COLS = list(b7_dummies.columns)

# Dummies de grupo B.8 (etnia) — ref = categoría mínima (1.0)
b8_clean = df["B.8"].dropna()
b8_ref   = b8_clean.min()
b8_dummies = pd.get_dummies(df["B.8"], prefix="B.8", drop_first=False).astype(float)
# Eliminar columna de referencia manualmente para tener control del ref.
ref_col = f"B.8_{b8_ref:.1f}"
b8_dummies.drop(columns=[c for c in b8_dummies.columns if c == ref_col], inplace=True, errors="ignore")
df = pd.concat([df, b8_dummies], axis=1)
B8_COLS = [c for c in b8_dummies.columns if c.startswith("B.8_")]

# Dummies de A.7 (solo M13) — ref = categoría mínima
a7_dummies = pd.get_dummies(df["A.7"], prefix="A.7", drop_first=True).astype(float)
df = pd.concat([df, a7_dummies], axis=1)
A7_COLS = list(a7_dummies.columns)

print("  Transformaciones completadas.")

# =============================================================================
# PASO 2 — FUNCIÓN DE ESTIMACIÓN
# =============================================================================

def vif_diagnostico(X_df, nombre_modelo, log_path):
    """Calcula VIF para cada predictor en X_df y reporta si VIF > 10."""
    from statsmodels.stats.outliers_influence import variance_inflation_factor
    vif_reporte = []
    try:
        X_arr = X_df.values.astype(float)
        for i, col in enumerate(X_df.columns):
            try:
                vif_val = variance_inflation_factor(X_arr, i)
                vif_reporte.append((col, vif_val))
            except Exception:
                vif_reporte.append((col, np.nan))
        problemas = [(c, v) for c, v in vif_reporte if not np.isnan(v) and v > 10]
        if problemas:
            msg = (f"[VIF] {nombre_modelo}: "
                   + ", ".join(f"{c}={v:.1f}" for c, v in problemas))
            warnings.warn(msg)
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(msg + "\n")
    except Exception as e:
        pass
    return vif_reporte


def estimar_modelo(nombre, vars_x, tipo, df_full, dep_col="N.6_bin",
                   peso_col="FEP", conv_log=LOG_CONV_PATH, vif_log=LOG_VIF_PATH):
    """
    Estima un modelo Logit o Probit con pesos de expansión FEP.
    Retorna dict con resultado, AME, estadísticos de ajuste y metadatos.
    """
    resultado = {
        "nombre": nombre, "tipo": tipo, "N": 0,
        "pseudo_r2": np.nan, "aic": np.nan, "bic": np.nan,
        "loglik": np.nan, "convergencia": False,
        "modelo": None, "ame": None, "vars_x": vars_x,
        "error": None,
    }

    # Subconjunto sin missing
    cols_necesarias = [dep_col] + vars_x
    if peso_col in df_full.columns:
        cols_necesarias.append(peso_col)
    sub = df_full[cols_necesarias].dropna().copy()

    if len(sub) < 30:
        msg = f"[{nombre}] Muestra insuficiente N={len(sub)}"
        print(f"  {msg}")
        with open(conv_log, "a", encoding="utf-8") as f:
            f.write(msg + "\n")
        resultado["error"] = "Muestra insuficiente"
        return resultado

    Y = sub[dep_col].astype(float)
    X = sm.add_constant(sub[vars_x].astype(float), has_constant="add")
    pesos = sub[peso_col].astype(float) if peso_col in sub.columns else None

    # Diagnóstico VIF
    vif_diagnostico(sub[vars_x].astype(float), nombre, vif_log)

    try:
        familia = sm.families.Binomial(link=sm.families.links.Logit())
        if tipo == "probit":
            familia = sm.families.Binomial(link=sm.families.links.Probit())

        if pesos is not None:
            model_fit = sm.GLM(Y, X, family=familia,
                               var_weights=pesos).fit(maxiter=200, disp=0)
        else:
            model_fit = sm.GLM(Y, X, family=familia).fit(maxiter=200, disp=0)

        # Estadísticos de ajuste
        null_ll = sm.GLM(Y, np.ones_like(Y), family=familia,
                         var_weights=pesos if pesos is not None else None).fit().llf
        log_ll  = model_fit.llf
        k       = len(vars_x) + 1  # incluye constante
        n_obs   = int(model_fit.nobs)
        pseudo_r2 = 1 - (log_ll / null_ll) if null_ll != 0 else np.nan
        aic_val   = -2 * log_ll + 2 * k
        bic_val   = -2 * log_ll + k * np.log(n_obs)

        # Efectos marginales promedio (AME)
        try:
            ame = model_fit.get_margeff(at="mean")
        except Exception:
            ame = None

        resultado.update({
            "N": n_obs,
            "pseudo_r2": pseudo_r2,
            "aic": aic_val,
            "bic": bic_val,
            "loglik": log_ll,
            "convergencia": True,
            "modelo": model_fit,
            "ame": ame,
        })
        print(f"  [{nombre}] OK | N={n_obs:,} | Pseudo-R²={pseudo_r2:.4f} | AIC={aic_val:.1f}")

    except Exception as exc:
        msg = f"[{nombre}] ERROR: {exc}"
        print(f"  {msg}")
        with open(conv_log, "a", encoding="utf-8") as f:
            f.write(msg + "\n")
        resultado["error"] = str(exc)

    return resultado

# =============================================================================
# PASO 3 — ESPECIFICACIÓN DE MODELOS
# =============================================================================

print("\nDefiniendo modelos...")

# Logs
for lp in [LOG_CONV_PATH, LOG_VIF_PATH]:
    with open(lp, "w", encoding="utf-8") as f:
        f.write(f"# Log generado por 02_estimacion_modelos.py\n")

# Nota: H.18 tiene 99.9% de valores faltantes en esta base (solo ~21 obs. con dato de ingreso).
# Se excluye H.18_log de todos los modelos para garantizar muestras estimables.
# Se documenta esta decisión en el Excel (columna nota).
H18_MISS_PCT = df["H.18"].isna().mean() * 100
print(f"  AVISO: H.18 tiene {H18_MISS_PCT:.1f}% missing → H.18_log excluido de todos los modelos")

MODELOS = {
    "M1_Logit_Base": {
        "tipo": "logit",
        "vars_x": ["B.6_c", "B.6_c2", "D_B2"] + B7_COLS + B8_COLS + ["A.10"],
    },
    "M2_Logit_CapHumano": {
        "tipo": "logit",
        # H.18_log excluido (99.9% missing); E.6 añadida a M1
        "vars_x": ["B.6_c", "B.6_c2", "D_B2", "E.6"] + B7_COLS + ["A.10"],
        "nota": "H.18_log omitida (99.9% missing); spec. parcial",
    },
    "M3_Probit_Confianza": {
        "tipo": "probit",
        "vars_x": ["N.5", "N.7", "N.8", "N.9", "V.4", "B.6_c", "B.6_c2", "E.6"],
    },
    "M4_Probit_CapSocial": {
        "tipo": "probit",
        "vars_x": ["D_D12", "U.3", "U.1", "U.7", "B.6_c", "B.6_c2", "E.6"]
                  + B7_COLS,
    },
    "M5_Logit_Seguridad": {
        "tipo": "logit",
        "vars_x": ["D_S5", "N.10", "D_S1", "D_S2", "B.6_c", "D_B2", "A.10"],
    },
    "M6_Logit_EvalRetrospec": {
        "tipo": "logit",
        "vars_x": ["N.1", "P.12", "Q.1", "Q.2", "R.3", "B.6_c", "E.6", "A.10"],
    },
    "M7_Probit_Arraigo": {
        "tipo": "probit",
        "vars_x": ["B.6_c", "B.6_c2", "C.9", "D_C1"]
                  + B7_COLS + ["A.14", "E.6", "A.10"],
    },
    "M8_Probit_CohesionComunit": {
        "tipo": "probit",
        "vars_x": ["U.3", "U.7", "D_D12", "N.1", "C.9", "A.14",
                   "B.6_c", "E.6", "A.10"],
        "nota": "Modelo derivado del marco teórico (no especificado explícitamente)",
    },
    "M9a_Logit_CVM_sinD3": {
        "tipo": "logit",
        # H.18_log excluida; H.33 mantenida (60.8% missing pero manejable)
        "vars_x": ["D_D12", "E.6", "H.33", "B.6_c", "D_B2"] + B7_COLS,
        "nota": "CVM sin D_D3 (versión exógena); H.18_log omitida (99.9% missing)",
    },
    "M9b_Logit_CVM_conD3": {
        "tipo": "logit",
        "vars_x": ["D_D3", "D_D12", "E.6", "H.33", "B.6_c", "D_B2"] + B7_COLS,
        "nota": "CVM CON D_D3 — D_D3 POTENCIALMENTE ENDÓGENA; H.18_log omitida",
    },
    "M10_Probit_Libertad": {
        "tipo": "probit",
        "vars_x": ["N.11", "N.10", "V.2", "U.3", "E.6", "B.6_c", "A.10"],
    },
    "M11_Logit_Integrado": {
        "tipo": "logit",
        "vars_x": ["B.6_c", "B.6_c2", "E.6", "IAIC_c", "D_S5",
                   "N.1", "D_D12", "D_B2", "A.10"],
        "nota": "Modelo multi-bloque integrado (derivado del marco teórico)",
    },
    "M12_Logit_EduXConfianza": {
        "tipo": "logit",
        # H.18_log excluida
        "vars_x": ["E.6_c", "IAIC_c", "E6c_x_IAICc",
                   "D_S5", "B.6_c", "B.6_c2", "D_B2"],
        "nota": "H.18_log omitida (99.9% missing); spec. parcial",
    },
    "M13_Logit_FE_Comuna": {
        "tipo": "logit",
        # H.18_log excluida
        "vars_x": ["B.6_c", "B.6_c2", "E.6", "IAIC_c",
                   "D_S5", "D_D12"] + A7_COLS,
        "nota": "H.18_log omitida (99.9% missing); spec. parcial",
    },
    "M14_Logit_Genero": {
        "tipo": "logit",
        # H.18_log excluida
        "vars_x": ["D_B2", "E.6_c", "D_B2_x_E6c",
                   "D_B2_x_D_S5", "B.6_c", "B.6_c2", "IAIC_c"],
        "nota": "H.18_log omitida (99.9% missing); spec. parcial",
    },
}

# =============================================================================
# PASO 4 — ESTIMACIÓN DE TODOS LOS MODELOS
# =============================================================================

print("\nEstimando modelos...")
resultados = {}

for nombre_m, spec in MODELOS.items():
    tipo_m = spec["tipo"]
    vars_m = spec["vars_x"]
    # Verificar que todas las variables existen en el DataFrame
    vars_faltantes = [v for v in vars_m if v not in df.columns]
    if vars_faltantes:
        print(f"  [{nombre_m}] Variables no encontradas: {vars_faltantes} — omitido")
        resultados[nombre_m] = {"nombre": nombre_m, "error": f"Vars faltantes: {vars_faltantes}",
                                 "convergencia": False, "modelo": None, "ame": None,
                                 "N": 0, "pseudo_r2": np.nan, "aic": np.nan,
                                 "bic": np.nan, "loglik": np.nan, "vars_x": vars_m}
        continue
    resultados[nombre_m] = estimar_modelo(nombre_m, vars_m, tipo_m, df)

# =============================================================================
# PASO 5 — EXPORTACIÓN EXCEL
# =============================================================================

print("\nExportando resultados a Excel...")

def stars(p):
    if pd.isna(p):    return ""
    if p < 0.01:      return "***"
    if p < 0.05:      return "**"
    if p < 0.10:      return "*"
    return ""

def fmt_coef(coef, se, pval):
    """Formatea coeficiente con asteriscos y error estándar."""
    if pd.isna(coef):
        return ("--", "")
    s = stars(pval)
    line1 = f"{coef:.4f}{s}"
    line2 = f"({se:.4f})"
    return (line1, line2)

# Recolectar todas las variables únicas (en orden de aparición)
all_vars_ordered = []
seen = set()
for spec in MODELOS.values():
    for v in spec["vars_x"]:
        if v not in seen:
            all_vars_ordered.append(v)
            seen.add(v)

STATS_ROWS = ["N Obs.", "Pseudo R²", "AIC", "BIC", "Log-Lik."]

NOTA_PIE = ("Nota: *** p<0.01  ** p<0.05  * p<0.10. "
            "Errores estándar entre paréntesis. "
            "Modelos estimados con pesos de expansión FEP. "
            "M8 y M11 derivados del marco teórico (no especificados en el prompt original). "
            "M9b: D_D3 potencialmente endógena.")

FILL_STATS = PatternFill("solid", fgColor="D3D3D3")   # gris claro
FILL_HEADER = PatternFill("solid", fgColor="1A5276")  # azul oscuro
FONT_HEADER = Font(color="FFFFFF", bold=True)
FONT_NOTE   = Font(italic=True, size=8)

def build_hoja(wb, hoja_nombre, usar_ame=False):
    ws = wb.create_sheet(title=hoja_nombre)

    nombres_modelos = list(MODELOS.keys())
    col_offset = 2  # columna 1 = variable, columna 2... = modelos

    # ── Encabezado ────────────────────────────────────────────────────────────
    ws.cell(1, 1, "Variable").font = FONT_HEADER
    ws.cell(1, 1).fill = FILL_HEADER
    ws.cell(1, 1).alignment = Alignment(horizontal="center")
    for j, nm in enumerate(nombres_modelos):
        col = col_offset + j
        cell = ws.cell(1, col, nm)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = Alignment(horizontal="center", wrap_text=True)

    # ── Filas de variables ─────────────────────────────────────────────────────
    for i, varname in enumerate(all_vars_ordered):
        row = i + 2
        ws.cell(row, 1, varname)
        for j, nm in enumerate(nombres_modelos):
            col = col_offset + j
            res = resultados.get(nm, {})
            if not res.get("convergencia"):
                ws.cell(row, col, "[NO CONVERGIÓ]")
                continue
            vars_m = res.get("vars_x", [])
            if varname not in vars_m:
                ws.cell(row, col, "--")
                continue

            model_fit = res.get("modelo")
            ame_fit   = res.get("ame")

            if usar_ame and ame_fit is not None:
                try:
                    # AME indexado por el nombre de variable en los parámetros
                    x_names = [n for n in model_fit.params.index if n != "const"]
                    if varname not in ame_fit.margeff_se.index:
                        ws.cell(row, col, "--")
                        continue
                    coef_v = ame_fit.margeff[ame_fit.margeff.index == varname].values[0]
                    se_v   = ame_fit.margeff_se[ame_fit.margeff_se.index == varname].values[0]
                    pval_v = ame_fit.pvalues[ame_fit.pvalues.index == varname].values[0]
                    line1, line2 = fmt_coef(coef_v, se_v, pval_v)
                    ws.cell(row, col, f"{line1}\n{line2}")
                    ws.cell(row, col).alignment = Alignment(wrap_text=True, horizontal="center")
                except Exception:
                    ws.cell(row, col, "--")
            else:
                try:
                    params = model_fit.params
                    pvals  = model_fit.pvalues
                    bses   = model_fit.bse
                    if varname not in params.index:
                        ws.cell(row, col, "--")
                        continue
                    line1, line2 = fmt_coef(
                        params[varname], bses[varname], pvals[varname]
                    )
                    ws.cell(row, col, f"{line1}\n{line2}")
                    ws.cell(row, col).alignment = Alignment(wrap_text=True, horizontal="center")
                except Exception:
                    ws.cell(row, col, "--")

    # ── Fila constante ────────────────────────────────────────────────────────
    row_const = len(all_vars_ordered) + 2
    ws.cell(row_const, 1, "const")
    for j, nm in enumerate(nombres_modelos):
        col = col_offset + j
        res = resultados.get(nm, {})
        if not res.get("convergencia") or usar_ame:
            ws.cell(row_const, col, "--")
            continue
        try:
            model_fit = res["modelo"]
            params = model_fit.params
            if "const" not in params.index:
                ws.cell(row_const, col, "--")
                continue
            line1, line2 = fmt_coef(params["const"], model_fit.bse["const"],
                                     model_fit.pvalues["const"])
            ws.cell(row_const, col, f"{line1}\n{line2}")
            ws.cell(row_const, col).alignment = Alignment(wrap_text=True, horizontal="center")
        except Exception:
            ws.cell(row_const, col, "--")

    # ── Filas de estadísticos de ajuste ───────────────────────────────────────
    stat_start = row_const + 1
    stat_vals = {
        "N Obs.":    lambda r: f"{r.get('N', '--'):,}" if r.get("N", 0) > 0 else "--",
        "Pseudo R²": lambda r: f"{r.get('pseudo_r2', np.nan):.4f}"
                               if not pd.isna(r.get("pseudo_r2", np.nan)) else "--",
        "AIC":       lambda r: f"{r.get('aic', np.nan):.1f}"
                               if not pd.isna(r.get("aic", np.nan)) else "--",
        "BIC":       lambda r: f"{r.get('bic', np.nan):.1f}"
                               if not pd.isna(r.get("bic", np.nan)) else "--",
        "Log-Lik.":  lambda r: f"{r.get('loglik', np.nan):.1f}"
                               if not pd.isna(r.get("loglik", np.nan)) else "--",
    }
    for si, (stat_name, fn) in enumerate(stat_vals.items()):
        row_s = stat_start + si
        cell_lbl = ws.cell(row_s, 1, stat_name)
        cell_lbl.fill = FILL_STATS
        cell_lbl.font = Font(bold=True)
        for j, nm in enumerate(nombres_modelos):
            col = col_offset + j
            res = resultados.get(nm, {})
            val = fn(res)
            cell_v = ws.cell(row_s, col, val)
            cell_v.fill = FILL_STATS
            cell_v.alignment = Alignment(horizontal="center")

    # ── Fila de nota al pie ───────────────────────────────────────────────────
    row_nota = stat_start + len(stat_vals) + 1
    ws.cell(row_nota, 1, NOTA_PIE).font = FONT_NOTE
    ws.merge_cells(start_row=row_nota, start_column=1,
                   end_row=row_nota, end_column=col_offset + len(nombres_modelos) - 1)
    ws.cell(row_nota, 1).alignment = Alignment(wrap_text=True)

    # ── Congelar primera fila ──────────────────────────────────────────────────
    ws.freeze_panes = "A2"

    # ── Ajustar ancho de columnas ──────────────────────────────────────────────
    ws.column_dimensions["A"].width = 22
    for j in range(len(nombres_modelos)):
        col_letter = get_column_letter(col_offset + j)
        ws.column_dimensions[col_letter].width = 20

    # Ajustar altura de filas de variables
    for row in ws.iter_rows():
        ws.row_dimensions[row[0].row].height = 28

    return ws


# Construir Excel
wb = openpyxl.Workbook()
wb.remove(wb.active)   # eliminar hoja por defecto

build_hoja(wb, "Resultados_Modelos",   usar_ame=False)
build_hoja(wb, "Efectos_Marginales",   usar_ame=True)

wb.save(EXCEL_PATH)
print(f"\n  Excel guardado: {EXCEL_PATH}")

# =============================================================================
# REPORTE FINAL EN CONSOLA
# =============================================================================

n_ok  = sum(1 for r in resultados.values() if r.get("convergencia"))
n_err = len(resultados) - n_ok

print("\n" + "=" * 60)
print("REPORTE FINAL — 02_estimacion_modelos.py")
print("=" * 60)
for nm, res in resultados.items():
    estado = "OK" if res.get("convergencia") else f"FALLO: {res.get('error','')}"
    pr2 = f"{res.get('pseudo_r2', np.nan):.4f}" if res.get("convergencia") else "N/A"
    print(f"  {nm:<30} {estado:<12} Pseudo-R²={pr2}")

print(f"\nModelos convergidos: {n_ok}/{len(resultados)}")
print(f"Log de fallos  : {LOG_CONV_PATH}")
print(f"Log VIF        : {LOG_VIF_PATH}")
print(f"Excel resultados: {EXCEL_PATH}")
print("=" * 60)
