# Guía de contribución

Gracias por tu interés en contribuir a este proyecto. Por favor lee estas guías antes de abrir un *issue* o enviar un *pull request*.

## Cómo contribuir

### 1. Reportar un bug

Abre un *issue* usando la plantilla **Reporte de error** e incluye:
- El script que falla y el comando exacto
- El traceback completo
- Tu versión de Python y las librerías principales

### 2. Proponer una mejora

Abre un *issue* usando la plantilla **Solicitud de mejora** antes de implementar cualquier cambio. Esto permite discutir la propuesta antes de invertir tiempo en el código.

### 3. Enviar código

1. Haz *fork* del repositorio
2. Crea una rama descriptiva: `git checkout -b feat/analisis-por-comunas`
3. Realiza tus cambios siguiendo las convenciones del proyecto
4. Actualiza `CHANGELOG.md` bajo `[Unreleased]`
5. Abre un *pull request* con la plantilla provista

## Convenciones de código

- **Python 3.10+** con type hints donde sea posible
- Nombres de variables en `snake_case`
- Rutas de archivo usando `pathlib.Path`, nunca strings hardcoded con `\\` o `/`
- Gráficos guardados siempre con `dpi=150` y `bbox_inches='tight'`
- Seguir el estilo existente de los scripts `01_` y `02_`

## Convenciones de commits

```
tipo(alcance): descripción corta en presente

Tipos: feat, fix, docs, refactor, test, chore
Ejemplo: feat(modelos): agregar modelo M15 con efectos territoriales
```

## Política de datos

- **Nunca** incluir archivos de datos en commits (`.xlsx`, `.csv`, archivos > 1 MB)
- Los datos van en `data/raw/` y están excluidos por `.gitignore`
- Las instrucciones para obtener los datos están en el `README.md`
