# AI-Powered Personal Finance / Expense Tracker

A college-level full-stack project using React, Flask, MySQL and AI/ML.

## Features in this starter
- User registration/login with JWT
- Income and expense management
- MySQL database
- Dashboard totals
- Natural-language expense entry
- ML-based expense categorization using TF-IDF + Logistic Regression
- Simple next-month expense prediction
- Basic anomaly detection
- React + Vite frontend

## Setup

### 1. MySQL
Create the database:
```sql
SOURCE database/schema.sql;
```

Or run:
```sql
CREATE DATABASE finance_tracker;
```

### 2. Backend
```bash
cd backend
python -m venv venv
```

Windows:
```bash
venv\Scripts\activate
```

Install:
```bash
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and enter your MySQL password.

Run:
```bash
python run.py
```

Backend:
http://localhost:5000

### 3. Frontend
Open a second terminal:
```bash
cd frontend
npm install
npm run dev
```

Frontend:
http://localhost:5173

## Important
This is a working foundation/MVP. Before a production deployment, add stronger security, validation, refresh-token handling, HTTPS, database migrations, rate limiting, secure cookie/token strategy, receipt OCR, tests and proper model evaluation.
