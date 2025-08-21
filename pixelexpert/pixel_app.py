import os
import re
import mysql.connector
import requests
import json
import hashlib
import logging
from flask import Flask, request, render_template, redirect, url_for, session, flash, send_from_directory, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import PyPDF2
from docx import Document
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
load_dotenv()
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")


if not EMAIL_USER or not EMAIL_PASS:


# Configure logging for detailed debugging
    logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = "talentsync_secret_key_2025"

# Database configuration
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "TalentSyncDB"
}

# Upload folder for storing files
UPLOAD_FOLDER = os.path.join("static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {"pdf", "doc", "docx"}

# Grok API configuration for parsing
groq_api_key = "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"
groq_endpoint = "https://api.groq.com/openai/v1/chat/completions"

# Regex for input validation
EMAIL_REGEX = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
MOBILE_REGEX = r'^\d{10}$'
PASSWORD_REGEX = r'^(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$'
ADMIN_USERNAME_REGEX = r'^admin[a-zA-Z]+$'

def allowed_file(filename):
    """Check if the file extension is allowed."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def validate_email(email):
    """Validate email format."""
    return re.match(EMAIL_REGEX, email)

def validate_mobile(mobile):
    """Validate mobile number format (10 digits)."""
    return re.match(MOBILE_REGEX, mobile)

def validate_password(password):
    """Validate password format (8+ chars, 1 uppercase, 1 number, 1 special char)."""
    return re.match(PASSWORD_REGEX, password)

def validate_admin_username(username):
    """Validate admin username (must start with 'admin' followed by letters)."""
    return re.match(ADMIN_USERNAME_REGEX, username)

def generate_hash(text1, text2):
    """Generate an MD5 hash from two text inputs."""
    start_time = datetime.now()
    combined = text1.strip() + text2.strip()
    hash_value = hashlib.md5(combined.encode()).hexdigest()
    logger.debug(f"Hash generation took {(datetime.now() - start_time).total_seconds()} seconds")
    return hash_value

def extract_text_from_pdf(file_path):
    """Extract text from a PDF file."""
    start_time = datetime.now()
    try:
        with open(file_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ""
            for page_num, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
                else:
                    logger.warning(f"No text extracted from page {page_num} in {file_path}")
                if (datetime.now() - start_time).total_seconds() > 1:
                    logger.debug(f"Pausing PDF extraction for {file_path} after {(datetime.now() - start_time).total_seconds()} seconds")
                    break
            if not text.strip():
                logger.warning(f"Extracted text from PDF {file_path} is empty")
            logger.debug(f"PDF extraction for {file_path} took {(datetime.now() - start_time).total_seconds()} seconds")
            return text
    except Exception as e:
        logger.error(f"Error extracting text from PDF {file_path}: {str(e)}")
        return ""

def extract_text_from_docx(file_path):
    """Extract text from a DOCX file."""
    start_time = datetime.now()
    try:
        doc = Document(file_path)
        text = ""
        for para in doc.paragraphs:
            if para.text.strip():
                text += para.text + "\n"
            else:
                logger.debug(f"Paragraph in {file_path} is empty")
            if (datetime.now() - start_time).total_seconds() > 1:
                logger.debug(f"Pausing DOCX extraction for {file_path} after {(datetime.now() - start_time).total_seconds()} seconds")
                break
        if not text.strip():
            logger.warning(f"Extracted text from DOCX {file_path} is empty")
        logger.debug(f"DOCX extraction for {file_path} took {(datetime.now() - start_time).total_seconds()} seconds")
        return text
    except Exception as e:
        logger.error(f"Error extracting text from DOCX {file_path}: {str(e)}")
        return ""

def extract_text(file_path):
    """Extract text from a file based on its extension."""
    start_time = datetime.now()
    if not os.path.exists(file_path):
        logger.error(f"File does not exist: {file_path}")
        return ""
    if file_path.endswith('.pdf'):
        text = extract_text_from_pdf(file_path)
    elif file_path.endswith('.doc') or file_path.endswith('.docx'):
        text = extract_text_from_docx(file_path)
    else:
        logger.error(f"Unsupported file format: {file_path}")
        return ""
    logger.debug(f"Total text extraction for {file_path} took {(datetime.now() - start_time).total_seconds()} seconds")
    return text

def parse_resume_with_groq(text):
    """Parse a resume using Grok API and return structured data."""
    start_time = datetime.now()
    prompt = f"""
    Extract the following fields from the resume text:
    - Name
    - Email
    - Phone
    - LinkedIn
    - Job Title
    - Skills
    - Experience
    - Education
    - Certifications
    - Projects
    - Location
    - Industry Domain

    Resume Text:
    {text}

    Return the result in the following JSON format:
    {{
        "Name": "John Doe",
        "Email": "john@example.com",
        "Phone": "+91 9876543210",
        "LinkedIn": "https://linkedin.com/in/johndoe",
        "Job Title": "Software Developer",
        "Skills": "Python, Flask, SQL",
        "Experience": "3 years in web development",
        "Education": "B.Tech in Computer Science",
        "Certifications": "AWS Certified Developer",
        "Projects": "Resume Parser, Chatbot",
        "Location": "Chennai, India",
        "Industry Domain": "IT Services"
    }}
    """

    headers = {
        "Authorization": f"Bearer {groq_api_key}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "deepseek-r1-distill-llama-70b",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0
    }

    try:
        response = requests.post(groq_endpoint, headers=headers, data=json.dumps(data))
        response.raise_for_status()
        logger.debug(f"Grok API call for resume parsing took {(datetime.now() - start_time).total_seconds()} seconds")
        return response.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"Error calling Grok API for resume parsing: {e}")
        return {"error": str(e)}

def parse_jd_with_groq(text):
    """Parse a job description using Grok API to extract required skills."""
    start_time = datetime.now()
    prompt = f"""
    Extract the required skills from the following job description text. Be precise and only extract skills that are explicitly mentioned as requirements. Do not infer or add skills that are not clearly stated.

    Job Description Text:
    {text}

    Return the result in the following JSON format:
    {{
        "Required Skills": ["Python", "Flask", "SQL", "Docker", "CI/CD"]
    }}
    """

    headers = {
        "Authorization": f"Bearer {groq_api_key}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "deepseek-r1-distill-llama-70b",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0
    }

    try:
        response = requests.post(groq_endpoint, headers=headers, data=json.dumps(data))
        response.raise_for_status()
        logger.debug(f"Grok API call for JD parsing took {(datetime.now() - start_time).total_seconds()} seconds")
        return response.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"Error calling Grok API for JD parsing: {e}")
        return {"error": str(e)}

def match_resume_job_desc(resume_skills, jd_skills):
    """Match resume skills with JD skills using Grok API."""
    start_time = datetime.now()
    prompt = f"""
    You are a resume-job analyzer. Your task is to perform an exact and precise match between the candidate's skills and the job description's required skills. Do not infer or assume skills; only match what is explicitly stated. Provide accurate match percentages for each required skill and an overall score.

    Given the following required skills from the job description (match exactly as provided):
    {', '.join(jd_skills)}

    And the candidate's skills from the resume (match exactly as provided):
    {resume_skills}

    Evaluate the match between the candidate's skills and the job requirements. Perform a deep analysis including:
    - An overall match score (from 0 to 100, based on exact matches),
    - A list of matched skills (exact matches only),
    - A list of lacking but necessary skills (exact matches only),
    - A brief reasoning on the candidate's overall fit for the job,
    - Individual match percentage for each required skill (0 to 100, 100 if exact match, 0 if no match),
    - Evaluation of whether the candidate's projects are relevant to the job description.

    Return the result in JSON format as:
    {{
       "score": 82,
       "matched": ["Python", "Flask"],
       "lacking": ["Docker", "CI/CD"],
       "fit_reasoning": "The candidate has strong web backend skills relevant for the role but lacks DevOps experience.",
       "skill_percentages": {{"Python": 100, "Flask": 100, "SQL": 100, "Docker": 0, "CI/CD": 0}},
       "project_relevance": "The candidate built a resume parser and a chatbot, which aligns well with the role's requirement for automation and intelligent systems."
    }}
    """

    headers = {
        "Authorization": f"Bearer {groq_api_key}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "deepseek-r1-distill-llama-70b",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0
    }

    try:
        response = requests.post(groq_endpoint, headers=headers, data=json.dumps(data))
        response.raise_for_status()
        logger.debug(f"Grok API call for matching took {(datetime.now() - start_time).total_seconds()} seconds")
        return response.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"Error calling Grok API for matching: {e}")
        return {"error": str(e)}
    def send_hr_email(to_email, name, custom_message=None):
        subject = "You're shortlisted! Let's connect"
        if not custom_message:
            body = f"""
            Dear {name},

            Congratulations! You've been shortlisted for the next round at TalentSync.

            Please reply with your availability, expected salary, and preferred working style.

            Best regards,  
            TalentSync HR Team
            """
        else:
            body = custom_message

        msg = MIMEMultipart()
        msg['From'] = EMAIL_USER
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASS)
        server.send_message(msg)
        server.quit()


    def migrate_db():
        """Migrate the database schema to include necessary tables and constraints."""
        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            
            # Create ts_roles table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS ts_roles (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL UNIQUE
                )
            ''')
            
            # Add role_id to ts_job_descriptions if not exists
            cursor.execute("SHOW COLUMNS FROM ts_job_descriptions LIKE 'role_id'")
            if not cursor.fetchone():
                cursor.execute('ALTER TABLE ts_job_descriptions ADD COLUMN role_id INT, ADD FOREIGN KEY (role_id) REFERENCES ts_roles(id)')
            
            # Add role_id to ts_resumes if not exists
            cursor.execute("SHOW COLUMNS FROM ts_resumes LIKE 'role_id'")
            if not cursor.fetchone():
                cursor.execute('ALTER TABLE ts_resumes ADD COLUMN role_id INT, ADD FOREIGN KEY (role_id) REFERENCES ts_roles(id)')
            
            # Update foreign key constraints to include ON DELETE SET NULL
            try:
                cursor.execute("ALTER TABLE ts_resumes DROP FOREIGN KEY ts_resumes_ibfk_2")
                cursor.execute("ALTER TABLE ts_job_descriptions DROP FOREIGN KEY ts_job_descriptions_ibfk_1")
                cursor.execute('ALTER TABLE ts_resumes ADD CONSTRAINT ts_resumes_ibfk_2 FOREIGN KEY (role_id) REFERENCES ts_roles(id) ON DELETE SET NULL')
                cursor.execute('ALTER TABLE ts_job_descriptions ADD CONSTRAINT ts_job_descriptions_ibfk_1 FOREIGN KEY (role_id) REFERENCES ts_roles(id) ON DELETE SET NULL')
            except mysql.connector.Error as e:
                logger.warning(f"Error updating foreign key constraints: {str(e)}. Constraints may already be correct.")
            
            conn.commit()
        except mysql.connector.Error as e:
            logger.error(f"Database migration failed: {str(e)}")
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
    migrate_db()        

@app.route("/admin/send_custom_email", methods=["POST"])
def send_email():
        to_email = request.form['to']
        subject = request.form['subject']
        message = request.form['message']

        try:
            msg = MIMEMultipart()
            msg['From'] = EMAIL_USER
            msg['To'] = to_email
            msg['Subject'] = subject
            msg.attach(MIMEText(message, 'plain'))

            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(EMAIL_USER, EMAIL_PASS)
            server.send_message(msg)
            server.quit()

            flash("Email sent successfully!", "success")
        except Exception as e:
            flash(f"Failed to send email: {str(e)}", "danger")

        return redirect(url_for('admin_home'))

@app.route("/admin/email_popup/<int:candidate_id>")
def email_popup(candidate_id):
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT p.name, p.email
            FROM ts_parsed_resumes p
            JOIN ts_resumes r ON p.resume_id = r.id
            WHERE r.id = %s
        """, (candidate_id,))
        candidate = cursor.fetchone()

        cursor.close()
        conn.close()

        if not candidate:
            return "Candidate not found", 404

        return render_template("email_popup.html", candidate=candidate)


