import os
from flask import Flask, render_template, request, jsonify, session as flask_session, redirect, url_for
from werkzeug.utils import secure_filename
import PyPDF2
import docx

app = Flask(__name__)
app.secret_key = 'careerpilot-engineering-2024'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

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

# Standard engineering resume template
RESUME_TEMPLATE = """{header}

{education_section}

{experience_section}

{skills_section}

{projects_section}

{objectives_section}
"""

@app.route('/')
def dashboard():
    return render_template('index.html')

# ===== CAREER GUIDANCE CHATBOT =====

@app.route('/career-guidance')
def career_guidance():
    if 'answers' not in flask_session:
        flask_session['answers'] = []
    if 'question_index' not in flask_session:
        flask_session['question_index'] = 0
    
    questions = [
        {
            'id': 1,
            'question': 'What is your highest level of education or current education status?',
            'type': 'select',
            'options': ['High School', 'Bachelor\'s Degree', 'Master\'s Degree', 'PhD', 'Diploma/Associate', 'Currently Studying']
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
            'question': 'What are your salary expectations? (per year)',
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
            'question': 'Which of these matters most to you in a job?',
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
    
    current_index = flask_session.get('question_index', 0)
    
    if current_index >= len(questions):
        # All answers collected, show guidance
        guidance = generate_career_guidance(flask_session.get('answers', []))
        flask_session['guidance'] = guidance
        return render_template('career_results.html', guidance=guidance, completed=True)
    
    q = questions[current_index]
    return render_template('career_guidance.html', question=q, questions=questions, current_index=current_index, total=len(questions))

def generate_career_guidance(answers):
    """Generate personalized career guidance based on collected answers"""
    guidance = {
        'recommended_roles': [],
        'suggested_learning': [],
        'job_market_outlook': 'Good',
        'resume_tips': []
    }
    
    selected_languages = [a for a in answers if a.get('type') == 'multi_select' and 'languages' in a.get('question', '').lower()]
    education = next((a.get('answer') for a in answers if a.get('type') == 'select' and 'education' in a.get('question', '').lower()), None)
    frontend_backend = next((a.get('answer') for a in answers if a.get('type') == 'select' and 'frontend' in a.get('question', '').lower() and 'fullstack' not in a.get('question', '').lower()), None)
    salary = next((a.get('answer') for a in answers if a.get('type') == 'number'), 0)
    problems = next((a.get('answer') for a in answers if a.get('type') == 'select' and 'problems' in a.get('question', '').lower()), None)
    interests = next((a.get('answer') for a in answers if a.get('type') == 'select' and 'area' in a.get('question', '').lower()), None)
    
    # Software engineering path
    if frontend_backend == 'Full Stack' or (frontend_backend == 'Frontend' and 'JavaScript' in str(selected_languages)):
        guidance['recommended_roles'].append({'title': 'Full Stack Developer', 'match': 'High'})
        guidance['recommended_roles'].append({'title': 'Frontend Developer', 'match': 'Medium-High'})
    
    if frontend_backend == 'Backend' or ('Python' in str(selected_languages) and 'Java' in str(selected_languages)):
        guidance['recommended_roles'].append({'title': 'Backend Developer', 'match': 'High'})
        guidance['recommended_roles'].append({'title': 'Software Engineer', 'match': 'Medium'})
    
    if 'Data Science' in str(interests) or 'Python' in str(selected_languages):
        guidance['recommended_roles'].append({'title': 'Data Scientist', 'match': 'Medium-High'})
        guidance['recommended_roles'].append({'title': 'ML Engineer', 'match': 'Medium'})
    
    if 'Cybersecurity' in str(interests):
        guidance['recommended_roles'].append({'title': 'Cybersecurity Analyst', 'match': 'High'})
    
    if 'Cloud Computing' in str(interests):
        guidance['recommended_roles'].append({'title': 'Cloud Architect', 'match': 'Medium-High'})
    
    # Suggested learning
    if 'Python' in str(selected_languages):
        guidance['suggested_learning'].append('Python programming fundamentals')
    if 'JavaScript' in str(selected_languages):
        guidance['suggested_learning'].append('JavaScript and React')
    if 'SQL' in str(selected_languages):
        guidance['suggested_learning'].append('Database management and SQL queries')
    guidance['suggested_learning'].append('Version control with Git')
    guidance['suggested_learning'].append('Cloud platforms (AWS, Azure, or GCP)')
    
    # Job market outlook
    if salary and salary > 100000:
        guidance['job_market_outlook'] = 'Excellent'
    elif salary and salary > 70000:
        guidance['job_market_outlook'] = 'Very Good'
    
    # Resume tips
    guidance['resume_tips'] = [
        'Highlight projects that demonstrate real-world problems solved',
        'Include specific technologies and versions used',
        'Quantify achievements with numbers where possible',
        'Tailor your resume for each application',
        'Keep it to 1-2 pages maximum'
    ]
    
    return guidance

@app.route('/career-guidance/answer', methods=['POST'])
def career_guidance_answer():
    data = request.get_json()
    answer = data.get('answer')
    question_id = data.get('question_id')
    
    if 'answers' not in flask_session:
        flask_session['answers'] = []
    
    # Store answer with question context
    flask_session['answers'].append({
        'question_id': question_id,
        'answer': answer,
        'type': determine_question_type(question_id)
    })
    
    flask_session['question_index'] = flask_session.get('question_index', 0) + 1
    
    next_index = flask_session.get('question_index', 0)
    
    if next_index >= 10:
        # All answers collected
        guidance = generate_career_guidance(flask_session.get('answers', []))
        flask_session['guidance'] = guidance
        return jsonify({
            'complete': True,
            'guidance_summary': f"Based on your answers, here are your top career recommendations: {', '.join([r['title'] for r in guidance['recommended_roles'][:3]])}"
        })
    
    # Get next question
    questions = [
        {'id': 1, 'question': 'What is your highest level of education or current education status?', 'type': 'select'},
        {'id': 2, 'question': 'Which area of engineering interests you most?', 'type': 'select'},
        {'id': 3, 'question': 'What programming languages are you most comfortable with?', 'type': 'multi_select'},
        {'id': 4, 'question': 'What type of work environment do you prefer?', 'type': 'select'},
        {'id': 5, 'question': 'What are your salary expectations? (per year)', 'type': 'number'},
        {'id': 6, 'question': 'Do you prefer working on frontend, backend, or fullstack?', 'type': 'select'},
        {'id': 7, 'question': 'What is your current coding experience level?', 'type': 'select'},
        {'id': 8, 'question': 'Which of these matters most to you in a job?', 'type': 'multi_select'},
        {'id': 9, 'question': 'Do you have any preferred location or willingness to relocate?', 'type': 'select'},
        {'id': 10, 'question': 'What kind of problems do you enjoy solving most?', 'type': 'select'}
    ]
    
    if next_index < len(questions):
        next_q = questions[next_index]
        return jsonify({
            'complete': False,
            'next_question': {
                'id': next_q['id'],
                'question': next_q['question'],
                'type': next_q['type']
            }
        })
    
    return jsonify({'complete': True})

def determine_question_type(question_id):
    types = {1: 'select', 2: 'select', 3: 'multi_select', 4: 'select', 5: 'number', 
             6: 'select', 7: 'select', 8: 'multi_select', 9: 'select', 10: 'select'}
    return types.get(question_id, 'text')

# ===== RESUME MAKER =====

@app.route('/resume-maker')
def resume_maker():
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {
            'personal': {},
            'education': [],
            'experience': [],
            'skills': [],
            'projects': []
        }
    
    return render_template('resume_maker.html', 
                         resume_data=flask_session['resume_data'],
                         step=1,
                         steps=5)

@app.route('/resume-maker/personal', methods=['POST'])
def resume_personal():
    data = request.get_json()
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {'personal': {}, 'education': [], 'experience': [], 'skills': [], 'projects': []}
    
    flask_session['resume_data']['personal'] = data
    return jsonify({'success': True, 'step': 2})

@app.route('/resume-maker/education', methods=['POST'])
def resume_education():
    data = request.get_json()
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {'personal': {}, 'education': [], 'experience': [], 'skills': [], 'projects': []}
    
    if not flask_session['resume_data']['education']:
        flask_session['resume_data']['education'] = []
    flask_session['resume_data']['education'].append(data)
    
    return jsonify({'success': True, 'step': 3})

@app.route('/resume-maker/experience', methods=['POST'])
def resume_experience():
    data = request.get_json()
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {'personal': {}, 'education': [], 'experience': [], 'skills': [], 'projects': []}
    
    if not flask_session['resume_data']['experience']:
        flask_session['resume_data']['experience'] = []
    flask_session['resume_data']['experience'].append(data)
    
    return jsonify({'success': True, 'step': 4})

@app.route('/resume-maker/skills', methods=['POST'])
def resume_skills():
    data = request.get_json()
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {'personal': {}, 'education': [], 'experience': [], 'skills': [], 'projects': []}
    
    if not flask_session['resume_data']['skills']:
        flask_session['resume_data']['skills'] = []
    flask_session['resume_data']['skills'].extend(data.get('skills', []))
    
    return jsonify({'success': True, 'step': 5})

@app.route('/resume-maker/projects', methods=['POST'])
def resume_projects():
    data = request.get_json()
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {'personal': {}, 'education': [], 'experience': [], 'skills': [], 'projects': []}
    
    if not flask_session['resume_data']['projects']:
        flask_session['resume_data']['projects'] = []
    flask_session['resume_data']['projects'].append(data)
    
    return jsonify({'success': True, 'step': 6})

@app.route('/resume-maker/generate', methods=['POST'])
def resume_generate():
    if 'resume_data' not in flask_session:
        return jsonify({'error': 'No resume data'}), 400
    
    data = flask_session['resume_data']
    
    # Generate resume in engineering format
    name = data.get('personal', {}).get('name', 'Your Name')
    email = data.get('personal', {}).get('email', 'email@example.com')
    phone = data.get('personal', {}).get('phone', '123-456-7890')
    location = data.get('personal', {}).get('location', 'City, State')
    
    # Education
    edu_parts = []
    for edu in data.get('education', []):
        degree = edu.get('degree', '')
        school = edu.get('school', '')
        graduation = edu.get('graduation', '')
        if degree and school:
            edu_parts.append(f"{degree} in {degree.split()[0]} | {school}" + (f" — {graduation}" if graduation else ""))
    
    # Experience
    exp_parts = []
    for exp in data.get('experience', []):
        title = exp.get('title', '')
        company = exp.get('company', '')
        duration = exp.get('duration', '')
        bullets = exp.get('bullets', [])
        if title and company:
            bullet_text = '\n'.join([f"• {b}" for b in bullets[:5]]) if bullets else "• Responsible for key responsibilities"
            exp_parts.append(f"{title} at {company} ({duration})\n{bullet_text}")
    
    # Skills
    skills = ', '.join(data.get('skills', [])[:10])
    
    # Projects
    proj_parts = []
    for proj in data.get('projects', []):
        name_p = proj.get('name', '')
        desc = proj.get('description', '')
        technologies = proj.get('technologies', '')
        if name_p:
            proj_parts.append(f"**{name_p}**{f' – {desc}' if desc else ''}{f' (Tech: {technologies})' if technologies else ''}")
    
    # Job matching based on resume content
    matched_jobs = match_jobs_skills(data.get('skills', []), data.get('education', []), data.get('experience', []))
    
    resume_content = RESUME_TEMPLATE.format(
        header=f"""{'='*60}
          ENGINEERING RESUME
          {'='*60}
          
          {name}
          {phone} | {email} | {location}
          
          {'='*60}
          PROFESSIONAL SUMMARY
          {'='*60}
          
          Results-oriented engineering professional with expertise in 
          {skills}. Proven experience in developing and implementing 
          engineering solutions that drive results.
          {'='*60}""",
        education_section=f"""\n\nEDUCATION
          {'='*40}"""
                + '\n'.join(edu_parts if edu_parts else ['• Bachelor of Science in Computer Science | University Name']),
        experience_section=f"""\n\nPROFESSIONAL EXPERIENCE
          {'='*40}"""
                + '\n'.join(exp_parts if exp_parts else ['• Software Engineer Intern | Tech Company | 2023-2024\n• Developed and maintained software applications']),
        skills_section=f"""\n\nTECHNICAL SKILLS
          {'='*40}"""
                + f"\n{skills}",
        projects_section=f"""\n\nPROJECTS
          {'='*40}"""
                + '\n'.join(proj_parts if proj_parts else ['• [Your Project Name]\n  Description of project and impact\n  Technologies used.']),
        objectives_section=f"""\n\nCAREER OBJECTIVES
          {'='*40}"""
                + "\nSeeking a challenging engineering position where I can utilize my skills and contribute to innovative projects."
    )
    
    # Store generated resume
    flask_session['generated_resume'] = resume_content
    flask_session['matched_jobs'] = matched_jobs
    
    return jsonify({
        'success': True,
        'resume': resume_content,
        'matched_jobs': matched_jobs
    })

def match_jobs_skills(skills, education, experience):
    """Match resume skills to available engineering jobs"""
    skill_set = set(s.lower().strip() for s in skills)
    matched = []
    
    for key, job in ENGINEERING_JOBS.items():
        job_skills = set(s.lower() for s in job['skills'])
        overlap = len(skill_set & job_skills)
        match_pct = int((overlap / len(job_skills)) * 100) if job_skills else 0
        
        if match_pct >= 30:  # Only show jobs with decent match
            matched.append({
                'title': job['title'],
                'match_percentage': match_pct,
                'companies': job['companies'][:3],
                'salary': job['avg_salary'],
                'description': job['description']
            })
    
    # Sort by match percentage
    matched.sort(key=lambda x: x['match_percentage'], reverse=True)
    
    return matched[:5]  # Return top 5 matches

@app.route('/resume-maker/jobs')
def resume_jobs():
    if 'matched_jobs' not in flask_session:
        return jsonify({'error': 'No jobs data'}), 400
    return jsonify({'jobs': flask_session['matched_jobs']})

@app.route('/resume-maker/clear', methods=['POST'])
def resume_clear():
    flask_session.pop('resume_data', None)
    flask_session.pop('generated_resume', None)
    flask_session.pop('matched_jobs', None)
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)