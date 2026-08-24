"""
pdf_report.py — Generates a real PDF report of recommendation results using ReportLab.
"""

import io
from datetime import datetime

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)


# ── Brand colours ─────────────────────────────────────────────────────────────
PURPLE      = colors.HexColor("#7c3aed")
PURPLE_LIGHT= colors.HexColor("#ede9fe")
BLUE        = colors.HexColor("#2563eb")
BLUE_LIGHT  = colors.HexColor("#dbeafe")
GREEN       = colors.HexColor("#059669")
GREEN_LIGHT = colors.HexColor("#d1fae5")
YELLOW      = colors.HexColor("#d97706")
YELLOW_LIGHT= colors.HexColor("#fef3c7")
RED         = colors.HexColor("#dc2626")
DARK        = colors.HexColor("#111827")
GREY        = colors.HexColor("#6b7280")
LIGHT_GREY  = colors.HexColor("#f3f4f6")
WHITE       = colors.white


# (hex string, Color object, light Color object)
_SCORE_TABLE = [
    (70, "#059669", GREEN,  GREEN_LIGHT),
    (45, "#2563eb", BLUE,   BLUE_LIGHT),
    (20, "#d97706", YELLOW, YELLOW_LIGHT),
    (0,  "#dc2626", RED,    colors.HexColor("#fee2e2")),
]

def _score_colour(pct: float):
    for threshold, hex_str, fg, bg in _SCORE_TABLE:
        if pct >= threshold:
            return hex_str, fg, bg
    return "#dc2626", RED, colors.HexColor("#fee2e2")


def _rank_label(rank: int) -> str:
    return {1: "BEST MATCH", 2: "STRONG MATCH", 3: "GOOD MATCH"}.get(rank, f"MATCH #{rank}")


