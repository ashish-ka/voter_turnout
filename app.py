"""
Voter Turnout Dashboard - India General Elections (2014, 2019, 2024)
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================
# PAGE CONFIGURATION
# ============================================================
st.set_page_config(
    page_title="Voter Turnout Dashboard",
    page_icon="🗳️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# COLOR SCHEME (Colorblind-friendly: Blue/Orange)
# ============================================================
COLORS = {
    'primary': '#1E88E5',        # Bold blue for 2024 / primary
    'secondary': '#FF8F00',      # Orange for contrast
    'tertiary': '#43A047',       # Green for third category
    'context_dark': '#757575',   # Grey for 2019
    'context_light': '#BDBDBD',  # Light grey for 2014
    'male': '#1E88E5',           # Blue for male
    'female': '#FF8F00',         # Orange for female
    'other': '#43A047',          # Green for other
}

YEAR_COLORS = {
    2014: COLORS['context_light'],
    2019: COLORS['context_dark'],
    2024: COLORS['primary']
}

# ============================================================
# MINIMAL CSS - Let Streamlit handle theming
# ============================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=DM+Serif+Display&display=swap');
    
    /* Reduce top padding */
    .block-container {
        padding-top: 1rem !important;
    }
    
    .metric-card {
        background: var(--secondary-background-color);
        border-radius: 16px;
        padding: 1.5rem;
        text-align: center;
        border: 1px solid var(--border-color, rgba(128,128,128,0.2));
    }
    
    .metric-value {
        font-family: 'DM Serif Display', serif;
        font-size: 2.5rem;
        font-weight: 700;
        color: #1E88E5;
        line-height: 1.1;
    }
    
    .metric-label {
        font-family: 'DM Sans', sans-serif;
        font-size: 0.9rem;
        opacity: 0.8;
        margin-top: 0.5rem;
    }
    
    .metric-delta {
        font-family: 'DM Sans', sans-serif;
        font-size: 0.85rem;
        margin-top: 0.25rem;
    }
    
    .delta-positive { color: #43A047; }
    .delta-negative { color: #E53935; }
    
    /* Category-colored text */
    .text-male { color: #1E88E5; font-weight: 600; }
    .text-female { color: #FF8F00; font-weight: 600; }
    .text-2024 { color: #1E88E5; font-weight: 600; }
    .text-2019 { color: #616161; font-weight: 600; }
    .text-2014 { color: #9E9E9E; font-weight: 600; }
    .text-south { color: #1E88E5; font-weight: 600; }
    .text-north { color: #FF8F00; font-weight: 600; }
    
    .insight-box {
        background: linear-gradient(135deg, #2D3436 0%, #1a1a2e 100%);
        border-radius: 12px;
        padding: 1.25rem;
        color: #E0E0E0;
        margin: 1rem 0;
        border: 1px solid rgba(255,255,255,0.1);
    }
    
    /* Push second column content up */
    .insight-box-top {
        background: linear-gradient(135deg, #2D3436 0%, #1a1a2e 100%);
        border-radius: 12px;
        padding: 1.25rem;
        color: #E0E0E0;
        margin-top: -1.5rem;
        margin-bottom: 1rem;
        border: 1px solid rgba(255,255,255,0.1);
    }
    
    .insight-box-top .insight-text,
    .insight-box .insight-text {
        font-size: 0.95rem;
        line-height: 1.6;
    }

    .insight-title {
        font-family: 'DM Sans', sans-serif;
        font-weight: 600;
        font-size: 0.9rem;
        color: #BDBDBD;
        margin-bottom: 0.5rem;
    }

    .insight-text {
        font-family: 'DM Sans', sans-serif;
        font-size: 1rem;
        line-height: 1.5;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# DATA LOADING
# ============================================================
@st.cache_data
def load_data():
    df = pd.read_csv('final_dataset.csv')
    return df


df = load_data()

# ============================================================
# SIDEBAR - Selection Features (Drill-down) with Dropdowns
# ============================================================
st.sidebar.markdown("## 🗳️ Dashboard Filters")

# Reset Filters Button
if st.sidebar.button("🔄 Reset All Filters", use_container_width=True):
    st.session_state.clear()
    st.rerun()

st.sidebar.markdown("---")

# Region filter - Dropdown
region_options = ['All Regions', 'North', 'South']
selected_region = st.sidebar.selectbox(
    "Select Region",
    options=region_options,
    index=0,
    key='region_filter'
)

# Determine selected regions for filtering
if selected_region == 'All Regions':
    selected_regions = ['North', 'South']
else:
    selected_regions = [selected_region]

# State filter - Dropdown (dynamic based on region)
available_states = sorted(df[df['region'].isin(selected_regions)]['state'].unique().tolist())
state_options = ['All States'] + available_states
selected_state = st.sidebar.selectbox(
    "Select State",
    options=state_options,
    index=0,
    key='state_filter'
)

if selected_state == 'All States':
    selected_states = available_states
else:
    selected_states = [selected_state]

# Constituency filter - Dropdown (dynamic based on state)
available_pcs = sorted(df[df['state'].isin(selected_states)]['pc_name'].unique().tolist())
pc_options = ['All Constituencies'] + available_pcs
selected_pc = st.sidebar.selectbox(
    "Select Constituency",
    options=pc_options,
    index=0,
    key='pc_filter'
)

if selected_pc == 'All Constituencies':
    selected_pcs = available_pcs
else:
    selected_pcs = [selected_pc]

# Always include all years
selected_years = [2014, 2019, 2024]

# Filter data
filtered_df = df[
    (df['region'].isin(selected_regions)) &
    (df['state'].isin(selected_states)) &
    (df['pc_name'].isin(selected_pcs)) &
    (df['year'].isin(selected_years))
]

st.sidebar.markdown("---")
st.sidebar.info(f"**Showing:** {len(filtered_df)} records\n\n**Constituencies:** {filtered_df['pc_name'].nunique()}")

# ============================================================
# MAIN CONTENT
# ============================================================

# Header
st.title("🗳️ India Voter Turnout Analysis")
st.caption("Tracking Electoral Participation Across 10 Constituencies (2014 – 2024)")

# ============================================================
# KEY METRICS ROW
# ============================================================
if len(filtered_df) > 0:
    # Calculate aggregate metrics
    agg_by_year = filtered_df.groupby('year').agg({
        'total_voters': 'sum',
        'total_electors': 'sum'
    }).reset_index()
    agg_by_year['overall_turnout'] = (agg_by_year['total_voters'] / agg_by_year['total_electors'] * 100)
    
    # Get latest and previous year data
    years_sorted = sorted(agg_by_year['year'].tolist())
    
    col1, col2, col3, col4 = st.columns(4)
    
    if 2024 in years_sorted:
        latest = agg_by_year[agg_by_year['year'] == 2024].iloc[0]
        latest_turnout = latest['overall_turnout']
        
        # Calculate change from 2019
        if 2019 in years_sorted:
            prev = agg_by_year[agg_by_year['year'] == 2019].iloc[0]
            delta = latest_turnout - prev['overall_turnout']
            delta_class = "delta-positive" if delta > 0 else "delta-negative"
            delta_sign = "+" if delta > 0 else ""
            delta_html = f'<div class="metric-delta {delta_class}">{delta_sign}{delta:.1f}% vs 2019</div>'
        else:
            delta_html = ""
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{latest_turnout:.1f}%</div>
                <div class="metric-label">2024 Overall Turnout</div>
                {delta_html}
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        total_voters_2024 = filtered_df[filtered_df['year'] == 2024]['total_voters'].sum() if 2024 in years_sorted else 0
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{total_voters_2024/1e6:.1f}M</div>
            <div class="metric-label">Total Voters (2024)</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        constituencies = filtered_df['pc_name'].nunique()
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{constituencies}</div>
            <div class="metric-label">Constituencies Analyzed</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        # Gender gap calculation for 2024
        if 2024 in years_sorted:
            df_2024 = filtered_df[filtered_df['year'] == 2024]
            male_turnout = (df_2024['male_voters'].sum() / df_2024['male_electors'].sum() * 100)
            female_turnout = (df_2024['female_voters'].sum() / df_2024['female_electors'].sum() * 100)
            gender_gap = female_turnout - male_turnout
            gap_color = "#43A047" if gender_gap > 0 else "#E53935"
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value" style="color: {gap_color};">{gender_gap:+.1f}%</div>
                <div class="metric-label">Gender Gap (F-M) 2024</div>
            </div>
            """, unsafe_allow_html=True)

