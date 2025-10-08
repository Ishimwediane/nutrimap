import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Rwanda Nutrition at a Glance",
    page_icon="🇷🇼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS matching the European template
st.markdown("""
<style>
    /* Main background */
    .main {
        background: linear-gradient(135deg, #f0f4f8 0%, #f7f9fc 100%);
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #314C5B 0%, #314C5B 100%); /* user requested #314C5B */
    }
    
    [data-testid="stSidebar"] .css-1d391kg {
        padding-top: 2rem;
    }
    
    /* Header styling */
    .dashboard-header {
        background: white;
        padding: 25px 35px;
        border-radius: 15px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        margin-bottom: 30px;
        border-bottom: 3px solid #3498db;
    }
    
    /* Metric cards */
    .metric-card {
        background: white;
        padding: 25px;
        border-radius: 12px;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.06);
        border-left: 4px solid #3498db;
        height: 100%;
        transition: transform 0.2s;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.12);
    }
    
    .metric-value {
        font-size: 2.8rem;
        font-weight: 700;
        color: #2c3e50;
        margin: 10px 0;
    }
    
    .metric-label {
        font-size: 0.85rem;
        color: #7f8c8d;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        font-weight: 600;
    }
    
    .metric-change {
        font-size: 0.85rem;
        padding: 5px 12px;
        border-radius: 20px;
        display: inline-block;
        margin-top: 8px;
        font-weight: 600;
    }
    
    .change-positive {
        background: #d5f4e6;
        color: #27ae60;
    }
    
    .change-negative {
        background: #fadbd8;
        color: #e74c3c;
    }
    
    /* Section styling */
    .section-card {
        background: white;
        padding: 30px;
        border-radius: 12px;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.06);
        margin-bottom: 25px;
    }
    
    .section-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #2c3e50;
        margin-bottom: 25px;
        padding-bottom: 12px;
        border-bottom: 2px solid #ecf0f1;
    }
    
    /* Progress bars */
    .progress-item {
        margin-bottom: 20px;
    }
    
    .progress-label {
        display: flex;
        justify-content: space-between;
        margin-bottom: 10px;
        font-size: 0.9rem;
        color: #34495e;
        font-weight: 600;
    }
    
    .progress-bar-container {
        background: #ecf0f1;
        height: 10px;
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
        background: linear-gradient(135deg, #ebf5fb 0%, #d6eaf8 100%);
        padding: 18px;
        border-radius: 12px;
        margin-bottom: 12px;
        border-left: 4px solid #3498db;
        transition: all 0.3s;
    }
    
    .district-card:hover {
        transform: translateX(8px);
        box-shadow: 0 4px 15px rgba(52, 152, 219, 0.2);
    }
    
    .district-name {
        font-weight: 700;
        color: #2c3e50;
        font-size: 1.05rem;
    }
    
    /* Icon styling */
    .metric-icon {
        font-size: 2.5rem;
        opacity: 0.15;
    }
    
    /* Nav button styling */
    .nav-button {
        background: rgba(255, 255, 255, 0.1);
        border: none;
        border-radius: 10px;
        padding: 15px;
        margin: 8px 0;
        color: white;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s;
        width: 100%;
        text-align: left;
    }
    
    .nav-button:hover {
        background: rgba(255, 255, 255, 0.2);
        transform: translateX(5px);
    }
    
    .nav-button.active {
        background: #3498db;
        border-left: 4px solid white;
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
    district_data = pd.DataFrame({
        'District': ['Nyamagabe', 'Nyaruguru', 'Gakenke', 'Ngororero', 'Nyamasheke', 
                     'Muhanga', 'Kamonyi', 'Kigali', 'Musanze', 'Rubavu',
                     'Bugesera', 'Gatsibo', 'Kayonza', 'Kirehe', 'Rwamagana'],
        'Stunting': [45.2, 43.8, 42.1, 40.5, 39.8, 36.2, 35.8, 28.3, 32.1, 33.5,
                     37.8, 39.2, 38.5, 41.2, 36.9],
        'Wasting': [3.8, 3.2, 2.9, 2.5, 2.8, 2.1, 2.0, 1.5, 1.8, 2.2,
                    2.6, 2.9, 2.7, 3.1, 2.4],
        'Anemia': [42.1, 40.5, 38.9, 37.2, 36.8, 34.5, 33.9, 28.1, 30.5, 31.8,
                   35.2, 37.8, 36.4, 39.1, 34.8],
        'Underweight': [15.2, 14.8, 13.1, 12.5, 12.8, 10.1, 9.8, 7.3, 8.5, 9.2,
                        11.8, 13.2, 12.5, 14.1, 10.9],
        'Poverty_Rate': [56.3, 51.2, 48.7, 45.3, 44.1, 38.2, 36.8, 16.8, 28.3, 32.1,
                         42.5, 46.8, 44.2, 49.5, 40.1],
        'Water_Access': [68.5, 71.2, 74.8, 76.5, 73.2, 82.1, 83.5, 94.2, 88.5, 85.3,
                         78.2, 75.5, 77.8, 72.3, 80.5],
        'Sanitation_Access': [72.3, 75.1, 78.5, 80.2, 76.8, 85.5, 87.2, 96.5, 91.2, 88.7,
                              82.1, 79.3, 81.5, 76.8, 84.2],
        'Vit_A_Coverage': [82.5, 79.2, 85.8, 87.5, 84.2, 89.1, 91.5, 95.2, 93.5, 90.3,
                          86.2, 83.5, 85.8, 81.3, 88.5],
        'Immunization': [88.5, 85.2, 91.8, 92.5, 89.2, 94.1, 96.5, 98.2, 97.5, 95.3,
                        92.2, 89.5, 91.8, 87.3, 94.5],
        'Food_Insecurity': [28.5, 26.8, 24.2, 22.5, 23.8, 18.9, 17.2, 8.5, 12.3, 15.8,
                           21.5, 23.8, 22.1, 25.9, 19.8],
        'Dietary_Diversity': [4.2, 4.5, 5.1, 5.5, 5.2, 6.8, 7.1, 8.5, 7.5, 6.9,
                             5.9, 5.2, 5.7, 4.8, 6.5],
        'Mother_Education_Secondary': [35.2, 38.5, 42.3, 45.8, 41.2, 52.1, 55.8, 78.5, 62.3, 58.7,
                                       48.5, 42.8, 46.5, 38.9, 51.2],
        'Avg_Income_USD': [850, 920, 1050, 1180, 1020, 1450, 1520, 2850, 1850, 1680,
                          1150, 1020, 1180, 920, 1380],
        'Population_U5': [85200, 78500, 72300, 68500, 71200, 58300, 55800, 125000, 82500, 88300,
                         69500, 75800, 71200, 79800, 62500],
        'Health_Facility_Dist_KM': [8.5, 7.8, 6.2, 5.8, 7.2, 4.5, 4.2, 2.1, 3.5, 4.8,
                                    6.8, 7.5, 6.9, 8.2, 5.5],
        'Lat': [-2.45, -2.58, -1.68, -1.88, -2.32, -2.08, -2.02, -1.95, -1.50, -1.68,
                -2.20, -1.52, -1.88, -2.12, -1.98],
        'Lon': [29.51, 29.33, 29.77, 29.53, 29.12, 29.75, 29.91, 30.06, 29.63, 29.27,
                30.15, 30.42, 30.52, 30.62, 30.43]
    })
    
    trend_data = pd.DataFrame({
        'Year': [2015, 2017, 2019, 2021, 2023],
        'Stunting': [44.3, 42.1, 40.5, 39.2, 38.2],
        'Wasting': [3.5, 3.0, 2.8, 2.6, 2.4],
        'Anemia': [38.2, 37.5, 37.1, 36.8, 36.5],
        'Food_Insecurity': [28.5, 26.2, 24.8, 23.1, 21.8],
        'Dietary_Diversity': [5.2, 5.6, 6.1, 6.5, 6.8]
    })
    
    return district_data, trend_data

district_df, trend_df = load_data()

# Ensure sidebar_page exists in session state so the sidebar radio has a default
if 'sidebar_page' not in st.session_state:
    st.session_state['sidebar_page'] = "🏠 Overview"
# Remove any leftover top_nav key (from previous iterations) to avoid empty-label warnings
if 'top_nav' in st.session_state:
    try:
        del st.session_state['top_nav']
    except Exception:
        pass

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
    
    # Replace radio navigation with clickable icon links (buttons) so each looks like a nav link
    # We'll render a vertical list of buttons; when clicked they set the session_state['sidebar_page']
    nav_items = [
        ("🏠 Overview", "Overview"),
        ("📊 Demographics", "Demographics"),
        ("💰 Socioeconomic", "Socioeconomic"),
        ("🌾 Agriculture", "Agriculture"),
        ("🌍 Environment", "Environment"),
        ("📈 Analytics", "Analytics")
    ]

    # current page (fallback to existing session value)
    current = st.session_state.get('sidebar_page', "🏠 Overview")

    for emoji_label, plain_label in nav_items:
        label = f"{emoji_label}  {plain_label}"
        # Use button; when clicked, update the session state and rerun
        if st.button(label, key=f"nav_{plain_label}"):
            st.session_state['sidebar_page'] = emoji_label
            # Immediately set current so subsequent buttons render correctly in this run
            current = emoji_label

    # visually separate nav and controls
    st.markdown("<hr style='border: 1px solid rgba(255,255,255,0.1); margin: 14px 0;'>", unsafe_allow_html=True)
    # Add indicator selector so users can click/select which metric to view on the map
    st.markdown("<br>", unsafe_allow_html=True)
    indicator = st.selectbox(
        "Select indicator to view on map",
        options=[
            'Stunting', 'Wasting', 'Anemia', 'Underweight', 'Poverty_Rate',
            'Water_Access', 'Sanitation_Access', 'Vit_A_Coverage', 'Immunization',
            'Food_Insecurity', 'Dietary_Diversity'
        ],
        index=0
    )

    # Allow user to highlight a district (makes it clickable/quick to focus)
    highlight_district = st.selectbox(
        "Highlight district (optional)",
        options=['None'] + district_df['District'].tolist(),
        index=0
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
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    st.markdown("""
    <div style="position: fixed; bottom: 20px; color: rgba(255,255,255,0.5); font-size: 0.75rem;">
        <p>ℹ️ About</p>
        <p>🔍 Search</p>
        <p>⚙️ Settings</p>
    </div>
    """, unsafe_allow_html=True)

# central page variable: read from the sidebar radio so navigation happens on the left
page = st.session_state.get('sidebar_page', "🏠 Overview")

# Header
st.markdown("""
<div class="dashboard-header">
    <h1 style="color: #2c3e50; margin: 0; font-size: 1.9rem; display: flex; align-items: center; gap: 15px;">
        <span style="font-size: 2.5rem;">📊</span>
        Rwanda at a Glance 
        <span style="color: #7f8c8d; font-size: 1.1rem; font-weight: 400; margin-left: 10px;">- Where Rwanda Stands Today</span>
    </h1>
</div>
""", unsafe_allow_html=True)

if page == "🏠 Overview":
    # Key Metrics Cards
    col1, col2, col3, col4 = st.columns(4)

    metrics = [
        {"label": "Stunting Rate Avg", "value": "38.2%", "change": "▼ -6.1%", "compare": "△ 2023 vs 2015", "icon": "📊", "negative": False},
        {"label": "Dietary Diversity", "value": "6.8/10", "change": "▲ +1.6", "compare": "△ 2023 vs 2015", "icon": "🍎", "negative": False},
        {"label": "Anemia Prevalence", "value": "36.5%", "change": "▼ -1.7%", "compare": "△ 2023 vs 2015", "icon": "💊", "negative": False},
        {"label": "Total Population U5", "value": "1.18M", "change": "▲ +2.3%", "compare": "△ 2023 vs 2015", "icon": "👶", "negative": False}
    ]

    for col, metric in zip([col1, col2, col3, col4], metrics):
        with col:
            change_class = "change-positive" if not metric["negative"] else "change-negative"
            st.markdown(f"""
            <div class="metric-card">
                <div style="display: flex; justify-content: space-between; align-items: start;">
                    <div class="metric-label">{metric["label"]}</div>
                    <div class="metric-icon">{metric["icon"]}</div>
                </div>
                <div class="metric-value">{metric["value"]}</div>
                <div class="metric-change {change_class}">{metric["change"]}</div>
                <div style="color: #95a5a6; font-size: 0.75rem; margin-top: 8px;">{metric["compare"]}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Main content area
    col_main, col_sidebar = st.columns([2.5, 1])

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
                    <span><strong>{intervention['name']}</strong></span>
                    <span style="color: #3498db; font-weight: 700;">{intervention['value']}%</span>
                </div>
                <div class="progress-bar-container">
                    <div class="progress-bar-fill" style="width: {intervention['value']}%"></div>
                </div>
                <div style="color: #27ae60; font-size: 0.75rem; margin-top: 6px; font-weight: 600;">▲ {intervention['change']}% improvement</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Map section
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Geographic Distribution - Malnutrition Hotspots</div>', unsafe_allow_html=True)
        
        # Use the indicator selected in the sidebar for coloring and sizing
        color_col = indicator if indicator in district_df.columns else 'Stunting'
        size_col = indicator if indicator in district_df.select_dtypes(include=[np.number]).columns else 'Stunting'

        # Prepare hover data formatting
        hover_data = {
            'Stunting': ':.1f',
            'Wasting': ':.1f',
            'Anemia': ':.1f',
            'Population_U5': ':,',
            'Lat': False,
            'Lon': False
        }

        fig_map = px.scatter_geo(
            district_df,
            lat='Lat',
            lon='Lon',
            color=color_col,
            size=size_col,
            hover_name='District',
            hover_data=hover_data,
            color_continuous_scale=[[0, '#d5f4e6'], [0.5, '#52c41a'], [0.7, '#faad14'], [1, '#ff4d4f']],
            height=450
        )

        # If user selected a district to highlight, adjust marker appearance
        if highlight_district and highlight_district != 'None':
            # increase size and change marker symbol/color for the highlighted district
            sel_idx = district_df.index[district_df['District'] == highlight_district].tolist()
            if sel_idx:
                idx = sel_idx[0]
                # create a copy of coordinates and sizes to overlay highlighted marker
                highlight_row = district_df.loc[[idx]]
                fig_map.add_trace(go.Scattergeo(
                    lat=highlight_row['Lat'],
                    lon=highlight_row['Lon'],
                    text=highlight_row['District'],
                    mode='markers+text',
                    marker=dict(size=20, color='#ff4d4f', line=dict(width=2, color='white')),
                    showlegend=False,
                    hoverinfo='text'
                ))
        
        fig_map.update_geos(
            center=dict(lat=-2.0, lon=29.8),
            projection_scale=50,
            visible=False,
            bgcolor='rgba(0,0,0,0)'
        )
        
        fig_map.update_layout(
            margin=dict(l=0, r=0, t=0, b=0),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            coloraxis_colorbar=dict(
                title="Stunting %",
                thickness=18,
                len=0.7
            )
        )
        
        st.plotly_chart(fig_map, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_sidebar:
        # Outstanding Districts
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Outstanding Districts</div>', unsafe_allow_html=True)
        
        top_districts = district_df.nsmallest(3, 'Stunting')[['District', 'Stunting']]
        
        flags = ["🟢", "🔵", "🟡"]
        for idx, (_, row) in enumerate(top_districts.iterrows()):
            performance = 100 - row['Stunting']
            st.markdown(f"""
            <div class="district-card">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <div style="font-size: 1.8rem; margin-bottom: 5px;">{flags[idx]}</div>
                        <div class="district-name">{row['District']}</div>
                    </div>
                    <div style="text-align: right;">
                        <div style="font-size: 1.6rem; font-weight: 700; color: #3498db;">{row['Stunting']:.1f}%</div>
                        <div style="font-size: 0.75rem; color: #7f8c8d;">stunting</div>
                    </div>
                </div>
                <div style="width: 100%; background: #ecf0f1; height: 6px; border-radius: 3px; margin-top: 12px;">
                    <div style="width: {performance}%; background: linear-gradient(90deg, #27ae60 0%, #229954 100%); height: 100%; border-radius: 3px;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Risk Districts
        st.markdown('<div class="section-card" style="background: #fff5f5;">', unsafe_allow_html=True)
        st.markdown('<div class="section-title" style="color: #e74c3c;">⚠️ High Risk Districts</div>', unsafe_allow_html=True)
        
        risk_districts = district_df.nlargest(3, 'Stunting')[['District', 'Stunting']]
        
        for idx, (_, row) in enumerate(risk_districts.iterrows()):
            st.markdown(f"""
            <div style="background: #fadbd8; padding: 12px; border-radius: 8px; margin-bottom: 10px; border-left: 4px solid #e74c3c;">
                <div style="display: flex; justify-content: space-between;">
                    <strong style="color: #c0392b;">{row['District']}</strong>
                    <span style="color: #e74c3c; font-weight: 700;">{row['Stunting']:.1f}%</span>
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
        line=dict(color='#3498db', width=4),
        marker=dict(size=12, color='#3498db', line=dict(color='white', width=2)),
        fill='tonexty',
        fillcolor='rgba(52, 152, 219, 0.1)'
    ))

    fig_trend.update_layout(
        xaxis_title="",
        yaxis_title="Percentage (%)",
        yaxis_range=[30, 50],
        plot_bgcolor='rgba(236, 240, 241, 0.3)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=350,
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
        font=dict(color="white", size=11),
        borderpad=6
    )
    
    fig_trend.add_annotation(
        x=2023, y=trend_df[trend_df['Year']==2023]['Stunting'].values[0],
        text="38.2%",
        showarrow=True,
        arrowhead=2,
        bgcolor="#27ae60",
        font=dict(color="white", size=11),
        borderpad=6
    )

    st.plotly_chart(fig_trend, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Context box
    st.markdown("""
    <div class="section-card" style="background: linear-gradient(135deg, #ebf5fb 0%, #d6eaf8 100%); border-left: 4px solid #3498db;">
        <div style="display: flex; gap: 25px; align-items: center;">
            <div style="font-size: 4rem;">🇷🇼</div>
            <div>
                <h3 style="color: #2c3e50; margin: 0 0 10px 0;">Regional Context</h3>
                <p style="color: #34495e; font-size: 0.95rem; line-height: 1.7; margin: 0;">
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
            fig7 = px.bar(filtered_df, x='District', y='Population_U5',
                         title='Population Under 5 Years',
                         color='Population_U5',
                         color_continuous_scale='Purples')
            fig7.update_layout(height=350)
            st.plotly_chart(fig7, use_container_width=True)
        
        with col2:
            fig8 = px.scatter(filtered_df, x='Population_U5', y='Stunting',
                             text='District', title='Population U5 vs Stunting Rate',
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
                                size='Population_U5', color='Stunting',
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
                                 size='Population_U5', color='Dietary_Diversity')
        fig_scatter1.update_layout(height=350)
        st.plotly_chart(fig_scatter1, use_container_width=True)
    
    with col4:
        fig_scatter2 = px.scatter(district_df, x='Dietary_Diversity', y='Anemia',
                                 text='District', title='Dietary Diversity vs Anemia',
                                 size='Population_U5', color='Stunting')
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
                             size='Population_U5', color='Stunting')
        fig_wash.update_layout(height=350)
        st.plotly_chart(fig_wash, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Impact analysis
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">WASH Impact on Malnutrition</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Use trendline='ols' only when statsmodels is available; otherwise overlay a simple numpy fit
        try:
            import statsmodels
            have_statsmodels = True
        except Exception:
            have_statsmodels = False

        if have_statsmodels:
            fig_water_impact = px.scatter(district_df, x='Water_Access', y='Stunting',
                                         text='District', title='Water Access vs Stunting Rate',
                                         trendline='ols', size='Population_U5')
        else:
            fig_water_impact = px.scatter(district_df, x='Water_Access', y='Stunting',
                                         text='District', title='Water Access vs Stunting Rate',
                                         size='Population_U5')
            # compute linear fit and add as a trace
            z = np.polyfit(district_df['Water_Access'], district_df['Stunting'], 1)
            p = np.poly1d(z)
            xs = np.linspace(district_df['Water_Access'].min(), district_df['Water_Access'].max(), 50)
            fig_water_impact.add_traces(go.Scatter(x=xs, y=p(xs), mode='lines', name='Linear fit', line=dict(color='red')))
        fig_water_impact.update_layout(height=350)
        st.plotly_chart(fig_water_impact, use_container_width=True)
    
    with col2:
        if have_statsmodels:
            fig_health_impact = px.scatter(district_df, x='Health_Facility_Dist_KM', y='Stunting',
                                          text='District', title='Distance to Health Facility vs Stunting',
                                          trendline='ols', size='Population_U5')
        else:
            fig_health_impact = px.scatter(district_df, x='Health_Facility_Dist_KM', y='Stunting',
                                          text='District', title='Distance to Health Facility vs Stunting',
                                          size='Population_U5')
            z2 = np.polyfit(district_df['Health_Facility_Dist_KM'], district_df['Stunting'], 1)
            p2 = np.poly1d(z2)
            xs2 = np.linspace(district_df['Health_Facility_Dist_KM'].min(), district_df['Health_Facility_Dist_KM'].max(), 50)
            fig_health_impact.add_traces(go.Scatter(x=xs2, y=p2(xs2), mode='lines', name='Linear fit', line=dict(color='red')))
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
        
        fig_matrix = px.scatter(district_df, x='Risk_Score', y='Population_U5',
                               text='District', title='Risk vs Population Under 5',
                               size='Stunting', color='Poverty_Rate',
                               color_continuous_scale='Reds')
        fig_matrix.add_hline(y=district_df['Population_U5'].median(), 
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