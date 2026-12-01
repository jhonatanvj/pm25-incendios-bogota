# Influencia de los incendios forestales sobre el PM2.5 en el sur de Bogotá (2022–2024)

Universidad Distrital Francisco José de Caldas — Facultad de Ingeniería
Jhonatan David Vergara Jiménez · Samuel Alberto Leal Saenz

## Estructura de la carpeta

```
datasetincendio/
├── notebook_completo_PM25_incendios.ipynb   ← NOTEBOOK PRINCIPAL (todo el proyecto, de punta a punta)
├── datos/
│   ├── crudos/                  ← datos originales (no se modifican)
│   │   ├── rmcab_csv/           15 CSV diarios RMCAB: 5 estaciones × 2022–2024 (los que lee el notebook)
│   │   ├── rmcab_xlsx/          los mismos 15 archivos en Excel, tal como se descargaron
│   │   └── incendios/           shapefile UAECOB 2009–2025 (+ .qmd de QGIS), datos.csv (tabla de atributos)
│   │                            e incendios_ventanas_7dias.pdf (listado de incendios con su ventana ±7 días)
│   └── procesados/              ← generados por el notebook principal
│       ├── dataset_maestro_espacial.csv   panel estación × día (5 480 filas) con todas las variables
│       ├── dataset_ventanas_pm7.csv       solo los días en ventanas ±7 alrededor de incendios
│       └── version_anterior/              datasets generados por los notebooks viejos (referencia)
├── resultados/
│   ├── tablas/                  CSV con los resultados de cada fase (fase1_*, fase2_*, fase3_*, tabla1/2…)
│   └── figuras/                 PNG en alta resolución para el artículo
├── articulo/                    ARTÍCULO FINAL en LaTeX (IEEE conferencia)
│   ├── main.tex / main.pdf      fuente y PDF compilado
│   ├── generar_figuras.py       regenera figuras/ a tamaño IEEE desde resultados/
│   └── figuras/
├── informes/                    PDF de las entregas (propuesta, avance, EDA, justificación series de tiempo)
└── notebooks_anteriores/        notebooks de cada etapa, en orden (traídos del Drive + modelo C)
```

## Cómo ejecutar

1. Python 3.10+ con: `pandas numpy matplotlib scipy scikit-learn xgboost statsmodels shap pyshp pyproj`
   (`pip install pyshp pyproj statsmodels xgboost shap scikit-learn scipy`).
2. Abrir `notebook_completo_PM25_incendios.ipynb` **desde esta carpeta** y ejecutar todo (≈ 15 min).
3. En Colab: subir la carpeta completa al Drive y cambiar `BASE` en la celda de configuración.

> Los notebooks de `notebooks_anteriores/` usaban rutas viejas (`salida/`, `datos/…`, Drive de Colab), así que no corren tal cual.
> Quedan como registro del proceso. Todo su contenido está integrado y corregido en el notebook principal.

## Compilar el artículo

Se usa [Tectonic](https://tectonic-typesetting.github.io) (instalado en `%LOCALAPPDATA%\Programs\tectonic\`). Desde `articulo/`:

```
python generar_figuras.py                                   # solo si cambian los resultados
%LOCALAPPDATA%\Programs\tectonic\tectonic.exe main.tex      # genera main.pdf
```

También compila en Overleaf (subir `main.tex` y `figuras/`; usa pdfLaTeX o XeLaTeX).

## Notas de los datos

- `SAN CRISTOBAL 2022.csv` contiene datos de **2023**, y `SAN CRISTOBAL 2023.csv` solo enero de **2022**. San Cristóbal no tiene PM2.5 en 2022.
- Los CSV de la carpeta `datos` del Drive son idénticos a los de `datos/crudos/rmcab_csv/` y `datos/crudos/incendios/datos.csv`.
