import io
import json
from datetime import datetime
from flask import Blueprint, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, ListFlowable, ListItem
from reportlab.lib.units import inch
from app.models import User, Resume, SkillGapAnalysis, LearningRoadmap, Course, Project

report_bp = Blueprint("report", __name__)


def _current_user():
    uid = get_jwt_identity()
    return User.query.get(int(uid))


def _safe_json(s, default):
    if not s:
        return default
    try:
        return json.loads(s)
    except Exception:
        return default


@report_bp.get("/report/download")
@jwt_required()
def download_report():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404

    analysis = SkillGapAnalysis.query.filter_by(user_id=user.id).order_by(SkillGapAnalysis.created_at.desc()).first()
    if not analysis:
        return jsonify({"error": "No analysis found. Run a skill gap analysis first."}), 400

    resume = Resume.query.get(analysis.resume_id)
    profile = user.profile
    matched = _safe_json(analysis.matched_skills, [])
    missing = _safe_json(analysis.missing_skills, [])
    roadmap = LearningRoadmap.query.filter_by(analysis_id=analysis.id).first()
    tasks = roadmap.tasks if roadmap else []

    # Recommended courses for missing skills
    course_rows = []
    for m in missing[:8]:
        c = Course.query.filter_by(skill_name=m.get("name")).first()
        if c:
            course_rows.append([m.get("name", ""), c.title, c.platform])

    # Suggested projects for role
    projects = Project.query.filter_by(role_name=analysis.role.name).limit(5).all()

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Small", parent=styles["Normal"], fontSize=9, leading=12, textColor=colors.HexColor("#444444")))
    styles.add(ParagraphStyle(name="Section", parent=styles["Heading3"], textColor=colors.HexColor("#1e3a8a"), spaceBefore=8, spaceAfter=6))

    story = []
    story.append(Paragraph("SkillBridge AI - Career Analysis Report", styles["Title"]))
    story.append(Paragraph(f"Generated on: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", styles["Small"]))
    story.append(Spacer(1, 0.15 * inch))

    # Student info
    story.append(Paragraph("Student Profile", styles["Section"]))
    info_data = [
        ["Name", (profile.full_name if profile else "") or "-"],
        ["Email", user.email],
        ["College", (profile.college_name if profile and profile.college_name else "-")],
        ["Department", (profile.department if profile and profile.department else "-")],
        ["Target Career", analysis.role.name if analysis.role else "-"],
        ["Skill Match", f"{analysis.match_percentage}% (role skill-requirements match)"],
    ]
    t = Table(info_data, colWidths=[1.6*inch, 5.2*inch])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#eef2ff')),
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#c7d2fe')),
        ('INNERGRID', (0,0), (-1,-1), 0.25, colors.HexColor('#dbe3ff')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t)

    story.append(Paragraph("Resume Analysis Summary", styles["Section"]))
    if resume:
        edu = _safe_json(resume.education, [])
        certs = _safe_json(resume.certifications, [])
        projects_found = _safe_json(resume.projects, [])
        summary = f"Resume: {resume.filename}. Detected {len(matched) + len(missing) and (len(matched))} matched skills for the selected role and {len(missing)} missing skills. " \
                  f"Education entries: {len(edu)}. Projects found: {len(projects_found)}. Certifications found: {len(certs)}."
        story.append(Paragraph(summary, styles["Normal"]))
    else:
        story.append(Paragraph("Resume data not available.", styles["Normal"]))

    story.append(Paragraph("Existing Skills (Matched)", styles["Section"]))
    if matched:
        story.append(ListFlowable([ListItem(Paragraph(f"{s.get('name')} ({'Required' if s.get('required') else 'Preferred'}, weight {s.get('importance_weight',1)})", styles["Normal"])) for s in matched], bulletType='bullet', leftIndent=12))
    else:
        story.append(Paragraph("No matched skills detected for the selected role.", styles["Normal"]))

    story.append(Paragraph("Missing Skills", styles["Section"]))
    if missing:
        story.append(ListFlowable([ListItem(Paragraph(f"{s.get('name')} ({'Required' if s.get('required') else 'Preferred'}, weight {s.get('importance_weight',1)})", styles["Normal"])) for s in missing], bulletType='bullet', leftIndent=12))
    else:
        story.append(Paragraph("No missing skills. Great match for the selected role.", styles["Normal"]))

    story.append(Paragraph("Recommended Courses", styles["Section"]))
    if course_rows:
        ct = Table([["Skill", "Course", "Platform"]] + course_rows, colWidths=[1.3*inch, 3.7*inch, 1.8*inch])
        ct.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1e3a8a')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 9),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8fafc')]),
            ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
            ('INNERGRID', (0,0), (-1,-1), 0.25, colors.HexColor('#e2e8f0')),
            ('PADDING', (0,0), (-1,-1), 5),
        ]))
        story.append(ct)
    else:
        story.append(Paragraph("No course recommendations available.", styles["Normal"]))

    story.append(Paragraph("Personalized Learning Roadmap", styles["Section"]))
    if tasks:
        for task in tasks[:12]:
            obj = _safe_json(task.objectives, [])
            obj_text = "; ".join(obj[:2]) if obj else "Practice and apply the skill."
            story.append(Paragraph(f"<b>Weeks {task.week_start}-{task.week_end}: {task.skill_name}</b> - {obj_text}", styles["Normal"]))
            story.append(Spacer(1, 0.05 * inch))
    else:
        story.append(Paragraph("No roadmap available.", styles["Normal"]))

    story.append(Paragraph("Suggested Projects", styles["Section"]))
    if projects:
        for p in projects:
            story.append(Paragraph(f"<b>{p.title}</b> ({p.difficulty}) - {p.description}", styles["Normal"]))
            story.append(Spacer(1, 0.04 * inch))
    else:
        story.append(Paragraph("No project suggestions available.", styles["Normal"]))

    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph("<i>Note: The skill match percentage reflects selected role requirements only and is not a guarantee of employability.</i>", styles["Small"]))

    doc.build(story)
    buffer.seek(0)
    filename = f"skillbridge_report_{user.id}.pdf"
    return send_file(buffer, as_attachment=True, download_name=filename, mimetype="application/pdf")
