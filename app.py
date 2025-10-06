import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import json

# Page configuration
st.set_page_config(
    page_title="Rwanda Nutrition at a Glance",
    page_icon="🇷🇼",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Main background */
    .main {
        background: linear-gradient(135deg, #f5f7fa 0%, #f9fafb 100%);
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #34495e 0%, #2c3e50 100%);
        transition: width 0.3s ease;
    }
    
    [data-testid="stSidebar"] .css-1d391kg {
        padding-top: 1rem;
    }
    
    /* Header styling */
    .dashboard-header {
        background: white;
        padding: 20px 30px;
        border-radius: 12px;
        box-shadow: 0 1px 6px rgba(0, 0, 0, 0.08);
        margin-bottom: 25px;
        border-top: 3px solid #3498db;
    }
    
    /* Metric cards */
    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 1px 6px rgba(0, 0, 0, 0.08);
        height: 100%;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    
    .metric-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
    }
    
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: #2c3e50;
        margin: 8px 0;
        line-height: 1;
    }
    
    .metric-label {
        font-size: 0.75rem;
        color: #7f8c8d;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-weight: 600;
    }
    
    /* Section styling */
    .section-card {
        background: white;
        padding: 25px;
        border-radius: 12px;
        box-shadow: 0 1px 6px rgba(0, 0, 0, 0.08);
        margin-bottom: 20px;
    }
    
    .section-title {
        font-size: 1rem;
        font-weight: 700;
        color: #2c3e50;
        margin-bottom: 20px;
        padding-bottom: 10px;
        border-bottom: 2px solid #ecf0f1;
    }
    
    /* Progress bars */
    .progress-item {
        margin-bottom: 18px;
    }
    
    .progress-label {
        display: flex;
        justify-content: space-between;
        margin-bottom: 8px;
        font-size: 0.85rem;
        color: #34495e;
    }
    
    .progress-bar-container {
        background: #ecf0f1;
        height: 8px;
        border-radius: 10px;
        overflow: hidden;
    }
    
    .progress-bar-fill {
        background: linear-gradient(90deg, #3498db 0%, #2980b9 100%);
        height: 100%;
        border-radius: 10px;
        transition: width 0.5s ease;
    }
    
    /* District cards */
    .district-card {
        background: #f8fffe;
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 12px;
        transition: all 0.3s;
    }
    
    .district-card:hover {
        transform: translateX(5px);
        box-shadow: 0 2px 10px rgba(52, 152, 219, 0.15);
    }
    
    .district-name {
        font-weight: 700;
        color: #2c3e50;
        font-size: 0.95rem;
    }
    
    /* Hide streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Sample data
@st.cache_data
def load_data():
    # Build district-level dataset entirely from CSVs (latest year per district)
    # 1) Nutrition/health
    nut = pd.read_csv('rwanda_nutrition_health_2005_2025.csv')
    nut_latest = (
        nut.sort_values(['District', 'Year'])
           .groupby('District', as_index=False)
           .tail(1)
           .rename(columns={
               'Stunting %': 'Stunting',
               'Wasting %': 'Wasting',
               'Underweight %': 'Underweight',
               'Anemia %': 'Anemia',
               'Vitamin A %': 'Vit_A_Coverage',
               'Immunization %': 'Immunization'
           })
    )
    base = nut_latest[['District', 'Province', 'Year', 'Stunting', 'Wasting', 'Underweight', 'Anemia', 'Vit_A_Coverage', 'Immunization']]

    # 2) Poverty/household (full 30 districts)
    pov = pd.read_csv('rwanda_poverty_household_2005_2025_full_30districts.csv')
    pov_latest = (
        pov.sort_values(['District', 'Year'])
           .groupby('District', as_index=False)
           .tail(1)
           .rename(columns={
               'Poverty headcount (%)': 'Poverty_Rate',
               "Mother's education level (%)": 'Mother_Education_Secondary',
               'Household income (RWF)': 'Household_Income_RWF'
           })
    )
    # Approximate conversion RWF->USD to keep app axis label consistent
    pov_latest['Avg_Income_USD'] = pov_latest['Household_Income_RWF'] / 1200.0
    base = base.merge(pov_latest[['District', 'Poverty_Rate', 'Mother_Education_Secondary', 'Avg_Income_USD']], on='District', how='left')

    # 3) Agriculture/food (diet diversity and food insecurity)
    ag = pd.read_csv('rwanda_agriculture_food_2005_2025_full_30districts.csv')
    ag_latest = (
        ag.sort_values(['District', 'Year'])
          .groupby('District', as_index=False)
          .tail(1)
          .rename(columns={
              'Dietary_Diversity_Score': 'Dietary_Diversity',
              'Food_Insecurity_pct': 'Food_Insecurity'
          })
    )
    base = base.merge(ag_latest[['District', 'Dietary_Diversity', 'Food_Insecurity']], on='District', how='left')

    # 4) Environment/access (water, sanitation, health distance)
    env = pd.read_csv('rwanda_environment_access_2005_2025_full_30districts.csv')
    env_latest = (
        env.sort_values(['District', 'Year'])
           .groupby('District', as_index=False)
           .tail(1)
           .rename(columns={
               'Access_Clean_Water_pct': 'Water_Access',
               'Access_Sanitation_pct': 'Sanitation_Access',
               'Distance_HealthFacility_km': 'Health_Facility_Dist_KM'
           })
    )
    base = base.merge(env_latest[['District', 'Water_Access', 'Sanitation_Access', 'Health_Facility_Dist_KM']], on='District', how='left')

    # 5) Attach Lat/Lon from existing static mapping (if present)
    latlon_lookup = pd.DataFrame({
        'District': [
            # Eastern (7)
            'Bugesera','Gatsibo','Kayonza','Kirehe','Ngoma','Nyagatare','Rwamagana',
            # Kigali (3)
            'Gasabo','Kicukiro','Nyarugenge',
            # Northern (5)
            'Burera','Gakenke','Gicumbi','Musanze','Rulindo',
            # Southern (8)
            'Gisagara','Huye','Kamonyi','Muhanga','Nyamagabe','Nyanza','Nyaruguru','Ruhango',
            # Western (7)
            'Karongi','Ngororero','Nyabihu','Nyamasheke','Rubavu','Rusizi','Rutsiro'
        ],
        'Lat': [
            # Eastern
            -2.20, -1.52, -1.86, -2.28, -2.15, -1.30, -1.98,
            # Kigali
            -1.90, -1.99, -1.94,
            # Northern
            -1.45, -1.69, -1.58, -1.50, -1.65,
            # Southern
            -2.53, -2.60, -2.08, -2.07, -2.47, -2.35, -2.62, -2.23,
            # Western
            -2.19, -1.95, -1.63, -2.35, -1.67, -2.52, -1.97
        ],
        'Lon': [
            # Eastern
            30.24, 30.42, 30.62, 30.70, 30.52, 30.32, 30.43,
            # Kigali
            30.12, 30.13, 30.06,
            # Northern
            29.85, 29.78, 30.08, 29.63, 30.07,
            # Southern
            29.85, 29.73, 29.78, 29.75, 29.58, 29.75, 29.46, 29.78,
            # Western
            29.36, 29.58, 29.55, 29.15, 29.37, 28.90, 29.27
        ]
    })
    district_data = base.merge(latlon_lookup, on='District', how='left')

    # Build national trend series from datasets (averages per year)
    nut_trend = nut.rename(columns={
        'Stunting %': 'Stunting',
        'Wasting %': 'Wasting',
        'Anemia %': 'Anemia'
    }).groupby('Year', as_index=False)[['Stunting', 'Wasting', 'Anemia']].mean()
    ag_trend = ag.groupby('Year', as_index=False)[['Dietary_Diversity_Score', 'Food_Insecurity_pct']].mean() \
                .rename(columns={'Dietary_Diversity_Score': 'Dietary_Diversity', 'Food_Insecurity_pct': 'Food_Insecurity'})
    trend_data = pd.merge(nut_trend, ag_trend, on='Year', how='outer').sort_values('Year')
    
    return district_data, trend_data

district_df, trend_df = load_data()

# Sidebar Navigation
with st.sidebar:
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; padding: 20px;">
        <div style="font-size: 3rem;">🇷🇼</div>
        <h2 style="color: white; margin: 10px 0; font-size: 1.3rem;">Rwanda Nutrition</h2>
        <p style="color: rgba(255,255,255,0.7); font-size: 0.85rem;">Ending Hidden Hunger</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<hr style='border: 1px solid rgba(255,255,255,0.1); margin: 20px 0;'>", unsafe_allow_html=True)
    
    page = st.radio(
        "Navigation",
        ["🏠 Overview", "📊 Demographics", "💰 Socioeconomic", "🌾 Agriculture", "🌍 Environment", "📈 Analytics"],
        label_visibility="collapsed"
    )
    
    st.markdown("<hr style='border: 1px solid rgba(255,255,255,0.1); margin: 20px 0;'>", unsafe_allow_html=True)
    
    st.markdown("""
    <div style="padding: 15px; background: rgba(255,255,255,0.1); border-radius: 10px; margin-top: 20px;">
        <p style="color: rgba(255,255,255,0.9); font-size: 0.8rem; margin: 0;">
            <strong>Track 2:</strong> Ending Hidden Hunger<br><br>
            <em>Mapping malnutrition hotspots and developing predictive models for targeted interventions.</em>
        </p>
    </div>
    """, unsafe_allow_html=True)

# Header
st.markdown("""
<div class="dashboard-header">
    <h1 style="color: #2c3e50; margin: 0; font-size: 1.7rem; display: flex; align-items: center; gap: 12px;">
        <span style="font-size: 2rem;">📊</span>
        Rwanda at a Glance 
        <span style="color: #7f8c8d; font-size: 1rem; font-weight: 400; margin-left: 8px;">- Where Rwanda Stands Today</span>
    </h1>
</div>
""", unsafe_allow_html=True)

if page == "🏠 Overview":
    # Key Metrics Cards - Updated Design
    col1, col2, col3, col4, col5 = st.columns(5)

    metrics = [
        {"label": "Stunting Rate Avg", "value": "38.2%", "change": "▼ -6.1%", "compare": "2023 vs 2015", "icon": "📊", "icon_bg": "#3498db"},
        {"label": "Dietary Diversity", "value": "6.8/10", "change": "▲ +1.6", "compare": "2023 vs 2015", "icon": "🍎", "icon_bg": "#27ae60"},
        {"label": "Anemia Prevalence", "value": "36.5%", "change": "▼ -1.7%", "compare": "2023 vs 2015", "icon": "💊", "icon_bg": "#9b59b6"},
        {"label": "Anemia Prevalence", "value": "36.5%", "change": "▼ -1.7%", "compare": "2023", "icon": "💊", "icon_bg": "#e67e22"},
        {"label": "Total Population U5", "value": "1.18M", "change": "▲ +2.3%", "compare": "2023 vs 2015", "icon": "👶", "icon_bg": "#f39c12"}
    ]

    for col, metric in zip([col1, col2, col3, col4, col5], metrics):
        with col:
            st.markdown(f"""
            <div class="metric-card" style="border-top: 3px solid {metric['icon_bg']};">
                <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 10px;">
                    <div style="background: {metric['icon_bg']}; width: 42px; height: 42px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 1.3rem;">
                        {metric["icon"]}
                    </div>
                    <div class="metric-label" style="margin: 0; font-size: 0.7rem; line-height: 1.3;">{metric["label"]}</div>
                </div>
                <div class="metric-value">{metric["value"]}</div>
                <div style="display: flex; align-items: center; gap: 6px; margin-top: 8px;">
                    <span style="background: #d5f4e6; color: #27ae60; padding: 2px 8px; border-radius: 10px; font-size: 0.7rem; font-weight: 600;">{metric["change"]}</span>
                    <span style="color: #95a5a6; font-size: 0.65rem;">{metric["compare"]}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Main content area
    col_main, col_sidebar = st.columns([2, 1])

    with col_main:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Use of Interventions Coverage</div>', unsafe_allow_html=True)
        
        # Progress bars for interventions
        interventions = [
            {"name": "Vitamin A Supplementation", "value": 87.2, "change": 4.7},
            {"name": "Immunization Coverage", "value": 92.8, "change": 5.8},
            {"name": "Nutrition Education Programs", "value": 72.5, "change": 12.4},
            {"name": "WASH (Water & Sanitation)", "value": 81.9, "change": 9.6},
            {"name": "Deworming Programs", "value": 78.5, "change": 6.3}
        ]
        
        for intervention in interventions:
            st.markdown(f"""
            <div class="progress-item">
                <div class="progress-label">
                    <span style="font-weight: 600; color: #2c3e50;">{intervention['name']}</span>
                    <span style="color: #3498db; font-weight: 700;">{intervention['value']}%</span>
                </div>
                <div class="progress-bar-container">
                    <div class="progress-bar-fill" style="width: {intervention['value']}%"></div>
                </div>
                <div style="color: #27ae60; font-size: 0.7rem; margin-top: 4px; font-weight: 600;">▲ {intervention['change']}% improvement</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Map section
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Geographic Distribution - Malnutrition Hotspots</div>', unsafe_allow_html=True)
        
        # Try a district-level choropleth using a local GeoJSON; fallback to scatter if unavailable
        choropleth_rendered = False
        for geojson_path in ['rwanda_districts.geojson', 'rwanda_districts_30.geojson']:
            if choropleth_rendered:
                break
            try:
                with open(geojson_path, 'r', encoding='utf-8') as f:
                    rwanda_geo = json.load(f)
                # Try several common district name property keys
                candidate_keys = [
                    'properties.District','properties.district','properties.DISTRICT',
                    'properties.NAME_2','properties.NAME_1','properties.name','properties.NOM'
                ]
                for featureidkey in candidate_keys:
                    try:
                        fig_map = px.choropleth(
                            district_df,
                            geojson=rwanda_geo,
                            locations='District',
                            featureidkey=featureidkey,
                            color='Stunting',
                            color_continuous_scale=[[0, '#d5f4e6'], [0.5, '#52c41a'], [0.7, '#faad14'], [1, '#ff4d4f']],
                            hover_name='District',
                            hover_data={
                                'Stunting': ':.1f%',
                                'Wasting': ':.1f%',
                                'Anemia': ':.1f%'
                            },
                            height=500
                        )
                        fig_map.update_geos(fitbounds="locations", visible=False)
                        fig_map.update_layout(
                            margin=dict(l=0, r=0, t=0, b=0),
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            coloraxis_colorbar=dict(title="Stunting %")
                        )
                        st.plotly_chart(fig_map, use_container_width=True)
                        choropleth_rendered = True
                        break
                    except Exception:
                        continue
            except Exception:
                continue

        if not choropleth_rendered:
            fig_map = px.scatter_geo(
                district_df,
                lat='Lat',
                lon='Lon',
                color='Stunting',
                size='Stunting',
                hover_name='District',
                hover_data={
                    'Stunting': ':.1f%',
                    'Wasting': ':.1f%',
                    'Anemia': ':.1f%',
                    'Lat': False,
                    'Lon': False
                },
                color_continuous_scale=[[0, '#d5f4e6'], [0.5, '#52c41a'], [0.7, '#faad14'], [1, '#ff4d4f']],
                scope='africa',
                height=450
            )
            fig_map.update_geos(
                center=dict(lat=-1.95, lon=29.9),
                projection_scale=50,
                visible=True,
                showland=True,
                landcolor='#f5f5f5',
                showcountries=True,
                countrycolor='#a0a0a0',
                showsubunits=True,
                subunitcolor='#c0c0c0',
                bgcolor='rgba(0,0,0,0)',
                fitbounds='locations'
            )
            fig_map.update_layout(
                margin=dict(l=0, r=0, t=0, b=0),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                coloraxis_colorbar=dict(title="Stunting %")
            )
            st.plotly_chart(fig_map, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_sidebar:
        # Outstanding Districts
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Outstanding Districts</div>', unsafe_allow_html=True)
        
        top_districts = district_df.nsmallest(2, 'Stunting')[['District', 'Stunting']]
        
        for idx, (_, row) in enumerate(top_districts.iterrows()):
            performance = 100 - row['Stunting']
            icon_color = "#27ae60" if idx == 0 else "#3498db"
            st.markdown(f"""
            <div class="district-card" style="border-left: 3px solid {icon_color};">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div style="flex: 1;">
                        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 5px;">
                            <div style="background: {icon_color}; width: 36px; height: 36px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 1.1rem; color: white; font-weight: bold;">
                                {idx + 1}
                            </div>
                            <div class="district-name">{row['District']}</div>
                        </div>
                        <div style="font-size: 1.5rem; font-weight: 700; color: {icon_color}; margin-top: 8px;">{row['Stunting']:.1f}%</div>
                        <div style="font-size: 0.7rem; color: #7f8c8d; margin-top: 2px;">stunting rate</div>
                    </div>
                </div>
                <div style="width: 100%; background: #ecf0f1; height: 5px; border-radius: 3px; margin-top: 10px;">
                    <div style="width: {performance}%; background: {icon_color}; height: 100%; border-radius: 3px;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Risk Districts
        st.markdown('<div class="section-card" style="background: #fff5f5; border-left: 3px solid #e74c3c;">', unsafe_allow_html=True)
        st.markdown('<div class="section-title" style="color: #e74c3c;"><span style="margin-right: 8px;">⚠️</span>High Risk Districts</div>', unsafe_allow_html=True)
        
        risk_districts = district_df.nlargest(1, 'Stunting')[['District', 'Stunting']]
        
        for idx, (_, row) in enumerate(risk_districts.iterrows()):
            st.markdown(f"""
            <div style="background: #fadbd8; padding: 12px 15px; border-radius: 8px; margin-bottom: 10px; border-left: 3px solid #e74c3c;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <strong style="color: #c0392b; font-size: 0.9rem;">{row['District']}</strong>
                        <div style="font-size: 0.7rem; color: #7f8c8d; margin-top: 2px;">High malnutrition</div>
                    </div>
                    <div style="text-align: right;">
                        <span style="color: #e74c3c; font-weight: 700; font-size: 1.3rem;">{row['Stunting']:.1f}%</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)

    # Trend Analysis
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Has there been any significant change in the annual trend?</div>', unsafe_allow_html=True)

    fig_trend = make_subplots(specs=[[{"secondary_y": False}]])

    fig_trend.add_trace(go.Scatter(
        x=trend_df['Year'],
        y=trend_df['Stunting'],
        mode='lines+markers',
        name='Stunting',
        line=dict(color='#3498db', width=3),
        marker=dict(size=10, color='#3498db', line=dict(color='white', width=2)),
        fill='tonexty',
        fillcolor='rgba(52, 152, 219, 0.08)'
    ))

    fig_trend.update_layout(
        xaxis_title="",
        yaxis_title="Percentage (%)",
        yaxis_range=[30, 50],
        plot_bgcolor='rgba(236, 240, 241, 0.2)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=320,
        showlegend=False,
        xaxis=dict(
            showgrid=False,
            tickmode='array',
            tickvals=trend_df['Year']
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='rgba(189, 195, 199, 0.3)',
            ticksuffix='%'
        ),
        margin=dict(l=50, r=30, t=20, b=50)
    )

    # Add annotations
    fig_trend.add_annotation(
        x=2015, y=trend_df[trend_df['Year']==2015]['Stunting'].values[0],
        text="44.3%",
        showarrow=True,
        arrowhead=2,
        bgcolor="#e74c3c",
        font=dict(color="white", size=10),
        borderpad=5
    )
    
    fig_trend.add_annotation(
        x=2023, y=trend_df[trend_df['Year']==2023]['Stunting'].values[0],
        text="38.2%",
        showarrow=True,
        arrowhead=2,
        bgcolor="#27ae60",
        font=dict(color="white", size=10),
        borderpad=5
    )

    st.plotly_chart(fig_trend, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Context box
    st.markdown("""
    <div class="section-card" style="background: linear-gradient(135deg, #e8f4f8 0%, #d4e9f2 100%); border-left: 4px solid #3498db;">
        <div style="display: flex; gap: 20px; align-items: flex-start;">
            <div style="background: white; padding: 15px; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.08);">
                <div style="font-size: 3.5rem;">🇷🇼</div>
            </div>
            <div style="flex: 1;">
                <h3 style="color: #2c3e50; margin: 0 0 12px 0; font-size: 1.1rem; font-weight: 700;">Regional Context</h3>
                <p style="color: #34495e; font-size: 0.88rem; line-height: 1.8; margin: 0;">
                    <strong>Southern Rwanda</strong> leads in malnutrition prevalence with an average rate of <strong>42%</strong>, 
                    which is 7 percentage points higher than Northern Rwanda (35%). Within Southern Rwanda, 
                    <strong>Nyamagabe, Nyaruguru, and Huye</strong> are the most affected districts with rates between 40-45%. 
                    Between 2015 and 2023, Rwanda achieved a <strong>6.1 percentage point reduction</strong> in stunting, 
                    but regional disparities persist and require targeted interventions.
                </p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

elif page == "📊 Demographics":
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Demographics & Health Indicators by District</div>', unsafe_allow_html=True)
    
    # Selection
    col1, col2 = st.columns([1, 3])
    with col1:
        selected_districts = st.multiselect(
            "Select Districts",
            options=district_df['District'].tolist(),
            default=district_df['District'].tolist()[:5]
        )
    
    filtered_df = district_df[district_df['District'].isin(selected_districts)]
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs(["Malnutrition Indicators", "Health Coverage", "Population Data"])
    
    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            fig1 = px.bar(filtered_df, x='District', y='Stunting', 
                         title='Stunting Rate by District',
                         color='Stunting',
                         color_continuous_scale=[[0, '#27ae60'], [0.5, '#f39c12'], [1, '#e74c3c']])
            fig1.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            fig2 = px.bar(filtered_df, x='District', y='Anemia',
                         title='Anemia Prevalence by District',
                         color='Anemia',
                         color_continuous_scale=[[0, '#27ae60'], [0.5, '#f39c12'], [1, '#e74c3c']])
            fig2.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig2, use_container_width=True)
        
        col3, col4 = st.columns(2)
        with col3:
            fig3 = px.scatter(filtered_df, x='Wasting', y='Underweight',
                             text='District', title='Wasting vs Underweight',
                             color='Stunting')
            fig3.update_traces(textposition='top center')
            fig3.update_layout(height=350)
            st.plotly_chart(fig3, use_container_width=True)
        
        with col4:
            fig4 = go.Figure()
            fig4.add_trace(go.Bar(name='Stunting', x=filtered_df['District'], y=filtered_df['Stunting']))
            fig4.add_trace(go.Bar(name='Wasting', x=filtered_df['District'], y=filtered_df['Wasting']))
            fig4.add_trace(go.Bar(name='Underweight', x=filtered_df['District'], y=filtered_df['Underweight']))
            fig4.update_layout(title='Comparative Malnutrition Indicators', height=350, barmode='group')
            st.plotly_chart(fig4, use_container_width=True)
    
    with tab2:
        col1, col2 = st.columns(2)
        
        with col1:
            fig5 = px.bar(filtered_df, x='District', y='Vit_A_Coverage',
                         title='Vitamin A Supplementation Coverage',
                         color='Vit_A_Coverage',
                         color_continuous_scale='Blues')
            fig5.update_layout(height=350)
            st.plotly_chart(fig5, use_container_width=True)
        
        with col2:
            fig6 = px.bar(filtered_df, x='District', y='Immunization',
                         title='Immunization Coverage Rate',
                         color='Immunization',
                         color_continuous_scale='Greens')
            fig6.update_layout(height=350)
            st.plotly_chart(fig6, use_container_width=True)
    
    with tab3:
        col1, col2 = st.columns(2)
        
        with col1:
            fig7 = px.bar(filtered_df, x='District', y='Avg_Income_USD',
                         title='Average Household Income (USD)',
                         color='Avg_Income_USD',
                         color_continuous_scale='Purples')
            fig7.update_layout(height=350)
            st.plotly_chart(fig7, use_container_width=True)
        
        with col2:
            fig8 = px.scatter(filtered_df, x='Poverty_Rate', y='Stunting',
                             text='District', title='Poverty Rate vs Stunting Rate',
                             size='Stunting', color='Stunting')
            fig8.update_layout(height=350)
            st.plotly_chart(fig8, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

elif page == "💰 Socioeconomic":
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Poverty & Socioeconomic Indicators</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_poverty = px.scatter(district_df, x='Poverty_Rate', y='Stunting',
                                text='District', title='Poverty Rate vs Stunting',
                                size='Stunting', color='Stunting',
                                color_continuous_scale='RdYlGn_r')
        fig_poverty.update_traces(textposition='top center')
        fig_poverty.update_layout(height=400)
        st.plotly_chart(fig_poverty, use_container_width=True)
    
    with col2:
        fig_income = px.bar(district_df.sort_values('Avg_Income_USD'), 
                           x='District', y='Avg_Income_USD',
                           title='Average Household Income by District',
                           color='Avg_Income_USD',
                           color_continuous_scale='Viridis')
        fig_income.update_layout(height=400, xaxis_tickangle=-45)
        st.plotly_chart(fig_income, use_container_width=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        fig_edu = px.bar(district_df, x='District', y='Mother_Education_Secondary',
                        title='Mothers with Secondary Education (%)',
                        color='Mother_Education_Secondary',
                        color_continuous_scale='Blues')
        fig_edu.update_layout(height=350, xaxis_tickangle=-45)
        st.plotly_chart(fig_edu, use_container_width=True)
    
    with col4:
        # Correlation heatmap
        corr_data = district_df[['Poverty_Rate', 'Avg_Income_USD', 'Mother_Education_Secondary', 
                                 'Stunting', 'Anemia', 'Food_Insecurity']].corr()
        fig_corr = px.imshow(corr_data, text_auto=True, aspect="auto",
                            title='Correlation Matrix: Socioeconomic vs Nutrition',
                            color_continuous_scale='RdBu_r')
        fig_corr.update_layout(height=350)
        st.plotly_chart(fig_corr, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

elif page == "🌾 Agriculture":
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Agriculture & Food Security Indicators</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_food = px.bar(district_df, x='District', y='Food_Insecurity',
                         title='Food Insecurity Rate by District (%)',
                         color='Food_Insecurity',
                         color_continuous_scale=[[0, '#27ae60'], [0.5, '#f39c12'], [1, '#e74c3c']])
        fig_food.update_layout(height=400, xaxis_tickangle=-45)
        st.plotly_chart(fig_food, use_container_width=True)
    
    with col2:
        fig_diet = px.bar(district_df, x='District', y='Dietary_Diversity',
                         title='Dietary Diversity Score (out of 10)',
                         color='Dietary_Diversity',
                         color_continuous_scale='Greens')
        fig_diet.update_layout(height=400, xaxis_tickangle=-45)
        st.plotly_chart(fig_diet, use_container_width=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        fig_scatter1 = px.scatter(district_df, x='Food_Insecurity', y='Stunting',
                                 text='District', title='Food Insecurity vs Stunting',
                                 size='Stunting', color='Dietary_Diversity')
        fig_scatter1.update_layout(height=350)
        st.plotly_chart(fig_scatter1, use_container_width=True)
    
    with col4:
        fig_scatter2 = px.scatter(district_df, x='Dietary_Diversity', y='Anemia',
                                 text='District', title='Dietary Diversity vs Anemia',
                                 size='Stunting', color='Stunting')
        fig_scatter2.update_layout(height=350)
        st.plotly_chart(fig_scatter2, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Trend in dietary diversity
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Dietary Diversity Trend (2015-2023)</div>', unsafe_allow_html=True)
    
    fig_diet_trend = go.Figure()
    fig_diet_trend.add_trace(go.Scatter(
        x=trend_df['Year'], y=trend_df['Dietary_Diversity'],
        mode='lines+markers', name='Dietary Diversity',
        line=dict(color='#27ae60', width=4),
        marker=dict(size=12, color='#27ae60'),
        fill='tonexty', fillcolor='rgba(39, 174, 96, 0.1)'
    ))
    fig_diet_trend.update_layout(height=300, yaxis_title='Score (out of 10)')
    st.plotly_chart(fig_diet_trend, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

elif page == "🌍 Environment":
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Environment & Access Indicators</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_water = px.bar(district_df, x='District', y='Water_Access',
                          title='Access to Clean Water (%)',
                          color='Water_Access',
                          color_continuous_scale='Blues')
        fig_water.update_layout(height=350, xaxis_tickangle=-45)
        st.plotly_chart(fig_water, use_container_width=True)
    
    with col2:
        fig_sanitation = px.bar(district_df, x='District', y='Sanitation_Access',
                               title='Access to Sanitation (%)',
                               color='Sanitation_Access',
                               color_continuous_scale='Teal')
        fig_sanitation.update_layout(height=350, xaxis_tickangle=-45)
        st.plotly_chart(fig_sanitation, use_container_width=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        fig_health_dist = px.bar(district_df, x='District', y='Health_Facility_Dist_KM',
                                title='Average Distance to Health Facility (km)',
                                color='Health_Facility_Dist_KM',
                                color_continuous_scale='Reds')
        fig_health_dist.update_layout(height=350, xaxis_tickangle=-45)
        st.plotly_chart(fig_health_dist, use_container_width=True)
    
    with col4:
        fig_wash = px.scatter(district_df, x='Water_Access', y='Sanitation_Access',
                             text='District', title='WASH Access Comparison',
                             size='Stunting', color='Stunting')
        fig_wash.update_layout(height=350)
        st.plotly_chart(fig_wash, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Impact analysis
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">WASH Impact on Malnutrition</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_water_impact = px.scatter(district_df, x='Water_Access', y='Stunting',
                                     text='District', title='Water Access vs Stunting Rate',
                                     trendline='ols', size='Stunting')
        fig_water_impact.update_layout(height=350)
        st.plotly_chart(fig_water_impact, use_container_width=True)
    
    with col2:
        fig_health_impact = px.scatter(district_df, x='Health_Facility_Dist_KM', y='Stunting',
                                      text='District', title='Distance to Health Facility vs Stunting',
                                      trendline='ols', size='Stunting')
        fig_health_impact.update_layout(height=350)
        st.plotly_chart(fig_health_impact, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

elif page == "📈 Analytics":
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Predictive Analytics & Root Cause Analysis</div>', unsafe_allow_html=True)
    
    # Correlation analysis
    st.subheader("Key Factors Influencing Malnutrition")
    
    factors_df = pd.DataFrame({
        'Factor': ['Poverty Rate', 'Food Insecurity', 'Water Access', 'Mother Education', 
                   'Sanitation Access', 'Dietary Diversity', 'Distance to Health Facility', 'Household Income'],
        'Correlation_with_Stunting': [0.85, 0.78, -0.72, -0.68, -0.65, -0.62, 0.58, -0.71],
        'Impact_Level': ['Very High', 'Very High', 'High', 'High', 'High', 'High', 'Medium', 'High']
    })
    
    fig_factors = px.bar(factors_df, x='Correlation_with_Stunting', y='Factor',
                        orientation='h', title='Correlation with Stunting Rate',
                        color='Impact_Level', 
                        color_discrete_map={'Very High': '#e74c3c', 'High': '#f39c12', 'Medium': '#3498db'})
    fig_factors.update_layout(height=400)
    st.plotly_chart(fig_factors, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Multi-factor analysis
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Multi-Factor Risk Assessment</div>', unsafe_allow_html=True)
        
        # Create risk score
        district_df['Risk_Score'] = (
            district_df['Stunting'] * 0.3 +
            district_df['Poverty_Rate'] * 0.25 +
            district_df['Food_Insecurity'] * 0.2 +
            (100 - district_df['Water_Access']) * 0.15 +
            (100 - district_df['Mother_Education_Secondary']) * 0.1
        )
        
        fig_risk = px.bar(district_df.sort_values('Risk_Score', ascending=False),
                         x='District', y='Risk_Score',
                         title='Composite Risk Score by District',
                         color='Risk_Score',
                         color_continuous_scale='RdYlGn_r')
        fig_risk.update_layout(height=350, xaxis_tickangle=-45)
        st.plotly_chart(fig_risk, use_container_width=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Intervention Priority Matrix</div>', unsafe_allow_html=True)
        
        fig_matrix = px.scatter(district_df, x='Risk_Score', y='Poverty_Rate',
                               text='District', title='Risk vs Poverty Rate',
                               size='Stunting', color='Poverty_Rate',
                               color_continuous_scale='Reds')
        fig_matrix.add_hline(y=district_df['Poverty_Rate'].median(), 
                            line_dash="dash", line_color="gray")
        fig_matrix.add_vline(x=district_df['Risk_Score'].median(), 
                            line_dash="dash", line_color="gray")
        fig_matrix.update_layout(height=350)
        st.plotly_chart(fig_matrix, use_container_width=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Recommended interventions
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Recommended Interventions by Priority</div>', unsafe_allow_html=True)
    
    interventions_df = pd.DataFrame({
        'Intervention': ['Poverty Reduction Programs', 'Food Security & Kitchen Gardens', 
                        'Clean Water Infrastructure', 'Nutrition Education for Mothers',
                        'Improved Sanitation Facilities', 'Biofortified Crop Distribution',
                        'Mobile Health Clinics', 'School Feeding Programs'],
        'Expected_Impact': [9.2, 8.5, 8.8, 7.9, 7.5, 8.2, 6.8, 7.2],
        'Cost_Million_USD': [15.5, 3.2, 12.8, 1.5, 8.5, 2.8, 5.5, 6.2],
        'Implementation_Time_Months': [24, 12, 18, 6, 15, 9, 12, 12],
        'Priority_Districts': [8, 10, 6, 12, 7, 9, 8, 10]
    })
    
    fig_interventions = px.scatter(interventions_df, x='Cost_Million_USD', y='Expected_Impact',
                                  text='Intervention', size='Priority_Districts',
                                  color='Implementation_Time_Months',
                                  title='Cost-Benefit Analysis of Interventions',
                                  color_continuous_scale='RdYlGn_r')
    fig_interventions.update_traces(textposition='top center')
    fig_interventions.update_layout(height=450)
    st.plotly_chart(fig_interventions, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Policy brief section
    st.markdown('<div class="section-card" style="background: linear-gradient(135deg, #fff5eb 0%, #ffe5d9 100%); border-left: 4px solid #f39c12;">', unsafe_allow_html=True)
    st.markdown("""
    <h3 style="color: #d68910; margin-bottom: 15px;">📋 Short Policy Brief: Priority Actions</h3>
    <div style="color: #34495e; line-height: 1.8;">
        <p><strong>Immediate Actions (0-6 months):</strong></p>
        <ul>
            <li>Launch intensive nutrition education programs targeting mothers in Nyamagabe, Nyaruguru, and Gakenke districts</li>
            <li>Scale up Vitamin A supplementation coverage to 95%+ in all high-risk districts</li>
            <li>Distribute biofortified crop seeds for the next planting season</li>
        </ul>
        
        <p><strong>Short-term Interventions (6-18 months):</strong></p>
        <ul>
            <li>Establish 500+ kitchen gardens in food-insecure households</li>
            <li>Deploy mobile health clinics to districts with >7km average distance to health facilities</li>
            <li>Implement school feeding programs in 100+ primary schools in high-risk zones</li>
        </ul>
        
        <p><strong>Medium-term Strategies (18-36 months):</strong></p>
        <ul>
            <li>Invest in clean water infrastructure in districts with <75% access</li>
            <li>Integrate poverty reduction programs with agricultural development initiatives</li>
            <li>Strengthen sanitation facilities in rural communities</li>
        </ul>
        
        <p><strong>Expected Outcomes:</strong> Reduction of stunting rates by 8-10 percentage points within 3 years, 
        with particular focus on bringing Southern Rwanda districts below the 35% threshold.</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# Footer
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("""
<div style="text-align: center; color: #95a5a6; font-size: 0.85rem; padding: 25px; background: white; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.05);">
    <strong>Data Sources:</strong> Ministry of Health (DHS 2019-20) | NISR (EICV5) | MINAGRI | WFP Rwanda | FAO Rwanda<br>
    <strong>Last Updated:</strong> October 2025 | <strong>Hackathon Track:</strong> Ending Hidden Hunger
</div>
""", unsafe_allow_html=True)