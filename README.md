# MuleShield AI - Fraud Investigation MVP

## Problem Statement
Banks lose money to mule accounts that receive and launder fraudulent funds. Rule-based monitoring misses evolving patterns. This project provides an explainable ML classifier that flags mule/suspicious bank accounts, wrapped in a specialized investigator dashboard. It uses a highly imbalanced dataset (81 positive cases out of 9,082, ~0.89%) and demonstrates handling severe class imbalance in a fraud detection context.

## Dataset Summary
- **Size**: 9,082 rows × 3,925 columns
- **Prevalence**: 0.89% (81 Mule accounts vs 9,001 Legitimate accounts)
- **Features**: Highly dimensional, containing anonymized banking features and categorical profiles.
- **Leakage handled**: The feature `F2230` was identified as a potential target leakage vector and is explicitly handled in the pipeline.

## System Architecture (MVP)
1. **Data Pipeline**: Preprocessing, missing value imputation, Label Encoding, and Stratified Splitting.
2. **Classifier (LightGBM)**: Class-weighted modeling to effectively identify minority mule cases.
3. **Risk Scoring (Mule Behaviour Index)**: A 0-100 score combining the model probability (65%) and an IsolationForest anomaly score (35%).
4. **Explainability Layer**: Global and local SHAP feature attributions.
5. **GenAI Explainer (Gemini)**: Translates technical SHAP values into a plain-English, actionable explanation for human investigators.
6. **Investigator Dashboard (Streamlit)**: Designed using a Corporate Modern Glass-Dark design system.

## Metrics
| Metric | Value |
| --- | --- |
| PR-AUC | *To be updated* |
| F1 Score | *To be updated* |
| Precision | *To be updated* |
| Recall | *To be updated* |
| Recall@Top50 | *To be updated* |

## Dashboard Screenshots
*(Add screenshots of the Streamlit dashboard here)*

## Live Demo
[Streamlit Community Cloud Link Placeholder]

## Limitations
- **High Variance in Split**: Due to the severe class imbalance (only 81 true positives), a single 80/20 train/test split leaves very few positive cases in the test set. This can result in high variance for metrics.
- **Static Dataset**: The current implementation operates on a static CSV file and does not simulate live streaming events.

## Production Roadmap (Not Built in MVP)
This repository represents a rapid prototyping scope. A production deployment would require the following architectural components:
- **Kafka / Flink**: Real-time transaction streaming and feature windowing.
- **Neo4j**: Transaction graph and Behavioural Risk Propagation Network.
- **FastAPI**: Microservice deployment for the core inference engine.
- **PostgreSQL**: Persistence layer for investigation workflows and queue state.
- **Docker/Kubernetes**: Containerized orchestration.
- Live regulatory/cyber-fraud feed ingestion.

---

## Setup Instructions

1. Install dependencies:
```bash
pip install -r requirements.txt
```
2. Place the raw dataset at `data/dataset.csv`.
3. Set your Gemini API key in your environment variables:
```bash
export GEMINI_API_KEY="your_api_key_here"
```
4. Run the data pipeline:
```bash
python src/data_pipeline.py
```
5. Run the model training:
```bash
python src/train_model.py
```
6. Run the risk scoring:
```bash
python src/risk_scoring.py
```
7. Start the dashboard:
```bash
streamlit run app/streamlit_app.py
```
