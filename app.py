import os
from flask import Flask, render_template, request, jsonify, session as flask_session, redirect, url_for
import json

app = Flask(__name__)
app.secret_key = 'careerpilot-engineering-2024'

# Engineering career paths with job data
ENGINEERING_JOBS = {
    'software': {
        'title': 'Software Engineer',
        'companies': ['Google', 'Microsoft', 'Amazon', 'Meta', 'Apple', 'Netflix', 'Uber', 'Airbnb'],
        'skills': ['Python', 'Java', 'JavaScript', 'React', 'Node.js', 'SQL', 'Git', 'Docker', 'AWS', 'Algorithms'],
        'avg_salary': '$120,000',
        'description': 'Design, develop, and maintain software applications'
    },
    'frontend': {
        'title': 'Frontend Developer',
        'companies': ['Google', 'Amazon', 'Netflix', 'Spotify', 'Twitter', 'Udemy'],
        'skills': ['HTML', 'CSS', 'JavaScript', 'React', 'Vue', 'CSS Framework', 'Responsive Design'],
        'avg_salary': '$95,000',
        'description': 'Build user interfaces and experiences for web applications'
    },
    'backend': {
        'title': 'Backend Developer',
        'companies': ['Amazon', 'Netflix', 'Spotify', 'Uber', 'Airbnb', 'Dropbox'],
        'skills': ['Python', 'Node.js', 'Java', 'SQL', 'REST APIs', 'Databases', 'Git', 'Docker'],
        'avg_salary': '$110,000',
        'description': 'Build and maintain server-side logic and databases'
    },
    'fullstack': {
        'title': 'Full Stack Developer',
        'companies': ['Google', 'Amazon', 'Meta', 'Microsoft', 'Netflix'],
        'skills': ['HTML', 'CSS', 'JavaScript', 'React', 'Node.js', 'Python', 'SQL', 'Git', 'APIs'],
        'avg_salary': '$115,000',
        'description': 'Work on both frontend and backend development'
    },
    'devops': {
        'title': 'DevOps Engineer',
        'companies': ['Amazon', 'Netflix', 'Google', 'Microsoft', 'Uber'],
        'skills': ['Docker', 'Kubernetes', 'AWS', 'CI/CD', 'Linux', 'Python', 'Terraform', 'Monitoring'],
        'avg_salary': '$125,000',
        'description': 'Automate deployment, scaling, and management of applications'
    }
}

# 10 Career Guidance Questions
CAREER_QUESTIONS = [
    {
        'id': 1,
        'question': 'What is your highest level of education or current education status?',
        'type': 'select',
        'options': ['High School', "Bachelor's Degree", "Master's Degree", 'PhD', 'Diploma/Associate', 'Currently Studying']
    },
    {
        'id': 2,
        'question': 'Which area of engineering interests you most?',
        'type': 'select',
        'options': ['Software Development', 'Web Development', 'Mobile Apps', 'Data Science', 'Cybersecurity', 'Artificial Intelligence', 'Cloud Computing', 'Networking', 'Hardware Engineering', 'Robotics']
    },
    {
        'id': 3,
        'question': 'What programming languages are you most comfortable with? (Select all that apply)',
        'type': 'multi_select',
        'options': ['Python', 'Java', 'JavaScript', 'C++', 'C#', 'Go', 'Rust', 'Swift', 'Kotlin', 'PHP', 'SQL']
    },
    {
        'id': 4,
        'question': 'What type of work environment do you prefer?',
        'type': 'select',
        'options': ['Startup (fast-paced, wearing many hats)', 'Mid-size Company (balanced growth)', 'Large Corporation (structured, resources)', 'Remote/Freelance (flexible)', 'Consulting (client-facing)']
    },
    {
        'id': 5,
        'question': 'What are your salary expectations? (per year in USD)',
        'type': 'number',
        'min': 40000,
        'max': 200000,
        'step': 5000
    },
    {
        'id': 6,
        'question': 'Do you prefer working on frontend (user interface), backend (server logic), or fullstack (both)?',
        'type': 'select',
        'options': ['Frontend', 'Backend', 'Full Stack']
    },
    {
        'id': 7,
        'question': 'What is your current coding experience level?',
        'type': 'select',
        'options': ['Beginner (just starting)', 'Intermediate (some projects)', 'Advanced (built applications)', 'Expert (complex systems)']
    },
    {
        'id': 8,
        'question': 'Which of these matters most to you in a job? (Select all that apply)',
        'type': 'multi_select',
        'options': ['High salary', 'Work-life balance', 'Learning/growth opportunities', 'Innovative projects', 'Job stability', 'Remote work']
    },
    {
        'id': 9,
        'question': 'Do you have any preferred location or willingness to relocate?',
        'type': 'select',
        'options': ['No preference, open to anywhere', 'Specific city/region', 'Remote only', 'Willing to relocate for right opportunity']
    },
    {
        'id': 10,
        'question': 'What kind of problems do you enjoy solving most?',
        'type': 'select',
        'options': ['User experience and design', 'System architecture and scalability', 'Data analysis and insights', 'Automation and efficiency', 'Security and protection', 'Hardware/physical systems']
    }
]

