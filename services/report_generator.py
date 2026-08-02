import os
import textwrap
import uuid

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def _draw_wrapped_text(pdf, text, x, y, max_chars=92, line_height=14):
    for raw_line in str(text).splitlines() or [""]:
        wrapped = textwrap.wrap(raw_line, width=max_chars) or [""]
        for line in wrapped:
            if y < 60:
                pdf.showPage()
                pdf.setFont("Helvetica", 10)
                y = 740
            pdf.drawString(x, y, line)
            y -= line_height
    return y


def generate_report(
    original_filename,
    resume_text,
    job_description,
    ats_result,
    ai_feedback,
    checks=None,
    report_folder="reports"
):
    os.makedirs(report_folder, exist_ok=True)
    base_name = os.path.splitext(os.path.basename(original_filename))[0] or "resume"
    safe_name = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in base_name)
    report_filename = f"{safe_name}_{uuid.uuid4().hex[:8]}_analysis.pdf"
    report_path = os.path.join(report_folder, report_filename)

    pdf = canvas.Canvas(report_path, pagesize=letter)
    pdf.setTitle("AI Resume Analysis Report")

    y = 750
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, y, "AI Resume Analysis Report")

    y -= 34
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, f"Uploaded Resume: {original_filename}")

    y -= 24
    pdf.drawString(50, y, f"ATS Score: {ats_result.get('score', 0)}%")

    y -= 28
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Skill Match")
    y -= 18
    pdf.setFont("Helvetica", 10)
    y = _draw_wrapped_text(pdf, f"Matched: {', '.join(ats_result.get('matched', [])) or 'None'}", 50, y)
    y = _draw_wrapped_text(pdf, f"Missing: {', '.join(ats_result.get('missing', [])) or 'None'}", 50, y)

    if checks:
        y -= 12
        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(50, y, "Resume Checks")
        y -= 18
        pdf.setFont("Helvetica", 10)
        for check in checks:
            y = _draw_wrapped_text(
                pdf,
                f"{check['name']}: {check['score']}% - {check['status'].title()} - {check['message']}",
                50,
                y
            )

    y -= 12
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "AI Feedback")
    y -= 18
    pdf.setFont("Helvetica", 10)
    y = _draw_wrapped_text(pdf, ai_feedback, 50, y)

    y -= 12
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Job Description")
    y -= 18
    pdf.setFont("Helvetica", 10)
    y = _draw_wrapped_text(pdf, job_description, 50, y)

    y -= 12
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Extracted Resume Text")
    y -= 18
    pdf.setFont("Helvetica", 10)
    _draw_wrapped_text(pdf, resume_text, 50, y)

    pdf.save()
    return report_filename
