import os
import google.generativeai as genai
import streamlit as st

@st.cache_data(show_spinner=False)
def explain_alert(account_id, risk_band, mbi_score, top_5_shap_features_and_values):
    """
    Calls the Gemini API to explain the alert.
    Caches based on the inputs (specifically account_id) to avoid redundant API calls.
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    
    # Try getting from Streamlit secrets if not in env
    if not api_key:
        try:
            api_key = st.secrets["GEMINI_API_KEY"]
        except Exception:
            pass
            
    if not api_key:
        return "Explanation service unavailable — missing API key.", "See SHAP chart above."

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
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

        response = model.generate_content(prompt)
        text = response.text
        
        # Parse explanation and action
        explanation = ""
        action = ""
        for line in text.split('\n'):
            if line.startswith("Explanation:"):
                explanation = line.replace("Explanation:", "").strip()
            elif line.startswith("Recommended action:"):
                action = line.replace("Recommended action:", "").strip()
                
        # If parsing fails, just return the raw text nicely
        if not explanation and not action:
            return text, "Review manually."
            
        return explanation, action
        
    except Exception as e:
        print(f"GenAI API Error: {e}")
        return "Explanation service unavailable — see SHAP chart above.", "Manually review account behavior."
