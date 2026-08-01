import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import os
import joblib

def load_and_preprocess_data(file_path="data/dataset.csv"):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Dataset not found at {file_path}. Please place the file and run again.")
    
    print("Loading data...")
    df = pd.read_csv(file_path)
    print(f"Initial shape: {df.shape}")
    
    if 'Unnamed: 0' in df.columns:
        df = df.drop(columns=['Unnamed: 0'])
        print("Dropped 'Unnamed: 0' index column.")
        
    import re
    df = df.rename(columns=lambda x: re.sub('[^A-Za-z0-9_]+', '', x))
    
    target_col = 'F3924'
    leakage_col = 'F2230'
    # Dynamically find all categorical/object columns
    cat_cols = [col for col in df.columns if df[col].dtype == 'object']
    prd_cats = ['F3886', 'F3888', 'F3889', 'F3891', 'F3892', 'F3893', 'F3894']
    for c in prd_cats:
        if c in df.columns and c not in cat_cols:
            cat_cols.append(c)
    
    print(f"Handling missing values for {len(cat_cols)} categorical columns...")
    # LightGBM handles numerical NaNs, so we only need to fill categoricals
    for col in cat_cols:
        if col in df.columns:
            df[col] = df[col].fillna('Unknown').astype(str)
            
    print("Encoding categoricals...")
    label_encoders = {}
    for col in cat_cols:
        if col in df.columns:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col])
            label_encoders[col] = le
            
    os.makedirs('models', exist_ok=True)
    joblib.dump(label_encoders, 'models/label_encoders.joblib')
    
    X = df.drop(columns=[target_col])
    y = df[target_col]
    
    # Train with and without leakage col as per instructions, but for MVP we drop it here.
    if leakage_col in X.columns:
        print(f"Dropping leakage column: {leakage_col}")
        X = X.drop(columns=[leakage_col])
        
    print(f"Features shape: {X.shape}, Target shape: {y.shape}")
    
    print("Splitting data (80/20 stratified)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )
    
    print("Saving processed datasets...")
    os.makedirs('data/processed', exist_ok=True)
    
    train_df = pd.concat([X_train, y_train], axis=1)
    test_df = pd.concat([X_test, y_test], axis=1)
    
    # Save as parquet for speed
    train_df.to_parquet('data/processed/train.parquet')
    test_df.to_parquet('data/processed/test.parquet')
    
    # Also save a sample for demo purposes
    print("Saving demo data sample...")
    demo_sample = pd.concat([train_df.sample(min(400, len(train_df)), random_state=42), 
                             train_df[train_df[target_col] == 1].sample(min(100, sum(train_df[target_col] == 1)), random_state=42, replace=True)]).drop_duplicates()
    os.makedirs('demo_data', exist_ok=True)
    demo_sample.to_parquet('demo_data/raw_sample.parquet')
    
    print("Data pipeline completed successfully!")

if __name__ == "__main__":
    load_and_preprocess_data()
