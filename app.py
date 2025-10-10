import dash
from dash import dcc, html, Input, Output, callback
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import pandas as pd
import numpy as np

# Initialize the Dash app
app = dash.Dash(__name__, suppress_callback_exceptions=True)
server = app.server

# Global Plotly theme
pio.templates.default = 'plotly_white'

# Load real dataset from CSV
def load_data():
    df = pd.read_csv('rwanda_master_dataset.csv')

    # Standardize column names expected by the app
    rename_map = {
        'Poverty headcount (%)': 'Poverty_Rate %',
        'Access to Clean Water (%)': 'Access_Clean_Water_pct',
        'Access to Sanitation (%)': 'Access_Sanitation_pct',
        'Distance_HealthFacility_km': 'Distance_HealthFacility_km',
    }
    # Only rename if present to avoid KeyErrors
    present = {k: v for k, v in rename_map.items() if k in df.columns}
    if present:
        df = df.rename(columns=present)

    # Ensure required columns exist
    required = [
        'Year','Province','District','Stunting %','Wasting %','Underweight %','Overweight %',
        'Anemia %','Vitamin A %','Immunization %','Access_Clean_Water_pct','Access_Sanitation_pct',
        'Poverty_Rate %','Food_Insecurity_pct','Dietary_Diversity_Score'
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing expected columns in rwanda_master_dataset.csv: {missing}")

    # Type cleaning
    df['Year'] = pd.to_numeric(df['Year'], errors='coerce').astype('Int64')
    numeric_cols = [c for c in required if c not in ['Year','Province','District']]
    for c in numeric_cols:
        df[c] = pd.to_numeric(df[c], errors='coerce')

    # Drop rows with missing core identifiers
    df = df.dropna(subset=['Year','Province','District']).copy()
    return df

df = load_data()

# Color schemes
colors = {
    'background': '#F5F5F5',  # Neutral Gray
    'card': '#FFFFFF',
    'primary_green': "#1B3454",  # Health, agriculture
    'primary_blue': '#1B3454',   # Economy, policy (updated)
    'neutral_gray': '#9E9E9E',
    'highlight_orange': '#FF5722',
    'highlight_red': '#c0392b',
    'text': '#1f2937'
}

# App layout
app.layout = html.Div([
    # Header
    html.Div([
        html.H1('NutriMap Rwanda', style={
            'textAlign': 'center',
            'color': 'white',
            'padding': '20px',
            'margin': '0',
        'background': f"linear-gradient(135deg, {colors['primary_green']} 0%, {colors['primary_blue']} 100%)"
        }),
        html.P('Fighting Hidden Hunger Through Data-Driven Insights', style={
            'textAlign': 'center',
            'color': 'white',
            'padding': '0 20px 20px 20px',
            'margin': '0',
            'background': f"linear-gradient(135deg, {colors['primary_green']} 0%, {colors['primary_blue']} 100%)"
        })
    ]),
    
    # Filter Section
    html.Div([
        html.Div([
            html.Label('Select Year:', style={'fontWeight': 'bold', 'marginBottom': '5px'}),
            dcc.Dropdown(
                id='year-filter',
                options=[{'label': str(int(year)), 'value': int(year)} for year in sorted(df['Year'].dropna().unique())],
                value=int(df['Year'].dropna().max()),
                clearable=False,
                style={'width': '100%'}
            )
        ], style={'width': '30%', 'display': 'inline-block', 'padding': '10px'}),
        
        html.Div([
            html.Label('Select Province:', style={'fontWeight': 'bold', 'marginBottom': '5px'}),
            dcc.Dropdown(
                id='province-filter',
                options=[{'label': 'All Provinces', 'value': 'All'}] + 
                        [{'label': prov, 'value': prov} for prov in sorted(df['Province'].unique())],
                value='All',
                clearable=False,
                style={'width': '100%'}
            )
        ], style={'width': '30%', 'display': 'inline-block', 'padding': '10px'}),
        
        html.Div([
            html.Label('Select District:', style={'fontWeight': 'bold', 'marginBottom': '5px'}),
            dcc.Dropdown(
                id='district-filter',
                options=[{'label': 'All Districts', 'value': 'All'}],
                value='All',
                clearable=False,
                style={'width': '100%'}
            )
        ], style={'width': '30%', 'display': 'inline-block', 'padding': '10px'}),
    ], style={
        'backgroundColor': colors['card'],
        'padding': '20px',
        'margin': '20px',
        'borderRadius': '10px',
        'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'
    }),
    
    # Tabs
    dcc.Tabs(id='tabs', value='child-health', children=[
        dcc.Tab(label=' Child Nutrition & Health', value='child-health'),
        dcc.Tab(label=' Maternal Health', value='maternal-health'),
        dcc.Tab(label=' Immunization & Disease', value='immunization'),
        dcc.Tab(label=' Socioeconomic Factors', value='socioeconomic'),
        dcc.Tab(label=' Performance & Rankings', value='performance'),
        dcc.Tab(label=' Policy Recommendations', value='recommendations'),
    ], style={'margin': '20px'}),
    
    # Content
    html.Div(id='tab-content', style={'padding': '20px'})
], style={'backgroundColor': colors['bacapp.layoutkground'], 'minHeight': '100vh'})

# Callback to update district dropdown based on province
@callback(
    Output('district-filter', 'options'),
    Output('district-filter', 'value'),
    Input('province-filter', 'value')
)
def update_districts(selected_province):
    if selected_province == 'All':
        return [{'label': 'All Districts', 'value': 'All'}], 'All'
    
    districts = df[df['Province'] == selected_province]['District'].unique()
    options = [{'label': 'All Districts', 'value': 'All'}] + \
              [{'label': dist, 'value': dist} for dist in sorted(districts)]
    return options, 'All'

# Main callback to render tab content
@callback(
    Output('tab-content', 'children'),
    Input('tabs', 'value'),
    Input('year-filter', 'value'),
    Input('province-filter', 'value'),
    Input('district-filter', 'value')
)
def render_content(tab, selected_year, selected_province, selected_district):
    # Filter data
    filtered_df = df[df['Year'] == selected_year].copy()
    if selected_province != 'All':
        filtered_df = filtered_df[filtered_df['Province'] == selected_province]
    if selected_district != 'All':
        filtered_df = filtered_df[filtered_df['District'] == selected_district]
    
    # Calculate national stats for the selected year
    year_df = df[df['Year'] == selected_year]
    
    if tab == 'child-health':
        return render_child_health(filtered_df, year_df, selected_year)
    elif tab == 'maternal-health':
        return render_maternal_health(filtered_df, year_df, selected_year)
    elif tab == 'immunization':
        return render_immunization(filtered_df, year_df, selected_year)
    elif tab == 'socioeconomic':
        return render_socioeconomic(filtered_df, year_df, selected_year)
    elif tab == 'performance':
        return render_performance(filtered_df, selected_year)
    elif tab == 'recommendations':
        return render_recommendations(filtered_df, selected_year)

def create_kpi_card(title, value, subtitle, color='primary'):
    color_map = {
        'primary': colors['primary_blue'],
        'success': colors['primary_green'],
        'warning': colors['highlight_orange'],
        'danger': colors['highlight_red'],
        'primary_green': colors['primary_green'],
        'primary_blue': colors['primary_blue'],
        'highlight_orange': colors['highlight_orange'],
        'highlight_red': colors['highlight_red']
    }
    resolved = color_map.get(color, colors['primary_blue'])
    return html.Div([
        html.H4(title, style={'margin': '0', 'color': colors['text'], 'fontSize': '14px'}),
        html.H2(f"{value:.1f}%", style={'margin': '10px 0', 'color': resolved, 'fontSize': '32px', 'fontWeight': 'bold'}),
        html.P(subtitle, style={'margin': '0', 'color': '#6b7280', 'fontSize': '12px'})
    ], style={
        'backgroundColor': colors['card'],
        'padding': '20px',
        'borderRadius': '10px',
        'boxShadow': '0 2px 4px rgba(0,0,0,0.1)',
        'borderLeft': f'4px solid {resolved}',
        'minHeight': '120px'
    })

def render_child_health(filtered_df, year_df, selected_year):
    # KPI Cards
    kpis = html.Div([
        html.Div([
            create_kpi_card('Stunting Rate', filtered_df['Stunting %'].mean(), 'Children under 5', 'highlight_red')
        ], style={'width': '32%', 'display': 'inline-block', 'padding': '10px'}),
        html.Div([
            create_kpi_card('Wasting Rate', filtered_df['Wasting %'].mean(), 'Acute malnutrition', 'highlight_orange')
        ], style={'width': '32%', 'display': 'inline-block', 'padding': '10px'}),
        html.Div([
            create_kpi_card('Underweight Rate', filtered_df['Underweight %'].mean(), 'Weight for age', 'highlight_orange')
        ], style={'width': '32%', 'display': 'inline-block', 'padding': '10px'}),
    ])
    
    # Top 10 districts by stunting
    top_stunting = filtered_df.nlargest(10, 'Stunting %')[['District', 'Stunting %']]
    fig_top_stunting = px.bar(
        top_stunting,
        x='District',
        y='Stunting %',
        title='Top 10 Districts with Highest Stunting Rates',
        color='Stunting %',
        color_continuous_scale='Reds'
    )
    fig_top_stunting.update_layout(showlegend=False, height=400)
    
    # Trend over time (respect province/district filters, ignore year filter)
    selected_provinces = filtered_df['Province'].dropna().unique()
    selected_districts = filtered_df['District'].dropna().unique()
    trend_base = df[df['Province'].isin(selected_provinces)].copy()
    if len(selected_districts) == 1:
        trend_base = trend_base[trend_base['District'] == selected_districts[0]]
    trend_df = trend_base.groupby('Year')[['Stunting %', 'Wasting %', 'Underweight %']].mean().reset_index()
    fig_trend = go.Figure()
    fig_trend.add_trace(go.Scatter(x=trend_df['Year'], y=trend_df['Stunting %'], 
                                       mode='lines+markers', name='Stunting', 
                                       line=dict(color=colors['highlight_red'], width=3)))
    fig_trend.add_trace(go.Scatter(x=trend_df['Year'], y=trend_df['Wasting %'], 
                                   mode='lines+markers', name='Wasting',
                                   line=dict(color=colors['highlight_orange'], width=3)))
    fig_trend.add_trace(go.Scatter(x=trend_df['Year'], y=trend_df['Underweight %'], 
                                   mode='lines+markers', name='Underweight',
                                   line=dict(color='#f59e0b', width=3)))
    fig_trend.update_layout(title='Malnutrition Trends (filtered selection)', height=400)
    
    # Provincial comparison (respects current filters)
    province_df = filtered_df.groupby('Province')['Stunting %'].mean().reset_index()
    fig_province = px.bar(
        province_df,
        x='Province',
        y='Stunting %',
        title='Stunting Rate by Province',
        color='Stunting %',
        color_continuous_scale='Reds'
    )
    fig_province.update_layout(height=400)
    
    return html.Div([
        kpis,
        html.Div([
            html.Div([
                dcc.Graph(figure=fig_top_stunting)
            ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
            html.Div([
                dcc.Graph(figure=fig_trend)
            ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
        ]),
        html.Div([
            dcc.Graph(figure=fig_province)
        ], style={'padding': '10px'})
    ])

def render_maternal_health(filtered_df, year_df, selected_year):
    # Use available columns from dataset
    mothers_edu_col = "Mother's education level (%)" if "Mother's education level (%)" in df.columns else None
    kpi1_value = filtered_df['Vitamin A %'].mean() if 'Vitamin A %' in filtered_df.columns else np.nan
    kpi2_value = filtered_df[mothers_edu_col].mean() if mothers_edu_col and mothers_edu_col in filtered_df.columns else np.nan
    combined = np.nanmean([kpi1_value, kpi2_value])

    kpis = html.Div([
        html.Div([
            create_kpi_card('Vitamin A Supplementation', kpi1_value, 'Children 6–59 months', 'warning')
        ], style={'width': '32%', 'display': 'inline-block', 'padding': '10px'}),
        html.Div([
            create_kpi_card("Mothers with Secondary Education", kpi2_value, 'Proxy for maternal empowerment', 'primary')
        ], style={'width': '32%', 'display': 'inline-block', 'padding': '10px'}),
        html.Div([
            create_kpi_card('Maternal Services Proxy', combined, 'Composite of available indicators', 'success')
        ], style={'width': '32%', 'display': 'inline-block', 'padding': '10px'}),
    ])
    
    # Provincial comparison (Mother's education) – respects current filters
    if mothers_edu_col and mothers_edu_col in filtered_df.columns:
        province_medu = filtered_df.groupby('Province')[mothers_edu_col].mean().reset_index()
        fig_anc = px.bar(
            province_medu,
            x='Province',
            y=mothers_edu_col,
            title="Mothers with Secondary Education by Province",
            color=mothers_edu_col,
            color_continuous_scale='Purples'
        )
        fig_anc.update_layout(height=400)
    else:
        fig_anc = go.Figure()
        fig_anc.update_layout(height=400, title='Maternal Indicator by Province (data unavailable)')
    
    # Maternal-related trends using available indicators
    # Respect province/district filters (ignore year filter to show time series)
    selected_provinces = filtered_df['Province'].dropna().unique()
    selected_districts = filtered_df['District'].dropna().unique()
    trend_base = df[df['Province'].isin(selected_provinces)].copy()
    if len(selected_districts) == 1:
        trend_base = trend_base[trend_base['District'] == selected_districts[0]]
    maternal_trend = trend_base.groupby('Year')[[c for c in ['Vitamin A %','Immunization %'] if c in trend_base.columns]].mean().reset_index()
    fig_maternal_trend = go.Figure()
    if 'Vitamin A %' in maternal_trend.columns:
        fig_maternal_trend.add_trace(go.Scatter(x=maternal_trend['Year'], y=maternal_trend['Vitamin A %'],
                                               mode='lines+markers', name='Vitamin A %',
                                               line=dict(color='#8b5cf6', width=3)))
    if 'Immunization %' in maternal_trend.columns:
        fig_maternal_trend.add_trace(go.Scatter(x=maternal_trend['Year'], y=maternal_trend['Immunization %'],
                                               mode='lines+markers', name='Immunization %',
                                               line=dict(color='#ec4899', width=3)))
    fig_maternal_trend.update_layout(title='Maternal & Child Health Trends (Proxies)', height=400)
    
    # District heatmap using Mother's education proxy (if available) – filtered year slice
    if mothers_edu_col and mothers_edu_col in filtered_df.columns:
        district_maternal = filtered_df.pivot_table(
            values=mothers_edu_col,
            index='District',
            columns='Province'
        ).fillna(0)
        fig_heatmap = px.imshow(
            district_maternal,
            title="District Comparison: Mother's Education Heatmap",
            color_continuous_scale='Purples',
            aspect='auto'
        )
        fig_heatmap.update_layout(height=500)
    else:
        fig_heatmap = go.Figure()
        fig_heatmap.update_layout(height=400, title='District Heatmap (data unavailable)')
    
    return html.Div([
        kpis,
        html.Div([
            html.Div([
                dcc.Graph(figure=fig_anc)
            ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
            html.Div([
                dcc.Graph(figure=fig_maternal_trend)
            ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
        ]),
        html.Div([
            dcc.Graph(figure=fig_heatmap)
        ], style={'padding': '10px'})
    ])

def render_immunization(filtered_df, year_df, selected_year):
    kpis = html.Div([
        html.Div([
            create_kpi_card('Immunization Coverage', filtered_df['Immunization %'].mean(), 'All vaccines', 'primary_green')
        ], style={'width': '32%', 'display': 'inline-block', 'padding': '10px'}),
        html.Div([
            create_kpi_card('Vitamin A Supplementation', filtered_df['Vitamin A %'].mean(), 'Children 6-59 months', 'highlight_orange')
        ], style={'width': '32%', 'display': 'inline-block', 'padding': '10px'}),
        html.Div([
            create_kpi_card('Anemia Prevalence', filtered_df['Anemia %'].mean(), 'Children under 5', 'highlight_red')
        ], style={'width': '32%', 'display': 'inline-block', 'padding': '10px'}),
    ])
    
    # Immunization by province
    province_immun = filtered_df.groupby('Province')['Immunization %'].mean().reset_index()
    fig_immun = px.bar(
        province_immun,
        x='Province',
        y='Immunization %',
        title='Immunization Coverage by Province',
        color='Immunization %',
        color_continuous_scale='Greens'
    )
    fig_immun.update_layout(height=400)
    
    # Lowest performing districts
    lowest_immun = filtered_df.nsmallest(10, 'Immunization %')[['District', 'Immunization %']]
    fig_lowest = px.bar(
        lowest_immun,
        x='District',
        y='Immunization %',
        title='Districts with Lowest Immunization Rates (Needs Priority)',
        color='Immunization %',
        color_continuous_scale='Reds_r'
    )
    fig_lowest.update_layout(height=400)
    
    # Immunization trends (respect province/district filters, ignore year filter for full series)
    selected_provinces = filtered_df['Province'].dropna().unique()
    selected_districts = filtered_df['District'].dropna().unique()
    trend_base = df[df['Province'].isin(selected_provinces)].copy()
    if len(selected_districts) == 1:
        trend_base = trend_base[trend_base['District'] == selected_districts[0]]
    immun_trend = trend_base.groupby('Year')['Immunization %'].mean().reset_index()
    fig_immun_trend = px.line(
        immun_trend,
        x='Year',
        y='Immunization %',
        title='Immunization Coverage Trend (filtered selection)',
        markers=True
    )
    fig_immun_trend.update_traces(line=dict(color=colors['primary_green'], width=3))
    fig_immun_trend.update_layout(height=400)
    
    return html.Div([
        kpis,
        html.Div([
            html.Div([
                dcc.Graph(figure=fig_immun)
            ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
            html.Div([
                dcc.Graph(figure=fig_lowest)
            ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
        ]),
        html.Div([
            dcc.Graph(figure=fig_immun_trend)
        ], style={'padding': '10px'})
    ])

def render_socioeconomic(filtered_df, year_df, selected_year):
    kpis = html.Div([
        html.Div([
            create_kpi_card('Access to Clean Water', filtered_df['Access_Clean_Water_pct'].mean(), 
                          'Population coverage', 'primary_blue')
        ], style={'width': '32%', 'display': 'inline-block', 'padding': '10px'}),
        html.Div([
            create_kpi_card('Access to Sanitation', filtered_df['Access_Sanitation_pct'].mean(), 
                          'Improved facilities', 'primary_blue')
        ], style={'width': '32%', 'display': 'inline-block', 'padding': '10px'}),
        html.Div([
            create_kpi_card('Poverty Rate', filtered_df['Poverty_Rate %'].mean(), 
                          'Below poverty line', 'highlight_red')
        ], style={'width': '32%', 'display': 'inline-block', 'padding': '10px'}),
    ])
    
    # Poverty vs Stunting scatter
    fig_scatter = px.scatter(
        filtered_df,
        x='Poverty_Rate %',
        y='Stunting %',
        hover_data=['District', 'Province'],
        title='Relationship: Poverty Rate vs Stunting Rate',
        trendline='ols',
        color='Province'
    )
    fig_scatter.update_layout(height=450)
    
    # WASH access by province (filtered)
    province_wash = filtered_df.groupby('Province')[['Access_Clean_Water_pct', 'Access_Sanitation_pct']].mean().reset_index()
    fig_wash = go.Figure()
    fig_wash.add_trace(go.Bar(x=province_wash['Province'], y=province_wash['Access_Clean_Water_pct'],
                              name='Clean Water', marker_color=colors['primary_blue']))
    fig_wash.add_trace(go.Bar(x=province_wash['Province'], y=province_wash['Access_Sanitation_pct'],
                              name='Sanitation', marker_color=colors['primary_green']))
    fig_wash.update_layout(title='WASH Access by Province', barmode='group', height=400)
    
    # Food insecurity by province (filtered)
    province_food = filtered_df.groupby('Province')['Food_Insecurity_pct'].mean().reset_index()
    fig_food = px.bar(
        province_food,
        x='Province',
        y='Food_Insecurity_pct',
        title='Food Insecurity Rate by Province',
        color='Food_Insecurity_pct',
        color_continuous_scale='Oranges'
    )
    fig_food.update_layout(height=400)
    
    return html.Div([
        kpis,
        html.Div([
            dcc.Graph(figure=fig_scatter)
        ], style={'padding': '10px'}),
        html.Div([
            html.Div([
                dcc.Graph(figure=fig_wash)
            ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
            html.Div([
                dcc.Graph(figure=fig_food)
            ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
        ])
    ])

def render_performance(year_df, selected_year):
    # Calculate composite health score
    # Rebalanced weights using available indicators (no ANC column in dataset)
    year_df['Health_Score'] = (
        (100 - year_df['Stunting %']) * 0.30 +
        (100 - year_df['Wasting %']) * 0.15 +
        year_df['Immunization %'] * 0.20 +
        year_df['Access_Clean_Water_pct'] * 0.20 +
        year_df['Access_Sanitation_pct'] * 0.15
    )
    
    # Top and bottom districts
    top_districts = year_df.nlargest(5, 'Health_Score')[['District', 'Province', 'Health_Score']]
    bottom_districts = year_df.nsmallest(5, 'Health_Score')[['District', 'Province', 'Health_Score']]
    
    # Best and worst cards
    best = top_districts.iloc[0]
    worst = bottom_districts.iloc[0]
    
    header_cards = html.Div([
        html.Div([
            html.H3(' Best Performing District', style={'color': 'white', 'margin': '0 0 10px 0'}),
            html.H2(best['District'], style={'color': 'white', 'margin': '0 0 5px 0'}),
            html.P(f"{best['Province']} • Score: {best['Health_Score']:.1f}", 
                  style={'color': 'white', 'margin': '0'})
        ], style={
        'background': f"linear-gradient(135deg, {colors['primary_green']} 0%, #047857 100%)",
            'padding': '30px',
            'borderRadius': '10px',
            'boxShadow': '0 4px 6px rgba(0,0,0,0.1)',
            'width': '48%',
            'display': 'block'
        }),
        html.Div([
            html.H3('⚠️ Needs Most Support', style={'color': 'white', 'margin': '0 0 10px 0'}),
            html.H2(worst['District'], style={'color': 'white', 'margin': '0 0 5px 0'}),
            html.P(f"{worst['Province']} • Score: {worst['Health_Score']:.1f}", 
                  style={'color': 'white', 'margin': '0'})
        ], style={
            'background': f"linear-gradient(135deg, {colors['highlight_red']} 0%, #991b1b 100%)",
            'padding': '30px',
            'borderRadius': '10px',
            'boxShadow': '0 4px 6px rgba(0,0,0,0.1)',
            'width': '48%',
            'display': 'block'
        })
    ], style={
        'display': 'flex',
        'flexWrap': 'nowrap',
        'justifyContent': 'space-between',
        'alignItems': 'stretch',
        'gap': '20px'
    })
    
    # Top 5 districts chart
    fig_top = px.bar(
        top_districts,
        x='Health_Score',
        y='District',
        orientation='h',
        title='Top 5 Performing Districts',
        color='Health_Score',
        color_continuous_scale=[[0, colors['neutral_gray']], [1, colors['primary_green']]],
        text='Health_Score'
    )
    fig_top.update_traces(texttemplate='%{text:.1f}', textposition='outside')
    fig_top.update_layout(height=400, yaxis={'categoryorder':'total ascending'})
    
    # Bottom 5 districts chart
    fig_bottom = px.bar(
        bottom_districts,
        x='Health_Score',
        y='District',
        orientation='h',
        title='Bottom 5 Districts (Priority for Intervention)',
        color='Health_Score',
        color_continuous_scale=[[0, colors['highlight_red']], [1, colors['neutral_gray']]],
        text='Health_Score'
    )
    fig_bottom.update_traces(texttemplate='%{text:.1f}', textposition='outside')
    fig_bottom.update_layout(height=400, yaxis={'categoryorder':'total descending'})
    
    # Provincial inequality - box plot (filtered slice)
    fig_box = px.box(
        year_df,
        x='Province',
        y='Health_Score',
        title='Health Score Distribution by Province (Filtered Selection)',
        color='Province'
    )
    fig_box.update_layout(height=400, showlegend=False)
    
    # All districts ranked
    all_ranked = year_df.sort_values('Health_Score', ascending=False)[['District', 'Province', 'Health_Score', 'Stunting %', 'Immunization %']]
    
    return html.Div([
        header_cards,
        html.Div([
            html.Div([
                dcc.Graph(figure=fig_top)
            ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
            html.Div([
                dcc.Graph(figure=fig_bottom)
            ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
        ]),
        html.Div([
            dcc.Graph(figure=fig_box)
        ], style={'padding': '10px'})
    ])

def render_recommendations(year_df, selected_year):
    # Calculate scores on filtered slice
    year_df['Health_Score'] = (
        (100 - year_df['Stunting %']) * 0.30 +
        (100 - year_df['Wasting %']) * 0.15 +
        year_df['Immunization %'] * 0.20 +
        year_df['Access_Clean_Water_pct'] * 0.20 +
        year_df['Access_Sanitation_pct'] * 0.15
    )
    
    # Get priority districts
    urgent_districts = year_df.nsmallest(3, 'Health_Score')[['District', 'Province', 'Health_Score']]
    success_districts = year_df.nlargest(3, 'Health_Score')[['District', 'Province', 'Health_Score']]
    
    # Header (kept constant)
    header = html.Div([
        html.H2(' Policy Recommendations & Action Plan', 
               style={'color': 'white', 'margin': '0 0 10px 0', 'fontSize': '28px'}),
        html.P(f'Data-Driven Insights for Targeted Interventions • Year {selected_year}',
              style={'color': 'white', 'margin': '0', 'fontSize': '16px'})
    ], style={
    'background': f"linear-gradient(135deg, {colors['primary_blue']} 0%, {colors['primary_blue']} 100%)",
        'padding': '40px',
        'borderRadius': '10px',
        'textAlign': 'center',
        'marginBottom': '20px',
        'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'
    })
    
    # Three key cards
    priority_cards = html.Div([
        # Urgent Priority
        html.Div([
            html.Div('⚠️', style={'fontSize': '40px', 'marginBottom': '10px'}),
            html.H3('Urgent Priority Districts', style={'color': colors['highlight_red'], 'marginBottom': '15px'}),
            html.Div([
                html.Div([
                    html.P(f"{i+1}. {row['District']}", 
                          style={'fontWeight': 'bold', 'margin': '5px 0', 'fontSize': '14px'}),
                    html.P(f"{row['Province']} • Score: {row['Health_Score']:.1f}",
                          style={'color': '#6b7280', 'margin': '0 0 10px 0', 'fontSize': '12px'})
                ]) for i, (_, row) in enumerate(urgent_districts.iterrows())
            ])
        ], style={
            'backgroundColor': '#fee2e2',
            'padding': '25px',
            'borderRadius': '10px',
            'border': f'3px solid {colors['highlight_red']}',
            'width': '32%',
            'display': 'block',
            'verticalAlign': 'top',
            'margin': '0'
        }),
        
        # Success Stories
        html.Div([
            html.Div('🏆', style={'fontSize': '40px', 'marginBottom': '10px'}),
            html.H3('Success Stories', style={'color': colors['primary_green'], 'marginBottom': '15px'}),
            html.Div([
                html.Div([
                    html.P(f"{i+1}. {row['District']}", 
                          style={'fontWeight': 'bold', 'margin': '5px 0', 'fontSize': '14px'}),
                    html.P(f"{row['Province']} • Score: {row['Health_Score']:.1f}",
                          style={'color': '#6b7280', 'margin': '0 0 10px 0', 'fontSize': '12px'})
                ]) for i, (_, row) in enumerate(success_districts.iterrows())
            ])
        ], style={
            'backgroundColor': '#d1fae5',
            'padding': '25px',
            'borderRadius': '10px',
            'border': f'3px solid {colors['primary_green']}',
            'width': '32%',
            'display': 'block',
            'verticalAlign': 'top',
            'margin': '0'
        }),
        
        # Key Interventions
        html.Div([
            html.Div('💡', style={'fontSize': '40px', 'marginBottom': '10px'}),
            html.H3('Key Interventions', style={'color': colors['primary_blue'], 'marginBottom': '15px'}),
            html.Ul([
                html.Li('School feeding programs', style={'margin': '8px 0', 'fontSize': '14px'}),
                html.Li('Micronutrient supplementation', style={'margin': '8px 0', 'fontSize': '14px'}),
                html.Li('Community nutrition education', style={'margin': '8px 0', 'fontSize': '14px'}),
                html.Li('WASH infrastructure', style={'margin': '8px 0', 'fontSize': '14px'}),
                html.Li('Agricultural diversification', style={'margin': '8px 0', 'fontSize': '14px'})
            ], style={'textAlign': 'left', 'paddingLeft': '20px'})
        ], style={
            'backgroundColor': '#dbeafe',
            'padding': '25px',
            'borderRadius': '10px',
            'border': f'3px solid {colors['primary_blue']}',
            'width': '32%',
            'display': 'block',
            'verticalAlign': 'top',
            'margin': '0'
        })
    ], style={
        'textAlign': 'center',
        'display': 'flex',
        'flexWrap': 'nowrap',
        'justifyContent': 'space-between',
        'alignItems': 'stretch',
        'gap': '20px'
    })
    
    # Provincial summary table
    province_summary = year_df.groupby('Province').agg({
        'Stunting %': 'mean',
        'Immunization %': 'mean',
        'Access_Clean_Water_pct': 'mean',
        'Poverty_Rate %': 'mean',
        'Health_Score': 'mean'
    }).round(1).reset_index()
    
    province_summary.columns = ['Province', 'Avg Stunting %', 'Avg Immunization %', 
                                'Avg Clean Water %', 'Avg Poverty %', 'Health Score']
    
    # Create recommendations based on data
    recommendations_by_province = []
    for _, prov in province_summary.iterrows():
        challenges = []
        strengths = []
        
        if prov['Avg Stunting %'] > year_df['Stunting %'].mean():
            challenges.append('High stunting rates')
        else:
            strengths.append('Low stunting rates')
            
        if prov['Avg Immunization %'] < year_df['Immunization %'].mean():
            challenges.append('Low immunization coverage')
        else:
            strengths.append('Good immunization coverage')
            
        if prov['Avg Clean Water %'] < year_df['Access_Clean_Water_pct'].mean():
            challenges.append('Limited water access')
        else:
            strengths.append('Good water access')
            
        recommendations_by_province.append({
            'Province': prov['Province'],
            'Health Score': prov['Health Score'],
            'Key Challenges': ', '.join(challenges) if challenges else 'Performing well',
            'Strengths': ', '.join(strengths) if strengths else 'Need improvement'
        })
    
    recommendations_df = pd.DataFrame(recommendations_by_province)
    
    # Create styled table
    table_header = [html.Thead(html.Tr([
        html.Th('Province', style={'padding': '12px', 'backgroundColor': '#f3f4f6', 'fontWeight': 'bold'}),
        html.Th('Health Score', style={'padding': '12px', 'backgroundColor': '#f3f4f6', 'fontWeight': 'bold'}),
        html.Th('Key Challenges', style={'padding': '12px', 'backgroundColor': '#f3f4f6', 'fontWeight': 'bold'}),
        html.Th('Strengths', style={'padding': '12px', 'backgroundColor': '#f3f4f6', 'fontWeight': 'bold'})
    ]))]
    
    table_body = [html.Tbody([
        html.Tr([
            html.Td(row['Province'], style={'padding': '12px', 'borderBottom': '1px solid #e5e7eb'}),
            html.Td(f"{row['Health Score']:.1f}", style={'padding': '12px', 'borderBottom': '1px solid #e5e7eb', 'fontWeight': 'bold'}),
            html.Td(row['Key Challenges'], style={'padding': '12px', 'borderBottom': '1px solid #e5e7eb', 'fontSize': '13px'}),
            html.Td(row['Strengths'], style={'padding': '12px', 'borderBottom': '1px solid #e5e7eb', 'fontSize': '13px'})
        ]) for _, row in recommendations_df.iterrows()
    ])]
    
    summary_table = html.Div([
        html.H3('Provincial Summary: Challenges & Strengths', 
               style={'marginBottom': '15px', 'color': colors['text']}),
        html.Table(
            table_header + table_body,
            style={
                'width': '100%',
                'borderCollapse': 'collapse',
                'backgroundColor': 'white',
                'boxShadow': '0 1px 3px rgba(0,0,0,0.1)'
            }
        )
    ], style={
        'backgroundColor': colors['card'],
        'padding': '20px',
        'borderRadius': '10px',
        'marginTop': '20px'
    })
    
    # Action plan
    action_plan = html.Div([
        html.H3('🎯 Recommended Action Plan', style={'color': colors['text'], 'marginBottom': '20px'}),
        html.Div([
            html.Div([
          html.H4('1. Immediate Actions (0-6 months)', 
              style={'color': colors['highlight_red'], 'marginBottom': '10px'}),
                html.Ul([
                    html.Li('Deploy mobile health units to priority districts'),
                    html.Li('Distribute micronutrient supplements'),
                    html.Li('Launch community awareness campaigns'),
                    html.Li('Strengthen health facility capacity')
                ], style={'fontSize': '14px', 'lineHeight': '1.8'})
            ], style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top', 'padding': '15px'}),
            
            html.Div([
                html.H4('2. Short-term Goals (6-18 months)', 
                       style={'color': '#f59e0b', 'marginBottom': '10px'}),
                html.Ul([
                    html.Li('Establish school feeding programs'),
                    html.Li('Improve WASH infrastructure'),
                    html.Li('Train community health workers'),
                    html.Li('Enhance agricultural support')
                ], style={'fontSize': '14px', 'lineHeight': '1.8'})
            ], style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top', 'padding': '15px'})
        ]),
        html.Div([
            html.Div([
          html.H4('3. Medium-term Strategies (1-3 years)', 
              style={'color': colors['primary_blue'], 'marginBottom': '10px'}),
                html.Ul([
                    html.Li('Develop sustainable food systems'),
                    html.Li('Strengthen health systems'),
                    html.Li('Implement nutrition surveillance'),
                    html.Li('Scale up successful models')
                ], style={'fontSize': '14px', 'lineHeight': '1.8'})
            ], style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top', 'padding': '15px'}),
            
            html.Div([
          html.H4('4. Long-term Vision (3-5 years)', 
              style={'color': colors['primary_green'], 'marginBottom': '10px'}),
                html.Ul([
                    html.Li('Achieve universal immunization coverage'),
                    html.Li('Reduce stunting below 20% nationally'),
                    html.Li('Ensure food security for all'),
                    html.Li('Build resilient health infrastructure')
                ], style={'fontSize': '14px', 'lineHeight': '1.8'})
            ], style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top', 'padding': '15px'})
        ])
    ], style={
        'backgroundColor': colors['card'],
        'padding': '25px',
        'borderRadius': '10px',
        'marginTop': '20px',
        'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'
    })
    
    # SMS/Chatbot engagement section
    engagement = html.Div([
        html.H3('📱 Community Engagement Strategy', style={'color': colors['text'], 'marginBottom': '15px'}),
        html.Div([
            html.Div([
                html.H4('SMS Tips for Parents & Youth', style={'color': '#8b5cf6', 'marginBottom': '10px'}),
                html.Div([
                    html.P('💬 "Eat beans, eggs, and green vegetables daily to prevent hidden hunger"', 
                          style={'backgroundColor': '#f3e8ff', 'padding': '10px', 'borderRadius': '5px', 
                                'marginBottom': '8px', 'fontSize': '13px'}),
                    html.P('💬 "Vitamin A-rich foods: carrots, mangoes, pumpkin, sweet potatoes"', 
                          style={'backgroundColor': '#f3e8ff', 'padding': '10px', 'borderRadius': '5px', 
                                'marginBottom': '8px', 'fontSize': '13px'}),
                    html.P('💬 "Take your child for regular health check-ups and immunizations"', 
                          style={'backgroundColor': '#f3e8ff', 'padding': '10px', 'borderRadius': '5px', 
                                'fontSize': '13px'})
                ])
            ], style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top', 'padding': '10px'}),
            
            html.Div([
                html.H4('Chatbot Features', style={'color': '#ec4899', 'marginBottom': '10px'}),
                html.Ul([
                    html.Li('Ask nutrition questions in Kinyarwanda', style={'marginBottom': '5px'}),
                    html.Li('Get personalized meal plans', style={'marginBottom': '5px'}),
                    html.Li('Find nearest health facility', style={'marginBottom': '5px'}),
                    html.Li('Track child growth milestones', style={'marginBottom': '5px'}),
                    html.Li('Receive immunization reminders', style={'marginBottom': '5px'})
                ], style={'fontSize': '13px', 'lineHeight': '1.6'})
            ], style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top', 'padding': '10px'})
        ])
    ], style={
        'backgroundColor': colors['card'],
        'padding': '25px',
        'borderRadius': '10px',
        'marginTop': '20px',
        'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'
    })
    
    return html.Div([
        header,
        priority_cards,
        summary_table,
        action_plan,
        engagement
    ])

# Run the app
if __name__ == '__main__':
    app.run(debug=True, port=8050)