import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import argparse

# --- Constantes de Configuración por Defecto ---
DEFAULT_DATA_DIR = Path('data')
DEFAULT_OUTPUT_DIR = Path('output')
DEFAULT_FILENAME = 'Tabla DRX articulo.xlsx'
DEFAULT_SHEET = 'G4'
MINERAL_START_COL = 'Qz'     # Columna inicial de minerales
MINERAL_END_COL = 'Barite'   # Columna final de minerales

def load_drx_data(file_path: Path, sheet_name: str) -> pd.DataFrame:
    """
    Carga datos de DRX desde un archivo Excel.
    
    Args:
        file_path (Path): Ruta al archivo Excel.
        sheet_name (str): Nombre de la hoja a leer.
        
    Returns:
        pd.DataFrame: DataFrame con los datos cargados.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {file_path.resolve()}")
    
    try:
        return pd.read_excel(file_path, sheet_name=sheet_name)
    except ValueError as e:
        raise ValueError(f"Error al leer la hoja '{sheet_name}'. Verifica que exista en el archivo.") from e

def preprocess_data(df: pd.DataFrame, start_col: str, end_col: str):
    """
    Extrae nombres de minerales y valida existencia de columnas.
    """
    if start_col not in df.columns or end_col not in df.columns:
        raise ValueError(f"Las columnas de rango '{start_col}' - '{end_col}' no existen en el archivo.")
    
    start_idx = df.columns.get_loc(start_col)
    end_idx = df.columns.get_loc(end_col)
    
    if start_idx > end_idx:
        raise ValueError(f"La columna de inicio '{start_col}' aparece después de la final '{end_col}'.")

    minerals = df.columns[start_idx : end_idx + 1]
    return minerals

def plot_drx_stacked_bars(df: pd.DataFrame, minerals, title: str):
    """Genera un gráfico de barras horizontales apiladas."""
    # Colores académicos
    colors = ['#85ADE9', '#435BEA', '#FFD966', 'black', '#E97691', '#7FE97F', '#C5E0B4', 
              '#4679A7', '#00B050', '#64E8D3', '#F4B183', 'lime', '#7030A0', '#EFB9EF', 
              '#8983E9', 'maroon', 'grey', 'yellow', '#BA6124', 'red']
    
    # Validación: 'Sample' debe existir
    if 'Sample' not in df.columns:
        raise ValueError("El archivo debe contener una columna llamada 'Sample'.")

    plot_df = df.set_index('Sample')[minerals]
    
    # Graficar
    ax = plot_df.plot(
        kind='barh', 
        stacked=True, 
        color=colors[:len(minerals)], 
        figsize=(10, 6),
        edgecolor='white',
        linewidth=0.5
    )
    
    ax.set_xlabel('Percentage (%)', fontsize=12)
    ax.set_ylabel('Sample (Well-depth)', fontsize=12)
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.set_xlim(40, 100) # Manteniendo el límite original, pero ahora es fácil de cambiar si se necesitara
    
    # Leyenda externa
    ax.legend(
        loc='upper center', 
        bbox_to_anchor=(0.5, -0.15), 
        ncol=4, 
        fontsize='small',
        frameon=False
    )
    
    return ax.get_figure()

def save_figure(fig, filename: str, output_dir: Path):
    """Guarda la figura asegurando que el directorio exista."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    filepath = output_dir / filename
    fig.savefig(filepath, bbox_inches='tight', dpi=300)
    print(f"Exito: Figura guardada en {filepath.resolve()}")

def run_drx_pipeline(input_file=None, sheet_name=None, output_name=None):
    
    # Resolución de rutas usando Pathlib
    # Si input_file es provisto, usamos ese, si no, construimos el default
    if input_file:
        file_path = Path(input_file)
    else:
        file_path = DEFAULT_DATA_DIR / DEFAULT_FILENAME
        
    sheet = sheet_name if sheet_name else DEFAULT_SHEET
    
    if output_name:
        out_filename = output_name
    else:
        out_filename = f'{sheet}_minerales_final_v2.pdf'
        
    print(f"Iniciando Pipeline V2...")
    print(f"Archivo: {file_path}")
    print(f"Hoja:   {sheet}")
    
    try:
        # Pipeline execution
        df_drx = load_drx_data(file_path, sheet)
        minerals = preprocess_data(df_drx, MINERAL_START_COL, MINERAL_END_COL)
        fig = plot_drx_stacked_bars(df_drx, minerals, f'Mineral phases - {sheet}')
        save_figure(fig, out_filename, DEFAULT_OUTPUT_DIR)
        
    except Exception as e:
        print(f"Error CRITICO en el pipeline: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pipeline de procesamiento DRX (Versión 2 - Pathlib)")
    parser.add_argument("--input", "-i", help="Ruta al archivo Excel")
    parser.add_argument("--sheet", "-s", help="Nombre de la hoja")
    parser.add_argument("--output", "-o", help="Nombre del archivo PDF de salida")
    
    args = parser.parse_args()
    
    run_drx_pipeline(args.input, args.sheet, args.output)
