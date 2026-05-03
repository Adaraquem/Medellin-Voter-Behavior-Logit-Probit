# Changelog

Todos los cambios notables a este proyecto están documentados en este archivo.

El formato sigue [Keep a Changelog](https://keepachangelog.com/es/1.0.0/),
y el proyecto adhiere a [Versionado Semántico](https://semver.org/lang/es/).

---

## [Unreleased]

### En progreso
- Integración de análisis espacial por comunas
- Modelos con efectos fijos territoriales

---

## [1.0.0] — 2025-05-03

### Agregado
- Script `data_cleaning_logit.py`: limpieza y transformación de variables ECV 2025
- Script `01_estadisticas_descriptivas.py`: generación de +70 visualizaciones académicas
  - Análisis univariado (24 variables)
  - Análisis bivariado variable × participación (30 gráficos)
  - Correlaciones Spearman y punto-biserial
  - Análisis por tramo etario (LOWESS + polinómico)
  - Índice IAIC (coordenadas paralelas y distribución)
  - Análisis socioeconómico por estrato y educación
  - Análisis territorial por comunas (5 gráficos)
- Script `02_estimacion_modelos.py`: 14 modelos Logit/Probit survey-weighted
  - Exporta coeficientes y efectos marginales promedio (AME)
  - Tabla de resultados en formato de publicación académica
- Dataset limpio `outputs/ECV_2025_Clean_Logit.csv`
- Resultados `outputs/resultados_participacion_electoral_MDE.xlsx`
- Documentación en `docs/Arquitectura_Modelos.pdf`
- Estructura profesional del repositorio con `.gitignore`, `README.md`, `LICENSE`

---

[Unreleased]: https://github.com/<usuario>/Encuesta_Calidad_Vida_Medellin/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/<usuario>/Encuesta_Calidad_Vida_Medellin/releases/tag/v1.0.0