def generate_career_guidance(answers):
    """Generate personalized career guidance based on collected answers"""
    guidance = {
        'recommended_roles': [],
        'suggested_learning': [],
        'job_market_outlook': 'Good',
        'resume_tips': []
    }
    
    education = next((a.get('answer') for a in answers if a.get('id') == 1), None)
    interests = next((a.get('answer') for a in answers if a.get('id') == 2), None)
    languages = next((a.get('answer') for a in answers if a.get('id') == 3), [])
    work_env = next((a.get('answer') for a in answers if a.get('id') == 4), None)
    salary = next((a.get('answer') for a in answers if a.get('id') == 5), 0)
    frontend_backend = next((a.get('answer') for a in answers if a.get('id') == 6), None)
    experience = next((a.get('answer') for a in answers if a.get('id') == 7), None)
    priorities = next((a.get('answer') for a in answers if a.get('id') == 8), [])
    location = next((a.get('answer') for a in answers if a.get('id') == 9), None)
    problems = next((a.get('answer') for a in answers if a.get('id') == 10), None)
    
    lang_str = ', '.join(languages) if isinstance(languages, list) else str(languages)
    interest_str = str(interests)
    
    if frontend_backend == 'Full Stack' or (frontend_backend == 'Frontend' and 'JavaScript' in lang_str):
        guidance['recommended_roles'].append({'title': 'Full Stack Developer', 'match': 'High', 'reason': 'Matches your fullstack preference and JavaScript skills'})
        guidance['recommended_roles'].append({'title': 'Frontend Developer', 'match': 'Medium-High', 'reason': 'Strong frontend focus with React/Vue'})
    
    if frontend_backend == 'Backend' or ('Python' in lang_str and 'Java' in lang_str):
        guidance['recommended_roles'].append({'title': 'Backend Developer', 'match': 'High', 'reason': 'Backend focus with Python/Java'})
        guidance['recommended_roles'].append({'title': 'Software Engineer', 'match': 'Medium', 'reason': 'General software engineering with strong backend skills'})
    
    if 'Data Science' in interest_str or 'Python' in lang_str:
        guidance['recommended_roles'].append({'title': 'Data Scientist', 'match': 'Medium-High', 'reason': 'Data science interest with Python'})
        guidance['recommended_roles'].append({'title': 'ML Engineer', 'match': 'Medium', 'reason': 'ML engineering path'})
    
    if 'Cybersecurity' in interest_str:
        guidance['recommended_roles'].append({'title': 'Cybersecurity Analyst', 'match': 'High', 'reason': 'Direct cybersecurity interest'})
    
    if 'Cloud Computing' in interest_str:
        guidance['recommended_roles'].append({'title': 'Cloud Architect', 'match': 'Medium-High', 'reason': 'Cloud computing interest'})
    
    if 'Python' in lang_str:
        guidance['suggested_learning'].append('Python programming fundamentals')
    if 'JavaScript' in lang_str:
        guidance['suggested_learning'].append('JavaScript and React')
    if 'SQL' in lang_str:
        guidance['suggested_learning'].append('Database management and SQL queries')
    guidance['suggested_learning'].extend([
        'Version control with Git',
        'Cloud platforms (AWS, Azure, or GCP)',
        'Docker and containerization',
        'CI/CD pipelines'
    ])
    
    if salary > 100000:
        guidance['job_market_outlook'] = 'Excellent'
    elif salary > 70000:
        guidance['job_market_outlook'] = 'Very Good'
    
    guidance['resume_tips'] = [
        'Highlight projects that demonstrate real-world problems solved',
        'Include specific technologies and versions used',
        'Quantify achievements with numbers where possible',
        'Tailor your resume for each application',
        'Keep it to 1-2 pages maximum'
    ]
    
    return guidance

def match_jobs_skills(skills):
    """Match resume skills to available engineering jobs"""
    skill_set = set(s.lower().strip() for s in skills)
    matched = []
    
    for key, job in ENGINEERING_JOBS.items():
        job_skills = set(s.lower() for s in job['skills'])
        overlap = len(skill_set & job_skills)
        match_pct = int((overlap / len(job_skills)) * 100) if job_skills else 0
        
        if match_pct >= 30:
            matched.append({
                'title': job['title'],
                'match_percentage': match_pct,
                'companies': job['companies'][:3],
                'salary': job['avg_salary'],
                'description': job['description']
            })
    
    matched.sort(key=lambda x: x['match_percentage'], reverse=True)
    return matched[:5]

