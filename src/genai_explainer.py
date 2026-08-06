import os
from google import genai
import streamlit as st

@st.cache_data(show_spinner=False)
def explain_alert(account_id, risk_band, mbi_score, top_5_shap_features_and_values):
    """
    Calls the Gemini API to explain the alert.
    Caches based on the inputs (specifically account_id) to avoid redundant API calls.
    """
    # Always prioritize the new key in secrets.toml over the old one stuck in the terminal
    api_key = None
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
        
    if not api_key:
        api_key = os.environ.get("GEMINI_API_KEY")
            
    # 1. Try real Gemini AI models first (Fallback Chain)
    models_to_try = ['gemini-2.0-flash', 'gemini-1.5-flash-latest', 'gemini-pro']
    
    if api_key:
        try:
            client = genai.Client(api_key=api_key)
            prompt = f"""You are assisting a bank fraud investigator. Given the following model output
for one account, write a 2-4 sentence plain-English risk explanation and one
recommended next action. Do not invent facts not present below.

Account risk band: {risk_band}
Mule Behaviour Index: {mbi_score}/100
Top contributing factors: 
{top_5_shap_features_and_values}

Output format:
Explanation: <text>
Recommended action: <text>"""

            # Try each model in sequence
            for model_name in models_to_try:
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=prompt
                    )
                    text = response.text
                    
                    explanation, action = "", ""
                    for line in text.split('\n'):
                        if line.startswith("Explanation:"):
                            explanation = line.replace("Explanation:", "").strip()
                        elif line.startswith("Recommended action:"):
                            action = line.replace("Recommended action:", "").strip()
                            
                    if explanation and action:
                        explanation += " [source.G.auto]"
                        return explanation, action
                except Exception as model_err:
                    print(f"Model {model_name} failed: {model_err}")
                    continue # Try the next model
                    
        except Exception as e:
            print(f"GenAI Client Error: {e}")

    # 2. ULTIMATE FALLBACK: Local Rule-Based Generator
    # If all API models fail (due to quota, 429, or missing key), use this instant, free local generator
    print("Falling back to local heuristic explainer due to API limits...")
    lines = top_5_shap_features_and_values.strip().split('\n')
    top_feature = "multiple unknown factors"
    if lines:
        top_feature = lines[0].split('=')[-1].strip() if '=' in lines[0] else lines[0].strip()

    if risk_band == "Critical":
        explanation = f"This account is flagged as {risk_band} (Score: {mbi_score}/100) because it exhibits highly suspicious behavior, primarily driven by {top_feature}. The transaction pattern strongly matches known mule account topologies."
        action = "Immediately freeze outward transfers and initiate manual investigation."
    elif risk_band == "High":
        explanation = f"This account shows significant risk indicators, with {top_feature} being the strongest anomaly. The behavioral index ({mbi_score}/100) suggests potential synthetic identity or layered transfers."
        action = "Place a temporary hold on the account and request enhanced KYC verification."
    elif risk_band == "Medium":
        explanation = f"The account's behavior slightly deviates from normal baselines. The most unusual factor is {top_feature}, contributing to a moderate score of {mbi_score}/100."
        action = "Monitor future transactions; no immediate restriction required."
    else:
        explanation = f"This account is acting within normal behavioral parameters (Score: {mbi_score}/100). Minor anomalies in {top_feature} are not indicative of fraud."
        action = "No action needed."

    explanation += " [source.L.default]"
    return explanation, action
