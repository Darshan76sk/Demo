# MarketMate AI – Smart Marketing Assistant for Small Businesses

MarketMate AI is a full-stack, responsive SaaS web application built with **Python Flask**, **MySQL**, **Bootstrap 5**, **Chart.js**, and **Google Gemini API**. It enables small businesses, cafés, restaurants, local shops, and home-based sellers to manage their brand, generate social media content, plan campaigns, segment customers, design price-aware offers, track marketing analytics, and receive AI optimization insights.

## Folder Structure

```text
marketmate-ai/
├── app.py
├── config.py
├── database.py
├── requirements.txt
├── .env.example
├── database/
│   └── schema.sql
├── models/
│   ├── __init__.py
│   └── entities.py
├── routes/
│   ├── __init__.py
│   ├── auth.py
│   ├── pages.py
│   └── api.py
├── services/
│   ├── __init__.py
│   ├── analytics_service.py
│   └── gemini_service.py
├── static/
│   ├── css/style.css
│   ├── js/main.js
│   └── images/uploads/
└── templates/
    ├── base.html
    ├── dashboard_layout.html
    ├── landing.html
    ├── register.html
    ├── login.html
    ├── dashboard.html
    ├── business_profile.html
    ├── products.html
    ├── content_generator.html
    ├── campaigns.html
    ├── segmentation.html
    ├── offers.html
    ├── analytics.html
    ├── recommendations.html
    └── settings.html
```

## Setup Instructions

### 1. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Edit `.env` and configure:
- `SECRET_KEY`: strong random session secret
- `GEMINI_API_KEY`: your Google Gemini API key (kept strictly server-side; never exposed in frontend code)
- `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`: your MySQL credentials (`DB_BACKEND=mysql`). If MySQL is not running locally during development, `database.py` falls back cleanly to a local SQLite file (`database/marketmate_local.db`) and displays the active database status in Settings.

### 2. Initialize MySQL Database
Run `database/schema.sql` in MySQL (or let `init_database()` initialize the tables automatically on startup):
```bash
mysql -u root -p < database/schema.sql
```

### 3. Install Dependencies & Run
```bash
pip install -r requirements.txt
python app.py
```
Open [http://127.0.0.1:5000](http://127.0.0.1:5000).
