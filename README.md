# CareerPilot AI

An AI-powered career guidance platform built with Flask. Features a chatbot-based career guidance system and an engineering-standard resume builder with job matching.

## Features

### 🤖 Career Guidance Chatbot
- Interactive conversation that asks 10 targeted questions
- Analyzes your education, skills, preferences, and goals
- Provides personalized engineering career path recommendations
- Suggests learning resources and next steps

### 📄 Resume Maker (Engineering Format)
- Step-by-step form for standard engineering resume sections:
  1. Personal Info
  2. Education (multiple entries)
  3. Experience (multiple entries with bullet points)
  4. Technical Skills
  5. Portfolio Projects
- Live preview and text download
- Professional formatting optimized for tech roles

### 🎯 Job Matching
- Displays relevant job listings based on your resume skills
- Matches skills, experience level, and preferred roles
- Shows match percentage, top companies, and salary ranges

## Tech Stack

- **Backend**: Flask (Python)
- **Frontend**: Bootstrap 5, Vanilla JS
- **Session**: Flask signed cookies (no database required)
- **Data**: In-memory job/skill data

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
│   ├── career_guidance.html  # Chatbot question interface
│   ├── career_results.html   # Career guidance results
│   ├── resume_maker.html     # 5-step resume builder
│   └── resume_result.html    # Generated resume + jobs
├── static/
│   └── style.css         # Custom styles
└── README.md
```

## Usage

1. **Dashboard** - Choose between Career Guidance or Resume Maker
2. **Career Guidance** - Chat with the AI, answer 10 questions, get personalized advice
3. **Resume Maker** - Fill in each section, preview, download as text file
4. **Job Matching** - After creating resume, see matched job listings with percentages

## API Endpoints

- `GET /` - Dashboard
- `GET /career-guidance` - Start career guidance chatbot
- `POST /career-guidance/answer` - Submit answer, get next question
- `GET /career-guidance/results` - View career guidance results
- `POST /career-guidance/restart` - Restart questionnaire
- `GET /resume-maker` - Start resume builder
- `GET /resume-maker/step/<int>` - Specific step
- `POST /resume-maker/personal` - Save personal info
- `POST /resume-maker/education` - Save education entry
- `POST /resume-maker/experience` - Save experience entry
- `POST /resume-maker/skills` - Save skills
- `POST /resume-maker/projects` - Save project
- `POST /resume-maker/generate` - Generate resume + job matches

## License

MIT License - feel free to use and modify!
