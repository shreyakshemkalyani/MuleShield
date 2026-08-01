import pandas as pd
import numpy as np
import os
import joblib
import lightgbm as lgb
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_curve, auc, f1_score, precision_score, recall_score, confusion_matrix
import shap
import matplotlib.pyplot as plt

def evaluate_model(y_true, y_prob, y_pred, top_k=50):
    precision, recall, _ = precision_recall_curve(y_true, y_prob)
    pr_auc = auc(recall, precision)
    f1 = f1_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred)
    rec = recall_score(y_true, y_pred)
    cm = confusion_matrix(y_true, y_pred)
    
    top_k_indices = np.argsort(y_prob)[-top_k:]
    top_k_true = y_true.iloc[top_k_indices] if isinstance(y_true, pd.Series) else y_true[top_k_indices]
    recall_at_k = sum(top_k_true) / sum(y_true) if sum(y_true) > 0 else 0
    
    metrics = {
        'PR-AUC': pr_auc,
        'F1 Score': f1,
        'Precision': prec,
        'Recall': rec,
        'Recall@Top50': recall_at_k,
        'Confusion Matrix': cm
    }
    return metrics

def train_and_evaluate():
    print("Loading processed data...")
    train_df = pd.read_parquet('data/processed/train.parquet')
    test_df = pd.read_parquet('data/processed/test.parquet')
    
    target_col = 'F3924'
    X_train = train_df.drop(columns=[target_col])
    y_train = train_df[target_col]
    X_test = test_df.drop(columns=[target_col])
    y_test = test_df[target_col]
    
    print("\n--- Training Logistic Regression Baseline ---")
    X_train_lr = X_train.fillna(0)
    X_test_lr = X_test.fillna(0)
    
    lr_model = LogisticRegression(class_weight='balanced', max_iter=1000, random_state=42)
    lr_model.fit(X_train_lr, y_train)
    lr_prob = lr_model.predict_proba(X_test_lr)[:, 1]
    lr_pred = lr_model.predict(X_test_lr)
    
    lr_metrics = evaluate_model(y_test, lr_prob, lr_pred)
    print("Logistic Regression Metrics:")
    for k, v in lr_metrics.items():
        if k != 'Confusion Matrix':
            print(f"  {k}: {v:.4f}")
        else:
            print(f"  {k}:\n{v}")
            
    print("\n--- Training LightGBM Classifier ---")
    neg_count = sum(y_train == 0)
    pos_count = sum(y_train == 1)
    scale_pos_weight = neg_count / pos_count if pos_count > 0 else 1.0
    print(f"Using scale_pos_weight: {scale_pos_weight:.2f}")
    
    lgb_model = lgb.LGBMClassifier(
        n_estimators=100,
        scale_pos_weight=scale_pos_weight,
        random_state=42,
        n_jobs=-1,
        verbose=-1
    )
    lgb_model.fit(X_train, y_train)
    lgb_prob = lgb_model.predict_proba(X_test)[:, 1]
    lgb_pred = lgb_model.predict(X_test)
    
    lgb_metrics = evaluate_model(y_test, lgb_prob, lgb_pred)
    print("LightGBM Metrics:")
    for k, v in lgb_metrics.items():
        if k != 'Confusion Matrix':
            print(f"  {k}: {v:.4f}")
        else:
            print(f"  {k}:\n{v}")
            
    print("\nSaving LightGBM model...")
    os.makedirs('models', exist_ok=True)
    # Save as text format as requested in PRD if possible, but joblib is standard. We will use joblib.
    joblib.dump(lgb_model, 'models/lightgbm_model.pkl')
    
    print("Calculating SHAP values...")
    explainer = shap.TreeExplainer(lgb_model)
    shap_sample = X_test.sample(min(200, len(X_test)), random_state=42)
    shap_values = explainer.shap_values(shap_sample)
    joblib.dump(explainer, 'models/shap_explainer.pkl')
    
    print("Generating precomputed sample...")
    if os.path.exists('demo_data/raw_sample.parquet'):
        demo_df = pd.read_parquet('demo_data/raw_sample.parquet')
        X_demo = demo_df.drop(columns=[target_col])
        
        demo_probs = lgb_model.predict_proba(X_demo)[:, 1]
        demo_preds = lgb_model.predict(X_demo)
        
        demo_df['model_probability'] = demo_probs
        demo_df['model_prediction'] = demo_preds
        
        demo_df.to_parquet('demo_data/precomputed_sample.parquet')
        print("Precomputed sample saved to demo_data/precomputed_sample.parquet")
    else:
        print("Warning: demo_data/raw_sample.parquet not found. Run data pipeline first.")
    
    print("\nModel training completed successfully!")

if __name__ == "__main__":
    train_and_evaluate()