@app.route("/")
def index():
        """Redirect to the appropriate dashboard or login page based on session."""
        if "user_id" in session:
            user_role = session.get("role")
            if user_role == "admin":
                return redirect(url_for("admin_home"))
            elif user_role == "candidate":
                return redirect(url_for("candidate_home"))
        return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
        """Handle user login for both admin and candidate roles."""
        start_time = datetime.now()
        if request.method == "POST":
            login_input = request.form["login_input"]
            password = request.form["password"]
            role = request.form["role"]

            conn = None
            cursor = None
            try:
                conn = mysql.connector.connect(**db_config)
                cursor = conn.cursor(dictionary=True)

                if role == "candidate":
                    query = "SELECT * FROM ts_users WHERE email = %s AND role = %s"
                    cursor.execute(query, (login_input, role))
                else:
                    query = "SELECT * FROM ts_users WHERE username = %s AND role = %s"
                    cursor.execute(query, (login_input, role))

                user = cursor.fetchone()
                if user and check_password_hash(user["password"], password):
                    session["user_id"] = user["id"]
                    session["role"] = user["role"]
                    session["username"] = user["username"] if user["role"] == "admin" else user["email"]
                    if user["role"] == "admin":
                        logger.debug(f"Admin login successful for {login_input}")
                        return redirect(url_for("admin_home"))
                    else:
                        logger.debug(f"Candidate login successful for {login_input}")
                        return redirect(url_for("candidate_home"))
                else:
                    flash("Invalid credentials or role", "error")
                    logger.warning(f"Login failed for {login_input} with role {role}")
            except mysql.connector.Error as e:
                flash(f"Database error: {str(e)}", "error")
                logger.error(f"Database error during login: {str(e)}")
            finally:
                if cursor:
                    cursor.close()
                if conn:
                    conn.close()

            return redirect(url_for("login"))

        logger.debug(f"Rendering login page, took {(datetime.now() - start_time).total_seconds()} seconds")
        return render_template("ts_login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
        """Handle user registration for both admin and candidate roles."""
        start_time = datetime.now()
        if request.method == "POST":
            role = request.form["role"]
            email = request.form["email"]
            mobile = request.form["mobile"]
            password = request.form["password"]

            # Input validation
            if not validate_email(email):
                flash("Invalid email format", "error")
                logger.warning(f"Invalid email format: {email}")
                return redirect(url_for("register"))
            if not validate_mobile(mobile):
                flash("Invalid mobile number (must be 10 digits)", "error")
                logger.warning(f"Invalid mobile number: {mobile}")
                return redirect(url_for("register"))
            if not validate_password(password):
                flash("Password must be at least 8 characters, with 1 uppercase, 1 number, and 1 special character", "error")
                logger.warning("Invalid password format")
                return redirect(url_for("register"))

            username = email
            if role == "admin":
                try:
                    username = request.form["username"]
                    if not username:
                        flash("Username is required for admin accounts", "error")
                        logger.warning("Missing username for admin registration")
                        return redirect(url_for("register"))
                    if not validate_admin_username(username):
                        flash("Admin username must start with 'admin' followed by letters", "error")
                        logger.warning(f"Invalid admin username: {username}")
                        return redirect(url_for("register"))
                except KeyError:
                    flash("Username field is missing for admin account", "error")
                    logger.warning("Username field missing for admin registration")
                    return redirect(url_for("register"))

            conn = None
            cursor = None
            try:
                conn = mysql.connector.connect(**db_config)
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM ts_users WHERE email = %s OR mobile = %s", (email, mobile))
                existing_user = cursor.fetchone()

                if existing_user:
                    flash("Email or mobile number already exists", "error")
                    logger.warning(f"Duplicate email or mobile: {email}, {mobile}")
                    return redirect(url_for("register"))

                hashed_password = generate_password_hash(password)
                cursor.execute(
                    "INSERT INTO ts_users (username, email, mobile, password, role) VALUES (%s, %s, %s, %s, %s)",
                    (username, email, mobile, hashed_password, role)
                )
                conn.commit()
                flash("Account created successfully! Please log in.", "success")
                logger.debug(f"Registration successful for {email}")
            except mysql.connector.Error as e:
                flash(f"Database error: {str(e)}", "error")
                logger.error(f"Database error during registration: {str(e)}")
            finally:
                if cursor:
                    cursor.close()
                if conn:
                    conn.close()

            return redirect(url_for("login"))

        logger.debug(f"Rendering register page, took {(datetime.now() - start_time).total_seconds()} seconds")
        return render_template("ts_register.html")

@app.route("/logout")
def logout():
        """Handle user logout by clearing the session."""
        start_time = datetime.now()
        session.clear()
        flash("Logged out successfully", "success")
        logger.debug(f"Logout successful, took {(datetime.now() - start_time).total_seconds()} seconds")
        return redirect(url_for("login"))

@app.route("/admin/home")
def admin_home():
        """Render the admin home page with candidate resumes and roles."""
        start_time = datetime.now()
        if "user_id" not in session or session.get("role") != "admin":
            logger.warning("Unauthorized access to admin home")
            return redirect(url_for("login"))

        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor(dictionary=True)

            # Fetch candidate resumes with parsed names and roles
            cursor.execute("""
                SELECT r.id, r.name AS filename, r.role_id, r.match_score, r.uploaded_date, r.status, u.email, pr.name AS parsed_name
                FROM ts_resumes r 
                JOIN ts_users u ON r.candidate_id = u.id 
                LEFT JOIN ts_parsed_resumes pr ON r.id = pr.resume_id
                WHERE u.role = 'candidate'
            """)
            candidates = cursor.fetchall()

            for candidate in candidates:
                candidate["display_name"] = candidate["parsed_name"] if candidate["parsed_name"] else candidate["filename"]
                if candidate["uploaded_date"]:
                    candidate["uploaded_date"] = candidate["uploaded_date"].strftime("%Y-%m-%d %H:%M:%S")
                # Fetch role name
                if candidate["role_id"]:
                    cursor.execute("SELECT name FROM ts_roles WHERE id = %s", (candidate["role_id"],))
                    role = cursor.fetchone()
                    candidate["role"] = role["name"] if role else "Not Specified"
                else:
                    candidate["role"] = "Not Specified"

            logger.debug(f"Rendering admin home page with {len(candidates)} candidates")
            return render_template("ts_index.html", role="admin", page="home", candidates=candidates)
        except mysql.connector.Error as e:
            flash(f"Database error: {str(e)}", "error")
            logger.error(f"Database error in admin_home: {str(e)}")
            return render_template("ts_index.html", role="admin", page="home", candidates=[])
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

@app.route("/admin/report/<int:candidate_id>", methods=["GET"])
def get_candidate_report(candidate_id):
        """Generate a report for a candidate by matching their resume with the last parsed JD for their role."""
        start_time = datetime.now()
        logger.debug(f"Starting report generation for candidate_id: {candidate_id}")

        if "user_id" not in session or session.get("role") != "admin":
            logger.warning(f"Unauthorized access to report for candidate_id: {candidate_id}")
            return jsonify({"error": "Unauthorized"}), 401

        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor(dictionary=True)

            # Fetch candidate's role
            cursor.execute("SELECT role_id FROM ts_resumes WHERE id = %s", (candidate_id,))
            resume = cursor.fetchone()
            if not resume:
                logger.error(f"Resume not found for candidate_id: {candidate_id}")
                return jsonify({"error": "Resume not found"}), 404

            role_id = resume["role_id"]
            if not role_id:
                logger.warning(f"No role associated with candidate_id: {candidate_id}")
                return jsonify({"error": "No role associated with this candidate"}), 400

            # Initialize last_parsed_jd_by_role if not present
            if "last_parsed_jd_by_role" not in session:
                session["last_parsed_jd_by_role"] = {}

            # Check if a JD has been parsed for the candidate's role
            jd_id = session["last_parsed_jd_by_role"].get(str(role_id))  # Convert role_id to string for session key
            if not jd_id:
                logger.warning(f"No JD parsed for role_id: {role_id} for candidate_id: {candidate_id}")
                return jsonify({"error": "No JD parsed for this role yet. Please parse a JD for this role first."}), 400

            # Fetch candidate resume
            cursor.execute("SELECT file_path, jd_resume_hash FROM ts_resumes WHERE id = %s", (candidate_id,))
            resume = cursor.fetchone()
            if not resume:
                logger.error(f"Resume not found for candidate_id: {candidate_id}")
                return jsonify({"error": "Resume not found"}), 404

            # Fetch JD
            cursor.execute("SELECT file_path FROM ts_job_descriptions WHERE id = %s", (jd_id,))
            jd = cursor.fetchone()
            if not jd:
                logger.error(f"JD not found for jd_id: {jd_id}")
                return jsonify({"error": "JD not found"}), 404

            resume_path = resume["file_path"]
            jd_path = jd["file_path"]

            # Generate hash for JD-resume pair
            resume_text = extract_text(resume_path)
            jd_text = extract_text(jd_path)
            jd_resume_hash = generate_hash(resume_text, jd_text)

            # Update the jd_resume_hash in ts_resumes
            cursor.execute(
                "UPDATE ts_resumes SET jd_resume_hash = %s WHERE id = %s",
                (jd_resume_hash, candidate_id)
            )
            conn.commit()

            # Check if match result is already cached
            cursor.execute(
                "SELECT * FROM ts_match_results WHERE jd_resume_hash = %s",
                (jd_resume_hash,)
            )
            cached_match = cursor.fetchone()

            if cached_match:
                skill_percentages = json.loads(cached_match["skill_percentages"])
                skills = list(skill_percentages.keys())
                percentages = [skill_percentages[skill] for skill in skills]
                report = {
                    "score": cached_match["score"],
                    "matching_skills": json.loads(cached_match["matched_skills"]),
                    "lacking_skills": json.loads(cached_match["lacking_skills"]),
                    "fit_reasoning": cached_match["fit_reasoning"],
                    "project_relevance": cached_match["project_relevance"],
                    "radar_data": {
                        "labels": skills,
                        "percentages": percentages
                    },
                    "cached": True
                }
                logger.debug(f"Report loaded from cache for candidate_id: {candidate_id}")
                return jsonify(report)

            # Parse resume if not already parsed
            cursor.execute("SELECT * FROM ts_parsed_resumes WHERE resume_id = %s", (candidate_id,))
            parsed_resume = cursor.fetchone()

            if not parsed_resume:
                resume_result = parse_resume_with_groq(resume_text)
                if "error" in resume_result:
                    logger.error(f"Failed to parse resume for candidate_id: {candidate_id}: {resume_result['error']}")
                    return jsonify({"error": "Failed to parse resume", "details": resume_result["error"]}), 500

                try:
                    message_content = resume_result["choices"][0]["message"]["content"]
                    json_match = re.search(r'\{.*\}', message_content, re.DOTALL)
                    if not json_match:
                        logger.error(f"No valid JSON in resume parsing response for candidate_id: {candidate_id}")
                        return jsonify({"error": "No valid JSON in resume parsing response"}), 500
                    resume_json = json.loads(json_match.group(0))
                    resume_skills = resume_json.get("Skills", "")
                    projects = resume_json.get("Projects", "")
                except Exception as e:
                    logger.error(f"Error extracting resume data for candidate_id: {candidate_id}: {str(e)}")
                    return jsonify({"error": "Error extracting resume data", "details": str(e)}), 500

                # Cache parsed resume data
                cursor.execute(
                    """
                    INSERT INTO ts_parsed_resumes (
                        resume_id, name, email, phone, linkedin, job_title, skills, experience,
                        education, certifications, projects, location, industry_domain
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        candidate_id,
                        resume_json.get("Name", ""),
                        resume_json.get("Email", ""),
                        resume_json.get("Phone", ""),
                        resume_json.get("LinkedIn", ""),
                        resume_json.get("Job Title", ""),
                        resume_json.get("Skills", ""),
                        resume_json.get("Experience", ""),
                        resume_json.get("Education", ""),
                        resume_json.get("Certifications", ""),
                        resume_json.get("Projects", ""),
                        resume_json.get("Location", ""),
                        resume_json.get("Industry Domain", "")
                    )
                )
                conn.commit()
            else:
                resume_skills = parsed_resume["skills"]
                projects = parsed_resume["projects"]

            # Parse JD if not already parsed
            cursor.execute("SELECT * FROM ts_parsed_jds WHERE jd_id = %s", (jd_id,))
            parsed_jd = cursor.fetchone()

            if not parsed_jd:
                jd_result = parse_jd_with_groq(jd_text)
                if "error" in jd_result:
                    logger.error(f"Failed to parse JD for jd_id: {jd_id}: {jd_result['error']}")
                    return jsonify({"error": "Failed to parse JD", "details": jd_result["error"]}), 500

                try:
                    message_content = jd_result["choices"][0]["message"]["content"]
                    json_match = re.search(r'\{.*\}', message_content, re.DOTALL)
                    if not json_match:
                        logger.error(f"No valid JSON in JD parsing response for jd_id: {jd_id}")
                        return jsonify({"error": "No valid JSON in JD parsing response"}), 500
                    jd_json = json.loads(json_match.group(0))
                    jd_skills = jd_json.get("Required Skills", [])
                except Exception as e:
                    logger.error(f"Error extracting JD skills for jd_id: {jd_id}: {str(e)}")
                    return jsonify({"error": "Error extracting JD skills", "details": str(e)}), 500

                cursor.execute(
                    "INSERT INTO ts_parsed_jds (jd_id, required_skills) VALUES (%s, %s)",
                    (jd_id, json.dumps(jd_skills))
                )
                conn.commit()
            else:
                jd_skills = json.loads(parsed_jd["required_skills"])

            # Match resume and JD
            match_result = match_resume_job_desc(resume_skills, jd_skills)
            if "error" in match_result:
                logger.error(f"Failed to match resume and JD for candidate_id: {candidate_id}: {match_result['error']}")
                return jsonify({"error": "Failed to match resume and JD", "details": match_result["error"]}), 500

            try:
                message_content = match_result["choices"][0]["message"]["content"]
                json_match = re.search(r'\{.*\}', message_content, re.DOTALL)
                if not json_match:
                    logger.error(f"No valid JSON in match response for candidate_id: {candidate_id}")
                    return jsonify({"error": "No valid JSON in match response"}), 500
                match_json = json.loads(json_match.group(0))
            except Exception as e:
                logger.error(f"Error extracting match data for candidate_id: {candidate_id}: {str(e)}")
                return jsonify({"error": "Error extracting match data", "details": str(e)}), 500

            # Cache match result
            cursor.execute(
                """
                INSERT INTO ts_match_results (
                    resume_id, jd_id, jd_resume_hash, score, matched_skills, lacking_skills,
                    fit_reasoning, project_relevance, skill_percentages
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    candidate_id,
                    jd_id,
                    jd_resume_hash,
                    match_json["score"],
                    json.dumps(match_json.get("matched", [])),
                    json.dumps(match_json.get("lacking", [])),
                    match_json.get("fit_reasoning", "No summary available."),
                    match_json.get("project_relevance", "No project relevance provided."),
                    json.dumps(match_json.get("skill_percentages", {}))
                )
            )

            # Update match score in ts_resumes
            cursor.execute(
                "UPDATE ts_resumes SET match_score = %s WHERE id = %s",
                (match_json["score"], candidate_id)
            )
            conn.commit()

            # Prepare radar chart data
            skill_percentages = match_json.get("skill_percentages", {})
            skills = list(skill_percentages.keys())
            percentages = [skill_percentages[skill] for skill in skills]

            report = {
                "score": match_json["score"],
                "matching_skills": match_json.get("matched", []),
                "lacking_skills": match_json.get("lacking", []),
                "fit_reasoning": match_json.get("fit_reasoning", "No summary available."),
                "project_relevance": match_json.get("project_relevance", "No project relevance provided."),
                "radar_data": {
                    "labels": skills,
                    "percentages": percentages
                },
                "cached": False
            }

            flash("Successfully parsed and generated report", "success")
            logger.debug(f"Report generated for candidate_id: {candidate_id}")
            return jsonify(report)
        except mysql.connector.Error as e:
            logger.error(f"Database error in get_candidate_report for candidate_id: {candidate_id}: {str(e)}")
            return jsonify({"error": "Database error", "details": str(e)}), 500
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
@app.route("/admin/upload_resume", methods=["GET", "POST"])
def admin_upload_resume():
    """Allow admin to upload resumes on behalf of candidates."""
    if "user_id" not in session or session.get("role") != "admin":
        return redirect(url_for("login"))

    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        candidate_id = request.form.get("candidate_id")
        role_id = request.form.get("role_id")
        file = request.files.get("resume")

        if not candidate_id or not role_id or not file:
            flash("Candidate, role, and resume file are required", "error")
            return redirect(url_for("admin_upload_resume"))

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            timestamp = int(datetime.now().timestamp())
            filename = f"resume_{candidate_id}_{timestamp}{os.path.splitext(filename)[1]}"
            file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(file_path)

            cursor.execute(
                "INSERT INTO ts_resumes (candidate_id, file_path, name, uploaded_date, role_id) VALUES (%s, %s, %s, NOW(), %s)",
                (candidate_id, file_path, filename, role_id)
            )
            conn.commit()
            flash("Resume uploaded successfully", "success")
        else:
            flash("Invalid file type. Allowed types: pdf, doc, docx", "error")

        return redirect(url_for("admin_upload_resume"))

    # Fetch all candidates & roles to populate dropdowns
    cursor.execute("SELECT id, email FROM ts_users WHERE role = 'candidate'")
    candidates = cursor.fetchall()
    cursor.execute("SELECT id, name FROM ts_roles")
    roles = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("ts_index.html", role="admin", page="upload_resume", candidates=candidates, roles=roles)

@app.route("/admin/action/<int:candidate_id>/<string:action>", methods=["POST"])
def handle_action(candidate_id, action):
        """Handle actions (shortlist, hold, reject) on a candidate's resume."""
        start_time = datetime.now()
        if "user_id" not in session or session.get("role") != "admin":
            logger.warning(f"Unauthorized action for candidate_id: {candidate_id}")
            return jsonify({"error": "Unauthorized"}), 401

        new_status = "profiles"
        if action == "accept":
            new_status = "shortlisted"
        elif action == "hold":
            new_status = "withheld"
        elif action == "reject":
            new_status = "rejected"
        elif action == "view":
            logger.debug(f"View action handled on frontend for candidate_id: {candidate_id}")
            return jsonify({"message": "View report handled on frontend"})

        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            cursor.execute("UPDATE ts_resumes SET status = %s WHERE id = %s", (new_status, candidate_id))
            conn.commit()
            logger.debug(f"Action '{action}' performed for candidate_id: {candidate_id}")
            return jsonify({"message": f"Action '{action}' performed successfully"})
        except mysql.connector.Error as e:
            logger.error(f"Database error in handle_action for candidate_id: {candidate_id}: {str(e)}")
            return jsonify({"error": "Database error", "details": str(e)}), 500
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

@app.route("/admin/add_role", methods=["POST"])
def add_role():
        """Add a new role to the database."""
        start_time = datetime.now()
        if "user_id" not in session or session.get("role") != "admin":
            logger.warning("Unauthorized access to add_role")
            return redirect(url_for("login"))

        role_name = request.form.get("role_name")
        if not role_name:
            flash("Role name is required.", "error")
            logger.warning("Missing role name in add_role request")
            return redirect(url_for("admin_upload_jd"))

        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO ts_roles (name) VALUES (%s)", (role_name,))
            conn.commit()
            flash("Role added successfully.", "success")
            logger.debug(f"Role '{role_name}' added successfully")
        except mysql.connector.Error as e:
            if e.errno == 1062:  # Duplicate entry
                flash("Role name already exists.", "error")
                logger.warning(f"Duplicate role name: {role_name}")
            else:
                flash(f"Error adding role: {str(e)}", "error")
                logger.error(f"Error adding role: {str(e)}")
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

        return redirect(url_for("admin_upload_jd"))

@app.route("/admin/upload_jd", methods=["GET", "POST"])
def admin_upload_jd():
        """Handle JD uploads and display the upload JD page."""
        start_time = datetime.now()
        if "user_id" not in session or session.get("role") != "admin":
            logger.warning("Unauthorized access to upload_jd")
            return redirect(url_for("login"))

        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor(dictionary=True)

            if request.method == "POST":
                if "jd_file" not in request.files:
                    flash("No file part", "error")
                    logger.warning("No file part in JD upload request")
                    return redirect(url_for("admin_upload_jd"))
                file = request.files["jd_file"]
                if file.filename == "":
                    flash("No file selected", "error")
                    logger.warning("No file selected in JD upload request")
                    return redirect(url_for("admin_upload_jd"))
                role_id = request.form.get("role_id")
                if not role_id:
                    flash("Please select a role.", "error")
                    logger.warning("No role selected in JD upload request")
                    return redirect(url_for("admin_upload_jd"))
                if file and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    base, extension = os.path.splitext(filename)
                    timestamp = int(datetime.now().timestamp())
                    filename = f"jd_{base}_{timestamp}{extension}"
                    file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
                    file.save(file_path)

                    cursor.execute(
                        "INSERT INTO ts_job_descriptions (file_path, uploaded_date, role_id) VALUES (%s, NOW(), %s)",
                        (file_path, role_id)
                    )
                    conn.commit()
                    flash("Job Description uploaded successfully", "success")
                    logger.debug(f"JD uploaded: {filename} for role_id: {role_id}")
                else:
                    flash("Invalid file type. Allowed types: pdf, doc, docx", "error")
                    logger.warning(f"Invalid file type in JD upload: {file.filename}")

            # Fetch all JDs and roles for display
            cursor.execute("SELECT id, file_path, role_id FROM ts_job_descriptions")
            jds = cursor.fetchall()
            cursor.execute("SELECT id, name FROM ts_roles")
            roles = cursor.fetchall()

            for jd in jds:
                jd["filename"] = os.path.basename(jd["file_path"])
                if jd["role_id"]:
                    cursor.execute("SELECT name FROM ts_roles WHERE id = %s", (jd["role_id"],))
                    role = cursor.fetchone()
                    jd["role_name"] = role["name"] if role else "Not Specified"
                else:
                    jd["role_name"] = "Not Specified"

            return render_template("ts_index.html", role="admin", page="upload_jd", jds=jds, roles=roles)
        except mysql.connector.Error as e:
            flash(f"Database error: {str(e)}", "error")
            logger.error(f"Database error in upload_jd: {str(e)}")
            return render_template("ts_index.html", role="admin", page="upload_jd", jds=[], roles=[])
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

@app.route("/admin/download_jd/<int:jd_id>")
def download_jd(jd_id):
        """Download a job description file."""
        start_time = datetime.now()
        if "user_id" not in session or session.get("role") != "admin":
            logger.warning(f"Unauthorized access to download_jd for jd_id: {jd_id}")
            return redirect(url_for("login"))

        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT file_path FROM ts_job_descriptions WHERE id = %s", (jd_id,))
            jd = cursor.fetchone()

            if not jd:
                flash("Job Description not found", "error")
                logger.error(f"JD not found for jd_id: {jd_id}")
                return redirect(url_for("admin_upload_jd"))

            file_path = jd["file_path"]
            filename = os.path.basename(file_path)
            directory = os.path.dirname(file_path)
            logger.debug(f"Downloading JD for jd_id: {jd_id}")
            return send_from_directory(directory, filename, as_attachment=True)
        except mysql.connector.Error as e:
            flash(f"Database error: {str(e)}", "error")
            logger.error(f"Database error in download_jd for jd_id: {jd_id}: {str(e)}")
            return redirect(url_for("admin_upload_jd"))
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

@app.route("/admin/delete_jd/<int:jd_id>", methods=["POST"])
def delete_jd(jd_id):
        """Delete a job description and its associated file."""
        start_time = datetime.now()
        if "user_id" not in session or session.get("role") != "admin":
            logger.warning(f"Unauthorized access to delete_jd for jd_id: {jd_id}")
            return redirect(url_for("login"))

        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            cursor.execute("SELECT file_path FROM ts_job_descriptions WHERE id = %s", (jd_id,))
            jd = cursor.fetchone()

            if not jd:
                flash("Job Description not found", "error")
                logger.error(f"JD not found for jd_id: {jd_id}")
                return redirect(url_for("admin_upload_jd"))

            file_path = jd[0]
            if os.path.exists(file_path):
                os.remove(file_path)

            cursor.execute("DELETE FROM ts_job_descriptions WHERE id = %s", (jd_id,))
            conn.commit()
            flash("Job Description deleted successfully", "success")
            logger.debug(f"JD deleted for jd_id: {jd_id}")
        except mysql.connector.Error as e:
            flash(f"Database error: {str(e)}", "error")
            logger.error(f"Database error in delete_jd for jd_id: {jd_id}: {str(e)}")
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

        return redirect(url_for("admin_upload_jd"))

@app.route("/admin/delete_role/<int:role_id>", methods=["POST"])
def delete_role(role_id):
        """Delete a role and set associated resume/JD role_ids to NULL."""
        start_time = datetime.now()
        if "user_id" not in session or session.get("role") != "admin":
            logger.warning(f"Unauthorized access to delete_role for role_id: {role_id}")
            return redirect(url_for("login"))

        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM ts_roles WHERE id = %s", (role_id,))
            role = cursor.fetchone()
            if not role:
                flash("Role not found", "error")
                logger.error(f"Role not found for role_id: {role_id}")
                return redirect(url_for("admin_upload_jd"))

            cursor.execute("DELETE FROM ts_roles WHERE id = %s", (role_id,))
            conn.commit()
            flash("Role deleted successfully", "success")
            logger.debug(f"Role deleted for role_id: {role_id}")
        except mysql.connector.Error as e:
            flash(f"Error deleting role: {str(e)}", "error")
            logger.error(f"Error deleting role for role_id: {role_id}: {str(e)}")
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

        return redirect(url_for("admin_upload_jd"))

@app.route("/admin/parse_role/<int:role_id>", methods=["POST"])
def parse_role(role_id):
        """Parse all resumes associated with a specific role against its latest JD."""
        start_time = datetime.now()
        if "user_id" not in session or session.get("role") != "admin":
            logger.warning(f"Unauthorized access to parse_role for role_id: {role_id}")
            return redirect(url_for("login"))

        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor(dictionary=True)

            # Validate role existence
            cursor.execute("SELECT id, name FROM ts_roles WHERE id = %s", (role_id,))
            role = cursor.fetchone()
            if not role:
                flash("Role not found", "error")
                logger.error(f"Role not found for role_id: {role_id}")
                return redirect(url_for("admin_upload_jd"))

            # Fetch the latest JD for the role
            cursor.execute("SELECT id, file_path FROM ts_job_descriptions WHERE role_id = %s ORDER BY uploaded_date DESC LIMIT 1", (role_id,))
            jd = cursor.fetchone()
            if not jd:
                flash("No Job Description found for this role", "error")
                logger.warning(f"No JD found for role_id: {role_id}")
                return redirect(url_for("admin_upload_jd"))

            # Fetch all resumes for the role
            cursor.execute("SELECT id, file_path, jd_resume_hash FROM ts_resumes WHERE role_id = %s", (role_id,))
            resumes = cursor.fetchall()
            if not resumes:
                flash("No resumes found for this role", "error")
                logger.warning(f"No resumes found for role_id: {role_id}")
                return redirect(url_for("admin_upload_jd"))

            # Initialize last_parsed_jd_by_role if not present
            if "last_parsed_jd_by_role" not in session:
                session["last_parsed_jd_by_role"] = {}
            session["last_parsed_jd_by_role"][str(role_id)] = jd["id"]  # Convert role_id to string for session key

            # Parse JD if not already parsed
            cursor.execute("SELECT * FROM ts_parsed_jds WHERE jd_id = %s", (jd["id"],))
            parsed_jd = cursor.fetchone()
            if not parsed_jd:
                jd_text = extract_text(jd["file_path"])
                jd_result = parse_jd_with_groq(jd_text)
                if "error" in jd_result:
                    flash(f"Failed to parse JD: {jd_result['error']}", "error")
                    logger.error(f"Failed to parse JD for jd_id: {jd['id']}: {jd_result['error']}")
                    return redirect(url_for("admin_upload_jd"))

                try:
                    message_content = jd_result["choices"][0]["message"]["content"]
                    json_match = re.search(r'\{.*\}', message_content, re.DOTALL)
                    if not json_match:
                        flash("No valid JSON in JD parsing response", "error")
                        logger.error(f"No valid JSON in JD parsing response for jd_id: {jd['id']}")
                        return redirect(url_for("admin_upload_jd"))
                    jd_json = json.loads(json_match.group(0))
                    jd_skills = jd_json.get("Required Skills", [])
                except Exception as e:
                    flash(f"Error extracting JD skills: {str(e)}", "error")
                    logger.error(f"Error extracting JD skills for jd_id: {jd['id']}: {str(e)}")
                    return redirect(url_for("admin_upload_jd"))

                cursor.execute(
                    "INSERT INTO ts_parsed_jds (jd_id, required_skills) VALUES (%s, %s)",
                    (jd["id"], json.dumps(jd_skills))
                )
                conn.commit()
            else:
                jd_skills = json.loads(parsed_jd["required_skills"])

            jd_text = extract_text(jd["file_path"])

            # Parse each resume
            for resume in resumes:
                resume_id = resume["id"]
                resume_path = resume["file_path"]

                # Generate hash for JD-resume pair
                resume_text = extract_text(resume_path)
                jd_resume_hash = generate_hash(resume_text, jd_text)

                cursor.execute(
                    "UPDATE ts_resumes SET jd_resume_hash = %s WHERE id = %s",
                    (jd_resume_hash, resume_id)
                )
                conn.commit()

                # Check cache
                cursor.execute(
                    "SELECT * FROM ts_match_results WHERE jd_resume_hash = %s",
                    (jd_resume_hash,)
                )
                cached_match = cursor.fetchone()
                if cached_match:
                    continue

                # Parse resume if not already parsed
                cursor.execute("SELECT * FROM ts_parsed_resumes WHERE resume_id = %s", (resume_id,))
                parsed_resume = cursor.fetchone()

                if not parsed_resume:
                    resume_result = parse_resume_with_groq(resume_text)
                    if "error" in resume_result:
                        logger.error(f"Failed to parse resume for resume_id: {resume_id}: {resume_result['error']}")
                        continue

                    try:
                        message_content = resume_result["choices"][0]["message"]["content"]
                        json_match = re.search(r'\{.*\}', message_content, re.DOTALL)
                        if not json_match:
                            logger.error(f"No valid JSON in resume parsing response for resume_id: {resume_id}")
                            continue
                        resume_json = json.loads(json_match.group(0))
                        resume_skills = resume_json.get("Skills", "")
                        projects = resume_json.get("Projects", "")
                    except Exception as e:
                        logger.error(f"Error extracting resume data for resume_id: {resume_id}: {str(e)}")
                        continue

                    cursor.execute(
                        """
                        INSERT INTO ts_parsed_resumes (
                            resume_id, name, email, phone, linkedin, job_title, skills, experience,
                            education, certifications, projects, location, industry_domain
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            resume_id,
                            resume_json.get("Name", ""),
                            resume_json.get("Email", ""),
                            resume_json.get("Phone", ""),
                            resume_json.get("LinkedIn", ""),
                            resume_json.get("Job Title", ""),
                            resume_json.get("Skills", ""),
                            resume_json.get("Experience", ""),
                            resume_json.get("Education", ""),
                            resume_json.get("Certifications", ""),
                            resume_json.get("Projects", ""),
                            resume_json.get("Location", ""),
                            resume_json.get("Industry Domain", "")
                        )
                    )
                    conn.commit()
                else:
                    resume_skills = parsed_resume["skills"]
                    projects = parsed_resume["projects"]

                # Match resume and JD
                match_result = match_resume_job_desc(resume_skills, jd_skills)
                if "error" in match_result:
                    logger.error(f"Failed to match resume and JD for resume_id: {resume_id}: {match_result['error']}")
                    continue

                try:
                    message_content = match_result["choices"][0]["message"]["content"]
                    json_match = re.search(r'\{.*\}', message_content, re.DOTALL)
                    if not json_match:
                        logger.error(f"No valid JSON in match response for resume_id: {resume_id}")
                        continue
                    match_json = json.loads(json_match.group(0))
                except Exception as e:
                    logger.error(f"Error extracting match data for resume_id: {resume_id}: {str(e)}")
                    continue

                # Cache match result
                cursor.execute(
                    """
                    INSERT INTO ts_match_results (
                        resume_id, jd_id, jd_resume_hash, score, matched_skills, lacking_skills,
                        fit_reasoning, project_relevance, skill_percentages
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        resume_id,
                        jd["id"],
                        jd_resume_hash,
                        match_json["score"],
                        json.dumps(match_json.get("matched", [])),
                        json.dumps(match_json.get("lacking", [])),
                        match_json.get("fit_reasoning", "No summary available."),
                        match_json.get("project_relevance", "No project relevance provided."),
                        json.dumps(match_json.get("skill_percentages", {}))
                    )
                )

                # Update match score
                cursor.execute(
                    "UPDATE ts_resumes SET match_score = %s WHERE id = %s",
                    (match_json["score"], resume_id)
                )
                conn.commit()

            flash(f"Successfully parsed {len(resumes)} resumes for role '{role['name']}'. You can now view candidate reports.", "success")
            logger.debug(f"Parsed {len(resumes)} resumes for role_id: {role_id}")
        except mysql.connector.Error as e:
            flash(f"Database error: {str(e)}", "error")
            logger.error(f"Database error in parse_role for role_id: {role_id}: {str(e)}")
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

        return redirect(url_for("admin_upload_jd"))

@app.route("/admin/parse_jd/<int:jd_id>", methods=["POST"])
def parse_jd(jd_id):
        """Parse a specific JD and prepare associated resumes for report generation."""
        start_time = datetime.now()
        if "user_id" not in session or session.get("role") != "admin":
            logger.warning(f"Unauthorized access to parse_jd for jd_id: {jd_id}")
            return redirect(url_for("login"))

        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT role_id FROM ts_job_descriptions WHERE id = %s", (jd_id,))
            jd = cursor.fetchone()
            if not jd:
                flash("Job Description not found", "error")
                logger.error(f"JD not found for jd_id: {jd_id}")
                return redirect(url_for("admin_upload_jd"))

            role_id = jd["role_id"]
            if not role_id:
                flash("No role associated with this JD", "error")
                logger.warning(f"No role associated with JD id: {jd_id}")
                return redirect(url_for("admin_upload_jd"))

            cursor.execute("SELECT id FROM ts_resumes WHERE role_id = %s", (role_id,))
            resumes = cursor.fetchall()
            if not resumes:
                flash("No resumes found for this role", "error")
                logger.warning(f"No resumes found for role_id: {role_id}")
                return redirect(url_for("admin_upload_jd"))

            # Initialize last_parsed_jd_by_role if not present
            if "last_parsed_jd_by_role" not in session:
                session["last_parsed_jd_by_role"] = {}
            session["last_parsed_jd_by_role"][str(role_id)] = jd_id  # Convert role_id to string for session key

            flash("JD parsed successfully. You can now view candidate reports.", "success")
            logger.debug(f"JD parse initiated for jd_id: {jd_id}")
        except mysql.connector.Error as e:
            flash(f"Database error: {str(e)}", "error")
            logger.error(f"Database error in parse_jd for jd_id: {jd_id}: {str(e)}")
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

        return redirect(url_for("admin_upload_jd"))

@app.route("/admin/create_account", methods=["GET", "POST"])
def admin_create_account():
        """Create a new admin account."""
        start_time = datetime.now()
        if "user_id" not in session or session.get("role") != "admin":
            logger.warning("Unauthorized access to create_account")
            return redirect(url_for("login"))

        if request.method == "POST":
            email = request.form["email"]
            mobile = request.form["mobile"]
            password = request.form["password"]
            username = request.form["username"]
            role = "admin"

            if not validate_email(email):
                flash("Invalid email format", "error")
                logger.warning(f"Invalid email format: {email}")
                return redirect(url_for("admin_create_account"))
            if not validate_mobile(mobile):
                flash("Invalid mobile number (must be 10 digits)", "error")
                logger.warning(f"Invalid mobile number: {mobile}")
                return redirect(url_for("admin_create_account"))
            if not validate_password(password):
                flash("Password must be at least 8 characters, with 1 uppercase, 1 number, and 1 special character", "error")
                logger.warning("Invalid password format")
                return redirect(url_for("admin_create_account"))
            if not username:
                flash("Username is required for admin accounts", "error")
                logger.warning("Missing username in create_account")
                return redirect(url_for("admin_create_account"))
            if not validate_admin_username(username):
                flash("Admin username must start with 'admin' followed by letters", "error")
                logger.warning(f"Invalid admin username: {username}")
                return redirect(url_for("admin_create_account"))

            conn = None
            cursor = None
            try:
                conn = mysql.connector.connect(**db_config)
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM ts_users WHERE email = %s OR mobile = %s", (email, mobile))
                existing_user = cursor.fetchone()

                if existing_user:
                    flash("Email or mobile number already exists", "error")
                    logger.warning(f"Duplicate email or mobile: {email}, {mobile}")
                    return redirect(url_for("admin_create_account"))

                hashed_password = generate_password_hash(password)
                cursor.execute(
                    "INSERT INTO ts_users (username, email, mobile, password, role) VALUES (%s, %s, %s, %s, %s)",
                    (username, email, mobile, hashed_password, role)
                )
                conn.commit()
                flash("Account created successfully", "success")
                logger.debug(f"Admin account created for {username}")
            except mysql.connector.Error as e:
                flash(f"Database error: {str(e)}", "error")
                logger.error(f"Database error in create_account: {str(e)}")
            finally:
                if cursor:
                    cursor.close()
                if conn:
                    conn.close()

            return redirect(url_for("admin_create_account"))

        return render_template("ts_index.html", role="admin", page="create_account")

@app.route("/candidate/home", methods=["GET", "POST"])
def candidate_home():
        """Render the candidate dashboard and handle resume uploads."""
        start_time = datetime.now()
        if "user_id" not in session or session.get("role") != "candidate":
            logger.warning("Unauthorized access to candidate_home")
            return redirect(url_for("login"))

        user_id = session["user_id"]
        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor(dictionary=True)

            if request.method == "POST":
                if "resume" not in request.files:
                    flash("No file part", "error")
                    logger.warning("No file part in resume upload")
                    return redirect(url_for("candidate_home"))
                file = request.files["resume"]
                if file.filename == "":
                    flash("No file selected", "error")
                    logger.warning("No file selected in resume upload")
                    return redirect(url_for("candidate_home"))
                role_id = request.form.get("role_id")
                if not role_id:
                    flash("Please select a role.", "error")
                    logger.warning("No role selected in resume upload request")
                    return redirect(url_for("candidate_home"))
                if file and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    base, extension = os.path.splitext(filename)
                    timestamp = int(datetime.now().timestamp())
                    filename = f"resume_{user_id}_{timestamp}{extension}"
                    file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
                    file.save(file_path)

                    cursor.execute(
                        "INSERT INTO ts_resumes (candidate_id, file_path, name, uploaded_date, role_id) VALUES (%s, %s, %s, NOW(), %s)",
                        (user_id, file_path, filename, role_id)
                    )
                    conn.commit()
                    flash("Resume uploaded successfully", "success")
                    logger.debug(f"Resume uploaded by candidate {user_id}: {filename} for role_id {role_id}")
                else:
                    flash("Invalid file type. Allowed types: pdf, doc, docx", "error")
                    logger.warning(f"Invalid file type in resume upload: {file.filename}")

            cursor.execute("SELECT id, name, file_path FROM ts_resumes WHERE candidate_id = %s", (user_id,))
            resumes = cursor.fetchall()
            cursor.execute("SELECT id, name FROM ts_roles")
            roles = cursor.fetchall()
            return render_template("ts_index.html", role="candidate", resumes=resumes, roles=roles)
        except mysql.connector.Error as e:
            flash(f"Database error: {str(e)}", "error")
            logger.error(f"Database error in candidate_home: {str(e)}")
            return render_template("ts_index.html", role="candidate", resumes=[], roles=[])
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

@app.route("/download/<int:resume_id>")
def download_resume(resume_id):
        """Download a candidate's resume file."""
        start_time = datetime.now()
        if "user_id" not in session or session.get("role") != "candidate":
            logger.warning(f"Unauthorized access to download_resume for resume_id: {resume_id}")
            return redirect(url_for("login"))

        user_id = session["user_id"]
        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT file_path, name FROM ts_resumes WHERE id = %s AND candidate_id = %s",
                (resume_id, user_id)
            )
            resume = cursor.fetchone()

            if not resume:
                flash("Resume not found or access denied", "error")
                logger.error(f"Resume not found or access denied for resume_id: {resume_id}")
                return redirect(url_for("candidate_home"))

            file_path = resume["file_path"]
            filename = resume["name"]
            directory = os.path.dirname(file_path)
            logger.debug(f"Downloading resume for resume_id: {resume_id}")
            return send_from_directory(directory, filename, as_attachment=True)
        except mysql.connector.Error as e:
            flash(f"Database error: {str(e)}", "error")
            logger.error(f"Database error in download_resume for resume_id: {resume_id}: {str(e)}")
            return redirect(url_for("candidate_home"))
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

