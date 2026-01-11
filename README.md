# Resultados DRX en barras apiladas (datos en Beltrán et al., 2025)

Este proyecto procesa datos de difracción de rayos X (DRX) desde una tabla de Excel y genera figuras de barras horizontales apiladas interactivas y estáticas (en formato PDF) de los datos publicados en el arículo "The Miocene to Pliocene depositional environments of the Llanos Basin: from the decline of the Pebas System to the inception of the Amazon fluvial complex".

## Estructura del Proyecto

- `data/`: Contiene los archivos de Excel de entrada.
- `output/`: Contiene las figuras generadas.
- `DRX_barras_apiladas_v1.ipynb`: Notebook principal. Idea original. Funcionamiento ok.
- `DRX_V2.ipynb`: Notebook final (corrección a v1)
- `drx_pipeline.py`: Creado con antigravity (corrección a v2) y transformación a .py
- `drx_interactive.py`: Creado con antigravity. Crea figuras interactivas con Plotly.
- `pyproject.toml`: Configuración de dependencias (gestionado con `uv`).

## Instalación y Uso

Este proyecto utiliza `uv` para la gestión de dependencias.

1.  **Instalar dependencias**:
    ```bash
    uv sync
    ```

2.  **Ejecutar el Notebook**:
    Asegúrate de tener el entorno virtual activado o usa `uv run jupyter notebook`.

## Requisitos

- Python >= 3.11
- Pandas
- Matplotlib
- Openpyxl
- Numpy
- pathlib
- plotly
- jupyter


