

import pandas as pd
import plotly.express as px
import dash
from dash import dcc
from dash import html
from dash.dependencies import Input, Output

# ----------------------------------------------------
# 1. ПОДГОТОВКА ДАННЫХ (Pandas)
# ----------------------------------------------------

file_path = 'sales_data.csv'
try:
    df = pd.read_csv(file_path)
    # Предобработка: очистка и преобразование типов
    df['Дата'] = pd.to_datetime(df['Дата'])
    mean_sales = df['Сумма_Продажи'].mean()
    df['Сумма_Продажи'].fillna(mean_sales, inplace=True)
    
except FileNotFoundError:
    print(f"⚠️ Ошибка: Файл '{file_path}' не найден. Убедитесь, что он создан.")
    exit()

# Получаем уникальные категории и диапазон дат для виджетов
available_categories = ['Все Категории'] + sorted(df['Категория'].unique().tolist())
min_date = df['Дата'].min()
max_date = df['Дата'].max()

# ----------------------------------------------------
# 2. ИНИЦИАЛИЗАЦИЯ И МАКЕТ (LAYOUT) DASH
# ----------------------------------------------------

app = dash.Dash(__name__)

app.layout = html.Div([
    
    html.H1("📈 Расширенный Анализ Продаж (Dash)", style={'textAlign': 'center', 'color': '#2C3E50'}),
    
    # ------------------
    # Блок Виджетов
    # ------------------
    html.Div([
        
        # 1. Выпадающий список Категорий
        html.Div([
            html.Label("Выберите Категорию:", style={'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='category-selector',
                options=[{'label': i, 'value': i} for i in available_categories],
                value='Все Категории', # Значение по умолчанию
                clearable=False
            ),
        ], style={'width': '48%', 'display': 'inline-block', 'margin-right': '4%'}),
        
        # 2. Выбор Диапазона Дат
        html.Div([
            html.Label("Выберите Диапазон Дат:", style={'fontWeight': 'bold'}),
            dcc.DatePickerRange(
                id='date-range-selector',
                min_date_allowed=min_date,
                max_date_allowed=max_date,
                start_date=min_date,
                end_date=max_date,
                display_format='YYYY-MM-DD'
            ),
        ], style={'width': '48%', 'display': 'inline-block'}),
        
    ], style={'padding': '20px', 'backgroundColor': '#ECF0F1', 'borderRadius': '5px', 'margin': '10px 0'}),
    
    html.Hr(),
    
    # ------------------
    # Блок Графиков
    # ------------------
    html.Div([
        # 1. Линейный график (занимает 70% ширины)
        html.Div([
            dcc.Graph(id='sales-trend-graph')
        ], style={'width': '70%', 'display': 'inline-block', 'padding': '10px'}),
        
        # 2. Круговая диаграмма (занимает 30% ширины)
        html.Div([
            dcc.Graph(id='category-pie-chart')
        ], style={'width': '30%', 'display': 'inline-block', 'padding': '10px'}),
        
    ], style={'display': 'flex'}), # Используем flexbox для расположения графиков в ряд
    
])

# ----------------------------------------------------
# 3. ОБРАТНЫЕ ВЫЗОВЫ (CALLBACKS)
# ----------------------------------------------------

# CALLBACK для обновления ОБОИХ графиков
@app.callback(
    [Output('sales-trend-graph', 'figure'),
     Output('category-pie-chart', 'figure')],
    [Input('category-selector', 'value'),
     Input('date-range-selector', 'start_date'),
     Input('date-range-selector', 'end_date')]
)
def update_charts(selected_category, start_date, end_date):
    
    # --- 1. ФИЛЬТРАЦИЯ ДАННЫХ (по Категории и Дате) ---
    
    # Фильтрация по дате
    dff = df[
        (df['Дата'] >= start_date) & 
        (df['Дата'] <= end_date)
    ]
    
    # Фильтрация по категории
    if selected_category != 'Все Категории':
        dff_trend = dff[dff['Категория'] == selected_category]
    else:
        dff_trend = dff # Если выбраны "Все Категории", берем все данные

    
    # --- 2. ГРАФИК ТРЕНДА (Линейный) ---
    
    # Агрегация по дням для линейного графика
    daily_sales = dff_trend.groupby('Дата')['Сумма_Продажи'].sum().reset_index()
    
    fig_trend = px.line(
        daily_sales, 
        x='Дата', 
        y='Сумма_Продажи',
        title=f'Ежедневный Тренд Продаж: {selected_category}',
        template='plotly_white'
    )
    fig_trend.update_xaxes(rangeslider_visible=True)
    
    
    # --- 3. КРУГОВАЯ ДИАГРАММА ---
    
    # Группировка данных для круговой диаграммы (ВСЕГДА по всем категориям в выбранном диапазоне)
    pie_data = dff.groupby('Категория')['Сумма_Продажи'].sum().reset_index()
    
    fig_pie = px.pie(
        pie_data,
        names='Категория',
        values='Сумма_Продажи',
        title='Доля продаж по Категориям'
    )
    fig_pie.update_traces(textposition='inside', textinfo='percent+label') # Настройки отображения текста
    
    
    return fig_trend, fig_pie

# ----------------------------------------------------
# 4. ЗАПУСК ПРИЛОЖЕНИЯ
# ----------------------------------------------------

# ----------------------------------------------------
# 4. ЗАПУСК ПРИЛОЖЕНИЯ (ИСПРАВЛЕНО)
# ----------------------------------------------------

if __name__ == '__main__':
    print("🚀 Запуск Dash приложения (Расширенная версия)...")
    print("Откройте в браузере: http://127.0.0.1:8050/")
    # Используем новый метод запуска
    app.run(debug=True)