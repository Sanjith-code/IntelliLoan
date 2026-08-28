import os
import sys
import joblib
import pandas as pd
import numpy as np

# Ensure src directory is in the import path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import preprocess
import financial_utils
import importlib
importlib.reload(preprocess)
importlib.reload(financial_utils)
from preprocess import clean_data
from financial_utils import explain_decision

class LoanPredictor:
    def __init__(self, models_dir='models'):
        self.models_dir = models_dir
        self.preprocessor_path = os.path.join(models_dir, 'preprocessor.joblib')
        self.model_path = os.path.join(models_dir, 'loan_model.joblib')
        self.metadata_path = os.path.join(models_dir, 'model_metadata.joblib')
        
        # Load artifacts
        if not os.path.exists(self.preprocessor_path) or not os.path.exists(self.model_path):
            raise FileNotFoundError(
                f"Model files not found in '{models_dir}'. Please run 'src/train.py' first."
            )
            
        self.preprocessor = joblib.load(self.preprocessor_path)
        self.model = joblib.load(self.model_path)
        
        # Try to load metadata
        if os.path.exists(self.metadata_path):
            self.metadata = joblib.load(self.metadata_path)
        else:
            self.metadata = None
            
    def predict(self, applicant_data: dict, interest_rate: float = 9.5) -> dict:
        """
        Predict loan approval for a single applicant dictionary.
        Returns a comprehensive dictionary with status, probability, and explainers.
        """
        df = pd.DataFrame([applicant_data])
        df_cleaned = clean_data(df)
        X_processed = self.preprocessor.transform(df_cleaned)
        
        prediction_code = self.model.predict(X_processed)[0]
        prediction_prob = self.model.predict_proba(X_processed)[0]
        
        status = 'Approved' if prediction_code == 1 else 'Rejected'
        # Convert to 0-100 percentage for UI consistency
        confidence = float(prediction_prob[1] if prediction_code == 1 else prediction_prob[0]) * 100
        
        # Get explanation
        explanation = explain_decision(
            prediction_label=status,
            probability=confidence,
            applicant_data=applicant_data,
            interest_rate=interest_rate
        )
        
        return {
            'prediction': status,
            'probability': confidence,
            'approval_probability': float(prediction_prob[1]) * 100,
            'explanation': explanation
        }
        
    def predict_batch(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Predicts loan approval for a bulk DataFrame of applicants.
        Appends predictions and probabilities to the DataFrame.
        """
        df_cleaned = clean_data(df)
        X_processed = self.preprocessor.transform(df_cleaned)
        
        predictions = self.model.predict(X_processed)
        probabilities = self.model.predict_proba(X_processed)
        
        # Add new columns
        result_df = df.copy()
        result_df['Predicted_Status'] = ['Approved' if p == 1 else 'Rejected' for p in predictions]
        result_df['Approval_Probability (%)'] = [round(prob[1] * 100, 2) for prob in probabilities]
        
        return result_df
