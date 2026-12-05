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

# 10 Career Guidance Questions (UNCHANGED)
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
                'description': job['description'],
                'required_skills': job['skills'][:8]
            })
    
    matched.sort(key=lambda x: x['match_percentage'], reverse=True)
    return matched[:5]

def generate_professional_resume(data):
    """Generate a professional HTML resume"""
    personal = data.get('personal', {})
    name = personal.get('name', 'Your Name')
    email = personal.get('email', 'email@example.com')
    phone = personal.get('phone', '123-456-7890')
    location = personal.get('location', 'City, State')
    linkedin = personal.get('linkedin', '')
    github = personal.get('github', '')
    portfolio = personal.get('portfolio', '')
    
    # Professional Summary
    skills_list = data.get('skills', [])
    top_skills = ', '.join(skills_list[:8]) if skills_list else 'Various technologies'
    summary = f"Results-driven software engineer with expertise in {top_skills}. Proven track record of delivering scalable solutions, optimizing system performance, and collaborating with cross-functional teams to drive technical innovation. Passionate about clean code, modern architectures, and continuous learning."
    
    # Education
    education_html = ''
    for edu in data.get('education', []):
        degree = edu.get('degree', '')
        school = edu.get('school', '')
        grad = edu.get('graduation', '')
        gpa = edu.get('gpa', '')
        if degree and school:
            education_html += f"""
            <div class="education-item">
                <div class="edu-header">
                    <span class="degree">{degree}</span>
                    <span class="graduation">{grad}</span>
                </div>
                <div class="school">{school}</div>
                {f'<div class="gpa">GPA: {gpa}</div>' if gpa else ''}
            </div>"""
    
    if not education_html:
        education_html = '<div class="education-item"><div class="edu-header"><span class="degree">Bachelor of Science in Computer Science</span><span class="graduation">2024</span></div><div class="school">University Name</div></div>'
    
    # Technical Skills - grouped by category
    skills = data.get('skills', [])
    skill_categories = {
        'Languages': [],
        'Frameworks & Libraries': [],
        'Databases & Storage': [],
        'Cloud & DevOps': [],
        'Tools & Others': []
    }
    
    lang_keywords = ['python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'go', 'rust', 'swift', 'kotlin', 'php', 'ruby', 'scala', 'r', 'sql', 'html', 'css']
    fw_keywords = ['react', 'vue', 'angular', 'node.js', 'express', 'django', 'flask', 'spring', 'rails', 'laravel', 'next.js', 'nuxt', 'svelte', 'jquery', 'bootstrap', 'tailwind', 'material-ui']
    db_keywords = ['postgresql', 'mysql', 'mongodb', 'redis', 'elasticsearch', 'dynamodb', 'cassandra', 'sqlite', 'oracle', 'sql server', 'firebase', 'supabase']
    cloud_keywords = ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'ci/cd', 'jenkins', 'github actions', 'gitlab ci', 'circleci', 'ansible', 'prometheus', 'grafana', 'linux', 'nginx']
    
    for skill in skills:
        skill_lower = skill.lower()
        if any(k in skill_lower for k in lang_keywords):
            skill_categories['Languages'].append(skill)
        elif any(k in skill_lower for k in fw_keywords):
            skill_categories['Frameworks & Libraries'].append(skill)
        elif any(k in skill_lower for k in db_keywords):
            skill_categories['Databases & Storage'].append(skill)
        elif any(k in skill_lower for k in cloud_keywords):
            skill_categories['Cloud & DevOps'].append(skill)
        else:
            skill_categories['Tools & Others'].append(skill)
    
    skills_html = ''
    for category, items in skill_categories.items():
        if items:
            skills_html += f"""
            <div class="skill-category">
                <h4>{category}</h4>
                <div class="skill-tags">
                    {''.join([f'<span class="skill-tag">{item}</span>' for item in items])}
                </div>
            </div>"""
    
    if not skills_html:
        skills_html = '<div class="skill-category"><h4>Technical Skills</h4><div class="skill-tags"><span class="skill-tag">Add skills in Step 3</span></div></div>'
    
    # Work Experience
    experience_html = ''
    for exp in data.get('experience', []):
        title = exp.get('title', '')
        company = exp.get('company', '')
        duration = exp.get('duration', '')
        location_exp = exp.get('location', '')
        bullets = exp.get('bullets', [])
        if title and company:
            bullet_html = ''.join([f'<li>{b}</li>' for b in bullets[:6]]) if bullets else '<li>Describe your key achievements and responsibilities</li>'
            experience_html += f"""
            <div class="experience-item">
                <div class="exp-header">
                    <div>
                        <div class="job-title">{title}</div>
                        <div class="company">{company}{f' · {location_exp}' if location_exp else ''}</div>
                    </div>
                    <span class="duration">{duration}</span>
                </div>
                <ul class="bullets">
                    {bullet_html}
                </ul>
            </div>"""
    
    if not experience_html:
        experience_html = """
        <div class="experience-item">
            <div class="exp-header">
                <div>
                    <div class="job-title">Software Engineer</div>
                    <div class="company">Company Name</div>
                </div>
                <span class="duration">2023 - Present</span>
            </div>
            <ul class="bullets">
                <li>Describe your key achievements and responsibilities</li>
                <li>Quantify impact with metrics where possible</li>
            </ul>
        </div>"""
    
    # Projects
    projects_html = ''
    for proj in data.get('projects', []):
        p_name = proj.get('name', '')
        p_desc = proj.get('description', '')
        p_tech = proj.get('technologies', '')
        p_link = proj.get('link', '')
        if p_name:
            projects_html += f"""
            <div class="project-item">
                <div class="project-header">
                    <h4>{p_name}</h4>
                    {f'<a href="{p_link}" target="_blank" class="project-link"><i class="bi bi-box-arrow-up-right"></i></a>' if p_link else ''}
                </div>
                <p class="project-desc">{p_desc}</p>
                {f'<div class="project-tech">Technologies: {p_tech}</div>' if p_tech else ''}
            </div>"""
    
    if not projects_html:
        projects_html = """
        <div class="project-item">
            <div class="project-header">
                <h4>Project Name</h4>
            </div>
            <p class="project-desc">Describe your project, the problem it solves, and your role.</p>
            <div class="project-tech">Technologies: Python, React, PostgreSQL</div>
        </div>"""
    
    # Contact links
    contact_links = []
    if email:
        contact_links.append(f'<a href="mailto:{email}" class="contact-link"><i class="bi bi-envelope"></i> {email}</a>')
    if phone:
        contact_links.append(f'<a href="tel:{phone}" class="contact-link"><i class="bi bi-phone"></i> {phone}</a>')
    if location:
        contact_links.append(f'<span class="contact-link"><i class="bi bi-geo-alt"></i> {location}</span>')
    if linkedin:
        contact_links.append(f'<a href="{linkedin}" target="_blank" class="contact-link"><i class="bi bi-linkedin"></i> LinkedIn</a>')
    if github:
        contact_links.append(f'<a href="{github}" target="_blank" class="contact-link"><i class="bi bi-github"></i> GitHub</a>')
    if portfolio:
        contact_links.append(f'<a href="{portfolio}" target="_blank" class="contact-link"><i class="bi bi-globe"></i> Portfolio</a>')
    
    # Build complete HTML resume
    resume_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{name} - Resume</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css" rel="stylesheet">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            line-height: 1.6;
            color: #1a1a2e;
            background: #ffffff;
            font-size: 14px;
        }}
        .resume-container {{
            max-width: 800px;
            margin: 0 auto;
            padding: 40px;
            background: #ffffff;
        }}
        /* Header */
        .header {{
            text-align: center;
            margin-bottom: 32px;
            padding-bottom: 24px;
            border-bottom: 2px solid #1e3a5f;
        }}
        .name {{
            font-size: 32px;
            font-weight: 700;
            color: #1e3a5f;
            letter-spacing: -0.5px;
            margin-bottom: 8px;
        }}
        .contact-info {{
            display: flex;
            justify-content: center;
            flex-wrap: wrap;
            gap: 16px;
            font-size: 13px;
            color: #4a5568;
        }}
        .contact-link {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            color: #2b6cb0;
            text-decoration: none;
            font-weight: 500;
            transition: color 0.2s;
        }}
        .contact-link:hover {{
            color: #1e3a5f;
        }}
        .contact-link:not(a) {{
            color: #4a5568;
        }}
        /* Sections */
        .section {{
            margin-bottom: 28px;
        }}
        .section-title {{
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 16px;
            font-weight: 600;
            color: #1e3a5f;
            margin-bottom: 16px;
            padding-bottom: 8px;
            border-bottom: 2px solid #e2e8f0;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .section-title i {{
            color: #2b6cb0;
            font-size: 18px;
        }}
        /* Summary */
        .summary-text {{
            font-size: 14px;
            line-height: 1.7;
            color: #2d3748;
        }}
        /* Education */
        .education-item {{
            margin-bottom: 16px;
            padding-left: 16px;
            border-left: 3px solid #2b6cb0;
        }}
        .edu-header {{
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            margin-bottom: 4px;
        }}
        .degree {{
            font-weight: 600;
            font-size: 14px;
            color: #1a1a2e;
        }}
        .graduation {{
            font-size: 13px;
            color: #718096;
            font-weight: 500;
        }}
        .school {{
            font-size: 13px;
            color: #4a5568;
            margin-bottom: 2px;
        }}
        .gpa {{
            font-size: 12px;
            color: #2b6cb0;
            font-weight: 500;
        }}
        /* Skills */
        .skills-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
        }}
        .skill-category {{
            background: #f7fafc;
            padding: 16px;
            border-radius: 8px;
            border: 1px solid #e2e8f0;
        }}
        .skill-category h4 {{
            font-size: 12px;
            font-weight: 600;
            color: #2b6cb0;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 10px;
        }}
        .skill-tags {{
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
        }}
        .skill-tag {{
            background: #ebf4ff;
            color: #2b6cb0;
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 500;
        }}
        /* Experience */
        .experience-item {{
            margin-bottom: 20px;
            padding-left: 16px;
            border-left: 3px solid #2b6cb0;
        }}
        .exp-header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 10px;
            flex-wrap: wrap;
            gap: 8px;
        }}
        .job-title {{
            font-size: 15px;
            font-weight: 600;
            color: #1a1a2e;
        }}
        .company {{
            font-size: 13px;
            color: #4a5568;
            margin-top: 2px;
        }}
        .duration {{
            font-size: 12px;
            font-weight: 500;
            color: #2b6cb0;
            background: #ebf4ff;
            padding: 4px 10px;
            border-radius: 20px;
            white-space: nowrap;
        }}
        .bullets {{
            list-style: none;
            padding: 0;
        }}
        .bullets li {{
            position: relative;
            padding-left: 18px;
            margin-bottom: 6px;
            font-size: 13px;
            color: #2d3748;
            line-height: 1.6;
        }}
        .bullets li::before {{
            content: '▸';
            position: absolute;
            left: 0;
            color: #2b6cb0;
            font-weight: bold;
        }}
        /* Projects */
        .project-item {{
            margin-bottom: 16px;
            padding: 16px;
            background: #f7fafc;
            border-radius: 8px;
            border: 1px solid #e2e8f0;
        }}
        .project-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 8px;
        }}
        .project-header h4 {{
            font-size: 14px;
            font-weight: 600;
            color: #1a1a2e;
        }}
        .project-link {{
            color: #2b6cb0;
            font-size: 14px;
            transition: color 0.2s;
        }}
        .project-link:hover {{
            color: #1e3a5f;
        }}
        .project-desc {{
            font-size: 13px;
            color: #4a5568;
            line-height: 1.6;
            margin-bottom: 8px;
        }}
        .project-tech {{
            font-size: 12px;
            color: #718096;
            font-style: italic;
        }}
        /* Print styles */
        @media print {{
            .resume-container {{
                padding: 0;
                max-width: none;
            }}
            .no-print {{
                display: none !important;
            }}
            body {{
                -webkit-print-color-adjust: exact;
                print-color-adjust: exact;
            }}
            .section-title {{
                border-bottom-color: #1e3a5f;
            }}
        }}
    </style>
