"""Generate a styled PDF from the Meta Ads report for The Rent Hub."""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
import os

OUTPUT_PATH = r"c:\Users\sani\media-buyer-agent\reports\output\meta_report_the_rent_hub_2026-05-03.pdf"

# ── Colour palette ─────────────────────────────────────────────────────────
NAVY      = colors.HexColor("#0D1B2A")
BLUE      = colors.HexColor("#1A73E8")
LIGHT_BG  = colors.HexColor("#F5F7FA")
HEADER_BG = colors.HexColor("#0D1B2A")
ALT_ROW   = colors.HexColor("#EEF2F7")
GREEN     = colors.HexColor("#1E8E3E")
RED       = colors.HexColor("#D93025")
ORANGE    = colors.HexColor("#F9AB00")
WHITE     = colors.white
GREY      = colors.HexColor("#6B7280")

def styles():
    s = getSampleStyleSheet()
    base = dict(fontName="Helvetica", leading=14)

    custom = {
        "ReportTitle": ParagraphStyle("ReportTitle", parent=s["Normal"],
            fontSize=22, fontName="Helvetica-Bold", textColor=WHITE,
            leading=28, alignment=TA_LEFT),
        "ReportSubtitle": ParagraphStyle("ReportSubtitle", parent=s["Normal"],
            fontSize=10, fontName="Helvetica", textColor=colors.HexColor("#CBD5E1"),
            leading=14, alignment=TA_LEFT),
        "SectionHeader": ParagraphStyle("SectionHeader", parent=s["Normal"],
            fontSize=13, fontName="Helvetica-Bold", textColor=NAVY,
            leading=18, spaceBefore=16, spaceAfter=6),
        "Body": ParagraphStyle("Body", parent=s["Normal"],
            fontSize=9.5, fontName="Helvetica", textColor=NAVY,
            leading=14, spaceAfter=4),
        "Callout": ParagraphStyle("Callout", parent=s["Normal"],
            fontSize=9, fontName="Helvetica-Oblique", textColor=colors.HexColor("#374151"),
            leading=13, leftIndent=10, rightIndent=10,
            borderPad=6, backColor=colors.HexColor("#EEF2F7"),
            borderRadius=4, spaceBefore=4, spaceAfter=8),
        "AlertRed": ParagraphStyle("AlertRed", parent=s["Normal"],
            fontSize=9, fontName="Helvetica-Bold", textColor=RED,
            leading=13, leftIndent=10, spaceBefore=4, spaceAfter=6),
        "Footer": ParagraphStyle("Footer", parent=s["Normal"],
            fontSize=8, fontName="Helvetica", textColor=GREY,
            leading=12, alignment=TA_CENTER),
        "BulletItem": ParagraphStyle("BulletItem", parent=s["Normal"],
            fontSize=9.5, fontName="Helvetica", textColor=NAVY,
            leading=14, leftIndent=16, spaceAfter=3),
    }
    return custom