# ===== ROUTES =====

@app.route('/')
def dashboard():
    """Dashboard with two options: Career Guidance and Resume Maker"""
    flask_session.clear()
    return render_template('index.html')

# ===== CAREER GUIDANCE CHATBOT =====

@app.route('/career-guidance')
def career_guidance():
    """Start or continue career guidance chatbot"""
    if 'career_answers' not in flask_session:
        flask_session['career_answers'] = []
    if 'career_question_index' not in flask_session:
        flask_session['career_question_index'] = 0
    
    current_index = flask_session['career_question_index']
    
    if current_index >= len(CAREER_QUESTIONS):
        guidance = generate_career_guidance(flask_session.get('career_answers', []))
        flask_session['career_guidance'] = guidance
        return render_template('career_results.html', guidance=guidance)
    
    q = CAREER_QUESTIONS[current_index]
    return render_template('career_guidance.html', 
                         question=q, 
                         current_index=current_index, 
                         total=len(CAREER_QUESTIONS))

@app.route('/career-guidance/answer', methods=['POST'])
def career_guidance_answer():
    """Process answer and return next question or results"""
    data = request.get_json()
    answer = data.get('answer')
    question_id = data.get('question_id')
    
    if 'career_answers' not in flask_session:
        flask_session['career_answers'] = []
    
    flask_session['career_answers'].append({
        'id': question_id,
        'answer': answer
    })
    
    flask_session['career_question_index'] = flask_session.get('career_question_index', 0) + 1
    next_index = flask_session['career_question_index']
    
    if next_index >= len(CAREER_QUESTIONS):
        guidance = generate_career_guidance(flask_session.get('career_answers', []))
        flask_session['career_guidance'] = guidance
        return jsonify({
            'complete': True,
            'redirect': url_for('career_results')
        })
    
    next_q = CAREER_QUESTIONS[next_index]
    return jsonify({
        'complete': False,
        'next_question': next_q,
        'progress': f'{next_index + 1}/{len(CAREER_QUESTIONS)}'
    })

@app.route('/career-guidance/results')
def career_results():
    """Show career guidance results"""
    if 'career_guidance' not in flask_session:
        return redirect(url_for('career_guidance'))
    return render_template('career_results.html', guidance=flask_session['career_guidance'])

@app.route('/career-guidance/restart', methods=['POST'])
def career_restart():
    """Restart career guidance"""
    flask_session.pop('career_answers', None)
    flask_session.pop('career_question_index', None)
    flask_session.pop('career_guidance', None)
    return jsonify({'success': True, 'redirect': url_for('career_guidance')})

# ===== RESUME MAKER =====

@app.route('/resume-maker')
def resume_maker():
    """Start resume maker - step 1"""
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {
            'personal': {},
            'education': [],
            'experience': [],
            'skills': [],
            'projects': []
        }
    flask_session['resume_step'] = 1
    return render_template('resume_maker.html', 
                         step=1, 
                         resume_data=flask_session['resume_data'],
                         generated_resume=None,
                         matched_jobs=None)

@app.route('/resume-maker/step/<int:step>')
def resume_step(step):
    """Show specific step of resume maker"""
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {'personal': {}, 'education': [], 'experience': [], 'skills': [], 'projects': []}
    flask_session['resume_step'] = step
    return render_template('resume_maker.html', 
                         step=step, 
                         resume_data=flask_session['resume_data'],
                         generated_resume=None,
                         matched_jobs=None)

@app.route('/resume-maker/personal', methods=['POST'])
def resume_personal():
    data = request.get_json()
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {'personal': {}, 'education': [], 'experience': [], 'skills': [], 'projects': []}
    flask_session['resume_data']['personal'] = data
    flask_session.modified = True
    return jsonify({'success': True, 'next_step': 2})

@app.route('/resume-maker/education', methods=['POST'])
def resume_education():
    data = request.get_json()
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {'personal': {}, 'education': [], 'experience': [], 'skills': [], 'projects': []}
    if 'education' not in flask_session['resume_data']:
        flask_session['resume_data']['education'] = []
    flask_session['resume_data']['education'].append(data)
    flask_session.modified = True
    return jsonify({'success': True, 'next_step': 3})

@app.route('/resume-maker/experience', methods=['POST'])
def resume_experience():
    data = request.get_json()
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {'personal': {}, 'education': [], 'experience': [], 'skills': [], 'projects': []}
    if 'experience' not in flask_session['resume_data']:
        flask_session['resume_data']['experience'] = []
    flask_session['resume_data']['experience'].append(data)
    flask_session.modified = True
    return jsonify({'success': True, 'next_step': 4})

