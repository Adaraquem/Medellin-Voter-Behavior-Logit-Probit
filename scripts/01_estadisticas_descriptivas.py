"""
Script: 01_estadisticas_descriptivas.py
Propósito: Análisis exploratorio exhaustivo de la ECV 2025 para el proyecto de
           participación electoral en Medellín. Genera estadísticas descriptivas
           y gráficos de grado de publicación.
Fuente de datos: outputs/ECV_2025_Clean_Logit.csv (ECV Medellín 2025, ya limpia)
Autor: [Investigador]
Fecha: 2025
Librerías: pandas, numpy, matplotlib, seaborn, scipy
"""

import sys
import warnings
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
from scipy import stats
from pathlib import Path

# Fix Windows console encoding
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

np.random.seed(42)
warnings.filterwarnings("ignore")

# ── Estilo académico uniforme ─────────────────────────────────────────────────
matplotlib.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "figure.dpi": 150,
    "savefig.bbox": "tight",
    "savefig.facecolor": "white",
})

# ── Colores institucionales ───────────────────────────────────────────────────
COLOR_VOTO    = "#1A5276"   # azul oscuro → votó
COLOR_NO_VOTO = "#C0392B"   # rojo → no votó
FUENTE = "Fuente: ECV Medellín 2025"

# ── Rutas ─────────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "outputs" / "ECV_2025_Clean_Logit.csv"

OUT_BASE   = ROOT / "outputs" / "Estadisticas"
OUT_UNI    = OUT_BASE / "univariados"
OUT_BIV    = OUT_BASE / "bivariados"
OUT_TER    = OUT_BASE / "territorial"
OUT_COR    = OUT_BASE / "correlaciones"
OUT_IDX    = OUT_BASE / "indices"
OUT_EDAD   = OUT_BASE / "edad"
OUT_SES    = OUT_BASE / "socioeconomico"

for d in [OUT_UNI, OUT_BIV, OUT_TER, OUT_COR, OUT_IDX, OUT_EDAD, OUT_SES]:
    d.mkdir(parents=True, exist_ok=True)

# ── Carga de datos ────────────────────────────────────────────────────────────
df_raw = pd.read_csv(DATA_PATH)
df_raw.replace([-99, -98, -88, -77], np.nan, inplace=True)

# Crear N.6_bin: 1 = Votó (N.6==1), 0 = No votó (N.6==2), NaN si falta
df_raw["N.6_bin"] = np.where(df_raw["N.6"] == 1, 1.0,
                    np.where(df_raw["N.6"] == 2, 0.0, np.nan))

df = df_raw.copy()

# ── Definición de variables ───────────────────────────────────────────────────
VAR_DEP = "N.6_bin"

VARS_CONT = [
    "B.6", "E.6", "H.18", "A.10", "C.9", "A.14",
    "N.5", "N.7", "N.8", "N.9", "N.10", "N.11",
    "N.1", "P.12", "Q.1", "Q.2", "R.3",
    "U.3", "U.1", "U.7", "V.2", "V.4", "H.33",
]

VARS_CAT = ["B.2", "B.7", "B.8", "C.1", "S.5", "S.1", "S.2", "D.1", "D.2", "D.3"]

VAR_GEO = "A.7"

# Filtrar sólo las columnas que existen en el CSV
VARS_CONT = [v for v in VARS_CONT if v in df.columns]
VARS_CAT  = [v for v in VARS_CAT  if v in df.columns]

# ── Utilidades ────────────────────────────────────────────────────────────────
def pie_fig(ax, texto=FUENTE):
    ax.text(0.5, -0.12, texto, transform=ax.transAxes,
            ha="center", va="top", fontsize=7, style="italic", color="gray")

def stars(p):
    if p < 0.01:  return "***"
    if p < 0.05:  return "**"
    if p < 0.10:  return "*"
    return ""

def cohen_d(a, b):
    n1, n2 = len(a), len(b)
    if n1 < 2 or n2 < 2:
        return np.nan
    pooled = np.sqrt(((n1-1)*a.std(ddof=1)**2 + (n2-1)*b.std(ddof=1)**2) / (n1+n2-2))
    return (a.mean() - b.mean()) / pooled if pooled > 0 else np.nan

def cramers_v(tab):
    chi2 = stats.chi2_contingency(tab, correction=False)[0]
    n = tab.sum().sum()
    k = min(tab.shape) - 1
    return np.sqrt(chi2 / (n * k)) if n > 0 and k > 0 else np.nan

COUNTER = {"graficos": 0}

def guardar(fig, ruta, dpi=150):
    fig.savefig(ruta, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    COUNTER["graficos"] += 1

# =============================================================================
# BLOQUE 1 — Resumen general de la base
# =============================================================================

print("\n[BLOQUE 1] Generando resumen general...")

print(f"  Dimensiones: {df.shape[0]:,} filas × {df.shape[1]} columnas")

# Tasa de missing por variable
missing = (df.isnull().mean() * 100).sort_values(ascending=False)
miss_df = missing.reset_index()
miss_df.columns = ["Variable", "% Missing"]
print("\n  Top 20 variables con más missing:")
print(miss_df.head(20).to_string(index=False))

# Distribución de N.6_bin
vc = df[VAR_DEP].value_counts(dropna=False)
print(f"\n  Distribución N.6_bin:\n{vc}")

fig, ax = plt.subplots(figsize=(5, 3.5))
cats = ["No Votó (0)", "Votó (1)"]
vals = [df[VAR_DEP].eq(0).sum(), df[VAR_DEP].eq(1).sum()]
bars = ax.bar(cats, vals, color=[COLOR_NO_VOTO, COLOR_VOTO], edgecolor="white", width=0.5)
for bar, v in zip(bars, vals):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 100,
            f"{v:,}\n({v/df[VAR_DEP].notna().sum()*100:.1f}%)",
            ha="center", va="bottom", fontsize=9)