def tbl_style_default(header_bg=HEADER_BG):
    return TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0),  header_bg),
        ("TEXTCOLOR",    (0, 0), (-1, 0),  WHITE),
        ("FONTNAME",     (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, 0),  8.5),
        ("BOTTOMPADDING",(0, 0), (-1, 0),  7),
        ("TOPPADDING",   (0, 0), (-1, 0),  7),
        ("FONTNAME",     (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE",     (0, 1), (-1, -1), 8.5),
        ("TOPPADDING",   (0, 1), (-1, -1), 5),
        ("BOTTOMPADDING",(0, 1), (-1, -1), 5),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [WHITE, ALT_ROW]),
        ("GRID",         (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
        ("ALIGN",        (0, 0), (-1, -1), "CENTER"),
        ("ALIGN",        (0, 0), (0, -1),  "LEFT"),
        ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING",  (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ])


def build():
    st = styles()
    doc = SimpleDocTemplate(
        OUTPUT_PATH,
        pagesize=A4,
        leftMargin=1.8*cm, rightMargin=1.8*cm,
        topMargin=1.5*cm, bottomMargin=2*cm,
        title="Meta Ads Performance Report — The Rent Hub",
        author="Admiral Media",
    )

    W = A4[0] - 3.6*cm   # usable width

    story = []

    # ── Header banner ─────────────────────────────────────────────────────
    header_data = [[
        Paragraph("Meta Ads Performance Report", st["ReportTitle"]),
        Paragraph("The Rent Hub", st["ReportTitle"]),
    ]]
    header_tbl = Table(header_data, colWidths=[W * 0.65, W * 0.35])
    header_tbl.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, -1), HEADER_BG),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",  (0, 0), (-1, -1), 18),
        ("BOTTOMPADDING",(0,0), (-1, -1), 18),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING",(0, 0), (-1, -1), 14),
        ("ALIGN",       (1, 0), (1, 0),   "RIGHT"),
    ]))
    story.append(header_tbl)

    sub_data = [[
        Paragraph("Period: Jan 23, 2024 → May 3, 2026 (All-Time)", st["ReportSubtitle"]),
        Paragraph("Prepared by: Admiral Media  |  Date: 2026-05-03", st["ReportSubtitle"]),
    ]]
    sub_tbl = Table(sub_data, colWidths=[W * 0.55, W * 0.45])
    sub_tbl.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, -1), BLUE),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",  (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING",(0,0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING",(0, 0), (-1, -1), 14),
        ("ALIGN",       (1, 0), (1, 0),   "RIGHT"),
    ]))
    story.append(sub_tbl)
    story.append(Spacer(1, 14))

    # ── Account Overview ──────────────────────────────────────────────────
    story.append(Paragraph("Account Overview", st["SectionHeader"]))
    acct_data = [
        ["Field", "Value"],
        ["Ad Account", "The Rent Hub (act_777219734423044)"],
        ["Currency", "INR"],
        ["Timezone", "Asia/Kolkata"],
        ["Campaign", "TRH_InstaDM_23012024"],
        ["Objective", "Engagement + DM Conversations + Leads"],
        ["Account Status", "ACTIVE"],
        ["Disapproved Ads", "None"],
    ]
    acct_tbl = Table(acct_data, colWidths=[W * 0.3, W * 0.7])
    acct_tbl.setStyle(tbl_style_default())
    story.append(acct_tbl)
    story.append(Spacer(1, 14))

    # ── All-Time Performance Summary ──────────────────────────────────────
    story.append(Paragraph("All-Time Performance Summary", st["SectionHeader"]))

    kpi_data = [
        ["Total Spend", "Total Impressions", "Total Clicks", "CTR",    "CPC"],
        ["₹4,237.28",   "1,56,379",           "471",          "0.30%", "₹8.99"],
        ["Total Leads", "DM Conversations",   "CPL",          "CPM",   "Reach (est.)"],
        ["23",          "58",                 "₹184.23",      "₹27.10","~89,184"],
    ]
    kpi_tbl = Table(kpi_data, colWidths=[W/5]*5)
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0),  HEADER_BG),
        ("BACKGROUND",   (0, 2), (-1, 2),  colors.HexColor("#1F3A5F")),
        ("TEXTCOLOR",    (0, 0), (-1, 0),  WHITE),
        ("TEXTCOLOR",    (0, 2), (-1, 2),  WHITE),
        ("FONTNAME",     (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTNAME",     (0, 2), (-1, 2),  "Helvetica-Bold"),
        ("FONTNAME",     (0, 1), (-1, 1),  "Helvetica-Bold"),
        ("FONTNAME",     (0, 3), (-1, 3),  "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, -1), 9),
        ("TEXTCOLOR",    (0, 1), (-1, 1),  BLUE),
        ("TEXTCOLOR",    (0, 3), (-1, 3),  BLUE),
        ("FONTSIZE",     (0, 1), (-1, 1),  11),
        ("FONTSIZE",     (0, 3), (-1, 3),  11),
        ("ALIGN",        (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",   (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 8),
        ("GRID",         (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
    ]))
    story.append(kpi_tbl)
    story.append(Spacer(1, 14))

    # ── Ad Set Breakdown ──────────────────────────────────────────────────
    story.append(Paragraph("Ad Set (Audience) Breakdown", st["SectionHeader"]))
    adset_data = [
        ["Ad Set",          "Spend",     "Impressions", "Clicks", "CTR",   "Leads", "DM Convos", "CPL"],
        ["Page Admins",     "₹1,298.52", "28,516",      "92",     "0.32%", "8",     "27",        "₹162.32"],
        ["HNI Clubs",       "₹1,276.26", "66,912",      "191",    "0.29%", "7",     "26",        "₹182.32"],
        ["Real Estate",     "₹616.15",   "24,108",      "73",     "0.30%", "2",     "10",        "₹308.08"],
        ["Franchisee Owner","₹433.52",   "16,564",      "47",     "0.28%", "2",     "7",         "₹216.76"],
        ["Doctor",          "₹330.09",   "8,383",       "30",     "0.36%", "0",     "0",         "—"],
        ["OpenTG",          "₹282.74",   "11,896",      "38",     "0.32%", "4",     "8",         "₹70.69"],
    ]
    cw = [W*0.18, W*0.1, W*0.12, W*0.09, W*0.09, W*0.09, W*0.12, W*0.11]
    adset_tbl = Table(adset_data, colWidths=cw)
    adset_style = tbl_style_default()
    # Highlight OpenTG row (row 6) green
    adset_style.add("BACKGROUND", (0, 6), (-1, 6), colors.HexColor("#D1FAE5"))
    adset_style.add("TEXTCOLOR",  (0, 6), (-1, 6), colors.HexColor("#065F46"))
    adset_style.add("FONTNAME",   (0, 6), (-1, 6), "Helvetica-Bold")
    # Highlight Doctor row (row 5) red
    adset_style.add("BACKGROUND", (0, 5), (-1, 5), colors.HexColor("#FEE2E2"))
    adset_style.add("TEXTCOLOR",  (0, 5), (-1, 5), colors.HexColor("#991B1B"))
    adset_tbl.setStyle(adset_style)
    story.append(adset_tbl)
    story.append(Paragraph(
        "OpenTG = best CPL ₹70.69 — first to scale when funded.   "
        "Doctor = ₹330 spent, 0 leads — pause immediately.",
        st["Callout"]))
    story.append(Spacer(1, 10))

    # ── Creative Format Breakdown ─────────────────────────────────────────
    story.append(Paragraph("Creative Format Breakdown", st["SectionHeader"]))
    creative_data = [
        ["Format",             "Spend",     "Impressions", "Clicks", "CTR",   "Leads", "CPL",     "% Budget"],
        ["Video_1",            "₹2,547.16", "89,634",      "288",    "0.32%", "13",    "₹196.01", "60.1%"],
        ["Static_23012024",    "₹1,460.41", "64,763",      "169",    "0.26%", "9",     "₹162.27", "34.5%"],
        ["Carousel_1",         "₹229.71",   "11,673",      "24",     "0.21%", "1",     "₹229.71", "5.4%"],
    ]
    cw2 = [W*0.2, W*0.1, W*0.12, W*0.09, W*0.09, W*0.09, W*0.12, W*0.09]
    creative_tbl = Table(creative_data, colWidths=cw2)
    creative_style = tbl_style_default()
    creative_style.add("BACKGROUND", (0, 2), (-1, 2), colors.HexColor("#DCFCE7"))
    creative_style.add("TEXTCOLOR",  (0, 2), (-1, 2), colors.HexColor("#166534"))
    creative_style.add("FONTNAME",   (0, 2), (-1, 2), "Helvetica-Bold")
    creative_style.add("BACKGROUND", (0, 3), (-1, 3), colors.HexColor("#FEE2E2"))
    creative_style.add("TEXTCOLOR",  (0, 3), (-1, 3), colors.HexColor("#991B1B"))
    creative_tbl.setStyle(creative_style)
    story.append(creative_tbl)
    story.append(Paragraph(
        "Static has the best CPL (₹162) vs Video (₹196). "
        "Carousel underperforming — 0.21% CTR, 1 lead total — pause recommended.",
        st["Callout"]))
    story.append(Spacer(1, 10))

    # ── Top Performing Ads ────────────────────────────────────────────────
    story.append(Paragraph("Top Performing Ads (by CPL)", st["SectionHeader"]))
    top_data = [
        ["#", "Ad Set",           "Creative", "Spend",    "Leads", "CPL",     "DM Convos"],
        ["1",  "OpenTG",           "Static",   "₹85.42",  "3",     "₹28.47",  "7"],
        ["2",  "Franchisee Owner", "Static",   "₹30.98",  "1",     "₹30.98",  "1"],
        ["3",  "Page Admins",      "Video",    "₹539.08", "7",     "₹77.01",  "25"],
        ["4",  "Page Admins",      "Carousel", "₹82.76",  "1",     "₹82.76",  "4"],
        ["5",  "HNI Clubs",        "Static",   "₹335.46", "3",     "₹111.82", "17"],
    ]
    cw3 = [W*0.05, W*0.2, W*0.13, W*0.12, W*0.1, W*0.13, W*0.13]
    top_tbl = Table(top_data, colWidths=cw3)
    top_style = tbl_style_default(header_bg=colors.HexColor("#1E8E3E"))
    top_style.add("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#D1FAE5"))
    top_style.add("FONTNAME",   (0, 1), (-1, 1), "Helvetica-Bold")
    top_tbl.setStyle(top_style)
    story.append(top_tbl)
    story.append(Spacer(1, 10))

    # ── Bottom Performing Ads ─────────────────────────────────────────────
    story.append(Paragraph("Bottom Performing Ads (zero leads)", st["SectionHeader"]))
    bot_data = [
        ["Ad Set",      "Creative", "Spend",    "Leads", "DM Convos", "Issue"],
        ["Doctor",      "Static",   "₹14.93",   "0",     "0",         "Zero engagement"],
        ["Doctor",      "Carousel", "₹8.58",    "0",     "0",         "Zero engagement"],
        ["Doctor",      "Video",    "₹306.58",  "0",     "0",         "₹306 spent, 0 leads — worst waste"],
        ["HNI Clubs",   "Carousel", "₹42.66",   "0",     "0",         "0.19% CTR, no conversions"],
        ["OpenTG",      "Carousel", "₹7.86",    "0",     "0",         "Low spend, no results"],
    ]
    cw4 = [W*0.18, W*0.13, W*0.1, W*0.09, W*0.12, W*0.38]
    bot_tbl = Table(bot_data, colWidths=cw4)
    bot_style = tbl_style_default(header_bg=colors.HexColor("#991B1B"))
    for r in [1, 2, 3, 4, 5]:
        bot_style.add("BACKGROUND", (0, r), (-1, r), colors.HexColor("#FEF2F2") if r != 3 else colors.HexColor("#FEE2E2"))
    bot_style.add("FONTNAME", (0, 3), (-1, 3), "Helvetica-Bold")
    bot_tbl.setStyle(bot_style)
    story.append(bot_tbl)
    story.append(Paragraph(
        "Doctor audience: ₹330.09 spent across ALL 3 creatives — 0 leads, 0 DM conversations. Pause entire segment.",
        st["AlertRed"]))
    story.append(Spacer(1, 10))

    # ── Frequency Analysis ────────────────────────────────────────────────
    story.append(Paragraph("Frequency Analysis", st["SectionHeader"]))
    freq_data = [
        ["Ad Set",           "Creative", "Frequency", "Risk"],
        ["Page Admins",      "Static",   "2.95",      "Approaching fatigue (>3.0)"],
        ["Page Admins",      "Video",    "1.60",      "Healthy"],
        ["HNI Clubs",        "Static",   "2.27",      "Watch closely"],
        ["HNI Clubs",        "Video",    "1.92",      "Healthy"],
        ["Franchisee Owner", "Video",    "1.56",      "Healthy"],
        ["Real Estate",      "Static",   "1.94",      "Healthy"],
    ]
    freq_tbl = Table(freq_data, colWidths=[W*0.25, W*0.2, W*0.15, W*0.4])
    freq_style = tbl_style_default()
    freq_style.add("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#FEF9C3"))
    freq_style.add("TEXTCOLOR",  (0, 1), (-1, 1), colors.HexColor("#92400E"))
    freq_style.add("FONTNAME",   (0, 1), (-1, 1), "Helvetica-Bold")
    freq_style.add("BACKGROUND", (0, 3), (-1, 3), colors.HexColor("#FEF9C3"))
    freq_style.add("TEXTCOLOR",  (0, 3), (-1, 3), colors.HexColor("#92400E"))
    freq_tbl.setStyle(freq_style)
    story.append(freq_tbl)
    story.append(Spacer(1, 10))

    # ── Lead Conversion Summary ───────────────────────────────────────────
    story.append(Paragraph("Lead Conversion Summary", st["SectionHeader"]))
    conv_data = [
        ["Source",           "Leads", "DM Starts", "Total Engagements"],
        ["Page Admins",      "8",     "27",         "35"],
        ["HNI Clubs",        "7",     "26",         "33"],
        ["OpenTG",           "4",     "8",          "12"],
        ["Franchisee Owner", "2",     "7",          "9"],
        ["Real Estate",      "2",     "10",         "12"],
        ["Doctor",           "0",     "0",          "0"],
        ["TOTAL",            "23",    "78",         "101"],
    ]
    conv_tbl = Table(conv_data, colWidths=[W*0.35, W*0.2, W*0.2, W*0.25])
    conv_style = tbl_style_default()
    conv_style.add("BACKGROUND", (0, 6), (-1, 6), colors.HexColor("#FEE2E2"))
    conv_style.add("TEXTCOLOR",  (0, 6), (-1, 6), colors.HexColor("#991B1B"))
    conv_style.add("BACKGROUND", (0, 7), (-1, 7), HEADER_BG)
    conv_style.add("TEXTCOLOR",  (0, 7), (-1, 7), WHITE)
    conv_style.add("FONTNAME",   (0, 7), (-1, 7), "Helvetica-Bold")
    conv_tbl.setStyle(conv_style)
    story.append(conv_tbl)
    story.append(Spacer(1, 14))

    # ── Key Findings ──────────────────────────────────────────────────────
    story.append(HRFlowable(width=W, thickness=2, color=BLUE, spaceAfter=8))
    story.append(Paragraph("Key Findings & Recommendations", st["SectionHeader"]))

    story.append(Paragraph("<b>Wins</b>", st["Body"]))
    wins = [
        "OpenTG Static is your best performing ad — ₹28.47 CPL, far below all other segments. First to scale when budget is loaded.",
        "Page Admins + Video: most total leads (7) and DM conversations (25) — strong audience with good creative resonance.",
        "Video format drives 60% of budget and 56% of leads — the algorithm is correctly favouring it.",
    ]
    for i, w in enumerate(wins, 1):
        story.append(Paragraph(f"{i}. {w}", st["BulletItem"]))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>Actions to Take When Account is Funded</b>", st["Body"]))
    actions = [
        "Pause Doctor audience immediately — ₹330.09 burned with zero returns across all 3 creatives.",
        "Pause Carousel format — 0.21% CTR and 1 lead from ₹229 spend. Reallocate to Static and Video.",
        "Scale OpenTG + Static — best CPL in the account. Start with +₹200/day budget allocation.",
        "Refresh Page Admins / Static creative — frequency at 2.95, approaching the 3.0 fatigue threshold.",
        "Test new Static creatives for HNI Clubs — good audience size (66K impressions) but CPL can be improved.",
    ]
    for i, a in enumerate(actions, 1):
        story.append(Paragraph(f"{i}. {a}", st["BulletItem"]))
    story.append(Spacer(1, 10))

    # ── Budget Priority Table ─────────────────────────────────────────────
    story.append(Paragraph("Budget Priority When Reloaded", st["SectionHeader"]))
    budget_data = [
        ["Priority", "Ad Set",           "Creative", "Recommended Daily Budget"],
        ["1",        "OpenTG",           "Static",   "₹300/day"],
        ["2",        "Page Admins",      "Video",    "₹500/day"],
        ["3",        "HNI Clubs",        "Static",   "₹300/day"],
        ["4",        "HNI Clubs",        "Video",    "₹400/day"],
        ["PAUSE",    "Doctor",           "All",      "—"],
        ["PAUSE",    "All Ad Sets",      "Carousel", "—"],
    ]
    budget_tbl = Table(budget_data, colWidths=[W*0.15, W*0.25, W*0.2, W*0.4])
    budget_style = tbl_style_default(header_bg=colors.HexColor("#1F3A5F"))
    budget_style.add("BACKGROUND", (0, 5), (-1, 5), colors.HexColor("#FEE2E2"))
    budget_style.add("TEXTCOLOR",  (0, 5), (-1, 5), colors.HexColor("#991B1B"))
    budget_style.add("FONTNAME",   (0, 5), (-1, 5), "Helvetica-Bold")
    budget_style.add("BACKGROUND", (0, 6), (-1, 6), colors.HexColor("#FEE2E2"))
    budget_style.add("TEXTCOLOR",  (0, 6), (-1, 6), colors.HexColor("#991B1B"))
    budget_style.add("FONTNAME",   (0, 6), (-1, 6), "Helvetica-Bold")
    budget_tbl.setStyle(budget_style)
    story.append(budget_tbl)
    story.append(Spacer(1, 14))

    # ── Account Alert ─────────────────────────────────────────────────────
    alert_data = [[
        Paragraph(
            "ACCOUNT STATUS ALERT — Balance: ₹0\n"
            "No ads are currently serving. All campaigns are live but unable to spend.\n"
            "Top up the ad account to resume delivery.",
            ParagraphStyle("AlertInner", fontName="Helvetica-Bold",
                           fontSize=10, textColor=WHITE, leading=16)
        )
    ]]
    alert_tbl = Table(alert_data, colWidths=[W])
    alert_tbl.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), colors.HexColor("#B91C1C")),
        ("TOPPADDING",   (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 12),
        ("LEFTPADDING",  (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
    ]))
    story.append(alert_tbl)
    story.append(Spacer(1, 16))

    # ── Footer ────────────────────────────────────────────────────────────
    story.append(HRFlowable(width=W, thickness=0.5, color=GREY, spaceAfter=6))
    story.append(Paragraph(
        "Report generated: 2026-05-03  |  Source: Meta Marketing API (live data)  |  Admiral Media  |  sani@theadmiralmedia.com",
        st["Footer"]
    ))

    doc.build(story)
    print(f"PDF saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build()
