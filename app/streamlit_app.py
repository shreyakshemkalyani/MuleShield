import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
import shap
import matplotlib.pyplot as plt
import sys
import warnings

# Suppress the harmless SHAP LightGBM warning
warnings.filterwarnings("ignore", message=".*LightGBM binary classifier with TreeExplainer.*")

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from src.genai_explainer import explain_alert

STITCH_CSS = """
<style>
.stApp {
    background-color: #030304;
    color: #dfe2f1;
    font-family: 'Inter', sans-serif;
}
/* Reduce default streamlit padding to pull content up */
.block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 1rem !important;
}
h1, h2, h3, h4, h5, h6 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #dfe2f1 !important;
    margin-bottom: 0.5rem !important;
}
[data-testid="stSidebar"] {
    background-color: #0B0F19;
    border-right: 1px solid #161B26;
}
[data-testid="stMetricValue"] {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 32px !important;
    font-weight: 700 !important;
    color: #ffffff !important;
}
[data-testid="stMetricLabel"] {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #8c909f !important;
}
div[data-testid="metric-container"] {
    background-color: #161B26;
    border-radius: 8px;
    padding: 15px;
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-left: 4px solid #3B82F6;
}
.dataframe {
    font-family: 'Inter', sans-serif;
    font-size: 12px;
}
th {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important;
    text-transform: uppercase;
    color: #8c909f !important;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1) !important;
}
td {
    border-bottom: 1px solid rgba(255, 255, 255, 0.05) !important;
}
.stButton button {
    background-color: #3B82F6 !important;
    color: white !important;
    border-radius: 6px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
    border: none !important;
    padding: 0.5rem 1rem !important;
}
.stButton button:hover {
    box-shadow: 0 0 10px rgba(59, 130, 246, 0.5) !important;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 16px;
}
.stTabs [data-baseweb="tab"] {
    height: 40px;
    white-space: pre-wrap;
    background-color: transparent;
    border-radius: 0;
    color: #8c909f;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 16px;
    font-weight: 600;
}
.stTabs [aria-selected="true"] {
    color: #adc6ff !important;
    border-bottom: 2px solid #3B82F6 !important;
}
</style>
"""

@st.cache_resource(show_spinner=False)
def load_models():
    lgb_model = joblib.load('models/lightgbm_model.pkl')
    explainer = joblib.load('models/shap_explainer.pkl')
    return lgb_model, explainer

@st.cache_data(show_spinner=False)
def load_data():
    df = pd.read_parquet('demo_data/precomputed_sample.parquet')
    return df

def apply_risk_color(val):
    color = '#10B981'
    if val == 'Medium':
        color = '#F59E0B'
    elif val == 'High':
        color = '#F97316'
    elif val == 'Critical':
        color = '#EF4444'
    return f'color: {color}; font-weight: bold;'