st.divider()

# ============================================================
# TAB NAVIGATION
# ============================================================
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Turnout Over Time", 
    "🗺️ Constituency View",
    "🇮🇳 Regional Comparison",
    "🎬 Animation"
])

# ============================================================
# TAB 1: VOTER TURNOUT OVER TIME (Line Graph)
# ============================================================
with tab1:
    # Sub-tabs for granular control
    subtab_overall, subtab_segments = st.tabs(["Overall Trend", "Gender & Region Trends"])
    
    with subtab_overall:
        st.subheader("Overall Voter Turnout has decreased slightly over the past decade")
        st.caption("Aggregate turnout percentage across selected constituencies")
        
        # Aggregate data by year
        time_agg = filtered_df.groupby('year').agg({
            'total_voters': 'sum',
            'total_electors': 'sum',
            'male_voters': 'sum',
            'female_voters': 'sum',
            'male_electors': 'sum',
            'female_electors': 'sum'
        }).reset_index()
        time_agg['overall_turnout'] = time_agg['total_voters'] / time_agg['total_electors'] * 100
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Create line chart
            fig_time = go.Figure()
            
            for idx, row in time_agg.iterrows():
                year = row['year']
                color = YEAR_COLORS.get(year, COLORS['context_dark'])
                
                fig_time.add_trace(go.Scatter(
                    x=[year],
                    y=[row['overall_turnout']],
                    mode='markers+text',
                    marker=dict(
                        size=20 if year == 2024 else 14,
                        color=color,
                        line=dict(width=2, color='white')
                    ),
                    text=[f"{row['overall_turnout']:.1f}%"],
                    textposition='top center',
                    textfont=dict(
                        size=14 if year == 2024 else 12,
                        color=color,
                        family="DM Sans"
                    ),
                    name=str(year),
                    showlegend=False
                ))
            
            # Add connecting line
            fig_time.add_trace(go.Scatter(
                x=time_agg['year'],
                y=time_agg['overall_turnout'],
                mode='lines',
                line=dict(color=COLORS['context_dark'], width=2, dash='dot'),
                showlegend=False
            ))
            
            fig_time.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="DM Sans"),
                xaxis=dict(
                    tickvals=[2014, 2019, 2024],
                    ticktext=['2014', '2019', '2024'],
                    showgrid=False,
                    showline=True,
                    linecolor='rgba(128,128,128,0.3)',
                    title=None
                ),
                yaxis=dict(
                    range=[0, 100],
                    showgrid=True,
                    gridcolor='rgba(128,128,128,0.1)',
                    showline=False,
                    title="Turnout %",
                    ticksuffix="%"
                ),
                margin=dict(l=60, r=40, t=40, b=60),
                height=400
            )
            
            st.plotly_chart(fig_time, use_container_width=True)
        
        with col2:
            # Insight box
            if len(time_agg) >= 2:
                change_2014_2024 = time_agg[time_agg['year'] == 2024]['overall_turnout'].values[0] - time_agg[time_agg['year'] == 2014]['overall_turnout'].values[0] if 2024 in time_agg['year'].values and 2014 in time_agg['year'].values else 0
                change_color = "#4CAF50" if change_2014_2024 > 0 else "#F44336"
                
                st.markdown(f"""
                <div class="insight-box-top">
                    <div class="insight-title">📊 KEY INSIGHT</div>
                    <div class="insight-text">
                        Overall voter turnout across the selected constituencies changed by 
                        <strong style="color: {change_color};">{change_2014_2024:+.1f}%</strong> from <span class="text-2014">2014</span> to <span class="text-2024">2024</span>.
                    </div>
                </div>
                """, unsafe_allow_html=True)
            st.divider()
            st.subheader("Year-wise Summary")
            summary_df = time_agg[['year', 'total_voters', 'total_electors', 'overall_turnout']].copy()
            summary_df.columns = ['Year', 'Voters', 'Electors', 'Turnout %']
            summary_df['Voters'] = summary_df['Voters'].apply(lambda x: f"{x:,.0f}")
            summary_df['Electors'] = summary_df['Electors'].apply(lambda x: f"{x:,.0f}")
            summary_df['Turnout %'] = summary_df['Turnout %'].apply(lambda x: f"{x:.1f}%")
            st.dataframe(summary_df, hide_index=True, use_container_width=True)
        
        # ---- NEW: Constituency-wise Change Chart (2014 vs 2024) ----
        st.divider()
        st.subheader("Turnout Change by Constituency (2014 → 2024)")
        st.caption("Base bar shows 2014 turnout, colored bar shows percentage point change")
        
        # Prepare data for 2014 and 2024 comparison
        df_2014 = filtered_df[filtered_df['year'] == 2014][['pc_name', 'state', 'region', 'total_voters', 'total_electors']].copy()
        df_2024 = filtered_df[filtered_df['year'] == 2024][['pc_name', 'total_voters', 'total_electors']].copy()
        
        if len(df_2014) > 0 and len(df_2024) > 0:
            df_2014['turnout_2014'] = df_2014['total_voters'] / df_2014['total_electors'] * 100
            df_2024['turnout_2024'] = df_2024['total_voters'] / df_2024['total_electors'] * 100
            
            # Merge on constituency name
            change_df = df_2014[['pc_name', 'state', 'region', 'turnout_2014']].merge(
                df_2024[['pc_name', 'turnout_2024']], on='pc_name', how='inner'
            )
            
            # Map states to standard acronyms
            state_acronyms = {
                'Andhra Pradesh': 'AP', 'Bihar': 'BR', 'Karnataka': 'KA', 
                'Kerala': 'KL', 'Punjab': 'PB', 'Uttar Pradesh': 'UP'
            }
            change_df['state_code'] = change_df['state'].map(state_acronyms).fillna(change_df['state'].str[:3].str.upper())
            
            change_df['change'] = change_df['turnout_2024'] - change_df['turnout_2014']
            change_df['change_color'] = change_df['change'].apply(lambda x: '#4CAF50' if x >= 0 else '#F44336')
            change_df = change_df.sort_values('turnout_2014', ascending=True)
            
            # Create the waterfall-style bar chart
            fig_change = go.Figure()
            
            # Base bars (2014 Turnout) - gray
            fig_change.add_trace(go.Bar(
                y=change_df['pc_name'] + ' (' + change_df['state_code'] + ')',
                x=change_df['turnout_2014'],
                orientation='h',
                name='2014 Turnout',
                marker=dict(color=COLORS['context_light']),
                text=[f"{v:.1f}%" for v in change_df['turnout_2014']],
                textposition='inside',
                insidetextanchor='end',  # Move 2014 text to the end of the bar
                textfont=dict(size=10, color='#333'),
                hovertemplate='%{y}<br>2014: %{x:.1f}%<extra></extra>'
            ))
            
            # Positive Change (Green) - Starts after 2014 bar
            pos_df = change_df[change_df['change'] > 0]
            if not pos_df.empty:
                fig_change.add_trace(go.Bar(
                    y=pos_df['pc_name'] + ' (' + pos_df['state_code'] + ')',
                    x=pos_df['change'],
                    base=pos_df['turnout_2014'],
                    orientation='h',
                    name='Positive Change (+ve)',
                    marker=dict(color='#4CAF50'),
                    text=[f"{v:+.1f}pp" for v in pos_df['change']],
                    textposition='outside',
                    textfont=dict(size=10, color='#333'),
                    hovertemplate='%{y}<br>Change: %{x:+.1f}pp<extra></extra>'
                ))
                
            # Negative Change (Red) - Starts at 0 and goes left
            neg_df = change_df[change_df['change'] < 0]
            if not neg_df.empty:
                fig_change.add_trace(go.Bar(
                    y=neg_df['pc_name'] + ' (' + neg_df['state_code'] + ')',
                    x=neg_df['change'],
                    orientation='h',
                    name='Negative Change (-ve)',
                    marker=dict(color='#F44336'),
                    text=[f"{v:+.1f}pp" for v in neg_df['change']],
                    textposition='outside',
                    textfont=dict(size=10, color='#333'),
                    hovertemplate='%{y}<br>Change: %{x:+.1f}pp<extra></extra>'
                ))
            
            # Calculate dynamic range for x-axis to show negative values
            min_change = change_df['change'].min()
            x_min = min(min_change, 0) - 8  # Add padding for labels
            
            fig_change.update_layout(
                barmode='overlay',
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="DM Sans"),
                xaxis=dict(
                    title="Turnout %",
                    showgrid=True,
                    gridcolor='rgba(128,128,128,0.1)',
                    zeroline=True,
                    zerolinecolor='rgba(128,128,128,0.3)',
                    zerolinewidth=2,
                    ticksuffix="%",
                    range=[x_min, 100]
                ),
                yaxis=dict(
                    showgrid=False,
                    title=None
                ),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="center",
                    x=0.5
                ),
                margin=dict(l=150, r=60, t=60, b=60),
                height=max(400, len(change_df) * 50)
            )
            
            st.plotly_chart(fig_change, use_container_width=True)
            
            # Summary stats
            increased = len(change_df[change_df['change'] > 0])
            decreased = len(change_df[change_df['change'] < 0])
            st.markdown(f"""
            **Summary:** <span style='color: #4CAF50;'>{increased} constituencies</span> saw increased turnout, 
            <span style='color: #F44336;'>{decreased} constituencies</span> saw decreased turnout.
            """, unsafe_allow_html=True)
        else:
            st.info("Select data that includes both 2014 and 2024 to see the change comparison.")
            summary_df['Turnout %'] = summary_df['Turnout %'].apply(lambda x: f"{x:.1f}%")
            st.dataframe(summary_df, hide_index=True, use_container_width=True)

    with subtab_segments:
        st.subheader("Turnout Trends by Segment")
        st.caption("Comparing voter participation across Gender and Region over time")
        
        seg_col1, seg_col2 = st.columns(2)
        
        with seg_col1:
            st.markdown("#### Gender Turnout")
            # Calculate gender-wise turnout by year
            gender_time = filtered_df.groupby('year').agg({
                'male_voters': 'sum',
                'female_voters': 'sum',
                'male_electors': 'sum',
                'female_electors': 'sum'
            }).reset_index()
            gender_time['Male'] = gender_time['male_voters'] / gender_time['male_electors'] * 100
            gender_time['Female'] = gender_time['female_voters'] / gender_time['female_electors'] * 100
            
            fig_g_time = go.Figure()
            # Male
            fig_g_time.add_trace(go.Scatter(
                x=gender_time['year'], y=gender_time['Male'],
                mode='lines+markers+text', name='Male',
                line=dict(color=COLORS['male'], width=3),
                marker=dict(size=8, color=COLORS['male']),
                text=[f"{v:.1f}%" for v in gender_time['Male']],
                textposition='top center',
                textfont=dict(color=COLORS['male'])
            ))
            # Female
            fig_g_time.add_trace(go.Scatter(
                x=gender_time['year'], y=gender_time['Female'],
                mode='lines+markers+text', name='Female',
                line=dict(color=COLORS['female'], width=3),
                marker=dict(size=8, color=COLORS['female']),
                text=[f"{v:.1f}%" for v in gender_time['Female']],
                textposition='bottom center',
                textfont=dict(color=COLORS['female'])
            ))
            
            fig_g_time.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="DM Sans"),
                xaxis=dict(
                    tickvals=[2014, 2019, 2024],
                    showgrid=False,
                    showline=True,
                    linecolor='rgba(128,128,128,0.3)',
                    title=None
                ),
                yaxis=dict(
                    title="Turnout %", 
                    showgrid=True,
                    gridcolor='rgba(128,128,128,0.1)',
                    ticksuffix="%"
                ),
                legend=dict(orientation="h", y=1.1, x=0.5, xanchor='center'),
                margin=dict(l=40, r=20, t=40, b=40),
                height=350
            )
            st.plotly_chart(fig_g_time, use_container_width=True)

            # Gender gap analysis text
            if 2024 in gender_time['year'].values:
                latest_male = gender_time[gender_time['year'] == 2024]['Male'].values[0]
                latest_female = gender_time[gender_time['year'] == 2024]['Female'].values[0]
                
                st.markdown(f"""
                <div class="insight-box">
                    <div class="insight-title">👥 GENDER DYNAMICS</div>
                    <div class="insight-text">
                        In <span class="text-2024">2024</span>, <span class="text-female">female</span> turnout ({latest_female:.1f}%) was roughly equal to <span class="text-male">male</span> turnout ({latest_male:.1f}%).
                        The trend indicates that the gender gap in voter turnout is narrowing but the turnout has dropped for both genders.
                    </div>
                </div>
                """, unsafe_allow_html=True)

        with seg_col2:
            st.markdown("#### Regional Turnout")
            # Calculate region-wise turnout by year
            region_time = filtered_df.groupby(['year', 'region']).agg({
                'total_voters': 'sum',
                'total_electors': 'sum'
            }).reset_index()
            region_time['turnout'] = region_time['total_voters'] / region_time['total_electors'] * 100
            
            fig_r_time = go.Figure()
            for region in ['North', 'South']:
                r_data = region_time[region_time['region'] == region]
                if not r_data.empty:
                    c = COLORS['primary'] if region == 'South' else COLORS['secondary']
                    
                    fig_r_time.add_trace(go.Scatter(
                        x=r_data['year'], y=r_data['turnout'],
                        mode='lines+markers+text', name=region,
                        line=dict(color=c, width=3),
                        marker=dict(size=8, color=c),
                        text=[f"{v:.1f}%" for v in r_data['turnout']],
                        textposition='top center' if region == 'South' else 'bottom center',
                        textfont=dict(color=c)
                    ))
            
            fig_r_time.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="DM Sans"),
                xaxis=dict(
                    tickvals=[2014, 2019, 2024],
                    showgrid=False,
                    showline=True,
                    linecolor='rgba(128,128,128,0.3)',
                    title=None
                ),
                yaxis=dict(
                    title="Turnout %", 
                    showgrid=True,
                    gridcolor='rgba(128,128,128,0.1)',
                    ticksuffix="%"
                ),
                legend=dict(orientation="h", y=1.1, x=0.5, xanchor='center'),
                margin=dict(l=40, r=20, t=40, b=40),
                height=350
            )
            st.plotly_chart(fig_r_time, use_container_width=True)


