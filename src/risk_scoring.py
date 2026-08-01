import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
import joblib
import os

def normalize_anomaly_scores(scores):
    # IsolationForest returns anomaly scores where lower (more negative) is more anomalous.
    # We want higher to mean more anomalous (0-1).
    scores_min = scores.min()
    scores_max = scores.max()
    if scores_max == scores_min:
        return np.zeros_like(scores)
    normalized = (scores_max - scores) / (scores_max - scores_min)
    return normalized

def assign_risk_band(mbi):
    if mbi <= 30:
        return 'Low'
    elif mbi <= 60:
        return 'Medium'
    elif mbi <= 80:
        return 'High'
    else:
        return 'Critical'

def train_and_score():
    print("Loading data for anomaly scoring...")
    train_df = pd.read_parquet('data/processed/train.parquet')
    
    target_col = 'F3924'
    X_train = train_df.drop(columns=[target_col])
    
    print("Training IsolationForest...")
    X_train_if = X_train.fillna(0)
    
    iso_forest = IsolationForest(n_estimators=100, contamination=0.01, random_state=42, n_jobs=-1)
    iso_forest.fit(X_train_if)
    
    os.makedirs('models', exist_ok=True)
    joblib.dump(iso_forest, 'models/isolation_forest.pkl')
    
    print("Applying risk scoring to demo data...")
    if os.path.exists('demo_data/precomputed_sample.parquet'):
        demo_df = pd.read_parquet('demo_data/precomputed_sample.parquet')
        
        cols_to_drop = [target_col, 'model_probability', 'model_prediction']
        drop_cols = [c for c in cols_to_drop if c in demo_df.columns]
        X_demo = demo_df.drop(columns=drop_cols)
        X_demo_if = X_demo.fillna(0)
        
        raw_anomaly = iso_forest.score_samples(X_demo_if)
        normalized_anomaly = normalize_anomaly_scores(raw_anomaly)
        
        model_prob = demo_df['model_probability']
        mbi = np.round(100 * (0.65 * model_prob + 0.35 * normalized_anomaly)).astype(int)
        
        demo_df['anomaly_score'] = normalized_anomaly
        demo_df['mbi_score'] = mbi
        demo_df['risk_band'] = demo_df['mbi_score'].apply(assign_risk_band)
        
        demo_df.to_parquet('demo_data/precomputed_sample.parquet')
        print("Risk scoring completed and saved to demo_data/precomputed_sample.parquet")
    else:
        print("Warning: demo_data/precomputed_sample.parquet not found. Run train_model.py first.")

if __name__ == "__main__":
    train_and_score()
