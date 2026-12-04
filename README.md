# CareerPilot AI

An AI-powered career guidance platform built with Flask. Features a chatbot-based career guidance system and an engineering-standard resume builder with job matching.

## Features

### 🤖 Career Guidance Chatbot
- Interactive conversation that asks targeted questions
- Analyzes your background, interests, and goals
- Provides personalized career path recommendations
- Suggests learning resources and next steps

### 📄 Resume Maker (Engineering Format)
- Step-by-step form for standard engineering resume sections
- Personal Info, Education, Experience, Projects, Skills, Certifications
- Live preview and PDF export
- Professional formatting optimized for tech roles

### 🎯 Job Matching
- Displays relevant job listings based on your resume
- Matches skills, experience level, and preferred roles
- Direct links to apply

## Tech Stack

- **Backend**: Flask (Python)
- **Frontend**: Bootstrap 5, Vanilla JS
- **PDF Generation**: ReportLab
- **Data Processing**: JSON-based (no database required)

## Quick Start

```bash
# Clone the repository
git clone https://github.com/soumyagani84-bot/carrerai.git
cd carrerai

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

Open http://localhost:5000 in your browser.

## Project Structure

```
carrerai/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── templates/
│   ├── base.html         # Base template
│   ├── index.html        # Dashboard with two options
│   ├── career_guidance.html  # Chatbot interface
│   └── resume_maker.html     # Resume builder
├── static/
│   ├── style.css         # Custom styles
│   └── app.js            # Frontend JavaScript
└── utils/
    └── resume_generator.py   # PDF resume generation
```

## Usage

1. **Dashboard** - Choose between Career Guidance or Resume Maker
2. **Career Guidance** - Chat with the AI, answer questions, get personalized advice
3. **Resume Maker** - Fill in each section, preview, download as PDF
4. **Job Matching** - After creating resume, see matched job listings

## License

MIT License - feel free to use and modify!