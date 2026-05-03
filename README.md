# Participación Electoral en Medellín — ECV 2025

[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Universidad EAFIT](https://img.shields.io/badge/Universidad-EAFIT-darkblue.svg)](https://www.eafit.edu.co)
[![Datos: ECV 2025](https://img.shields.io/badge/Datos-ECV%202025-green.svg)](https://www.medellin.gov.co)

Análisis econométrico de los determinantes de la **participación electoral** en Medellín a partir de los microdatos de la Encuesta de Calidad de Vida (ECV) 2025. El proyecto estima 14 modelos Logit/Probit con pesos muestrales (*survey-weighted*) y genera un conjunto completo de estadísticas descriptivas y visualizaciones de nivel académico.

---

## Tabla de contenidos

1. [Descripción del proyecto](#descripción-del-proyecto)
2. [Estructura del repositorio](#estructura-del-repositorio)
3. [Requisitos e instalación](#requisitos-e-instalación)
4. [Uso](#uso)
5. [Datos](#datos)
6. [Metodología](#metodología)
7. [Resultados](#resultados)
8. [Contribuciones](#contribuciones)
9. [Licencia](#licencia)

---

## Descripción del proyecto

Este repositorio contiene el código, la documentación y los outputs del análisis de participación electoral en Medellín. El flujo de trabajo comprende tres etapas secuenciales:

| Etapa | Script | Descripción |
|-------|--------|-------------|
| 1 | `data_cleaning_logit.py` | Limpia y transforma variables del cuestionario ECV para modelado econométrico |
| 2 | `01_estadisticas_descriptivas.py` | Genera +70 gráficos (univariados, bivariados, correlaciones, análisis territorial) |
| 3 | `02_estimacion_modelos.py` | Estima 14 especificaciones Logit/Probit y exporta coeficientes y AME |

### Variable de interés

- **Dependiente**: `N.6_bin` — Votó en las últimas elecciones (1 = Sí, 0 = No)
- **Muestra**: Residentes de Medellín mayores de 18 años, ECV 2025

---

## Estructura del repositorio

```
Encuesta_Calidad_Vida_Medellin/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   └── feature_request.md
│   └── pull_request_template.md
│
├── data/
│   ├── raw/                          # Microdatos originales ECV 2025 (no versionados)
│   │   ├── ECV_2025.xlsx             # Microdatos (25 MB — Git LFS / no incluido)
│   │   ├── Diccionario-de-Datos-2025.xlsx
│   │   ├── Ficha-Tecnica-ECV2025.xlsx
│   │   └── Instructivo-filtros-bases-de-datos-ECV-2025.xlsx
│   └── processed/                    # Datos procesados intermedios (no versionados)
│
├── docs/
│   ├── Arquitectura_Modelos.pdf      # Especificación completa de los 14 modelos
│   └── prompt.md                     # Documentación metodológica del proyecto
│
├── outputs/
│   ├── ECV_2025_Clean_Logit.csv      # Dataset limpio para modelos (18 MB — Git LFS)
│   ├── resultados_participacion_electoral_MDE.xlsx
│   ├── logs/                         # Logs de convergencia y reportes VIF
│   └── Estadisticas/
│       ├── dashboard_descriptivo.pdf
│       ├── dashboard_descriptivo.png
│       ├── univariados/              # 24 gráficos univariados
│       ├── bivariados/               # 30 gráficos bivariados
│       ├── correlaciones/            # Correlaciones Spearman y punto-biserial
│       ├── edad/                     # Análisis de participación por tramo etario
│       ├── indices/                  # Índice IAIC
│       ├── socioeconomico/           # Análisis por estrato y educación
│       └── territorial/              # Análisis por comunas
│
├── scripts/
│   ├── 01_estadisticas_descriptivas.py
│   ├── 02_estimacion_modelos.py
│   ├── data_cleaning_logit.py
│   └── utils/
│       └── check_data.py
│
├── .gitattributes
├── .gitignore
├── CHANGELOG.md
├── LICENSE
├── README.md
└── requirements.txt
```

---

## Requisitos e instalación

### Prerrequisitos

- Python **3.10** o superior
- `pip` o `conda`
- *(Opcional)* [Git LFS](https://git-lfs.com/) para versionar los archivos de datos grandes

### Instalación

```bash
# 1. Clonar el repositorio
git clone https://github.com/<usuario>/Encuesta_Calidad_Vida_Medellin.git
cd Encuesta_Calidad_Vida_Medellin

# 2. Crear y activar entorno virtual
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
# source .venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt
```

### Git LFS (opcional, para archivos de datos)

```bash
git lfs install
git lfs pull
```

> **Nota sobre los datos**: Los microdatos (`ECV_2025.xlsx`) y el dataset procesado (`ECV_2025_Clean_Logit.csv`) no están incluidos en el repositorio por razones de tamaño. Coloque los archivos originales en `data/raw/` antes de ejecutar los scripts.

---

## Uso

Ejecutar los scripts en el siguiente orden desde la raíz del repositorio:

```bash
# Paso 1 — Limpieza de datos
python scripts/data_cleaning_logit.py

# Paso 2 — Estadísticas descriptivas y visualizaciones
python scripts/01_estadisticas_descriptivas.py

# Paso 3 — Estimación de modelos econométricos
python scripts/02_estimacion_modelos.py
```

Los resultados se guardan automáticamente en `outputs/`.

---

## Datos

| Archivo | Descripción | Fuente |
|---------|-------------|--------|
| `ECV_2025.xlsx` | Microdatos ECV Medellín 2025 (~25 MB) | Municipio de Medellín / DANE |
| `Diccionario-de-Datos-2025.xlsx` | Diccionario de variables y niveles de medición | Municipio de Medellín |
| `Ficha-Tecnica-ECV2025.xlsx` | Ficha técnica y diseño muestral de la encuesta | Municipio de Medellín |
| `Instructivo-filtros-bases-de-datos-ECV-2025.xlsx` | Guía de filtros para la base de datos | Municipio de Medellín |

Los archivos de datos **no están incluidos** en el repositorio. Para obtenerlos, consulte el portal de datos abiertos del [Municipio de Medellín](https://www.medellin.gov.co).

---

## Metodología

La especificación completa de los modelos está documentada en [`docs/Arquitectura_Modelos.pdf`](docs/Arquitectura_Modelos.pdf).

### Resumen

- **14 modelos** Logit y Probit con pesos muestrales (*survey-weighted*)
- **Variable dependiente**: `N.6_bin` (participación electoral binaria)
- **Grupos de variables**:
  - Sociodemográficas (edad, género, estado civil, etnia, estrato)
  - Capital humano (educación, ingreso)
  - Seguridad ciudadana
  - Participación cívica y organizacional
  - Satisfacción con servicios públicos
  - Interacciones y efectos no lineales
- **Efectos marginales**: AME (*Average Marginal Effects*) para interpretación sustantiva
- **Índice**: IAIC (Índice de Actitudes e Interés Cívico) construido como media de *z-scores*

---

## Resultados

| Archivo | Contenido |
|---------|-----------|
| `outputs/resultados_participacion_electoral_MDE.xlsx` | Tabla de coeficientes y AME de los 14 modelos |
| `outputs/Estadisticas/dashboard_descriptivo.pdf` | Dashboard descriptivo completo |
| `outputs/Estadisticas/univariados/` | 24 gráficos de distribución univariada |
| `outputs/Estadisticas/bivariados/` | 30 gráficos bivariados (variable × participación) |
| `outputs/Estadisticas/territorial/` | Mapas de participación por comunas |

---

## Contribuciones

Las contribuciones son bienvenidas. Por favor, consulte [CONTRIBUTING.md](.github/CONTRIBUTING.md) y abra un *issue* antes de enviar un *pull request*.

---

## Licencia

Este proyecto está bajo la licencia **MIT**. Ver [`LICENSE`](LICENSE) para más detalles.

---

*Universidad EAFIT · Proyecto Político · Medellín, Colombia · 2025*
