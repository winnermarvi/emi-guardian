# 🛡️ EMI Guardian

**A cash-flow-based early warning system for preventing missed EMI payments.**

Problem Statement: Create a solution that helps users improve their credit score.

Credit scores are affected by repayment behaviour and missed EMI payments can negatively impact a person's credit history. People with irregular income may struggle to plan their finances around fixed repayment dates.

EMI Guardian addresses this problem through proactive financial planning:

1. Track Financial Obligations: Users record their income, expenses, current balance and active EMIs in one place.

2. Predict Cash Shortfalls: The system projects upcoming cash flow over 30 days to identify dates when users may not have enough money for their obligations.

3. Identify Repayment Risks: It classifies financial risk as LOW, MEDIUM or HIGH and explains which upcoming obligation may cause a shortfall.

4. Preventive Actions: Users receive suggestions to manage upcoming payments and reduce the likelihood of missed EMIs.

5. Compare Loan Costs: The loan simulator helps users understand how different interest rates affect their EMI and total interest repayment.

The core idea: Instead of trying to calculate or manipulate a credit score, EMI Guardian focuses on helping users build consistent repayment habits and avoid preventable missed payments, which can support healthier credit history over time.

## Key Features

- **User Authentication:** Secure registration and login using JWT authentication and Argon2 password hashing.
- **Financial Profile:** Maintain current balance and its reference date.
- **Income Management:** Track expected, received and cancelled income.
- **Expense Management:** Record one-time, weekly, and monthly expenses.
- **Loan Management:** Add, update, track, and manage active and closed loans.
- **Cash Flow Risk Analysis:** Project daily balances over a 30-day period.
- **Risk Classification:** Identify LOW, MEDIUM, and HIGH financial risk based on projected balances and a configurable safety buffer.
- **Risk Explanations:** Identify obligations that contribute to potential shortfalls and provide preventive recommendations.
- **Assessment History:** Store and review previous risk assessments.
- **Loan Savings Simulator:** Compare hypothetical interest rates and calculate EMI, total repayment, interest, and potential savings.

## How It Works

1. The user enters their current financial balance.
2. They record expected income, recurring expenses, and loan obligations.
3. The backend generates dated cash-flow events.
4. The risk engine calculates projected daily balances.
5. The system identifies potential shortfalls and classifies the risk.
6. Users receive explanations and recommendations to help manage upcoming obligations.

### Risk Classification

| Risk Level | Condition |
|---|---|
| LOW | Projected balance remains at or above the safety buffer. |
| MEDIUM | Obligations are covered, but projected balance falls below the safety buffer. |
| HIGH | Projected balance becomes negative. |

**Default configuration:**
- Projection period: 30 days
- Safety buffer: ₹5,000

These classifications are internal rule-based indicators, not credit scores or statistically validated probabilities.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | MySQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Authentication | JWT |
| Password Hashing | Argon2 |
| Data Processing | Pandas |
| Visualization | Plotly |
| Validation | Pydantic |
| Testing | Pytest |
| Database Driver | PyMySQL |

## Architecture

```text
          Streamlit Frontend
                 |
              HTTP/JSON
                 |
           FastAPI Backend
                 |
       -----------------------
       |          |          |
   Routers    Services   Authentication
       |          |          |
       -----------------------
                 |
             SQLAlchemy
                 |
               MySQL
```

The application follows a modular monolith architecture. Financial calculations are separated from API route handlers, while database operations are handled through SQLAlchemy.

## Project Structure

```text
emi-guardian/
│
├── backend/
│   ├── app/
│   │   ├── dependencies/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── database.py
│   │   └── main.py
│   │
│   ├── migrations/
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── pages/
│   ├── services/
│   │   └── api_client.py
│   └── app.py
│
├── database/
│   └── schema_design.md
│
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11 or later
- MySQL Server
- Git

### 1. Clone the repository

```bash
git clone https://github.com/winnermarvi/emi-guardian.git
cd emi-guardian
```

### 2. Configure the backend

```bash
cd backend
python -m venv venv
```

Activate the virtual environment.

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file inside the `backend` directory.

```env
DATABASE_URL=mysql+pymysql://USERNAME:PASSWORD@localhost:3306/emi_guardian

TEST_DATABASE_URL=mysql+pymysql://USERNAME:PASSWORD@localhost:3306/emi_guardian_test

JWT_SECRET_KEY=YOUR_SECRET_KEY
```

Replace the placeholders with your local MySQL credentials and a securely generated JWT secret.

Create the databases in MySQL:

```sql
CREATE DATABASE emi_guardian;
CREATE DATABASE emi_guardian_test;
```

### 4. Apply database migrations

From the backend directory:

```bash
alembic upgrade head
```

### 5. Start the backend

```bash
uvicorn app.main:app --reload
```

Backend API:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 6. Start the frontend

Open another terminal:

```bash
cd frontend
```

Activate the backend virtual environment:

```powershell
..\backend\venv\Scripts\Activate.ps1
```

Install frontend dependencies if they are not already installed:

```bash
pip install streamlit requests pandas plotly
```

Run Streamlit:

```bash
streamlit run app.py
```

The frontend will be available at:

`http://localhost:8501`

## Running Tests

From the backend directory, activate the virtual environment and execute:

```bash
pytest -v
```

The tests cover authentication, financial calculations, cash-flow risk analysis, and loan calculator functionality.

**Important:** The test database must be configured separately from the application database.

## API Overview

| Module | Endpoints |
|---|---|
| Authentication | `/auth/register`, `/auth/login`, `/auth/me` |
| Financial Profile | `/profile` |
| Income | `/income/` |
| Expenses | `/expenses/` |
| Loans | `/loans/` |
| Risk Analysis | `/risk/analyze`, `/risk/history` |
| Loan Simulator | `/simulator/calculate` |

Financial endpoints require authentication.

## Important Notes

- The application uses user-entered financial information and does not connect to real bank accounts, payment gateways, or credit bureaus.
- Expected income is treated as projected income, not guaranteed income.
- Risk classifications are based on internal cash-flow rules and should not be interpreted as credit scores.
- Loan simulator comparisons use hypothetical interest rates and do not guarantee refinancing eligibility, interest-rate reductions, or actual savings.
- The simulator does not include lender fees, taxes, or other refinancing charges.

## Future Improvements

- More flexible income and expense forecasting.
- Interactive daily cash-flow visualizations.
- Improved handling of uncertain income and financial commitments.
- better UI

## Author

**Winner Marvi**

- Resume: [winnermarvi](https://winnermarvi.github.io/resume/Winner_Marvi_Resume.pdf)
- LinkedIn: [linkedin.com/in/winnermarvi](https://linkedin.com/in/winnermarvi)
- Portfolio: [winnermarvi-potfolio](https://winnermarvi-portfolio.onrender.com)

---

*EMI Guardian is an educational software project and is not a substitute for professional financial advice.*