def generate_pdf(
    user_skills: list[str],
    results: pd.DataFrame,
    cold_start: bool,
) -> bytes:
    """
    Build a styled PDF report and return it as raw bytes.

    Args:
        user_skills: Skills the user submitted.
        results:     DataFrame with columns [role, skills, match_percent].
        cold_start:  Whether the cold-start fallback was used.

    Returns:
        PDF file content as bytes (ready for st.download_button).
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=18*mm, rightMargin=18*mm,
        topMargin=14*mm,  bottomMargin=14*mm,
    )

    styles = getSampleStyleSheet()
    W = A4[0] - 36*mm   # usable width

    def style(name, **kw) -> ParagraphStyle:
        base = styles["Normal"]
        return ParagraphStyle(name, parent=base, **kw)

    title_style    = style("Title",    fontSize=22, textColor=WHITE,      fontName="Helvetica-Bold", leading=28)
    sub_style      = style("Sub",      fontSize=10, textColor=colors.HexColor("#c4b5fd"), leading=14)
    section_style  = style("Section",  fontSize=11, textColor=DARK,       fontName="Helvetica-Bold", leading=16)
    body_style     = style("Body",     fontSize=9,  textColor=GREY,       leading=13)
    role_style     = style("Role",     fontSize=13, textColor=DARK,       fontName="Helvetica-Bold", leading=18)
    pct_style      = style("Pct",      fontSize=20, fontName="Helvetica-Bold", leading=24)
    tag_style      = style("Tag",      fontSize=8,  textColor=GREY,       leading=12)
    cold_style     = style("Cold",     fontSize=9,  textColor=YELLOW,     leading=13)
    footer_style   = style("Footer",   fontSize=8,  textColor=GREY,       alignment=1, leading=11)

    story = []

    # ── Header banner ─────────────────────────────────────────────────────────
    header_data = [[
        Paragraph("🧠  Tech Stack Recommender", title_style),
        Paragraph("Your personalised career path report", sub_style),
    ]]
    header_table = Table(header_data, colWidths=[W])
    header_table.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,-1), PURPLE),
        ("ROUNDEDCORNERS", [8]),
        ("TOPPADDING",  (0,0), (-1,-1), 14),
        ("BOTTOMPADDING",(0,0),(-1,-1), 14),
        ("LEFTPADDING", (0,0), (-1,-1), 18),
        ("RIGHTPADDING",(0,0), (-1,-1), 18),
        ("VALIGN",      (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 6*mm))

    # ── Meta row ──────────────────────────────────────────────────────────────
    date_str = datetime.now().strftime("%B %d, %Y  %H:%M")
    meta_data = [[
        Paragraph(f"<b>Skills analysed:</b> {len(user_skills)}", body_style),
        Paragraph(f"<b>Roles compared:</b> 10", body_style),
        Paragraph(f"<b>Results shown:</b> {len(results)}", body_style),
        Paragraph(f"<b>Generated:</b> {date_str}", body_style),
    ]]
    meta_table = Table(meta_data, colWidths=[W/4]*4)
    meta_table.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), LIGHT_GREY),
        ("ROUNDEDCORNERS",[6]),
        ("TOPPADDING",   (0,0),(-1,-1), 7),
        ("BOTTOMPADDING",(0,0),(-1,-1), 7),
        ("LEFTPADDING",  (0,0),(-1,-1), 10),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 5*mm))

    # ── Skills submitted ──────────────────────────────────────────────────────
    story.append(Paragraph("Skills You Submitted", section_style))
    story.append(Spacer(1, 2*mm))

    skill_cells = [[Paragraph(f"  {s}  ", style("sk", fontSize=8, textColor=PURPLE,
                    fontName="Helvetica-Bold"))] for s in user_skills]
    # lay them out in rows of 5
    rows, row = [], []
    for i, cell in enumerate(skill_cells):
        row.append(cell[0])
        if (i + 1) % 5 == 0:
            rows.append(row); row = []
    if row:
        row += [Paragraph("", body_style)] * (5 - len(row))
        rows.append(row)

    if rows:
        sk_table = Table(rows, colWidths=[W/5]*5)
        sk_table.setStyle(TableStyle([
            ("BACKGROUND",   (0,0),(-1,-1), PURPLE_LIGHT),
            ("ROUNDEDCORNERS",[10]),
            ("TOPPADDING",   (0,0),(-1,-1), 5),
            ("BOTTOMPADDING",(0,0),(-1,-1), 5),
            ("LEFTPADDING",  (0,0),(-1,-1), 8),
            ("GRID",         (0,0),(-1,-1), 0.3, colors.HexColor("#ddd6fe")),
        ]))
        story.append(sk_table)

    story.append(Spacer(1, 5*mm))

    # ── Cold-start warning ────────────────────────────────────────────────────
    if cold_start:
        warn_data = [[Paragraph(
            "<b>Cold-start fallback:</b> None of your skills matched our dataset vocabulary. "
            "Showing the most skill-rich roles as a starting point instead.", cold_style
        )]]
        warn_table = Table(warn_data, colWidths=[W])
        warn_table.setStyle(TableStyle([
            ("BACKGROUND",   (0,0),(-1,-1), YELLOW_LIGHT),
            ("ROUNDEDCORNERS",[6]),
            ("TOPPADDING",   (0,0),(-1,-1), 8),
            ("BOTTOMPADDING",(0,0),(-1,-1), 8),
            ("LEFTPADDING",  (0,0),(-1,-1), 12),
        ]))
        story.append(warn_table)
        story.append(Spacer(1, 4*mm))

    # ── Result cards ──────────────────────────────────────────────────────────
    story.append(Paragraph("Your Top Career Path Matches", section_style))
    story.append(Spacer(1, 3*mm))

    user_lower = {s.lower() for s in user_skills}

    for rank, row in enumerate(results.itertuples(), start=1):
        pct         = row.match_percent
        hex_str, fg, bg = _score_colour(pct)
        rank_label  = _rank_label(rank)
        role_skills = row.skills.split()

        # rank badge + role name row
        badge_data = [[
            Paragraph(f"  {rank_label}  ", style("badge", fontSize=8, textColor=fg,
                       fontName="Helvetica-Bold")),
            Paragraph(row.role, role_style),
        ]]
        badge_table = Table(badge_data, colWidths=[38*mm, W - 38*mm])
        badge_table.setStyle(TableStyle([
            ("BACKGROUND",   (0,0),(0,0), bg),
            ("ROUNDEDCORNERS",[6]),
            ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
            ("TOPPADDING",   (0,0),(-1,-1), 6),
            ("BOTTOMPADDING",(0,0),(-1,-1), 6),
            ("LEFTPADDING",  (0,0),(-1,-1), 8),
        ]))
        story.append(badge_table)
        story.append(Spacer(1, 2*mm))

        if not cold_start:
            # percentage + progress bar
            bar_filled = max(int((pct / 100) * (W - 2*mm)), 2)
            bar_empty  = max(int(W - 2*mm) - bar_filled, 0)

            pct_para = Paragraph(f'<font color="{hex_str}">{pct:.1f}%</font>', pct_style)

            bar_data = [[
                Table([[""]], colWidths=[bar_filled], rowHeights=[5],
                      style=TableStyle([("BACKGROUND",(0,0),(-1,-1), fg),
                                        ("ROUNDEDCORNERS",[3])])),
                Table([[""]], colWidths=[bar_empty],  rowHeights=[5],
                      style=TableStyle([("BACKGROUND",(0,0),(-1,-1), LIGHT_GREY),
                                        ("ROUNDEDCORNERS",[3])])),
            ]]
            bar_table = Table(bar_data, colWidths=[bar_filled, bar_empty])
            bar_table.setStyle(TableStyle([
                ("LEFTPADDING",(0,0),(-1,-1),0),
                ("RIGHTPADDING",(0,0),(-1,-1),0),
                ("TOPPADDING",(0,0),(-1,-1),0),
                ("BOTTOMPADDING",(0,0),(-1,-1),0),
            ]))
            story.append(pct_para)
            story.append(Spacer(1, 1*mm))
            story.append(bar_table)
            story.append(Spacer(1, 2*mm))
        else:
            story.append(Paragraph("Fallback ranking — no vocabulary match", cold_style))
            story.append(Spacer(1, 2*mm))

        # skill tags
        matched   = [s for s in role_skills if s.lower() in user_lower]
        unmatched = [s for s in role_skills if s.lower() not in user_lower]

        tags_html = ""
        for s in matched:
            tags_html += f'<font color="#059669"><b>[{s}]</b></font>  '
        for s in unmatched:
            tags_html += f'<font color="#6b7280">[{s}]</font>  '

        story.append(Paragraph(tags_html.strip(), tag_style))
        story.append(Paragraph(
            '<font color="#9ca3af" size="7">Green = skills you already have</font>',
            body_style
        ))
        story.append(Spacer(1, 1*mm))
        story.append(HRFlowable(width=W, thickness=0.5, color=colors.HexColor("#e5e7eb")))
        story.append(Spacer(1, 4*mm))

    # ── Footer ────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 4*mm))
    story.append(HRFlowable(width=W, thickness=0.5, color=colors.HexColor("#e5e7eb")))
    story.append(Spacer(1, 3*mm))
    story.append(Paragraph(
        "Tech Stack Recommender  ·  Content-based filtering  ·  TF-IDF + Cosine Similarity",
        footer_style
    ))

    doc.build(story)
    return buffer.getvalue()