ax.set_title("Distribución de la variable dependiente N.6_bin")
ax.set_ylabel("Frecuencia")
ax.set_xlabel("N.6_bin — Participación electoral")
pie_fig(ax)
guardar(fig, OUT_BASE / "distribucion_N6_bin.png")

# Panel A: estadísticos de variables continuas
panel_a_rows = []
for v in VARS_CONT:
    s = df[v].dropna()
    if len(s) < 2:
        continue
    panel_a_rows.append({
        "Variable": v, "N": len(s),
        "Media": round(s.mean(), 3), "Mediana": round(s.median(), 3),
        "DE": round(s.std(), 3), "Mín": round(s.min(), 3),
        "P25": round(s.quantile(0.25), 3), "P75": round(s.quantile(0.75), 3),
        "Máx": round(s.max(), 3),
        "Skew": round(s.skew(), 3), "Kurt": round(s.kurtosis(), 3),
    })
panel_a = pd.DataFrame(panel_a_rows)

# Panel B: frecuencias de variables categóricas
panel_b_rows = []
for v in VARS_CAT:
    vc2 = df[v].value_counts(dropna=True)
    n_total = vc2.sum()
    for cat, cnt in vc2.items():
        panel_b_rows.append({
            "Variable": v, "Categoría": cat,
            "N": cnt, "%": round(cnt / n_total * 100, 1)
        })
panel_b = pd.DataFrame(panel_b_rows)

print("\n  Panel A — Variables continuas:")
print(panel_a.to_string(index=False))
print("\n  Panel B — Variables categóricas (primeras 30):")
print(panel_b.head(30).to_string(index=False))

print("[BLOQUE 1] Resumen general completado")

# =============================================================================
# BLOQUE 2 — Univariado de variables continuas
# =============================================================================

print("\n[BLOQUE 2] Generando gráficos univariados...")

for v in VARS_CONT:
    s = df[v].dropna()
    if len(s) < 10:
        continue

    # Test de normalidad
    n_test = min(len(s), 5000)
    s_sample = s.sample(n_test, random_state=42) if len(s) > 5000 else s
    if len(s_sample) <= 50:
        stat_norm, p_norm = stats.shapiro(s_sample)
        test_name = "Shapiro-Wilk"
    else:
        stat_norm, p_norm = stats.kstest(s_sample, "norm",
                                          args=(s_sample.mean(), s_sample.std()))
        test_name = "K-S"

    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))

    # Histograma + KDE
    ax = axes[0]
    ax.hist(s, bins=30, color=COLOR_VOTO, alpha=0.6, edgecolor="white", density=True)
    try:
        kde = stats.gaussian_kde(s)
        xs = np.linspace(s.min(), s.max(), 300)
        ax.plot(xs, kde(xs), color=COLOR_NO_VOTO, lw=2)
    except Exception:
        pass
    ax.set_title(f"{v} — Histograma + KDE\n{test_name}: stat={stat_norm:.3f}, p={p_norm:.3f}{stars(p_norm)}")
    ax.set_xlabel(v)
    ax.set_ylabel("Densidad")
    pie_fig(ax)

    # Boxplot
    ax = axes[1]
    ax.boxplot(s, vert=True, patch_artist=True,
               boxprops=dict(facecolor=COLOR_VOTO, alpha=0.6),
               medianprops=dict(color="white", lw=2))
    ax.set_title(f"{v} — Boxplot")
    ax.set_ylabel(v)
    pie_fig(ax)

    # Q-Q plot
    ax = axes[2]
    (osm, osr), (slope, intercept, r) = stats.probplot(s, dist="norm")
    ax.scatter(osm, osr, s=6, alpha=0.5, color=COLOR_VOTO)
    ax.plot(osm, slope * np.array(osm) + intercept, color=COLOR_NO_VOTO, lw=1.5)
    ax.set_title(f"{v} — Q-Q Normal (R²={r**2:.3f})")
    ax.set_xlabel("Cuantiles teóricos")
    ax.set_ylabel("Cuantiles observados")
    pie_fig(ax)

    fig.suptitle(f"Análisis univariado — {v}", fontsize=12, y=1.01)
    guardar(fig, OUT_UNI / f"uni_{v.replace('.', '_')}.png")

print(f"[BLOQUE 2] {COUNTER['graficos']} gráficos univariados  -> {OUT_UNI}")

# =============================================================================
# BLOQUE 3 — Bivariado: cada variable vs. N.6_bin
# =============================================================================

print("\n[BLOQUE 3] Generando gráficos bivariados...")

cnt_biv_inicio = COUNTER["graficos"]
mask_dep = df[VAR_DEP].notna()
voto1 = df.loc[mask_dep & (df[VAR_DEP] == 1)]
voto0 = df.loc[mask_dep & (df[VAR_DEP] == 0)]

