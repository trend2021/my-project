import spacy
from docx import Document
import argparse
import os

# Load the spaCy model
nlp = spacy.load("en_core_web_sm")

def read_file_content(filepath):
    """Reads the content of a file (.txt, .docx)."""
    if not os.path.exists(filepath):
        # try to find the file in the parent directory
        filepath = os.path.join("..", filepath)
        if not os.path.exists(filepath):
            print(f"Error: File not found at {filepath}")
            return None

    if filepath.endswith(".docx"):
        doc = Document(filepath)
        return "\n".join([para.text for para in doc.paragraphs])
    else:
        with open(filepath, "r") as f:
            return f.read()

def extract_keywords(text):
    """Extracts keywords (nouns and proper nouns) from the text."""
    if not text:
        return []
    doc = nlp(text)
    keywords = [token.text for token in doc if token.pos_ in ["NOUN", "PROPN"]]
    # A simple stop list for common but irrelevant words
    stop_list = ["job", "title", "responsibilities", "requirements", "experience", "skills", "education", "summary", "contact", "email", "phone", "linkedin"]
    keywords = [keyword for keyword in keywords if keyword.lower() not in stop_list]
    return list(set(keywords))

def analyze_cv(cv_text, job_description_text):
    """Analyzes the CV against the job description and suggests improvements."""
    job_keywords = extract_keywords(job_description_text)
    cv_keywords = extract_keywords(cv_text)

    missing_keywords = [keyword for keyword in job_keywords if keyword.lower() not in [cv_keyword.lower() for cv_keyword in cv_keywords]]

    suggestions = f"Keywords from the job description missing in your CV: {', '.join(missing_keywords)}"
    return suggestions, missing_keywords

def get_cv_details(cv_text):
    """Extracts details from the CV text."""
    details = {
        "name": "Candidate",
        "summary": "a summary of my skills and experiences",
        "skills": "a set of relevant skills"
    }
    lines = cv_text.split('\n')
    if lines:
        details["name"] = lines[0]

    try:
        summary_index = cv_text.lower().index('summary')
        experience_index = cv_text.lower().index('experience')
        details["summary"] = cv_text[summary_index + len('summary'):experience_index].strip()
    except ValueError:
        pass # sections not found

    try:
        skills_index = cv_text.lower().index('skills')
        details["skills"] = cv_text[skills_index + len('skills'):].strip()
    except ValueError:
        pass # section not found

    return details


def generate_cover_letter(cv_text, job_description_text, missing_keywords):
    """Generates a cover letter using a template."""
    template_path = "templates/cover_letter_template.txt"
    try:
        with open(template_path, "r") as f:
            template = f.read()
    except FileNotFoundError:
        return "Error: Cover letter template not found."

    cv_details = get_cv_details(cv_text)

    # Simple parsing for job title and company
    job_title = "the position"
    company_name = "your company"

    jd_lines = job_description_text.split('\n')
    for line in jd_lines:
        if "job title:" in line.lower():
            job_title = line.split(":", 1)[1].strip()
        if "company:" in line.lower(): # Assuming company is specified like this
            company_name = line.split(":", 1)[1].strip()

    replacements = {
        "name": cv_details["name"],
        "job_title": job_title,
        "company_name": company_name,
        "cv_summary": cv_details["summary"],
        "cv_skills": cv_details["skills"],
        "missing_keywords": ", ".join(missing_keywords)
    }

    cover_letter = template
    for placeholder, value in replacements.items():
        cover_letter = cover_letter.replace(f"{{{placeholder}}}", value)

    return cover_letter

def main():
    """Main function to run the application."""
    parser = argparse.ArgumentParser(description="CV Tailor and Cover Letter Generator")
    parser.add_argument("--cv", required=True, help="Path to the CV file.")
    parser.add_argument("--job-description", required=True, help="Path to the job description file.")
    args = parser.parse_args()

    print("Welcome to the CV Tailor and Cover Letter Generator!")

    # Change working directory to the script's directory to handle relative paths
    script_dir = os.path.dirname(os.path.realpath(__file__))
    os.chdir(script_dir)

    cv_text = read_file_content(args.cv)
    job_description_text = read_file_content(args.job_description)

    if cv_text is None or job_description_text is None:
        print("Exiting due to file reading errors.")
        return

    # Analyze the CV
    suggestions, missing_keywords = analyze_cv(cv_text, job_description_text)
    print("\n--- CV Analysis ---")
    print(suggestions)

    # Generate the cover letter
    cover_letter = generate_cover_letter(cv_text, job_description_text, missing_keywords)
    print("\n--- Cover Letter ---")
    print(cover_letter)

if __name__ == "__main__":
    main()
