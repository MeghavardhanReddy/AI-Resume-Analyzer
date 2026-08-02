from flask import Flask, render_template, request, redirect, flash, send_from_directory
from werkzeug.utils import secure_filename
from services.resume_parser import extract_text
from services.ats_engine import build_resume_checks, calculate_ats_score
from services.ai_service import analyze_resume
from services.report_generator import generate_report
from config import Config
import os
import uuid

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Create uploads folder if it doesn't exist
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
os.makedirs(app.config["REPORT_FOLDER"], exist_ok=True)


# Check allowed file extensions
def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in app.config["ALLOWED_EXTENSIONS"]
    )


# Home Page
@app.route("/")
def home():
    return render_template("index.html")


# Upload Resume
@app.route("/upload", methods=["POST"])
def upload():

    # Check if file is uploaded
    if "resume" not in request.files:
        flash("No file selected.")
        return redirect("/")

    file = request.files["resume"]

    # Check filename
    if file.filename == "":
        flash("Please choose a resume.")
        return redirect("/")

    # Validate file type
    if not allowed_file(file.filename):
        flash("Only PDF and DOCX files are allowed.")
        return redirect("/")

    # Secure filename
    filename = secure_filename(file.filename)
    unique_filename = f"{uuid.uuid4().hex}_{filename}"

    # Save file
    file_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_filename)
    file.save(file_path)

    # Extract resume text
    try:
        resume_text = extract_text(file_path)
    except Exception as e:
        flash(f"Error reading resume: {e}")
        return redirect("/")

    if not resume_text.strip():
        flash("Could not extract readable text from this resume.")
        return redirect("/")

    # Get Job Description
    job_description = request.form.get("job_description", "").strip()

    # Display Result
    ats_result = calculate_ats_score(
        resume_text,
        job_description
    )
    checks, check_counts = build_resume_checks(
        resume_text,
        job_description,
        ats_result
    )
    ai_feedback = analyze_resume(
        resume_text,
        job_description,
        ats_result["score"],
        ats_result
    )

    report_filename = generate_report(
        filename,
        resume_text,
        job_description,
        ats_result,
        ai_feedback,
        checks,
        app.config["REPORT_FOLDER"]
    )

    return render_template(
        "result.html",
        filename=filename,
        resume_text=resume_text,
        job_description=job_description,
        ats=ats_result,
        ai_feedback=ai_feedback,
        checks=checks,
        check_counts=check_counts,
        report_filename=report_filename
    )


@app.route("/reports/<path:filename>")
def download_report(filename):
    return send_from_directory(
        app.config["REPORT_FOLDER"],
        filename,
        as_attachment=True
    )


# Run Application
if __name__ == "__main__":
    app.run(
        host=app.config["HOST"],
        port=app.config["PORT"],
        debug=app.config["DEBUG"]
    )
