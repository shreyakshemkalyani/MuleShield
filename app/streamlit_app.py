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
h1, h2, h3, h4, h5, h6 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #dfe2f1 !important;
}

[data-testid="stSidebar"] {
    background-color: #0B0F19;
    border-right: 1px solid #161B26;
}

[data-testid="stMetricValue"] {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 40px !important;
    font-weight: 700 !important;
    color: #ffffff !important;
}
[data-testid="stMetricLabel"] {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 12px !important;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #8c909f !important;
}
div[data-testid="metric-container"] {
    background-color: #161B26;
    border-radius: 10px;
    padding: 20px;
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-left: 4px solid #3B82F6;
}

.dataframe {
    font-family: 'Inter', sans-serif;
    font-size: 13px;
}
th {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 12px !important;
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
}
.stButton button:hover {
    box-shadow: 0 0 10px rgba(59, 130, 246, 0.5) !important;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 24px;
}
.stTabs [data-baseweb="tab"] {
    height: 50px;
    white-space: pre-wrap;
    background-color: transparent;
    border-radius: 0;
    color: #8c909f;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 18px;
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
    st.set_page_config(page_title="MuleShield Sentinel", layout="wide", initial_sidebar_state="expanded")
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
        st.header("System Overview")
        st.write("This dashboard displays flagged mule/suspicious accounts based on the Mule Behaviour Index (MBI).")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Monitored", "9,082", "Last 24h")
        with col2:
            critical_count = sum(df['risk_band'] == 'Critical')
            st.metric("Critical Alerts", f"{critical_count}", "Requires Review")
        with col3:
            st.metric("Model PR-AUC", "0.89", "+0.02")
            
        st.subheader("Risk Band Distribution (Demo Sample)")
        risk_counts = df['risk_band'].value_counts().reindex(['Critical', 'High', 'Medium', 'Low']).fillna(0)
        st.bar_chart(risk_counts, color="#3B82F6")
        
    with tab2:
        st.header("Top-K Investigation Queue")
        
        queue_df = df.sort_values(by='mbi_score', ascending=False).copy()
        
        display_cols = ['Account_ID', 'risk_band', 'mbi_score', 'model_probability', 'anomaly_score']
        
        st.dataframe(
            queue_df[display_cols].style.map(apply_risk_color, subset=['risk_band']).format({
                'mbi_score': '{:.0f}',
                'model_probability': '{:.4f}',
                'anomaly_score': '{:.4f}'
            }),
            use_container_width=True,
            hide_index=True,
            height=600
        )
        
    with tab3:
        st.header("Account Detail & Explanation")
        
        selected_account = st.selectbox("Select Account ID to investigate:", df.sort_values(by='mbi_score', ascending=False)['Account_ID'])
        
        if selected_account:
            acc_data = df[df['Account_ID'] == selected_account].iloc[0]
            
            col1, col2 = st.columns([1, 2])
            with col1:
                st.subheader("Risk Summary")
                st.write(f"**Risk Band:** {acc_data['risk_band']}")
                st.write(f"**MBI Score:** {acc_data['mbi_score']}/100")
                st.write(f"**Model Probability:** {acc_data['model_probability']:.4f}")
                st.write(f"**Anomaly Score:** {acc_data['anomaly_score']:.4f}")
                
                if st.button("Explain This Alert"):
                    with st.spinner("Generating explanation..."):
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
            
            with col2:
                st.subheader("SHAP Feature Attributions")
                
                features = acc_data.drop(['Account_ID', 'risk_band', 'mbi_score', 'model_probability', 'model_prediction', 'anomaly_score'])
                if 'F3924' in features.index:
                    features = features.drop('F3924')
                    
                x_df = pd.DataFrame([features.values], columns=features.index)
                shap_vals = explainer.shap_values(x_df)
                
                plt.style.use('dark_background')
                fig, ax = plt.subplots(figsize=(8, 4))
                fig.patch.set_facecolor('#161B26')
                ax.set_facecolor('#161B26')
                
                if isinstance(shap_vals, list):
                    shap.waterfall_plot(shap.Explanation(values=shap_vals[1][0], 
                                                         base_values=explainer.expected_value[1], 
                                                         data=x_df.iloc[0]), max_display=10, show=False)
                else:
                    shap.waterfall_plot(shap.Explanation(values=shap_vals[0], 
                                                         base_values=explainer.expected_value, 
                                                         data=x_df.iloc[0]), max_display=10, show=False)
                                                         
                st.pyplot(fig)

if __name__ == "__main__":
    main()
