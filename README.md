# MesB

<div align="center">

<img src="./assets/logo.png" width="120"/>

# MessageBee · AI-powered Intelligence Subscription System

An AI-driven platform for automated technology intelligence collection, keyword expansion, report generation, and email delivery.

</div>

---

# Overview

MesB (MessageBee) is an AI-powered technology intelligence subscription platform designed for researchers, students, and technology enthusiasts.

The system automatically collects information from multiple technical sources, expands domain keywords using large language models, filters high-value content, generates AI summaries, and delivers personalized daily or weekly reports via email.

Unlike traditional RSS aggregators, MesB focuses on:

- AI-assisted keyword expansion
- Multi-source technical intelligence collection
- Automated report generation
- Personalized topic subscriptions

---

# Features

- Multi-source information crawling
- AI keyword expansion
- Personalized subscriptions
- Daily / weekly report generation
- AI-generated summaries
- Email delivery
- Web-based management interface
- SQLite lightweight storage
- OpenAI-compatible API support

---

# Tech Stack

## Backend

- Python 3.10
- Flask
- SQLite

## AI Services

- OpenAI Compatible API
- Qwen / DashScope

## Information Sources

- RSS
- arXiv API
- GitHub API
- OpenAlex
- Semantic Scholar
- Hacker News

## Frontend

- HTML
- CSS
- Jinja2

---

# System Screenshots

## Login Page

![login](./assets/login.jpg)

---

## AI Keyword Expansion

![keywords](./assets/keywords.jpg)

---

## Subscription Schedule

![schedule](./assets/schedule.jpg)

---

## Dashboard

![dashboard](./assets/dashboard.jpg)

---

## Email Report Example

![mail](./assets/mail.jpg)

---

# Architecture

```text
MesB/
│
├── app/
│   ├── config/          # configuration
│   ├── db/              # database layer
│   ├── models/          # data models
│   ├── pipeline/        # filtering and scoring pipeline
│   ├── services/        # AI / mail / reporting services
│   ├── sources/         # information crawlers
│   ├── utils/           # utility functions
│   └── web/             # Flask web application
│
├── scripts/             # runnable scripts
├── data/                # SQLite database
├── requirements.txt
├── schema.sql
└── README.md
```

---

# Workflow

```text
User Input
    ↓
AI Keyword Expansion
    ↓
Multi-source Crawling
    ↓
Content Filtering & Scoring
    ↓
AI Summarization
    ↓
Daily / Weekly Report Generation
    ↓
Email Delivery
```

---

# Installation

## Clone Repository

```bash
git clone https://github.com/yourname/MesB.git

cd MesB
```

---

## Create Environment

```bash
conda create -n mesb python=3.10

conda activate mesb
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Environment Configuration

Create a `.env` file:

```env
OPENAI_API_KEY=your_api_key

OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1

OPENAI_MODEL=qwen-plus

SMTP_HOST=smtp.example.com
SMTP_PORT=465
SMTP_USER=your_email@example.com
SMTP_PASS=your_password

DATABASE_PATH=data/messagebee_v2.db
```

---

# Database Initialization

```bash
python scripts/init_db.py
```

---

# Run Web Application

```bash
python scripts/run_web.py
```

Default address:

```text
http://127.0.0.1:5000
```

---

# Report Generation

## Daily Report

```bash
python scripts/run_daily_report.py
```

## Weekly Report

```bash
python scripts/run_weekly_report.py
```

## Send Pending Reports

```bash
python scripts/send_reports.py
```

---

# Public Access with ngrok

MesB can be exposed to the public Internet using ngrok.

---

## Install ngrok

Download:

```text
https://ngrok.com/download
```

---

## Configure Token

```bash
ngrok config add-authtoken YOUR_TOKEN
```

---

## Start Flask Service

```bash
python scripts/run_web.py
```

---

## Create Public URL

```bash
ngrok http 5000
```

Example:

```text
Forwarding https://xxxxx.ngrok-free.app
```

The generated URL can be accessed publicly.

---

# Deployment Notes

As long as the server or local machine keeps running, the website can remain accessible continuously.

If the Flask process or terminal is closed, the website will stop working.

For long-term deployment, Linux server deployment is recommended.

---

# Current Limitations

This project is currently a lightweight prototype-oriented system.

Some limitations include:

- No production-level security mechanisms
- No HTTPS deployment by default
- No anti-crawling or rate-limiting protection
- Simple user authentication implementation
- SQLite is used instead of enterprise databases
- Primarily intended for research demos and personal projects

---

# .gitignore

```gitignore
__pycache__/
*.pyc

.env
*.db

*.egg-info/

.vscode/
.idea/
```

---

# License

MIT License