for v in VARS_CONT:
    s1 = voto1[v].dropna()
    s0 = voto0[v].dropna()
    if len(s1) < 5 or len(s0) < 5:
        continue

    # Test de diferencia
    try:
        _, p_sw1 = stats.shapiro(s1.sample(min(50, len(s1)), random_state=42))
        _, p_sw0 = stats.shapiro(s0.sample(min(50, len(s0)), random_state=42))
        if p_sw1 > 0.05 and p_sw0 > 0.05:
            stat_t, p_t = stats.ttest_ind(s1, s0)
            test_label = f"t-test: t={stat_t:.2f}, p={p_t:.3f}{stars(p_t)}"
        else:
            stat_u, p_t = stats.mannwhitneyu(s1, s0, alternative="two-sided")
            test_label = f"Mann-Whitney U: U={stat_u:.0f}, p={p_t:.3f}{stars(p_t)}"
    except Exception:
        p_t = 1.0
        test_label = "Test no disponible"
    d = cohen_d(s1, s0)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))

    # Boxplot doble
    ax = axes[0]
    bp = ax.boxplot([s0, s1], notch=True, patch_artist=True,
                    labels=["No Votó (0)", "Votó (1)"])
    bp["boxes"][0].set_facecolor(COLOR_NO_VOTO)
    bp["boxes"][0].set_alpha(0.7)
    bp["boxes"][1].set_facecolor(COLOR_VOTO)
    bp["boxes"][1].set_alpha(0.7)
    ax.scatter([1, 2], [s0.mean(), s1.mean()], marker="D", s=50,
               zorder=5, color=["white", "white"], edgecolors=["black", "black"])
    ax.set_title(f"{v} por grupo N.6_bin\n{test_label}\nd Cohen={d:.3f}" if not np.isnan(d) else f"{v} por grupo\n{test_label}")
    ax.set_ylabel(v)
    pie_fig(ax)

    # Violin o histograma superpuesto
    ax = axes[1]
    try:
        parts = ax.violinplot([s0, s1], positions=[0, 1], showmedians=True)
        for i, pc in enumerate(parts["bodies"]):
            pc.set_facecolor([COLOR_NO_VOTO, COLOR_VOTO][i])
            pc.set_alpha(0.6)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["No Votó (0)", "Votó (1)"])
    except Exception:
        ax.hist(s0, bins=20, alpha=0.5, color=COLOR_NO_VOTO, density=True, label="No Votó")
        ax.hist(s1, bins=20, alpha=0.5, color=COLOR_VOTO, density=True, label="Votó")
        ax.legend()
    ax.set_title(f"{v} — Distribución por grupo")
    ax.set_ylabel("Densidad")
    pie_fig(ax)

    guardar(fig, OUT_BIV / f"biv_{v.replace('.', '_')}.png")

for v in VARS_CAT:
    s_v = df[v].dropna()
    dep = df.loc[df[v].notna() & mask_dep, [v, VAR_DEP]]
    if len(dep) < 10:
        continue

    # Tabla de contingencia
    try:
        tab = pd.crosstab(dep[v], dep[VAR_DEP])
        chi2, p_chi, _, _ = stats.chi2_contingency(tab)
        v_cramer = cramers_v(tab.values)
        test_label = (f"χ²={chi2:.2f}, p={p_chi:.3f}{stars(p_chi)}, "
                      f"V Cramér={v_cramer:.3f}")
    except Exception:
        tab = None
        test_label = "Test no disponible"

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))

    # Barras agrupadas: % votantes por categoría
    ax = axes[0]
    if tab is not None and 1 in tab.columns and 0 in tab.columns:
        prop = (tab[1] / tab.sum(axis=1) * 100).sort_index()
        ax.barh(prop.index.astype(str), prop.values, color=COLOR_VOTO, alpha=0.7, edgecolor="white")
        ax.axvline(dep[VAR_DEP].mean() * 100, color=COLOR_NO_VOTO, lw=1.5, ls="--", label="Promedio")
        ax.set_xlabel("% Votó")
        ax.legend(fontsize=8)
    ax.set_title(f"{v} — % Votantes por categoría\n{test_label}")
    ax.set_ylabel(v)
    pie_fig(ax)

    # Tabla de contingencia como heatmap
    ax = axes[1]
    if tab is not None:
        prop_tab = tab.div(tab.sum(axis=1), axis=0).round(2)
        sns.heatmap(prop_tab, annot=True, fmt=".2f", cmap="Blues",
                    ax=ax, cbar_kws={"label": "Proporción"})
        ax.set_title(f"{v} — Proporciones por fila")
        ax.set_xlabel("N.6_bin")
        ax.set_ylabel(v)
    pie_fig(ax)

    guardar(fig, OUT_BIV / f"biv_{v.replace('.', '_')}.png")

print(f"[BLOQUE 3] {COUNTER['graficos'] - cnt_biv_inicio} gráficos bivariados   -> {OUT_BIV}")

# =============================================================================
# BLOQUE 4 — Análisis territorial por A.7 (comuna)
# =============================================================================

print("\n[BLOQUE 4] Generando análisis territorial...")

cnt_ter_inicio = COUNTER["graficos"]

