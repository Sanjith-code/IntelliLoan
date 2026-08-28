def calculate_dti(monthly_debt: float, monthly_income: float) -> float:
    """Calculates Debt-to-Income ratio as a percentage."""
    if monthly_income <= 0:
        raise ValueError("Monthly income must be greater than zero.")
    if monthly_debt < 0:
        raise ValueError("Monthly debt cannot be negative.")
    
    return (monthly_debt / monthly_income) * 100


def calculate_emi(principal: float, annual_rate: float, tenure_years: int) -> float:
    """Calculates the Equated Monthly Installment (EMI)."""
    if principal <= 0 or tenure_years <= 0:
        return 0.0
    if annual_rate == 0:
        return principal / (tenure_years * 12)
        
    monthly_rate = annual_rate / 12 / 100
    tenure_months = tenure_years * 12
    
    emi = principal * monthly_rate * ((1 + monthly_rate) ** tenure_months) / (((1 + monthly_rate) ** tenure_months) - 1)
    
    return round(emi, 2)