@app.route("/candidate/delete_resume/<int:resume_id>", methods=["POST"])
def delete_resume(resume_id):
        """Delete a candidate's resume and its associated file."""
        start_time = datetime.now()
        if "user_id" not in session or session.get("role") != "candidate":
            logger.warning(f"Unauthorized access to delete_resume for resume_id: {resume_id}")
            return redirect(url_for("login"))

        user_id = session["user_id"]
        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT file_path FROM ts_resumes WHERE id = %s AND candidate_id = %s",
                (resume_id, user_id)
            )
            resume = cursor.fetchone()

            if not resume:
                flash("Resume not found or access denied", "error")
                logger.error(f"Resume not found or access denied for resume_id: {resume_id}")
                return redirect(url_for("candidate_home"))

            file_path = resume[0]
            if os.path.exists(file_path):
                os.remove(file_path)

            cursor.execute("DELETE FROM ts_resumes WHERE id = %s AND candidate_id = %s", (resume_id, user_id))
            conn.commit()
            flash("Resume deleted successfully", "success")
            logger.debug(f"Resume deleted for resume_id: {resume_id}")
        except mysql.connector.Error as e:
            flash(f"Database error: {str(e)}", "error")
            logger.error(f"Database error in delete_resume for resume_id: {resume_id}: {str(e)}")
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

        return redirect(url_for("candidate_home"))

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5001))
    app.run(host="0.0.0.0", port=port, debug=False)