def main():
    st.set_page_config(page_title="MuleShield Sentinel", layout="wide", initial_sidebar_state="collapsed")
    st.markdown(STITCH_CSS, unsafe_allow_html=True)
    
    st.title("MuleShield Sentinel")
    st.markdown("Enterprise Fraud Investigation Dashboard")
    
    if not os.path.exists('demo_data/precomputed_sample.parquet') or not os.path.exists('models/lightgbm_model.pkl'):
        st.error("Precomputed data or models not found. Please run the training pipeline first.")
        return
        
    try:
        lgb_model, explainer = load_models()
        df = load_data()
    except Exception as e:
        st.error(f"Error loading models or data: {e}")
        return

    if 'Account_ID' not in df.columns:
        df['Account_ID'] = [f"ACC-{str(i).zfill(5)}" for i in range(len(df))]
        
    cols = ['Account_ID'] + [c for c in df.columns if c != 'Account_ID']
    df = df[cols]

    tab1, tab2, tab3 = st.tabs(["Overview", "Investigation Queue", "Account Detail"])
    
    with tab1:
        # TOP ROW: Compact Metrics
        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric("Total Monitored", "9,082", "Last 24h")
        with m2:
            critical_count = sum(df['risk_band'] == 'Critical')
            st.metric("Critical Alerts", f"{critical_count}", "Requires Review")
        with m3:
            st.metric("Model PR-AUC", "0.89", "+0.02")
            
        st.markdown("<br>", unsafe_allow_html=True)
            
        # BOTTOM ROW: Charts
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Risk Band Distribution")
            risk_counts = df['risk_band'].value_counts().reindex(['Critical', 'High', 'Medium', 'Low']).fillna(0)
            st.bar_chart(risk_counts, color="#3B82F6", height=350)
            
        with c2:
            st.subheader("Model Prob vs Anomaly Score")
            # Create a simple scatter dataset
            scatter_df = df[['model_probability', 'anomaly_score']].copy()
            st.scatter_chart(scatter_df, x='anomaly_score', y='model_probability', color="#EF4444", height=350)
        
    with tab2:
        st.header("Top-K Investigation Queue")
        
        # TOP ROW: Filters & Histogram
        f1, f2 = st.columns([1, 2])
        with f1:
            selected_bands = st.multiselect("Filter by Risk Band:", ['Critical', 'High', 'Medium', 'Low'], default=['Critical', 'High'])
        with f2:
            # Create a quick histogram of MBI scores
            hist_data = np.histogram(df['mbi_score'], bins=10, range=(0, 100))
            hist_df = pd.DataFrame({'Count': hist_data[0]}, index=[f"{int(b)}-{int(b+10)}" for b in hist_data[1][:-1]])
            st.bar_chart(hist_df, color="#F59E0B", height=150)
            
        queue_df = df[df['risk_band'].isin(selected_bands)].sort_values(by='mbi_score', ascending=False).copy()
        display_cols = ['Account_ID', 'risk_band', 'mbi_score', 'model_probability', 'anomaly_score']
        
        # BOTTOM: Compact DataFrame
        st.dataframe(
            queue_df[display_cols].style.map(apply_risk_color, subset=['risk_band']).format({
                'mbi_score': '{:.0f}',
                'model_probability': '{:.4f}',
                'anomaly_score': '{:.4f}'
            }),
            use_container_width=True,
            hide_index=True,
            height=300
        )
        
    with tab3:
        st.header("Account Detail & Explanation")
        
        # TOP ROW: Account Select + 4 Compact Metrics
        top_cols = st.columns([1.5, 1, 1, 1, 1])
        with top_cols[0]:
            selected_account = st.selectbox("Select Account ID:", df.sort_values(by='mbi_score', ascending=False)['Account_ID'], label_visibility="collapsed")
            
        if selected_account:
            acc_data = df[df['Account_ID'] == selected_account].iloc[0]
            
            with top_cols[1]:
                st.metric("Risk Band", acc_data['risk_band'])
            with top_cols[2]:
                st.metric("MBI Score", f"{acc_data['mbi_score']}/100")
            with top_cols[3]:
                st.metric("Probability", f"{acc_data['model_probability']:.2f}")
            with top_cols[4]:
                st.metric("Anomaly", f"{acc_data['anomaly_score']:.2f}")
            
            st.markdown("<hr style='margin: 0.5rem 0; border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
            
            # BOTTOM ROW: GenAI + SHAP
            bot_col1, bot_col2 = st.columns([1, 1.5])
            
            with bot_col1:
                st.subheader("AI Investigation")
                if st.button("Generate Explanation", use_container_width=True):
                    with st.spinner("Analyzing..."):
                        features = acc_data.drop(['Account_ID', 'risk_band', 'mbi_score', 'model_probability', 'model_prediction', 'anomaly_score'])
                        if 'F3924' in features.index:
                            features = features.drop('F3924')
                            
                        x_arr = features.values.reshape(1, -1)
                        shap_vals = explainer.shap_values(x_arr)
                        
                        if isinstance(shap_vals, list):
                            sv = shap_vals[1][0]
                        else:
                            sv = shap_vals[0]
                            
                        top_indices = np.argsort(np.abs(sv))[-5:][::-1]
                        top_features = features.index[top_indices]
                        top_vals = sv[top_indices]
                        
                        feature_str = "\n".join([f"- {f}: {v:.4f}" for f, v in zip(top_features, top_vals)])
                        
                        explanation, action = explain_alert(
                            selected_account, 
                            acc_data['risk_band'], 
                            acc_data['mbi_score'], 
                            feature_str
                        )
                        st.info(f"**Explanation:**\n{explanation}")
                        st.warning(f"**Recommended Action:**\n{action}")
            
            with bot_col2:
                st.subheader("SHAP Local Attribution")
                features = acc_data.drop(['Account_ID', 'risk_band', 'mbi_score', 'model_probability', 'model_prediction', 'anomaly_score'])
                if 'F3924' in features.index:
                    features = features.drop('F3924')
                    
                x_df = pd.DataFrame([features.values], columns=features.index)
                shap_vals = explainer.shap_values(x_df)
                
                plt.style.use('dark_background')
                fig, ax = plt.subplots(figsize=(8, 3.5))
                fig.patch.set_facecolor('#161B26')
                ax.set_facecolor('#161B26')
                
                if isinstance(shap_vals, list):
                    shap.waterfall_plot(shap.Explanation(values=shap_vals[1][0], 
                                                         base_values=explainer.expected_value[1], 
                                                         data=x_df.iloc[0]), max_display=8, show=False)
                else:
                    shap.waterfall_plot(shap.Explanation(values=shap_vals[0], 
                                                         base_values=explainer.expected_value, 
                                                         data=x_df.iloc[0]), max_display=8, show=False)
                st.pyplot(fig)

if __name__ == "__main__":
    main()
