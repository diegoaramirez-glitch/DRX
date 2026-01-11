import pandas as pd
import plotly.graph_objects as go
from pathlib import Path
import argparse

# --- Constantes de Configuración ---
DEFAULT_DATA_DIR = Path('data')
DEFAULT_OUTPUT_DIR = Path('output')
DEFAULT_FILENAME = 'Tabla DRX articulo.xlsx'
DEFAULT_SHEET = 'G5'
MINERAL_START_COL = 'Qz'     
MINERAL_END_COL = 'Barite'   

# Colores académicos fijos
COLORS = [
    '#85ADE9', '#435BEA', '#FFD966', 'black', '#E97691', '#7FE97F', '#C5E0B4', 
    '#4679A7', '#00B050', '#64E8D3', '#F4B183', 'lime', '#7030A0', '#EFB9EF', 
    '#8983E9', 'maroon', 'grey', 'yellow', '#BA6124', 'red'
]

def load_drx_data(file_path: Path, sheet_name: str) -> pd.DataFrame:
    """Carga datos de DRX desde un archivo Excel."""
    if not file_path.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {file_path.resolve()}")
    try:
        return pd.read_excel(file_path, sheet_name=sheet_name)
    except ValueError as e:
        raise ValueError(f"Error al leer la hoja '{sheet_name}'. Verifica que exista en el archivo.") from e

def preprocess_data(df: pd.DataFrame, start_col: str, end_col: str):
    """Extrae nombres de minerales y valida existencia de columnas."""
    if start_col not in df.columns or end_col not in df.columns:
        raise ValueError(f"Las columnas de rango '{start_col}' - '{end_col}' no existen en el archivo.")
    
    start_idx = df.columns.get_loc(start_col)
    end_idx = df.columns.get_loc(end_col)
    
    if start_idx > end_idx:
        raise ValueError(f"La columna de inicio '{start_col}' aparece después de la final '{end_col}'.")

    minerals = df.columns[start_idx : end_idx + 1]
    return minerals

def build_interactive_figure(df: pd.DataFrame, minerals, title: str):
    """
    Genera una figura interactiva con Plotly Graph Objects.
    Usa 'graph_objects' para control total del hovertemplate y colores.
    """
    
    if 'Sample' not in df.columns:
        raise ValueError("El archivo debe contener una columna llamada 'Sample'.")

    fig = go.Figure()
    
    # Iterar sobre cada mineral para añadirlo como una traza separada (Stacked Bar)
    for i, mineral in enumerate(minerals):
        # Asignar color cíclicamente o hasta fin de lista
        color = COLORS[i % len(COLORS)]
        
        # Datos para este mineral
        values = df[mineral]
        samples = df['Sample']
        
        # Custom Hover Template
        # %{x:.2f} es el porcentaje.
        # <extra></extra> elimina la etiqueta secundaria del trace que suele aparecer al lado.
        # Insertamos el span de color manualmente como pidió el usuario.
        hover_bg = f"<span style='color:{color}; font-size:16px;'>■</span>"
        custom_hover = f"{hover_bg} <b>{mineral}:</b> %{{x:.2f}} %<extra></extra>"
        
        fig.add_trace(go.Bar(
            name=mineral,
            y=samples,
            x=values,
            orientation='h',
            marker=dict(
                color=color,
                line=dict(width=0.5, color='white') # Borde blanco fino como en matplotlib
            ),
            hovertemplate=custom_hover
        ))

    # Configuración del Layout
    fig.update_layout(
        width=1500, 
        height=700,
        title=dict(
            text=f"<b>{title}</b>", 
            font=dict(size=24, family="Arial", color='black'),
            x=0.5,
            xanchor='center'
        ),
        barmode='stack',
        template='simple_white',
        
        # Ejes
        xaxis=dict(
            title='Percentage (%)', 
            range=[0, 100], 
            showgrid=True,
            gridcolor='lightgrey'
        ),
        yaxis=dict(
            title='Sample (Well-depth)',
            autorange="reversed" 
        ),
        
        # Hover
        hovermode="y unified",
        
        # Leyenda (ajustada para dar más espacio)
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.25,      # Bajamos un poco más la leyenda
            xanchor="center",
            x=0.5,
            traceorder="normal",
            font=dict(size=14) # Aumentamos fuente
        ),
        
        # Márgenes (ajustados para el tamaño fijo)
        margin=dict(l=50, r=50, t=80, b=100),
        
        # Estilo del tooltip general
        hoverlabel=dict(
            bgcolor="white",
            font_size=13,
            font_family="Arial"
        )
    )

    return fig

def save_html(fig, filename: str, output_dir: Path):
    """Guarda la figura como HTML interactivo."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    filepath = output_dir / filename
    
    # config={'displayModeBar': True} habilita herramientas de zoom/pan
    fig.write_html(filepath, config={'displayModeBar': True, 'scrollZoom': True})
    print(f"Exito: Figura exportada a {filepath.resolve()}")

def run_drx_pipeline(input_file=None, sheet_name=None, output_name=None):
    
    # Configuración de rutas
    if input_file:
        file_path = Path(input_file)
    else:
        file_path = DEFAULT_DATA_DIR / DEFAULT_FILENAME
        
    sheet = sheet_name if sheet_name else DEFAULT_SHEET
    
    if output_name:
        out_filename = output_name
    else:
        out_filename = f'{sheet}_minerales_interactivo.html'
        
    print(f"Iniciando Pipeline Interactivo (Plotly Graph Objects)...")
    print(f"Archivo: {file_path}")
    print(f"Hoja:   {sheet}")
    
    try:
        # 1. Cargar
        df_drx = load_drx_data(file_path, sheet)
        
        # 2. Pre-procesar
        minerals = preprocess_data(df_drx, MINERAL_START_COL, MINERAL_END_COL)
        
        # 3. Construir Figura Refinada
        fig = build_interactive_figure(df_drx, minerals, f'Mineral phases - {sheet}')
        
        # 4. Exportar
        save_html(fig, out_filename, DEFAULT_OUTPUT_DIR)
        
    except Exception as e:
        print(f"Error CRITICO en el pipeline: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pipeline Interactivo DRX (Plotly Custom Hover)")
    parser.add_argument("--input", "-i", help="Ruta al archivo Excel")
    parser.add_argument("--sheet", "-s", help="Nombre de la hoja (ej. G4, G5)")
    parser.add_argument("--output", "-o", help="Nombre del archivo HTML de salida")
    
    args = parser.parse_args()
    
    run_drx_pipeline(args.input, args.sheet, args.output)
