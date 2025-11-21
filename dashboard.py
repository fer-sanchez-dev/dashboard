import dash
from dash import dcc, html, Input, Output
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import requests
from datetime import datetime

# Configuración de la aplicación
app = dash.Dash(__name__)
app.title = "Dashboard Accidentes Bucaramanga"

# Cargar datos de la API
@app.callback(
    Output('data-store', 'data'),
    Input('interval-component', 'n_intervals')
)
def load_data(n):
    try:
        print("Cargando datos de la API...")
        url = "https://www.datos.gov.co/resource/7cci-nqqb.json?$limit=50000"
        response = requests.get(url)
        data = response.json()
        df = pd.DataFrame(data)
        print(f"Datos cargados: {len(df)} registros")
        return df.to_dict('records')
    except Exception as e:
        print(f"Error cargando datos: {e}")
        return []

# Layout del dashboard
app.layout = html.Div([
    # Store para los datos
    dcc.Store(id='data-store'),
    dcc.Interval(id='interval-component', interval=1000, n_intervals=0, max_intervals=1),
    
    # Header
    html.Div([
        html.H1("Dashboard de Accidentes de Tránsito", 
                style={'textAlign': 'center', 'color': '#1f2937', 'marginBottom': '10px'}),
        html.P("Bucaramanga - Análisis de Datos", 
               style={'textAlign': 'center', 'color': '#6b7280', 'fontSize': '18px'})
    ], style={'backgroundColor': 'white', 'padding': '30px', 'borderRadius': '10px', 
              'boxShadow': '0 4px 6px rgba(0,0,0,0.1)', 'marginBottom': '20px'}),
    
    # Filtros
    html.Div([
        html.H3("Filtros", style={'color': '#374151', 'marginBottom': '15px'}),
        html.Div([
            html.Div([
                html.Label("Año:", style={'fontWeight': 'bold', 'marginBottom': '5px'}),
                dcc.Dropdown(
                    id='filter-year',
                    options=[],
                    value='Todos',
                    style={'width': '100%'}
                )
            ], style={'flex': '1', 'marginRight': '10px'}),
            
            html.Div([
                html.Label("Gravedad:", style={'fontWeight': 'bold', 'marginBottom': '5px'}),
                dcc.Dropdown(
                    id='filter-gravedad',
                    options=[],
                    value='Todos',
                    style={'width': '100%'}
                )
            ], style={'flex': '1', 'marginRight': '10px'}),
            
            html.Div([
                html.Label("Comuna:", style={'fontWeight': 'bold', 'marginBottom': '5px'}),
                dcc.Dropdown(
                    id='filter-comuna',
                    options=[],
                    value='Todas',
                    style={'width': '100%'}
                )
            ], style={'flex': '1'})
        ], style={'display': 'flex', 'gap': '15px'})
    ], style={'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '10px',
              'boxShadow': '0 4px 6px rgba(0,0,0,0.1)', 'marginBottom': '20px'}),
    
    # KPIs
    html.Div(id='kpis-container', style={'marginBottom': '20px'}),
    
    # Gráficos principales
    html.Div([
        html.Div([
            dcc.Graph(id='gravedad-chart')
        ], style={'flex': '1', 'marginRight': '10px', 'backgroundColor': 'white', 
                  'padding': '20px', 'borderRadius': '10px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'}),
        
        html.Div([
            dcc.Graph(id='horario-chart')
        ], style={'flex': '1', 'backgroundColor': 'white', 'padding': '20px', 
                  'borderRadius': '10px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'})
    ], style={'display': 'flex', 'marginBottom': '20px'}),
    
    # Tendencia por año
    html.Div([
        dcc.Graph(id='tendencia-chart')
    ], style={'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '10px',
              'boxShadow': '0 4px 6px rgba(0,0,0,0.1)', 'marginBottom': '20px'}),
    
    # Vehículos y comunas
    html.Div([
        html.Div([
            dcc.Graph(id='vehiculos-chart')
        ], style={'flex': '1', 'marginRight': '10px', 'backgroundColor': 'white',
                  'padding': '20px', 'borderRadius': '10px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'}),
        
        html.Div([
            dcc.Graph(id='comunas-chart')
        ], style={'flex': '1', 'backgroundColor': 'white', 'padding': '20px',
                  'borderRadius': '10px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'})
    ], style={'display': 'flex', 'marginBottom': '20px'}),
    
    # Footer
    html.Div([
        html.P("Fuente: Datos Abiertos Colombia - datos.gov.co", 
               style={'textAlign': 'center', 'color': '#6b7280', 'marginBottom': '5px'}),
        html.P("Dashboard interactivo de accidentes de tránsito en Bucaramanga",
               style={'textAlign': 'center', 'color': '#6b7280'})
    ], style={'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '10px',
              'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'})
    
], style={'backgroundColor': '#f3f4f6', 'padding': '20px', 'fontFamily': 'Arial, sans-serif'})