if VAR_GEO in df.columns:
    # Tasa de participación por comuna
    part_com = df.groupby(VAR_GEO)[VAR_DEP].agg(["mean", "count", "std"]).dropna()
    part_com.columns = ["tasa", "n", "std"]
    part_com["se"] = part_com["std"] / np.sqrt(part_com["n"])
    part_com = part_com.sort_values("tasa", ascending=True)
    prom_global = df[VAR_DEP].mean()

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.barh(part_com.index.astype(str), part_com["tasa"] * 100,
            color=COLOR_VOTO, alpha=0.75, edgecolor="white")
    ax.axvline(prom_global * 100, color=COLOR_NO_VOTO, lw=2, ls="--",
               label=f"Promedio global: {prom_global*100:.1f}%")
    ax.set_xlabel("Tasa de participación (%)")
    ax.set_ylabel(f"Comuna / Corregimiento ({VAR_GEO})")
    ax.set_title("Tasa de participación electoral por comuna\nordenada de menor a mayor")
    ax.legend()
    pie_fig(ax)
    guardar(fig, OUT_TER / "participacion_por_comuna.png")

    # Boxplots de E.6, A.10, H.18 por comuna
    for vv in ["E.6", "A.10", "H.18"]:
        if vv not in df.columns:
            continue
        comunas = sorted(df[VAR_GEO].dropna().unique())
        datos_com = [df.loc[df[VAR_GEO] == c, vv].dropna().values for c in comunas]
        datos_com = [(c, d) for c, d in zip(comunas, datos_com) if len(d) > 2]
        if not datos_com:
            continue
        cs, ds = zip(*datos_com)
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.boxplot(ds, labels=[str(c) for c in cs], vert=True, patch_artist=True,
                   boxprops=dict(facecolor=COLOR_VOTO, alpha=0.5),
                   medianprops=dict(color="white", lw=1.5),
                   flierprops=dict(marker=".", ms=3, alpha=0.3))
        ax.set_title(f"Distribución de {vv} por comuna/corregimiento")
        ax.set_xlabel(f"Comuna ({VAR_GEO})")
        ax.set_ylabel(vv)
        pie_fig(ax)
        guardar(fig, OUT_TER / f"dist_{vv.replace('.','_')}_por_comuna.png")

    # Heatmap de variables clave por comuna (z-scores)
    vars_heat = [v for v in ["N.6_bin", "E.6", "A.10"] if v in df.columns]
    heat_data = df.groupby(VAR_GEO)[vars_heat].mean().dropna()
    if len(heat_data) > 1:
        heat_z = (heat_data - heat_data.mean()) / heat_data.std()
        fig, ax = plt.subplots(figsize=(7, 6))
        sns.heatmap(heat_z, annot=True, fmt=".2f", cmap="RdBu_r",
                    ax=ax, center=0, cbar_kws={"label": "Z-score"})
        ax.set_title("Heatmap de variables clave por comuna (z-scores)")
        ax.set_xlabel("Variable")
        ax.set_ylabel(f"Comuna ({VAR_GEO})")
        pie_fig(ax)
        guardar(fig, OUT_TER / "heatmap_variables_por_comuna.png")

print(f"[BLOQUE 4] {COUNTER['graficos'] - cnt_ter_inicio} gráficos territoriales-> {OUT_TER}")

# =============================================================================
# BLOQUE 5 — Análisis de correlaciones
# =============================================================================

print("\n[BLOQUE 5] Generando análisis de correlaciones...")

cnt_cor_inicio = COUNTER["graficos"]
vars_corr = [v for v in VARS_CONT if df[v].dropna().shape[0] > 100]
corr_df = df[vars_corr].dropna(how="all")

if len(vars_corr) > 1:
    # Matriz de correlación de Spearman
    corr_mat = corr_df[vars_corr].corr(method="spearman")

    fig, ax = plt.subplots(figsize=(14, 12))
    mask_upper = np.triu(np.ones_like(corr_mat, dtype=bool))
    sns.heatmap(corr_mat, mask=mask_upper, annot=True, fmt=".2f",
                cmap="RdBu_r", center=0, vmin=-1, vmax=1,
                ax=ax, square=True, linewidths=0.3,
                annot_kws={"size": 7}, cbar_kws={"label": "Spearman ρ"})
    ax.set_title("Matriz de correlación de Spearman — Variables continuas del modelo")
    pie_fig(ax)
    guardar(fig, OUT_COR / "matriz_correlacion_spearman.png", dpi=200)

    # Top 10 pares con mayor correlación absoluta
    corr_pairs = (corr_mat.where(~mask_upper)
                  .stack()
                  .reset_index())
    corr_pairs.columns = ["Var1", "Var2", "Spearman_rho"]
    corr_pairs["abs_rho"] = corr_pairs["Spearman_rho"].abs()
    top10 = corr_pairs.nlargest(10, "abs_rho")
    print("\n  Top 10 pares con mayor correlación absoluta:")
    print(top10[["Var1", "Var2", "Spearman_rho"]].to_string(index=False))

# Correlación punto-biserial con N.6_bin
biserial_rows = []
for v in VARS_CONT:
    pair = df[[v, VAR_DEP]].dropna()
    if len(pair) < 10:
        continue
    try:
        r, p = stats.pointbiserialr(pair[VAR_DEP], pair[v])
        biserial_rows.append({"Variable": v, "r_pb": r, "p": p})
    except Exception:
        pass

