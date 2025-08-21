-- Create database
CREATE DATABASE IF NOT EXISTS TalentSyncDB;
USE TalentSyncDB;

-- Create ts_users table
CREATE TABLE IF NOT EXISTS ts_users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(255) UNIQUE,
    email VARCHAR(255) UNIQUE NOT NULL,
    mobile VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role ENUM('admin', 'candidate') NOT NULL
);

-- Create ts_roles table
CREATE TABLE IF NOT EXISTS ts_roles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE
);

-- Create ts_resumes table
CREATE TABLE IF NOT EXISTS ts_resumes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    candidate_id INT NOT NULL,
    file_path VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    role_id INT,
    match_score FLOAT,
    jd_resume_hash VARCHAR(255),
    uploaded_date DATETIME NOT NULL,
    status ENUM('profiles', 'shortlisted', 'withheld', 'rejected') DEFAULT 'profiles',
    FOREIGN KEY (candidate_id) REFERENCES ts_users(id),
    FOREIGN KEY (role_id) REFERENCES ts_roles(id)
);

-- Create ts_job_descriptions table
CREATE TABLE IF NOT EXISTS ts_job_descriptions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    file_path VARCHAR(255) NOT NULL,
    role_id INT,
    uploaded_date DATETIME NOT NULL,
    FOREIGN KEY (role_id) REFERENCES ts_roles(id)
);

-- Create ts_parsed_resumes table
CREATE TABLE IF NOT EXISTS ts_parsed_resumes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    resume_id INT NOT NULL,
    name VARCHAR(255),
    email VARCHAR(255),
    phone VARCHAR(255),
    linkedin VARCHAR(255),
    job_title VARCHAR(255),
    skills TEXT,
    experience TEXT,
    education TEXT,
    certifications TEXT,
    projects TEXT,
    location VARCHAR(255),
    industry_domain VARCHAR(255),
    FOREIGN KEY (resume_id) REFERENCES ts_resumes(id)
);

-- Create ts_parsed_jds table
CREATE TABLE IF NOT EXISTS ts_parsed_jds (
    id INT AUTO_INCREMENT PRIMARY KEY,
    jd_id INT NOT NULL,
    required_skills TEXT,
    FOREIGN KEY (jd_id) REFERENCES ts_job_descriptions(id)
);

-- Create ts_match_results table
CREATE TABLE IF NOT EXISTS ts_match_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    resume_id INT NOT NULL,
    jd_id INT NOT NULL,
    jd_resume_hash VARCHAR(255) NOT NULL,
    score FLOAT NOT NULL,
    matched_skills TEXT,
    lacking_skills TEXT,
    fit_reasoning TEXT,
    project_relevance TEXT,
    skill_percentages TEXT,
    FOREIGN KEY (resume_id) REFERENCES ts_resumes(id),
    FOREIGN KEY (jd_id) REFERENCES ts_job_descriptions(id)
);