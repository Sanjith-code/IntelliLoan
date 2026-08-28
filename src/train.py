import os
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score

from preprocess import clean_data, get_preprocessor, get_features_and_target

def train_model(data_path="data/loan_approval_dataset.csv", models_dir="models"):
    print("Loading data...")
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Dataset not found at {data_path}")
        
    df = pd.read_csv(data_path)
    
    print("Cleaning data...")
    df_cleaned = clean_data(df)
    
    # Identify feature columns
    numerical_cols = [
        'no_of_dependents', 'income_annum', 'loan_amount', 'loan_term', 
        'cibil_score', 'residential_assets_value', 'commercial_assets_value', 
        'luxury_assets_value', 'bank_asset_value'
    ]
    categorical_cols = ['education', 'self_employed']
    
    print("Extracting features and target...")
    X, y = get_features_and_target(df_cleaned, target_col='loan_status')
    
    print("Splitting data into train and test sets...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    print("Building preprocessing pipeline...")
    preprocessor = get_preprocessor(categorical_cols, numerical_cols)
    
    print("Fitting preprocessor on training data...")
    X_train_processed = preprocessor.fit_transform(X_train)
    X_test_processed = preprocessor.transform(X_test)
    
    print("Training RandomForest model...")
    # Initialize the RandomForest classifier with matching parameters
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train_processed, y_train)
    
    print("Evaluating model...")
    y_pred = model.predict(X_test_processed)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Model Accuracy on Test Set: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Rejected', 'Approved']))
    
    # Ensure models directory exists
    os.makedirs(models_dir, exist_ok=True)
    
    preprocessor_path = os.path.join(models_dir, "preprocessor.joblib")
    model_path = os.path.join(models_dir, "loan_model.joblib")
    
    print(f"Saving preprocessor to {preprocessor_path}...")
    joblib.dump(preprocessor, preprocessor_path)
    
    print(f"Saving model to {model_path}...")
    joblib.dump(model, model_path)
    
    # Save feature importances and names for UI explainability
    try:
        feature_names = preprocessor.get_feature_names_out().tolist()
        importances = model.feature_importances_.tolist()
        
        metadata = {
            'feature_names': feature_names,
            'feature_importances': importances,
            'accuracy': float(accuracy)
        }
        metadata_path = os.path.join(models_dir, "model_metadata.joblib")
        joblib.dump(metadata, metadata_path)
        print(f"Saved model metadata to {metadata_path}")
    except Exception as e:
        print(f"Warning: Could not save model metadata. {e}")
        
    print("Training complete!")

if __name__ == "__main__":
    # Work from root folder of project
    train_model()