if biserial_rows:
    biser_df = pd.DataFrame(biserial_rows).sort_values("r_pb", key=abs, ascending=False)
    # IC 95% bootstrap aproximado mediante fórmula analítica
    n_bs = df.shape[0]
    biser_df["se"] = np.sqrt((1 - biser_df["r_pb"]**2) / (n_bs - 2))
    biser_df["ci_lo"] = biser_df["r_pb"] - 1.96 * biser_df["se"]
    biser_df["ci_hi"] = biser_df["r_pb"] + 1.96 * biser_df["se"]

    fig, ax = plt.subplots(figsize=(8, max(5, len(biser_df) * 0.35)))
    colors = [COLOR_VOTO if r >= 0 else COLOR_NO_VOTO for r in biser_df["r_pb"]]
    ax.barh(biser_df["Variable"], biser_df["r_pb"], color=colors, alpha=0.75, edgecolor="white")
    ax.errorbar(biser_df["r_pb"], range(len(biser_df)),
                xerr=[biser_df["r_pb"] - biser_df["ci_lo"],
                      biser_df["ci_hi"] - biser_df["r_pb"]],
                fmt="none", color="black", capsize=3, lw=1)
    ax.axvline(0, color="black", lw=0.8)
    ax.set_xlabel("Correlación punto-biserial con N.6_bin")
    ax.set_title("Correlación punto-biserial de variables continuas con participación electoral\n(con IC 95%)")
    pie_fig(ax)
    guardar(fig, OUT_COR / "correlacion_punto_biserial.png")

print(f"[BLOQUE 5] Correlaciones            -> {OUT_COR}")
COUNTER["graficos"] += 1  # heatmap ya contado

# =============================================================================
# BLOQUE 6 — Índice IAIC (Confianza Institucional)
# =============================================================================

print("\n[BLOQUE 6] Generando análisis IAIC...")

cnt_idx_inicio = COUNTER["graficos"]
iaic_vars = [v for v in ["N.5", "N.7", "N.8", "N.9"] if v in df.columns]

if len(iaic_vars) >= 2:
    sub = df[iaic_vars + [VAR_DEP]].copy()

    # Z-scores y IAIC
    for v in iaic_vars:
        mu, sigma = sub[v].mean(), sub[v].std()
        if sigma > 0:
            sub[f"z_{v}"] = (sub[v] - mu) / sigma
        else:
            sub[f"z_{v}"] = 0
    z_cols = [f"z_{v}" for v in iaic_vars]
    sub["IAIC"] = sub[z_cols].mean(axis=1)

    # Alpha de Cronbach
    n_items = len(iaic_vars)
    sub_iaic = sub[iaic_vars].dropna()
    if len(sub_iaic) > 1 and n_items >= 2:
        item_vars = sub_iaic.var(ddof=1)
        total_var = sub_iaic.sum(axis=1).var(ddof=1)
        alpha = (n_items / (n_items - 1)) * (1 - item_vars.sum() / total_var) if total_var > 0 else np.nan
    else:
        alpha = np.nan

    print(f"  Alpha de Cronbach del IAIC: {alpha:.4f}" if not np.isnan(alpha) else "  Alpha de Cronbach: no calculable")

    # Distribución de IAIC por grupo
    iaic_valid = sub.dropna(subset=["IAIC", VAR_DEP])
    iaic1 = iaic_valid.loc[iaic_valid[VAR_DEP] == 1, "IAIC"]
    iaic0 = iaic_valid.loc[iaic_valid[VAR_DEP] == 0, "IAIC"]

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))

    ax = axes[0]
    for dat, color, label in [(iaic0, COLOR_NO_VOTO, "No Votó"),
                               (iaic1, COLOR_VOTO, "Votó")]:
        if len(dat) > 5:
            ax.hist(dat, bins=30, alpha=0.55, color=color, density=True, label=label)
            try:
                kde = stats.gaussian_kde(dat)
                xs = np.linspace(dat.min(), dat.max(), 200)
                ax.plot(xs, kde(xs), color=color, lw=2)
            except Exception:
                pass
    alpha_str = f"{alpha:.4f}" if not np.isnan(alpha) else "N/A"
    ax.set_title(f"Distribución del IAIC por grupo N.6_bin\nAlpha de Cronbach = {alpha_str}")
    ax.set_xlabel("IAIC (índice estandarizado)")
    ax.set_ylabel("Densidad")
    ax.legend()
    pie_fig(ax)

    # Correlación entre componentes y el índice total
    ax = axes[1]
    corr_comp = [sub[[v, "IAIC"]].dropna().corr(method="spearman").loc[v, "IAIC"]
                 for v in iaic_vars]
    ax.barh(iaic_vars, corr_comp, color=COLOR_VOTO, alpha=0.7, edgecolor="white")
    ax.axvline(0, color="black", lw=0.8)
    ax.set_xlabel("Correlación de Spearman con IAIC total")
    ax.set_title("Correlación de cada componente con el índice IAIC")
    ax.set_ylabel("Variable")
    pie_fig(ax)

    guardar(fig, OUT_IDX / "IAIC_distribucion_correlaciones.png")

    # Gráfico de coordenadas paralelas
    if len(iaic_valid) > 10:
        try:
            from pandas.plotting import parallel_coordinates
            pc_df = iaic_valid[iaic_vars + [VAR_DEP]].copy()
            pc_df[VAR_DEP] = pc_df[VAR_DEP].map({1: "Votó", 0: "No Votó"})
            pc_df = pc_df.dropna()
            fig, ax = plt.subplots(figsize=(9, 5))
            sample_pc = pc_df.sample(min(1000, len(pc_df)), random_state=42)
            parallel_coordinates(sample_pc, VAR_DEP, color=[COLOR_NO_VOTO, COLOR_VOTO],
                                 alpha=0.15, ax=ax)
            ax.set_title("Coordenadas paralelas de los componentes del IAIC\ncoloreado por N.6_bin (muestra aleatoria)")
            ax.set_xlabel("Componentes del IAIC")
            pie_fig(ax)
            guardar(fig, OUT_IDX / "IAIC_coordenadas_paralelas.png")
        except Exception as e:
            print(f"  Coordenadas paralelas no generadas: {e}")

