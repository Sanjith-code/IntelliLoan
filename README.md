# IntelliLoan: Automated Credit Underwriting Engine

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Native-red.svg)](https://streamlit.io/)
[![Supabase](https://img.shields.io/badge/Supabase-Native_Auth_%26_RLS-47C25E.svg)](https://supabase.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 📌 Project Overview
**IntelliLoan** is a high-performance, multi-tenant B2B FinTech SaaS application designed for loan officers, Non-Banking Financial Companies (NBFCs), and credit analysts. It automates complex credit underwriting processes, calculates critical financial health metrics (such as EMI and DTI), and delivers robust, AI-driven risk scoring. By blending predictive machine learning with enterprise-grade security architecture, IntelliLoan accelerates the decision-making process while maintaining strict data isolation across different lending agencies.

## ✨ Key Features
- **Explainable AI Diagnostics:** Satisfies financial compliance and regulatory requirements by visually breaking down machine learning decision drivers. Understand exactly *why* a profile was approved or rejected via clear, intuitive Feature Importance charts.
- **Enterprise Security & Isolation:** Implements Supabase Native Auth paired with strict PostgreSQL Row-Level Security (RLS) policies. Ensures that agency-specific data and historical loan evaluations remain completely isolated, secure, and private.
- **Batch Processing Engine:** Streamlines operations by allowing underwriters to upload bulk CSV application files for simultaneous scoring, drastically reducing manual review times for large application pipelines.
- **Scenario & Sensitivity Analysis:** Empowers credit analysts with interactive counterfactual profiling and interest rate adjustment simulators to model alternative financial risk scenarios on the fly.

## 🛠️ Tech Stack
- **Frontend:** [Streamlit](https://streamlit.io/), [Plotly](https://plotly.com/) (for interactive, high-fidelity data visualization)
- **Backend:** [Supabase](https://supabase.com/) (PostgreSQL, Native Authentication, Row-Level Security)
- **Machine Learning & Data Processing:** [Scikit-learn](https://scikit-learn.org/), [Pandas](https://pandas.pydata.org/), [NumPy](https://numpy.org/)

## 🚀 Local Setup & Installation

To run IntelliLoan locally on your machine, follow these steps:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/IntelliLoan.git
   cd IntelliLoan
   ```

2. **Create and activate a virtual environment (recommended):**
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install the required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch the application:**
   ```bash
   streamlit run app.py
   ```

## 🔐 Environment Variables

IntelliLoan relies on Supabase for its backend database and authentication. You must configure your environment variables securely before running the application.

Create a directory named `.streamlit` in the root of the project, and inside it, create a file named `secrets.toml`:

```toml
[supabase]
url = "YOUR_SUPABASE_PROJECT_URL"
key = "YOUR_SUPABASE_ANON_KEY"
```

> **IMPORTANT:** Ensure you use your project's **publishable anon key** for the `key` variable. Do not expose your secret `service_role` key, and ensure `.streamlit/secrets.toml` is included in your `.gitignore` to prevent accidental commits.

## 👤 Author & License

**Author:** Sanjith Madhavan  

This project is licensed under the MIT License.

```text
MIT License

Copyright (c) 2026 Sanjith Madhavan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