# ============================================================
# TAB 2: CONSTITUENCY VIEW (Horizontal Bar Charts)
# ============================================================
with tab2:
    st.subheader("South Indian Constituencies Show Higher Voter Participation")
    st.markdown("<span style='color: gray; font-size: 0.9em;'>Constituency-wise turnout comparison across election years (<span class='text-south'>South</span> vs <span class='text-north'>North</span>)</span>", unsafe_allow_html=True)
    
    if filtered_df.empty:
        st.info("No constituency data available for the current filters.")
    else:
        view_df = filtered_df.copy()
        year_options = sorted(view_df['year'].unique().tolist())
        
        if len(year_options) == 0:
            st.info("No data available for the selected states.")
        else:
            controls_year, controls_sort = st.columns([1, 2])
            with controls_year:
                year_select = st.selectbox(
                    "Select Year",
                    options=year_options,
                    index=len(year_options) - 1,
                    key='constituency_year'
                )
            with controls_sort:
                sort_option = st.radio("Sort By", ["Highest Turnout", "Lowest Turnout"], horizontal=True)
            
            pc_data_year = view_df[view_df['year'] == year_select].copy()
            if pc_data_year.empty:
                st.info("No constituencies match the selected filters for this year.")
            else:
                pc_data_year['turnout'] = pc_data_year['total_voters'] / pc_data_year['total_electors'] * 100
                
                state_acronyms = {
                    'Andhra Pradesh': 'AP', 'Bihar': 'BR', 'Karnataka': 'KA', 
                    'Kerala': 'KL', 'Punjab': 'PB', 'Uttar Pradesh': 'UP'
                }
                pc_data_year['state_code'] = pc_data_year['state'].map(state_acronyms).fillna(pc_data_year['state'].str[:3].str.upper())
                
                max_constituencies = len(pc_data_year)
                slider_min = 1 if max_constituencies < 3 else 3
                pc_sorted = pc_data_year.sort_values('turnout', ascending=True)
                pc_display = pc_sorted.tail(max_constituencies)
                pc_display = pc_display.sort_values('turnout', ascending=True)
                
                fig_pc = go.Figure()
                colors = [COLORS['primary'] if r == 'South' else COLORS['secondary'] for r in pc_display['region']]
                
                fig_pc.add_trace(go.Bar(
                    y=pc_display['pc_name'] + ' (' + pc_display['state_code'] + ')',
                    x=pc_display['turnout'],
                    orientation='h',
                    marker=dict(color=colors),
                    text=[f"{v:.1f}%" for v in pc_display['turnout']],
                    textposition='outside',
                    textfont=dict(family="DM Sans", size=11),
                    hovertemplate=(
                        "<b>%{y}</b><br>" +
                        "Turnout: %{x:.1f}%<br>" +
                        "Voters: %{customdata[0]:,.0f}<br>" +
                        "Electors: %{customdata[1]:,.0f}<extra></extra>"
                    ),
                    customdata=pc_display[['total_voters', 'total_electors']].values
                ))
                
                avg_turnout = pc_data_year['turnout'].mean()
                
                fig_pc.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(family="DM Sans"),
                    xaxis=dict(
                        range=[0, 105],
                        showgrid=True,
                        gridcolor='rgba(128,128,128,0.1)',
                        title="Turnout %",
                        ticksuffix="%"
                    ),
                    yaxis=dict(
                        showgrid=False,
                        title=None
                    ),
                    margin=dict(l=150, r=60, t=40, b=60),
                    height=max(400, len(pc_display) * 45),
                    shapes=[
                        dict(
                            type="line",
                            x0=avg_turnout, y0=0, x1=avg_turnout, y1=1,
                            xref="x", yref="paper",
                            line=dict(color="gray", width=1, dash="dash")
                        )
                    ],
                    annotations=[
                        dict(
                            x=avg_turnout, y=1.05, xref="x", yref="paper",
                            text=f"Avg: {avg_turnout:.1f}%",
                            showarrow=False,
                            font=dict(size=10, color="gray")
                        )
                    ]
                )
                
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.plotly_chart(fig_pc, use_container_width=True)
                
                with col2:
                    highest_row = pc_data_year.loc[pc_data_year['turnout'].idxmax()]
                    lowest_row = pc_data_year.loc[pc_data_year['turnout'].idxmin()]
                    
                    highest_class = "text-south" if highest_row['region'] == "South" else "text-north"
                    lowest_class = "text-south" if lowest_row['region'] == "South" else "text-north"
                    
                    st.markdown(f"""
                    <div class="insight-box-top">
                        <div class="insight-title">📍 {year_select} HIGHLIGHTS</div>
                        <div class="insight-text">
                            <strong>Highest:</strong> <span class="{highest_class}">{highest_row['pc_name']}</span> <strong>({highest_row['turnout']:.1f}%)</strong><br>
                            <strong>Lowest:</strong> <span class="{lowest_class}">{lowest_row['pc_name']}</span> <strong>({lowest_row['turnout']:.1f}%)</strong><br>
                            <strong>Range:</strong> {pc_data_year['turnout'].max() - pc_data_year['turnout'].min():.1f}% points
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown("""
                    **Legend:**
                    - <span class="text-south">●</span> South India
                    - <span class="text-north">●</span> North India
                    - <span style="color: gray;">--</span> Average
                    """, unsafe_allow_html=True)
                    
                    state_summary = pc_data_year.groupby(['state', 'region']).agg(
                        turnout=('turnout', 'mean'),
                        constituencies=('pc_name', 'nunique')
                    ).reset_index()
                    if len(state_summary) > 0:
                        state_summary['state_code'] = state_summary['state'].map(state_acronyms).fillna(state_summary['state'].str[:3].str.upper())
                        state_colors = [COLORS['primary'] if r == 'South' else COLORS['secondary'] for r in state_summary['region']]
                        
                        st.markdown("**State Average Turnout (Selected Year)**")
                        fig_state = go.Figure()
                        fig_state.add_trace(go.Bar(
                            y=state_summary['state_code'],
                            x=state_summary['turnout'],
                            orientation='h',
                            marker=dict(color=state_colors),
                            text=[f"{v:.1f}%" for v in state_summary['turnout']],
                            textposition='outside',
                            hovertemplate=(
                                "<b>%{y}</b><br>"
                                "Avg Turnout: %{x:.1f}%<br>"
                                "Constituencies: %{customdata[0]}<extra></extra>"
                            ),
                            customdata=state_summary[['constituencies']].values
                        ))
                        fig_state.update_layout(
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            font=dict(family="DM Sans"),
                            xaxis=dict(range=[0, 105], title="Turnout %", ticksuffix="%"),
                            yaxis=dict(title=None),
                            height=max(250, len(state_summary) * 40),
                            margin=dict(l=120, r=40, t=20, b=40)
                        )
                        st.plotly_chart(fig_state, use_container_width=True)

    # ---- NEW: Constituency Region Trend ----
    st.divider()
    st.subheader("Compare Constituency Trends")
    st.caption("Turnout trajectory for every constituency within a region")
    
    trend_region_options = sorted(filtered_df['region'].dropna().unique().tolist())
    if len(trend_region_options) == 0:
        st.info("No regions available for trend comparison.")
    else:
        selected_region_trend = st.selectbox(
            "Select Region",
            options=trend_region_options,
            key='trend_region_select'
        )
        
        compare_df = filtered_df[filtered_df['region'] == selected_region_trend].copy()
        if compare_df.empty:
            st.info("No constituencies available for the selected region.")
        else:
            compare_df['turnout'] = compare_df['total_voters'] / compare_df['total_electors'] * 100
            
            fig_compare = go.Figure()
            palette = [COLORS['primary'], COLORS['secondary'], COLORS['tertiary'], '#E91E63', '#9C27B0', '#00BCD4', '#FFEB3B', '#795548']
            
            pcs_sorted = sorted(compare_df['pc_name'].unique())
            for idx, pc in enumerate(pcs_sorted):
                pc_data = compare_df[compare_df['pc_name'] == pc].sort_values('year')
                color = palette[idx % len(palette)]
                
                fig_compare.add_trace(go.Scatter(
                    x=pc_data['year'],
                    y=pc_data['turnout'],
                    mode='lines+markers',
                    name=pc,
                    line=dict(width=3, color=color),
                    marker=dict(size=8, symbol='circle'),
                    text=[f"{v:.1f}%" for v in pc_data['turnout']],
                    hovertemplate='<b>%{text}</b><br>%{x}<extra></extra>'
                ))
            
            fig_compare.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="DM Sans"),
                xaxis=dict(
                    tickvals=[2014, 2019, 2024],
                    showgrid=False,
                    showline=True,
                    linecolor='rgba(128,128,128,0.3)',
                    title=None
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor='rgba(128,128,128,0.1)',
                    title="Turnout %",
                    ticksuffix="%"
                ),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="center",
                    x=0.5
                ),
                margin=dict(l=60, r=40, t=60, b=60),
                height=400
            )
            
            st.plotly_chart(fig_compare, use_container_width=True)

# ============================================================
# TAB 3: REGIONAL COMPARISON
# ============================================================
with tab3:
    st.subheader("Regional Voter Turnout Patterns Over Time")
    st.markdown("<span style='color: gray; font-size: 0.9em;'>Comparing <span class='text-north'>North</span> vs <span class='text-south'>South</span> India electoral participation</span>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Regional trend
        regional_agg = filtered_df.groupby(['year', 'region']).agg({
            'total_voters': 'sum',
            'total_electors': 'sum'
        }).reset_index()
        regional_agg['turnout'] = regional_agg['total_voters'] / regional_agg['total_electors'] * 100
        
        fig_region = go.Figure()
        
        for region in ['North', 'South']:
            data = regional_agg[regional_agg['region'] == region]
            color = COLORS['secondary'] if region == 'North' else COLORS['primary']
            fig_region.add_trace(go.Scatter(
                x=data['year'],
                y=data['turnout'],
                mode='lines+markers+text',
                name=region,
                line=dict(color=color, width=3),
                marker=dict(size=10, line=dict(width=2, color='white')),
                text=[f"{v:.1f}%" for v in data['turnout']],
                textposition='top center',
                textfont=dict(size=10)
            ))
        
        fig_region.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family="DM Sans"),
            xaxis=dict(
                tickvals=[2014, 2019, 2024],
                showgrid=False,
                showline=True,
                linecolor='rgba(128,128,128,0.3)'
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor='rgba(128,128,128,0.1)',
                title="Turnout %",
                ticksuffix="%"
            ),
            legend=dict(orientation="h", y=1.25),
            height=350
        )
        
        st.plotly_chart(fig_region, use_container_width=True)
    
    with col2:
        # State-wise heatmap
        state_year = filtered_df.groupby(['state', 'year']).agg({
            'total_voters': 'sum',
            'total_electors': 'sum'
        }).reset_index()
        state_year['turnout'] = state_year['total_voters'] / state_year['total_electors'] * 100
        
        pivot = state_year.pivot(index='state', columns='year', values='turnout')
        
        fig_heat = go.Figure(data=go.Heatmap(
            z=pivot.values,
            x=[str(c) for c in pivot.columns],
            y=pivot.index,
            colorscale=[[0, '#BBDEFB'], [0.5, '#64B5F6'], [1, '#1565C0']],
            text=[[f"{v:.1f}%" if pd.notna(v) else "" for v in row] for row in pivot.values],
            texttemplate="%{text}",
            textfont=dict(size=11, family="DM Sans"),
            showscale=False
        ))
        
        fig_heat.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family="DM Sans"),
            xaxis=dict(
                title=None, 
                side='top',
                type='category',
                tickmode='array',
                tickvals=[str(c) for c in pivot.columns],
                ticktext=[str(c) for c in pivot.columns]
            ),
            yaxis=dict(title=None, autorange='reversed'),
            height=350,
            margin=dict(l=100, r=20, t=40, b=20)
        )
        
        st.markdown("**State-wise Turnout Heatmap**")
        st.plotly_chart(fig_heat, use_container_width=True)
    
    # Gender by region comparison
    st.divider()
    st.markdown("**Gender-wise Turnout by Region (<span class='text-2024'>2024</span>)**", unsafe_allow_html=True)
    
    if 2024 in filtered_df['year'].values:
        gender_region = filtered_df[filtered_df['year'] == 2024].groupby('region').agg({
            'male_voters': 'sum', 'female_voters': 'sum',
            'male_electors': 'sum', 'female_electors': 'sum'
        }).reset_index()
        gender_region['male_turnout'] = gender_region['male_voters'] / gender_region['male_electors'] * 100
        gender_region['female_turnout'] = gender_region['female_voters'] / gender_region['female_electors'] * 100
        
        col1, col2 = st.columns(2)
        for idx, region in enumerate(['North', 'South']):
            if region in gender_region['region'].values:
                data = gender_region[gender_region['region'] == region].iloc[0]
                region_class = "text-south" if region == "South" else "text-north"
                with [col1, col2][idx]:
                    st.markdown(f"**<span class='{region_class}'>{region} India</span>**", unsafe_allow_html=True)
                    diff = data['female_turnout'] - data['male_turnout']
                    st.metric("Male Turnout", f"{data['male_turnout']:.1f}%")
                    st.metric("Female Turnout", f"{data['female_turnout']:.1f}%", f"{diff:+.1f}% vs Male")


# ============================================================
# TAB 4: ANIMATION
# ============================================================
with tab4:
    st.subheader("Watch Voter Turnout Evolve Over Time")
    st.caption("Animated visualization showing constituency-wise changes across elections")
    
    # Prepare animation data
    anim_df = filtered_df.copy()
    anim_df['turnout'] = anim_df['total_voters'] / anim_df['total_electors'] * 100
    
    # Animated bar chart
    fig_anim = px.bar(
        anim_df.sort_values(['year', 'turnout']),
        x='turnout',
        y='pc_name',
        color='region',
        orientation='h',
        animation_frame='year',
        range_x=[0, 100],
        color_discrete_map={'North': COLORS['secondary'], 'South': COLORS['primary']},
        labels={'turnout': 'Turnout %', 'pc_name': 'Constituency', 'region': 'Region'},
        text='turnout'
    )
    
    fig_anim.update_traces(
        texttemplate='%{text:.1f}%',
        textposition='outside'
    )
    
    fig_anim.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="DM Sans"),
        xaxis=dict(
            range=[0, 100],
            showgrid=True,
            gridcolor='rgba(128,128,128,0.1)',
            ticksuffix="%"
        ),
        yaxis=dict(showgrid=False, categoryorder='total ascending'),
        legend=dict(orientation="h", y=1.2),
        height=500,
        margin=dict(l=150, r=80, t=60, b=60)
    )
    
    # Slow down animation
    fig_anim.layout.updatemenus[0].buttons[0].args[1]['frame']['duration'] = 1500
    fig_anim.layout.updatemenus[0].buttons[0].args[1]['transition']['duration'] = 800
    
    st.plotly_chart(fig_anim, use_container_width=True)
    
    # Animated gender comparison
    st.divider()
    st.markdown("**Gender Turnout Animation**")
    
    gender_anim = filtered_df.groupby(['year', 'region']).agg({
        'male_voters': 'sum', 'female_voters': 'sum',
        'male_electors': 'sum', 'female_electors': 'sum'
    }).reset_index()
    gender_anim['male_turnout'] = gender_anim['male_voters'] / gender_anim['male_electors'] * 100
    gender_anim['female_turnout'] = gender_anim['female_voters'] / gender_anim['female_electors'] * 100
    
    # Melt for animation
    gender_melt = pd.melt(
        gender_anim,
        id_vars=['year', 'region'],
        value_vars=['male_turnout', 'female_turnout'],
        var_name='gender',
        value_name='turnout'
    )
    gender_melt['gender'] = gender_melt['gender'].replace({'male_turnout': 'Male', 'female_turnout': 'Female'})
    
    fig_gender_anim = px.bar(
        gender_melt,
        x='region',
        y='turnout',
        color='gender',
        barmode='group',
        animation_frame='year',
        range_y=[0, 100],
        color_discrete_map={'Male': COLORS['male'], 'Female': COLORS['female']},
        text='turnout'
    )
    
    fig_gender_anim.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    
    fig_gender_anim.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="DM Sans"),
        yaxis=dict(range=[0, 100], ticksuffix="%", showgrid=True, gridcolor='rgba(128,128,128,0.1)'),
        xaxis=dict(showgrid=False),
        legend=dict(orientation="h", y=1.1),
        height=400
    )
    
    fig_gender_anim.layout.updatemenus[0].buttons[0].args[1]['frame']['duration'] = 1500
    fig_gender_anim.layout.updatemenus[0].buttons[0].args[1]['transition']['duration'] = 800
    
    st.plotly_chart(fig_gender_anim, use_container_width=True)