print(f"[BLOQUE 6] Análisis IAIC (α={alpha_str})  -> {OUT_IDX}")

# =============================================================================
# BLOQUE 7 — Análisis de la variable Edad (B.6)
# =============================================================================

print("\n[BLOQUE 7] Generando análisis de edad...")

cnt_edad_inicio = COUNTER["graficos"]

if "B.6" in df.columns:
    df_edad = df[["B.6", VAR_DEP]].dropna()
    df_edad = df_edad[df_edad["B.6"] >= 18].copy()  # solo adultos
    g1 = df_edad.loc[df_edad[VAR_DEP] == 1, "B.6"]
    g0 = df_edad.loc[df_edad[VAR_DEP] == 0, "B.6"]

    # Distribución de edad por grupo
    fig, ax = plt.subplots(figsize=(9, 4))
    for dat, color, label in [(g0, COLOR_NO_VOTO, "No Votó"), (g1, COLOR_VOTO, "Votó")]:
        ax.hist(dat, bins=35, alpha=0.5, color=color, density=True, label=label)
        try:
            kde = stats.gaussian_kde(dat)
            xs = np.linspace(dat.min(), dat.max(), 300)
            ax.plot(xs, kde(xs), color=color, lw=2)
        except Exception:
            pass
    ax.set_title("Distribución de edad (B.6 ≥18) por grupo N.6_bin")
    ax.set_xlabel("Edad (B.6)")
    ax.set_ylabel("Densidad")
    ax.legend()
    pie_fig(ax)
    guardar(fig, OUT_EDAD / "edad_distribucion_por_grupo.png")

    # Tasa de participación por tramos de 5 años
    bins_edad = range(18, int(df_edad["B.6"].max()) + 6, 5)
    df_edad["tramo"] = pd.cut(df_edad["B.6"], bins=list(bins_edad), right=False)
    part_tramo = df_edad.groupby("tramo")[VAR_DEP].agg(["mean", "count", "std"]).dropna()
    part_tramo.columns = ["tasa", "n", "std"]
    part_tramo["se"] = part_tramo["std"] / np.sqrt(part_tramo["n"])
    part_tramo["ci"] = 1.96 * part_tramo["se"]
    tramo_labels = [str(t) for t in part_tramo.index]

    fig, ax = plt.subplots(figsize=(12, 4))
    xs = range(len(part_tramo))
    ax.bar(xs, part_tramo["tasa"] * 100, color=COLOR_VOTO, alpha=0.6, edgecolor="white")
    ax.errorbar(xs, part_tramo["tasa"] * 100, yerr=part_tramo["ci"] * 100,
                fmt="none", color="black", capsize=4, lw=1.2)
    ax.set_xticks(xs)
    ax.set_xticklabels(tramo_labels, rotation=45, ha="right")
    ax.set_title("Tasa de participación por tramo de edad (bins de 5 años)\ncon IC 95%")
    ax.set_xlabel("Tramo de edad")
    ax.set_ylabel("Tasa de participación (%)")
    pie_fig(ax)
    guardar(fig, OUT_EDAD / "tasa_participacion_por_tramo_edad.png")

    # LOWESS + curva polinómica grado 2
    from statsmodels.nonparametric.smoothers_lowess import lowess as sm_lowess

    prop_edad = df_edad.groupby("B.6")[VAR_DEP].mean().reset_index()
    prop_edad.columns = ["edad", "prop"]

    smooth = sm_lowess(prop_edad["prop"].values, prop_edad["edad"].values, frac=0.4)

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.scatter(prop_edad["edad"], prop_edad["prop"] * 100, s=8, alpha=0.4,
               color=COLOR_VOTO, label="Datos observados")
    ax.plot(smooth[:, 0], smooth[:, 1] * 100, color=COLOR_NO_VOTO, lw=2.5,
            label="LOWESS")

    # Ajuste cuadrático
    try:
        x_ed = prop_edad["edad"].values
        y_ed = prop_edad["prop"].values
        mask_fit = ~(np.isnan(x_ed) | np.isnan(y_ed))
        coefs = np.polyfit(x_ed[mask_fit], y_ed[mask_fit], 2)
        xs_fit = np.linspace(x_ed.min(), x_ed.max(), 300)
        ys_fit = np.polyval(coefs, xs_fit)
        ax.plot(xs_fit, ys_fit * 100, color="darkgreen", lw=2, ls="--",
                label=f"Polinomio grado 2\n({coefs[0]:.5f}·x²)")
    except Exception:
        pass

    ax.set_title("Relación edad–participación electoral\nLOWESS + curva polinómica grado 2")
    ax.set_xlabel("Edad (B.6)")
    ax.set_ylabel("Tasa de participación (%)")
    ax.legend()
    pie_fig(ax)
    guardar(fig, OUT_EDAD / "edad_lowess_polinomico.png")

print(f"[BLOQUE 7] Análisis edad            -> {OUT_EDAD}")

# =============================================================================
# BLOQUE 8 — Análisis socioeconómico integrado
# =============================================================================

print("\n[BLOQUE 8] Generando análisis socioeconómico...")

cnt_ses_inicio = COUNTER["graficos"]

