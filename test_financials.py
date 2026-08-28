# test_financials.py
import pytest
from financials import calculate_dti, calculate_emi

# --- DTI TESTS ---

def test_dti_standard_case():
    # 20,000 debt on 50,000 income should be exactly 40%
    assert calculate_dti(20000, 50000) == 40.0

def test_dti_zero_debt():
    # 0 debt should return a 0% DTI
    assert calculate_dti(0, 50000) == 0.0

def test_dti_zero_income_raises_error():
    # Testing the edge case: zero income should crash safely
    with pytest.raises(ValueError, match="Monthly income must be greater than zero"):
        calculate_dti(20000, 0)

def test_dti_negative_debt_raises_error():
    with pytest.raises(ValueError):
        calculate_dti(-500, 50000)


# --- EMI TESTS ---

def test_emi_standard_loan():
    # 1,00,000 loan at 10% for 5 years. Expected EMI is ~2124.70
    expected_emi = 2124.70
    actual_emi = calculate_emi(100000, 10, 5)
    assert actual_emi == pytest.approx(expected_emi, rel=1e-2)

def test_emi_zero_interest():
    # 1,20,000 loan at 0% for 10 years (120 months) = exactly 1000 per month
    assert calculate_emi(120000, 0, 10) == 1000.0

def test_emi_zero_principal():
    # A loan of 0 should have an EMI of 0
    assert calculate_emi(0, 10, 5) == 0.0