# Callbacks para actualizar filtros
@app.callback(
    [Output('filter-year', 'options'),
     Output('filter-gravedad', 'options'),
     Output('filter-comuna', 'options')],
    Input('data-store', 'data')
)
def update_filters(data):
    if not data:
        return [], [], []
    
    df = pd.DataFrame(data)
    
    years = [{'label': 'Todos', 'value': 'Todos'}] + \
            [{'label': str(year), 'value': str(year)} for year in sorted(df['a_o'].unique()) if pd.notna(year)]
    
    gravedades = [{'label': 'Todos', 'value': 'Todos'}] + \
                 [{'label': g, 'value': g} for g in df['gravedad'].unique() if pd.notna(g)]
    
    comunas = [{'label': 'Todas', 'value': 'Todas'}] + \
              [{'label': c, 'value': c} for c in sorted(df['nombrecomuna'].unique()) if pd.notna(c)][:30]
    
    return years, gravedades, comunas

# Callback para actualizar todos los gráficos
@app.callback(
    [Output('kpis-container', 'children'),
     Output('gravedad-chart', 'figure'),
     Output('horario-chart', 'figure'),
     Output('tendencia-chart', 'figure'),
     Output('vehiculos-chart', 'figure'),
     Output('comunas-chart', 'figure')],
    [Input('data-store', 'data'),
     Input('filter-year', 'value'),
     Input('filter-gravedad', 'value'),
     Input('filter-comuna', 'value')]
)
def update_dashboard(data, year_filter, gravedad_filter, comuna_filter):
    if not data:
        empty_fig = go.Figure()
        empty_fig.update_layout(title="Cargando datos...")
        return html.Div("Cargando..."), empty_fig, empty_fig, empty_fig, empty_fig, empty_fig
    
    df = pd.DataFrame(data)
    
    # Aplicar filtros
    filtered_df = df.copy()
    if year_filter != 'Todos':
        filtered_df = filtered_df[filtered_df['a_o'] == year_filter]
    if gravedad_filter != 'Todos':
        filtered_df = filtered_df[filtered_df['gravedad'] == gravedad_filter]
    if comuna_filter != 'Todas':
        filtered_df = filtered_df[filtered_df['nombrecomuna'] == comuna_filter]
    
    # KPIs
    total_accidentes = len(filtered_df)
    con_heridos = len(filtered_df[filtered_df['gravedad'] == 'Con heridos'])
    con_muertos = len(filtered_df[filtered_df['gravedad'] == 'Con muertos'])
    solo_danos = len(filtered_df[filtered_df['gravedad'] == 'Solo daños'])
    
    kpis = html.Div([
        html.Div([
            html.Div([
                html.H2(f"{total_accidentes:,}", style={'color': 'white', 'fontSize': '36px', 'margin': '0'}),
                html.P("Total Accidentes", style={'color': 'rgba(255,255,255,0.9)', 'margin': '5px 0 0 0'})
            ], style={'background': 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
                      'padding': '25px', 'borderRadius': '10px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)',
                      'flex': '1', 'marginRight': '10px'})
        ], style={'flex': '1'}),
        
        html.Div([
            html.Div([
                html.H2(f"{con_heridos:,}", style={'color': 'white', 'fontSize': '36px', 'margin': '0'}),
                html.P("Con Heridos", style={'color': 'rgba(255,255,255,0.9)', 'margin': '5px 0 0 0'})
            ], style={'background': 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)',
                      'padding': '25px', 'borderRadius': '10px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)',
                      'flex': '1', 'marginRight': '10px'})
        ], style={'flex': '1'}),
        
        html.Div([
            html.Div([
                html.H2(f"{con_muertos:,}", style={'color': 'white', 'fontSize': '36px', 'margin': '0'}),
                html.P("Con Muertos", style={'color': 'rgba(255,255,255,0.9)', 'margin': '5px 0 0 0'})
            ], style={'background': 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)',
                      'padding': '25px', 'borderRadius': '10px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)',
                      'flex': '1', 'marginRight': '10px'})
        ], style={'flex': '1'}),
        
        html.Div([
            html.Div([
                html.H2(f"{solo_danos:,}", style={'color': 'white', 'fontSize': '36px', 'margin': '0'}),
                html.P("Solo Daños", style={'color': 'rgba(255,255,255,0.9)', 'margin': '5px 0 0 0'})
            ], style={'background': 'linear-gradient(135deg, #6b7280 0%, #4b5563 100%)',
                      'padding': '25px', 'borderRadius': '10px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)',
                      'flex': '1'})
        ], style={'flex': '1'})
    ], style={'display': 'flex', 'gap': '15px'})
    
    # Gráfico de gravedad
    gravedad_counts = filtered_df['gravedad'].value_counts()
    fig_gravedad = px.pie(
        values=gravedad_counts.values,
        names=gravedad_counts.index,
        title="Distribución por Gravedad",
        color_discrete_map={'Con heridos': '#f59e0b', 'Con muertos': '#ef4444', 'Solo daños': '#3b82f6'}
    )
    fig_gravedad.update_traces(textposition='inside', textinfo='percent+label')
    
    # Gráfico horario
    horario_counts = filtered_df['diurnio_nocturno'].value_counts()
    fig_horario = px.pie(
        values=horario_counts.values,
        names=horario_counts.index,
        title="Accidentes Diurnos vs Nocturnos",
        color_discrete_map={'Diurno': '#fbbf24', 'Nocturno': '#1e3a8a'}
    )
    fig_horario.update_traces(textposition='inside', textinfo='percent+label')
    
    # Tendencia por año
    year_counts = df.groupby('a_o').size().reset_index(name='total')
    year_counts = year_counts.sort_values('a_o')
    fig_tendencia = px.line(
        year_counts,
        x='a_o',
        y='total',
        title="Tendencia de Accidentes por Año",
        labels={'a_o': 'Año', 'total': 'Total Accidentes'}
    )
    fig_tendencia.update_traces(line_color='#3b82f6', line_width=3)
    
    # Vehículos involucrados
    vehiculos_data = {
        'Moto': filtered_df['moto'].astype(float).sum(),
        'Automóvil': filtered_df['automovil'].astype(float).sum(),
        'Camioneta': filtered_df['camioneta'].astype(float).sum(),
        'Bus': filtered_df['bus'].astype(float).sum(),
        'Camión': filtered_df['camion'].astype(float).sum(),
        'Bicicleta': filtered_df['bicicleta'].astype(float).sum()
    }
    vehiculos_df = pd.DataFrame(list(vehiculos_data.items()), columns=['Tipo', 'Cantidad'])
    vehiculos_df = vehiculos_df[vehiculos_df['Cantidad'] > 0].sort_values('Cantidad', ascending=False)
    
    fig_vehiculos = px.bar(
        vehiculos_df,
        x='Tipo',
        y='Cantidad',
        title="Vehículos Más Involucrados",
        color='Cantidad',
        color_continuous_scale='Purples'
    )
    
    # Top 10 comunas
    top_comunas = filtered_df['nombrecomuna'].value_counts().head(10).reset_index()
    top_comunas.columns = ['Comuna', 'Cantidad']
    
    fig_comunas = px.bar(
        top_comunas,
        x='Cantidad',
        y='Comuna',
        title="Top 10 Comunas con Más Accidentes",
        orientation='h',
        color='Cantidad',
        color_continuous_scale='Reds'
    )
    fig_comunas.update_layout(yaxis={'categoryorder': 'total ascending'})
    
    return kpis, fig_gravedad, fig_horario, fig_tendencia, fig_vehiculos, fig_comunas

# Ejecutar la aplicación
if __name__ == '__main__':
    print("Iniciando Dashboard de Accidentes de Tránsito...")
    print("Abre tu navegador en: http://127.0.0.1:8050/")
    app.run(debug=True, host='127.0.0.1', port=8050)