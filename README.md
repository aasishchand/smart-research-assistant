# Smart Research Assistant Agent

A comprehensive AI-powered research assistant that generates structured, evidence-based reports with fresh data integration.

## Features

- **Intelligent Question Processing**: Ask questions and get comprehensive, cited answers
- **Multi-Source Research**: Searches through uploaded PDFs and live data sources
- **Real-time Data Integration**: Uses Pathway for incremental ingestion of news/blog updates
- **Usage Tracking**: Flexprice integration for billing per question/report
- **Citation Management**: All answers include proper citations for trustability
- **Dashboard Analytics**: Track usage, view sources, and monitor key takeaways

## Project Structure

```
smart-research-assistant/
├── frontend/                 # React application
├── backend/                  # Python FastAPI server
├── data/                     # Uploaded files and processed data
├── docs/                     # Documentation
└── README.md
```

## Tech Stack

- **Frontend**: React, TypeScript, Tailwind CSS
- **Backend**: Python, FastAPI, SQLAlchemy
- **AI/ML**: OpenAI API, LangChain, Vector Database
- **Live Data**: Pathway for real-time ingestion
- **Database**: PostgreSQL/SQLite
- **Billing**: Flexprice integration

## Getting Started

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/smart-research-assistant.git
   cd smart-research-assistant
   ```

2. **Backend Setup**
   ```bash
   cd backend
   pip install -r requirements.txt
   cp .env.example .env
   # Edit .env with your API keys
   python start.py
   ```

3. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

4. **Access the application**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000

### Quick Deploy to GitHub

🚀 **One-Click Deployment Options:**

- **GitHub Codespaces**: Click "Code" → "Codespaces" → "Create codespace"
- **GitHub Pages**: Push to main branch (auto-deploys frontend)
- **Docker**: `docker-compose up --build`

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment instructions.

## Usage Tracking

- Questions asked: Billed per question
- Reports generated: Billed per report
- Real-time counters show credit usage

## Live Data Integration

The system continuously ingests fresh information from:
- News sources
- Blog updates
- Research papers
- Market data

Answers automatically refresh when new relevant information is available.