@app.route('/resume-maker/skills', methods=['POST'])
def resume_skills():
    data = request.get_json()
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {'personal': {}, 'education': [], 'experience': [], 'skills': [], 'projects': []}
    flask_session['resume_data']['skills'] = data.get('skills', [])
    flask_session.modified = True
    return jsonify({'success': True, 'next_step': 5})

@app.route('/resume-maker/projects', methods=['POST'])
def resume_projects():
    data = request.get_json()
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {'personal': {}, 'education': [], 'experience': [], 'skills': [], 'projects': []}
    if 'projects' not in flask_session['resume_data']:
        flask_session['resume_data']['projects'] = []
    flask_session['resume_data']['projects'].append(data)
    flask_session.modified = True
    return jsonify({'success': True, 'next_step': 6})

@app.route('/resume-maker/generate', methods=['POST'])
def resume_generate():
    if 'resume_data' not in flask_session:
        return jsonify({'error': 'No resume data'}), 400
    
    data = flask_session['resume_data']
    
    personal = data.get('personal', {})
    name = personal.get('name', 'Your Name')
    email = personal.get('email', 'email@example.com')
    phone = personal.get('phone', '123-456-7890')
    location = personal.get('location', 'City, State')
    
    edu_parts = []
    for edu in data.get('education', []):
        degree = edu.get('degree', '')
        school = edu.get('school', '')
        grad = edu.get('graduation', '')
        if degree and school:
            edu_parts.append(f"{degree} | {school}" + (f" — {grad}" if grad else ""))
    
    exp_parts = []
    for exp in data.get('experience', []):
        title = exp.get('title', '')
        company = exp.get('company', '')
        duration = exp.get('duration', '')
        bullets = exp.get('bullets', [])
        if title and company:
            bullet_text = '\n'.join([f"• {b}" for b in bullets[:5]]) if bullets else "• Responsible for key responsibilities"
            exp_parts.append(f"{title} at {company} ({duration})\n{bullet_text}")
    
    skills = ', '.join(data.get('skills', [])[:12])
    
    proj_parts = []
    for proj in data.get('projects', []):
        p_name = proj.get('name', '')
        p_desc = proj.get('description', '')
        p_tech = proj.get('technologies', '')
        if p_name:
            proj_parts.append(f"**{p_name}**{f' – {p_desc}' if p_desc else ''}{f' (Tech: {p_tech})' if p_tech else ''}")
    
    matched_jobs = match_jobs_skills(data.get('skills', []))
    
    resume_text = f"""============================================================
                        ENGINEERING RESUME
============================================================

{name}
{phone} | {email} | {location}

============================================================
PROFESSIONAL SUMMARY
============================================================

Results-oriented engineering professional with expertise in 
{skills}. Proven experience in developing and implementing 
engineering solutions that drive results.

============================================================
EDUCATION
============================================================
{chr(10).join(edu_parts) if edu_parts else "• Bachelor of Science in Computer Science | University Name"}

============================================================
PROFESSIONAL EXPERIENCE
============================================================
{chr(10).join(exp_parts) if exp_parts else "• Software Engineer Intern | Tech Company | 2023-2024\n• Developed and maintained software applications"}

============================================================
TECHNICAL SKILLS
============================================================
{skills}

============================================================
PROJECTS
============================================================
{chr(10).join(proj_parts) if proj_parts else "• [Your Project Name]\n  Description of project and impact\n  Technologies used."}

============================================================
CAREER OBJECTIVES
============================================================
Seeking a challenging engineering position where I can utilize my skills and contribute to innovative projects.
"""
    
    flask_session['generated_resume'] = resume_text
    flask_session['matched_jobs'] = matched_jobs
    
    return jsonify({
        'success': True,
        'resume': resume_text,
        'matched_jobs': matched_jobs
    })

@app.route('/resume-maker/result')
def resume_result():
    """Show generated resume and job matches"""
    if 'generated_resume' not in flask_session:
        return redirect(url_for('resume_maker'))
    return render_template('resume_result.html', 
                         resume=flask_session['generated_resume'],
                         jobs=flask_session.get('matched_jobs', []))

@app.route('/resume-maker/restart', methods=['POST'])
def resume_restart():
    """Restart resume maker"""
    flask_session.pop('resume_data', None)
    flask_session.pop('resume_step', None)
    flask_session.pop('generated_resume', None)
    flask_session.pop('matched_jobs', None)
    return jsonify({'success': True, 'redirect': url_for('resume_maker')})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