</head>
<body>
    <div class="resume-container">
        <!-- Header -->
        <header class="header">
            <h1 class="name">{name}</h1>
            <div class="contact-info">
                {''.join(contact_links)}
            </div>
        </header>

        <!-- Professional Summary -->
        <section class="section">
            <h2 class="section-title"><i class="bi bi-person-lines-fill"></i> Professional Summary</h2>
            <p class="summary-text">{summary}</p>
        </section>

        <!-- Technical Skills -->
        <section class="section">
            <h2 class="section-title"><i class="bi bi-cpu"></i> Technical Skills</h2>
            <div class="skills-grid">
                {skills_html}
            </div>
        </section>

        <!-- Work Experience -->
        <section class="section">
            <h2 class="section-title"><i class="bi bi-briefcase"></i> Work Experience</h2>
            {experience_html}
        </section>

        <!-- Projects -->
        <section class="section">
            <h2 class="section-title"><i class="bi bi-folder"></i> Projects</h2>
            {projects_html}
        </section>

        <!-- Education -->
        <section class="section">
            <h2 class="section-title"><i class="bi bi-mortarboard"></i> Education</h2>
            {education_html}
        </section>
    </div>
</body>
</html>"""
    
    return resume_html

# ===== ROUTES =====

@app.route('/')
def dashboard():
    """Dashboard with two options: Career Guidance and Resume Maker"""
    flask_session.clear()
    return render_template('index.html')

# ===== CAREER GUIDANCE CHATBOT (UNCHANGED) =====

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

# ===== RESUME MAKER (4 STEPS) =====

@app.route('/resume-maker')
def resume_maker():
    """Start resume maker - step 1"""
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {
            'personal': {},
            'education': [],
            'skills': [],
            'experience': [],  # Combined work experience
            'projects': []     # Projects
        }
    flask_session['resume_step'] = 1
    return render_template('resume_maker.html', 
                         step=1, 
                         resume_data=flask_session['resume_data'],
                         generated_resume=flask_session.get('generated_resume'),
                         matched_jobs=flask_session.get('matched_jobs'))

@app.route('/resume-maker/step/<int:step>')
def resume_step(step):
    """Show specific step of resume maker (1-4)"""
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {'personal': {}, 'education': [], 'skills': [], 'experience': [], 'projects': []}
    flask_session['resume_step'] = step
    
    # For step 4, regenerate resume from session data (avoids cookie size limit)
    generated_resume = None
    matched_jobs = None
    if step == 4 and flask_session.get('resume_data'):
        data = flask_session['resume_data']
        generated_resume = generate_professional_resume(data)
        matched_jobs = match_jobs_skills(data.get('skills', []))
    
    return render_template('resume_maker.html', 
                         step=step, 
                         resume_data=flask_session['resume_data'],
                         generated_resume=generated_resume,
                         matched_jobs=matched_jobs)

@app.route('/resume-maker/personal', methods=['POST'])
def resume_personal():
    data = request.get_json()
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {'personal': {}, 'education': [], 'skills': [], 'experience': [], 'projects': []}
    flask_session['resume_data']['personal'] = data
    flask_session.modified = True
    return jsonify({'success': True, 'next_step': 2})

@app.route('/resume-maker/education', methods=['POST'])
def resume_education():
    data = request.get_json()
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {'personal': {}, 'education': [], 'skills': [], 'experience': [], 'projects': []}
    if 'education' not in flask_session['resume_data']:
        flask_session['resume_data']['education'] = []
    flask_session['resume_data']['education'].append(data)
    flask_session.modified = True
    return jsonify({'success': True})

@app.route('/resume-maker/experience', methods=['POST'])
def resume_experience():
    """Combined endpoint for work experience and projects (Step 2 & 3)"""
    data = request.get_json()
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {'personal': {}, 'education': [], 'skills': [], 'experience': [], 'projects': []}
    
    exp_type = data.get('type', 'experience')  # 'experience' or 'project'
    
    if exp_type == 'project':
        if 'projects' not in flask_session['resume_data']:
            flask_session['resume_data']['projects'] = []
        flask_session['resume_data']['projects'].append(data)
    else:
        if 'experience' not in flask_session['resume_data']:
            flask_session['resume_data']['experience'] = []
        flask_session['resume_data']['experience'].append(data)
    
    flask_session.modified = True
    return jsonify({'success': True})

@app.route('/resume-maker/skills', methods=['POST'])
def resume_skills():
    data = request.get_json()
    if 'resume_data' not in flask_session:
        flask_session['resume_data'] = {'personal': {}, 'education': [], 'skills': [], 'experience': [], 'projects': []}
    flask_session['resume_data']['skills'] = data.get('skills', [])
    flask_session.modified = True
    return jsonify({'success': True})

@app.route('/resume-maker/generate', methods=['POST'])
def resume_generate():
    if 'resume_data' not in flask_session:
        return jsonify({'error': 'No resume data'}), 400
    
    data = flask_session['resume_data']
    
    # Generate professional HTML resume
    resume_html = generate_professional_resume(data)
    
    # Job matching
    matched_jobs = match_jobs_skills(data.get('skills', []))
    
    flask_session['generated_resume'] = resume_html
    flask_session['matched_jobs'] = matched_jobs
    flask_session.modified = True
    
    return jsonify({
        'success': True,
        'resume': resume_html,
        'matched_jobs': matched_jobs
    })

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
