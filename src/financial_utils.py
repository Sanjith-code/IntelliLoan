import numpy as np

def calculate_emi(loan_amount, term_years, annual_interest_rate=9.5):
    """
    Calculates the Equated Monthly Installment (EMI).
    Formula: P x R x (1+R)^N / [(1+R)^N-1]
    """
    if loan_amount <= 0 or term_years <= 0:
        return 0.0
        
    P = float(loan_amount)
    # monthly interest rate
    R = (annual_interest_rate / 12.0) / 100.0
    # number of monthly installments
    N = float(term_years) * 12.0
    
    if R == 0:
        return P / N
        
    emi = P * R * ((1 + R)**N) / (((1 + R)**N) - 1)
    return emi

def calculate_dti(monthly_emi, annual_income):
    """
    Calculates the Debt-to-Income (DTI) ratio as a percentage.
    """
    if annual_income <= 0:
        return float('inf')
        
    monthly_income = annual_income / 12.0
    dti = (monthly_emi / monthly_income) * 100.0
    return dti

def explain_decision(prediction_label, probability, applicant_data, feature_importances=None, interest_rate=9.5):
    """
    Provides a plain-text breakdown of why a loan was approved or rejected
    by analyzing the applicant's raw data against standard banking thresholds.
    """
    positive_drivers = []
    negative_drivers = []
    
    # 1. CIBIL Score Impact
    cibil = float(applicant_data.get('cibil_score', 0))
    if cibil >= 750:
        positive_drivers.append("Excellent CIBIL score indicates very high creditworthiness.")
    elif cibil >= 650:
        positive_drivers.append("Good CIBIL score meets standard underwriting guidelines.")
    elif cibil < 550:
        negative_drivers.append("Poor CIBIL score indicates recent credit distress or defaults.")
        
    # 2. DTI and Income burden
    annual_income = float(applicant_data.get('income_annum', 0))
    loan_amount = float(applicant_data.get('loan_amount', 0))
    term_years = float(applicant_data.get('loan_term', 1))
    
    emi = calculate_emi(loan_amount, term_years, interest_rate)
    dti = calculate_dti(emi, annual_income)
    
    if dti > 45:
        negative_drivers.append(f"High Debt-to-Income ratio ({dti:.1f}%). Monthly burden is too high relative to income.")
    elif dti < 30 and annual_income > 0:
        positive_drivers.append(f"Healthy Debt-to-Income ratio ({dti:.1f}%). Comfortable repayment capacity.")
        
    # 3. Assets Coverage
    res_asset = float(applicant_data.get('residential_assets_value', 0))
    com_asset = float(applicant_data.get('commercial_assets_value', 0))
    lux_asset = float(applicant_data.get('luxury_assets_value', 0))
    bank_asset = float(applicant_data.get('bank_asset_value', 0))
    total_assets = res_asset + com_asset + lux_asset + bank_asset
    
    if total_assets >= loan_amount * 1.5:
        positive_drivers.append("Strong collateral. Total asset value heavily exceeds requested loan amount.")
    elif total_assets < loan_amount:
        negative_drivers.append("Insufficient collateral. Total declared assets are lower than the requested loan.")
        
    # 4. Employment Profile
    if applicant_data.get('self_employed') == 'Yes':
        # Self-employed can be slightly riskier due to volatile income
        if annual_income < 3000000:
            negative_drivers.append("Self-employed profile with lower income bracket shows slightly elevated risk.")
    
    return {
        "positive": positive_drivers,
        "negative": negative_drivers,
        "emi": emi,
        "dti": dti
    }