def tasa_ic(series_dep, grupos):
    res = []
    for g in sorted(grupos.dropna().unique()):
        mask_g = (grupos == g) & series_dep.notna()
        vals = series_dep[mask_g]
        n = len(vals)
        if n < 5:
            continue
        m = vals.mean()
        se = vals.std() / np.sqrt(n)
        res.append({"grupo": g, "tasa": m * 100, "ci": 1.96 * se * 100})
    return pd.DataFrame(res)

# Tasa por estrato A.10
if "A.10" in df.columns:
    res_estrato = tasa_ic(df[VAR_DEP], df["A.10"])
    if not res_estrato.empty:
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.plot(res_estrato["grupo"], res_estrato["tasa"], marker="o",
                color=COLOR_VOTO, lw=2)
        ax.errorbar(res_estrato["grupo"], res_estrato["tasa"],
                    yerr=res_estrato["ci"], fmt="none", color="gray", capsize=4)
        ax.set_title("Tasa de participación electoral por estrato socioeconómico (A.10)")
        ax.set_xlabel("Estrato (A.10)")
        ax.set_ylabel("Tasa de participación (%)")
        pie_fig(ax)
        guardar(fig, OUT_SES / "tasa_por_estrato.png")

# Tasa por nivel educativo E.6
if "E.6" in df.columns:
    res_edu = tasa_ic(df[VAR_DEP], df["E.6"])
    if not res_edu.empty:
        fig, ax = plt.subplots(figsize=(9, 4))
        ax.bar(res_edu["grupo"].astype(str), res_edu["tasa"],
               color=COLOR_VOTO, alpha=0.7, edgecolor="white")
        ax.errorbar(range(len(res_edu)), res_edu["tasa"],
                    yerr=res_edu["ci"], fmt="none", color="black", capsize=4)
        ax.set_title("Tasa de participación electoral por nivel educativo (E.6)")
        ax.set_xlabel("Nivel educativo (E.6)")
        ax.set_ylabel("Tasa de participación (%)")
        pie_fig(ax)
        guardar(fig, OUT_SES / "tasa_por_educacion.png")

# Heatmap: estrato × educación → proporción votantes
if "A.10" in df.columns and "E.6" in df.columns:
    heat = df.groupby(["A.10", "E.6"])[VAR_DEP].mean().unstack()
    if heat.shape[0] > 1 and heat.shape[1] > 1:
        fig, ax = plt.subplots(figsize=(10, 5))
        sns.heatmap(heat, annot=True, fmt=".2f", cmap="Blues",
                    ax=ax, cbar_kws={"label": "Proporción votantes"})
        ax.set_title("Tasa de participación: Estrato (A.10) × Educación (E.6)")
        ax.set_xlabel("Nivel educativo (E.6)")
        ax.set_ylabel("Estrato (A.10)")
        pie_fig(ax)
        guardar(fig, OUT_SES / "heatmap_estrato_educacion.png")

# Tasa por quintil de ingreso H.18
if "H.18" in df.columns:
    h18_valid = df[["H.18", VAR_DEP]].dropna()
    if len(h18_valid) >= 50:
        h18_valid["quintil"] = pd.qcut(h18_valid["H.18"], 5, labels=False)
        res_ing = tasa_ic(h18_valid[VAR_DEP], h18_valid["quintil"])
        if not res_ing.empty:
            fig, ax = plt.subplots(figsize=(7, 4))
            ax.bar(["Q1\n(más bajo)", "Q2", "Q3", "Q4", "Q5\n(más alto)"][:len(res_ing)],
                   res_ing["tasa"], color=COLOR_VOTO, alpha=0.7, edgecolor="white")
            ax.errorbar(range(len(res_ing)), res_ing["tasa"],
                        yerr=res_ing["ci"], fmt="none", color="black", capsize=4)
            ax.set_title(f"Tasa de participación por quintil de ingreso H.18\n(n={len(h18_valid):,})")
            ax.set_xlabel("Quintil de ingreso")
            ax.set_ylabel("Tasa de participación (%)")
            pie_fig(ax)
            guardar(fig, OUT_SES / "tasa_por_quintil_ingreso.png")
    else:
        print(f"  H.18 insuficiente ({len(h18_valid)} obs. con N.6_bin). Gráfico omitido.")

print(f"[BLOQUE 8] Análisis socioeconómico  -> {OUT_SES}")

# =============================================================================
# BLOQUE 9 — Dashboard resumen (figura publicable)
# =============================================================================

print("\n[BLOQUE 9] Generando dashboard resumen...")

fig = plt.figure(figsize=(16.54, 11.69), dpi=300)  # A4 landscape
gs = gridspec.GridSpec(3, 2, figure=fig, hspace=0.45, wspace=0.35)

# Panel 1 — Distribución N.6_bin
ax1 = fig.add_subplot(gs[0, 0])
vals_p1 = [df[VAR_DEP].eq(0).sum(), df[VAR_DEP].eq(1).sum()]
bars_p1 = ax1.bar(["No Votó", "Votó"], vals_p1, color=[COLOR_NO_VOTO, COLOR_VOTO],
                   edgecolor="white", width=0.5)
for b, v in zip(bars_p1, vals_p1):
    ax1.text(b.get_x() + b.get_width()/2, b.get_height() + 50,
             f"{v:,}\n({v/df[VAR_DEP].notna().sum()*100:.1f}%)",
             ha="center", va="bottom", fontsize=8)
ax1.set_title("P1 · Distribución de N.6_bin", fontsize=10)
ax1.set_ylabel("Frecuencia")
pie_fig(ax1)

