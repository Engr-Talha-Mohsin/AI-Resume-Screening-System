# app/services/resume_parser.py
"""
Resume Parser Service
Extracts information from PDF and DOCX resumes using regex and NLP
"""

import os
import re
from datetime import datetime

import docx2txt
import PyPDF2


class ResumeParser:
    """Parses resume files and extracts candidate information"""

    def __init__(self):
        self.email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
        self.phone_pattern = (
            r"\b(\+?\d{1,3}[-.]?)?\s*\(?\d{3}\)?[-.]?\s*\d{3}[-.]?\s*\d{4}\b"
        )

    def extract_text_from_pdf(self, file_path):
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, "rb") as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f"Error extracting PDF text: {e}")
        return text

    def extract_text_from_docx(self, file_path):
        """Extract text from DOCX file"""
        try:
            return docx2txt.process(file_path)
        except Exception as e:
            print(f"Error extracting DOCX text: {e}")
            return ""

    def extract_text_from_txt(self, file_path):
        """Extract text from TXT file"""
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
                return file.read()
        except Exception as e:
            print(f"Error extracting TXT text: {e}")
            return ""

    def extract_text(self, file_path):
        """Extract text based on file extension"""
        extension = os.path.splitext(file_path)[1].lower()

        if extension == ".pdf":
            return self.extract_text_from_pdf(file_path)
        elif extension in [".docx", ".doc"]:
            return self.extract_text_from_docx(file_path)
        elif extension == ".txt":
            return self.extract_text_from_txt(file_path)
        return ""

    def extract_email(self, text):
        """Extract email from text"""
        match = re.search(self.email_pattern, text)
        return match.group(0) if match else ""

    def extract_phone(self, text):
        """Extract phone number from text"""
        match = re.search(self.phone_pattern, text)
        if match:
            return match.group(0).strip()
        return ""

    def extract_name(self, text):
        """Extract candidate name from text - IMPROVED"""
        if not text:
            return "Unknown"

        lines = text.strip().split("\n")

        # First, try to find name in the first few lines
        for i, line in enumerate(lines[:10]):
            line = line.strip()

            # Skip empty lines and lines that are clearly not names
            if not line or len(line) < 3:
                continue

            # Skip lines with emails, phones, websites
            if (
                "@" in line
                or "http" in line.lower()
                or re.search(r"\d{3}[-.]?\d{3}", line)
            ):
                continue

            # Skip lines that look like job titles or skills
            skip_words = [
                "engineer",
                "developer",
                "manager",
                "student",
                "university",
                "college",
                "institute",
                "school",
                "bachelor",
                "master",
                "phd",
                "objective",
                "summary",
                "profile",
                "experience",
                "education",
                "skills",
                "project",
                "contact",
                "phone",
                "email",
                "address",
                "backend",
                "frontend",
                "fullstack",
                "support",
                "crafted",
                "swing",
            ]

            if any(word in line.lower() for word in skip_words):
                continue

            # Check if line looks like a name (2-3 words, starts with capital letters)
            words = line.split()
            if 2 <= len(words) <= 3:
                # Check if all words start with capital letters
                if all(w[0].isupper() for w in words if w):
                    # Check if it contains only letters and maybe a period
                    if all(re.match(r"^[A-Za-z.\'-]+$", w) for w in words):
                        return line

        # Second pass: look for "Name:" prefix
        name_patterns = [
            r"(?:Name|Full Name)[:\s]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})",
            r"^([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)$",
        ]

        for pattern in name_patterns:
            match = re.search(pattern, text, re.MULTILINE | re.IGNORECASE)
            if match:
                return match.group(1).strip()

        # Third pass: try to find the most prominent text at the top
        for line in lines[:5]:
            line = line.strip()
            words = line.split()
            if 2 <= len(words) <= 3:
                # Check if it could be a name (capitalized, no special chars)
                if all(w[0].isupper() for w in words if w and len(w) > 1):
                    return line

        return "Unknown"

    def extract_skills(self, text):
        """Extract skills from resume text"""
        common_skills = [
            "Python",
            "Java",
            "JavaScript",
            "C++",
            "C#",
            "Ruby",
            "PHP",
            "Swift",
            "SQL",
            "MySQL",
            "PostgreSQL",
            "MongoDB",
            "Oracle",
            "HTML",
            "CSS",
            "React",
            "Angular",
            "Vue.js",
            "Node.js",
            "Django",
            "Flask",
            "Spring",
            "ASP.NET",
            "FastAPI",
            "AWS",
            "Azure",
            "GCP",
            "Docker",
            "Kubernetes",
            "Machine Learning",
            "Deep Learning",
            "AI",
            "Data Science",
            "TensorFlow",
            "PyTorch",
            "Scikit-learn",
            "NLP",
            "Git",
            "GitHub",
            "CI/CD",
            "Jenkins",
            "Agile",
            "Scrum",
            "Project Management",
            "Excel",
            "PowerPoint",
            "Tableau",
            "Power BI",
            "Communication",
            "Leadership",
            "Team Management",
            "Data Analysis",
            "Statistics",
            "Research",
            "Linux",
            "Unix",
            "Windows",
            "REST API",
            "GraphQL",
            "Microservices",
            "Testing",
            "Debugging",
            "Problem Solving",
            "TypeScript",
            "Go",
            "Rust",
            "Kotlin",
        ]

        found_skills = []
        text_lower = text.lower()

        for skill in common_skills:
            if skill.lower() in text_lower:
                found_skills.append(skill)

        return found_skills

    def extract_education(self, text):
        """Extract education information"""
        education_keywords = [
            "Bachelor",
            "Master",
            "PhD",
            "B.Sc",
            "M.Sc",
            "B.A",
            "M.A",
            "MBA",
            "B.Tech",
            "M.Tech",
            "B.E",
            "M.E",
            "BBA",
            "BCA",
            "MCA",
            "University",
            "College",
            "Institute",
            "Computer Science",
            "Engineering",
            "Business",
            "Information Technology",
            "Software Engineering",
        ]

        education_info = []
        lines = text.split("\n")

        for line in lines:
            for keyword in education_keywords:
                if keyword.lower() in line.lower():
                    education_info.append(line.strip())
                    break

        return " | ".join(education_info[:3]) if education_info else "Not specified"

    def extract_experience(self, text):
        """Extract work experience information"""
        experience_keywords = [
            "experience",
            "work",
            "employment",
            "job",
            "position",
            "role",
            "worked",
            "intern",
            "internship",
            "company",
            "organization",
            "firm",
        ]

        experience_info = []
        lines = text.split("\n")

        for i, line in enumerate(lines):
            for keyword in experience_keywords:
                if keyword.lower() in line.lower():
                    if len(line.strip()) > 20:
                        experience_info.append(line.strip())
                    break

        return " | ".join(experience_info[:3]) if experience_info else "Not specified"

    def parse_resume(self, file_path):
        """Parse resume and extract all information"""
        text = self.extract_text(file_path)

        if not text:
            return None

        candidate_info = {
            "candidate_name": self.extract_name(text),
            "email": self.extract_email(text),
            "phone": self.extract_phone(text),
            "skills": ", ".join(self.extract_skills(text)),
            "education": self.extract_education(text),
            "experience": self.extract_experience(text),
            "uploaded_resume_path": file_path,
            "uploaded_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        print(f"📄 Parsed Resume:")
        print(f"   Name: {candidate_info['candidate_name']}")
        print(f"   Email: {candidate_info['email']}")
        print(f"   Skills: {candidate_info['skills'][:50]}...")

        return candidate_info