# Panel 2 — Tasa por estrato
ax2 = fig.add_subplot(gs[0, 1])
if "A.10" in df.columns and not res_estrato.empty:
    ax2.plot(res_estrato["grupo"], res_estrato["tasa"], marker="o",
             color=COLOR_VOTO, lw=2)
    ax2.errorbar(res_estrato["grupo"], res_estrato["tasa"],
                 yerr=res_estrato["ci"], fmt="none", color="gray", capsize=3)
    ax2.set_xlabel("Estrato (A.10)")
    ax2.set_ylabel("Tasa (%)")
    ax2.set_title("P2 · Participación por estrato", fontsize=10)
    pie_fig(ax2)

# Panel 3 — LOWESS edad
ax3 = fig.add_subplot(gs[1, 0])
if "B.6" in df.columns:
    try:
        ax3.scatter(prop_edad["edad"], prop_edad["prop"] * 100,
                    s=5, alpha=0.3, color=COLOR_VOTO)
        ax3.plot(smooth[:, 0], smooth[:, 1] * 100, color=COLOR_NO_VOTO, lw=2)
        ax3.set_xlabel("Edad (B.6)")
        ax3.set_ylabel("Tasa (%)")
        ax3.set_title("P3 · Participación por edad (LOWESS)", fontsize=10)
        pie_fig(ax3)
    except Exception:
        ax3.text(0.5, 0.5, "No disponible", ha="center", transform=ax3.transAxes)

# Panel 4 — Correlaciones punto-biserial top 10
ax4 = fig.add_subplot(gs[1, 1])
if biserial_rows:
    top_bis = biser_df.head(10)
    colors4 = [COLOR_VOTO if r >= 0 else COLOR_NO_VOTO for r in top_bis["r_pb"]]
    ax4.barh(top_bis["Variable"], top_bis["r_pb"], color=colors4, alpha=0.75, edgecolor="white")
    ax4.axvline(0, color="black", lw=0.8)
    ax4.set_xlabel("r punto-biserial")
    ax4.set_title("P4 · Correlaciones con N.6_bin (top 10)", fontsize=10)
    pie_fig(ax4)

# Panel 5 — Distribución IAIC por grupo
ax5 = fig.add_subplot(gs[2, 0])
if len(iaic_vars) >= 2:
    try:
        for dat, color, label in [(iaic0, COLOR_NO_VOTO, "No Votó"),
                                   (iaic1, COLOR_VOTO, "Votó")]:
            if len(dat) > 5:
                ax5.hist(dat, bins=25, alpha=0.5, color=color, density=True, label=label)
        ax5.set_title(f"P5 · Distribución IAIC por grupo\n(α={alpha_str})", fontsize=10)
        ax5.set_xlabel("IAIC")
        ax5.set_ylabel("Densidad")
        ax5.legend(fontsize=8)
        pie_fig(ax5)
    except Exception:
        ax5.text(0.5, 0.5, "No disponible", ha="center", transform=ax5.transAxes)

# Panel 6 — Tasa por comuna (top/bottom 5)
ax6 = fig.add_subplot(gs[2, 1])
if VAR_GEO in df.columns:
    try:
        n_sel = min(5, len(part_com) // 2)
        sel = pd.concat([part_com.head(n_sel), part_com.tail(n_sel)])
        colors6 = [COLOR_NO_VOTO] * n_sel + [COLOR_VOTO] * n_sel
        ax6.barh(sel.index.astype(str), sel["tasa"] * 100,
                 color=colors6, alpha=0.75, edgecolor="white")
        ax6.axvline(prom_global * 100, color="black", lw=1.2, ls="--",
                    label="Promedio")
        ax6.set_xlabel("Tasa (%)")
        ax6.set_title("P6 · Top/Bottom comunas por participación", fontsize=10)
        ax6.legend(fontsize=8)
        pie_fig(ax6)
    except Exception:
        ax6.text(0.5, 0.5, "No disponible", ha="center", transform=ax6.transAxes)

fig.suptitle("Dashboard Descriptivo — Participación Electoral Medellín · ECV 2025",
             fontsize=14, fontweight="bold", y=1.01)

png_path = OUT_BASE / "dashboard_descriptivo.png"
pdf_path = OUT_BASE / "dashboard_descriptivo.pdf"
fig.savefig(png_path, dpi=300, bbox_inches="tight")
fig.savefig(pdf_path, bbox_inches="tight")
plt.close(fig)
COUNTER["graficos"] += 2

print(f"[BLOQUE 9] Dashboard generado       -> {png_path}")

# =============================================================================
# REPORTE FINAL
# =============================================================================

print(f"\n[BLOQUE 1] Resumen general completado")
print(f"[BLOQUE 2] {len(VARS_CONT)} gráficos univariados  -> {OUT_UNI}")
print(f"[BLOQUE 3] {len(VARS_CONT) + len(VARS_CAT)} gráficos bivariados   -> {OUT_BIV}")
print(f"[BLOQUE 4] Gráficos territoriales-> {OUT_TER}")
print(f"[BLOQUE 5] Correlaciones            -> {OUT_COR}")
print(f"[BLOQUE 6] Análisis IAIC (α={alpha_str})  -> {OUT_IDX}")
print(f"[BLOQUE 7] Análisis edad            -> {OUT_EDAD}")
print(f"[BLOQUE 8] Análisis socioeconómico  -> {OUT_SES}")
print(f"[BLOQUE 9] Dashboard generado       -> {OUT_BASE / 'dashboard_descriptivo.png'}")
print(f"[COMPLETADO] Total de archivos generados: {COUNTER['graficos']}")
