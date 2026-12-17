"""Generate:
1. A clean, executive 2-slide PowerPoint deck (border_smuggling_overview_2slides.pptx)
2. A Kahoot!-ready Excel spreadsheet import file (kahoot_ai_ml_basics_quiz.xlsx)
3. A Facilitator Guide (kahoot_exercise_guide.md)
"""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

PROJECT_DIR = Path(__file__).resolve().parent
WORKSHEET_XLSX = PROJECT_DIR / "border_smuggling_worksheet_2027.xlsx"
HEATMAP_PNG = PROJECT_DIR / "heatmap_2027_slide.png"
PPTX_PATH = PROJECT_DIR / "border_smuggling_overview_2slides.pptx"
KAHOOT_XLSX = PROJECT_DIR / "kahoot_ai_ml_basics_quiz.xlsx"
KAHOOT_GUIDE_MD = PROJECT_DIR / "kahoot_exercise_guide.md"


def render_heatmap_png() -> None:
    """Render a crisp 2027 Risk Score Heatmap PNG for Slide 2."""
    df_f = pd.read_excel(WORKSHEET_XLSX, sheet_name="Forecast_2027_Detailed")
    piv = df_f.pivot(index="Checkpost", columns="Month", values="Weighted_Risk_Score")
    piv = piv.reindex(["Raxaul", "Jogbani", "Bhimnagar"])
    piv.columns = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=220)
    sns.heatmap(
        piv,
        annot=True,
        fmt=".0f",
        cmap="YlOrRd",
        linewidths=0.8,
        linecolor="#FFFFFF",
        cbar_kws={"label": "Weighted Risk Score"},
        annot_kws={"size": 9, "weight": "bold"},
        ax=ax,
    )
    ax.set_title("2027 Predicted Monthly Weighted Risk Score by Checkpost", fontsize=11, fontweight="bold", pad=10, color="#1B365D")
    ax.set_xlabel("Month (2027)", fontsize=9.5, fontweight="bold", color="#333333")
    ax.set_ylabel("")
    ax.tick_params(axis="both", labelsize=9)
    plt.tight_layout()
    plt.savefig(HEATMAP_PNG, dpi=220, facecolor="white")
    plt.close(fig)


def add_rounded_card(slide, left, top, width, height, fill_rgb, border_rgb=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.adjustments[0] = 0.04
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_rgb
    if border_rgb:
        shape.line.color.rgb = border_rgb
        shape.line.width = Pt(1.2)
    else:
        shape.line.fill.background()
    return shape


def build_two_slide_ppt() -> None:
    """Build a clean, non-technical 16:9 2-slide executive PPTX:
    Slide 1: Problem Statement
    Slide 2: Proposed Solution
    """
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    NAVY = RGBColor(0x1B, 0x36, 0x5D)
    DARK_SLATE = RGBColor(0x2B, 0x3A, 0x4A)
    TEAL = RGBColor(0x0E, 0x74, 0x90)
    AMBER = RGBColor(0xD9, 0x77, 0x06)
    CRIMSON = RGBColor(0xB9, 0x1C, 0x1C)
    LIGHT_BG = RGBColor(0xF4, 0xF7, 0xFA)
    WHITE = RGBColor(0xFF, 0xFF, 0xFF)
    BORDER = RGBColor(0xD0, 0xD9, 0xE3)
    MUTED = RGBColor(0x52, 0x60, 0x6D)

    # =========================================================================
    # SLIDE 1: PROBLEM STATEMENT (Simple, Executive, Non-Technical)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    bg1 = s1.background.fill
    bg1.solid()
    bg1.fore_color.rgb = LIGHT_BG

    # Top Navy Banner
    banner1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.3))
    banner1.fill.solid()
    banner1.fill.fore_color.rgb = NAVY
    banner1.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.6), Inches(0.18), Inches(12.1), Inches(0.95))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Problem Statement"
    p.font.size = Pt(30)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p2 = tf.add_paragraph()
    p2.text = "Anticipating Cross-Border Smuggling Surges Across the India–Nepal Corridor"
    p2.font.size = Pt(14.5)
    p2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    # 3 Simple, Clear Cards across Slide 1
    cards_s1 = [
        (
            "Challenges & Security Risks",
            CRIMSON,
            [
                "• Porous cross-border movement makes smuggling spikes hard to anticipate manually.",
                "• Four high-risk banned categories:",
                "   - FICN (Fake Indian Currency Notes)",
                "   - Illegal Arms & Ammunition",
                "   - Narcotics / Drugs",
                "   - General Contraband Goods",
                "• Fixed, year-round staffing leaves check posts stretched during sudden surges and under-utilized in quiet months.",
            ],
        ),
        (
            "3 Focus Exit / Entry Check Posts",
            NAVY,
            [
                "• Raxaul (East Champaran):",
                "   Major transit & trade corridor with the highest baseline risk across FICN, Arms & Contraband.",
                "• Jogbani (Araria):",
                "   Busy eastern crossing with elevated Drugs & festive-season smuggling.",
                "• Bhimnagar (Supaul):",
                "   Riverine / Kosi belt crossing where monsoon shifts contraband routes.",
            ],
        ),
        (
            "Key Data Needed to Solve It",
            TEAL,
            [
                "• 3 Years of Past Records (2024–2026):",
                "   Monthly incident counts per check post & item category (108-row demo dataset).",
                "• Event & Seasonal Calendar:",
                "   Elections & By-Elections (FICN & Arms spikes), Holi & Diwali/Chhath (Drugs spikes), and Monsoon shifts.",
                "• Threat Priority Weights:",
                "   Leadership-defined risk priority so Arms & FICN outweigh routine contraband.",
            ],
        ),
    ]

    card_w = Inches(3.85)
    card_h = Inches(4.5)
    gap = Inches(0.32)
    start_x = Inches(0.55)
    start_y = Inches(1.62)

    for idx, (title, accent, bullets) in enumerate(cards_s1):
        cx = start_x + idx * (card_w + gap)
        add_rounded_card(s1, cx, start_y, card_w, card_h, WHITE, BORDER)

        hdr = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, start_y, card_w, Inches(0.55))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = accent
        hdr.line.fill.background()
        htf = hdr.text_frame
        htf.vertical_anchor = MSO_ANCHOR.MIDDLE
        hp = htf.paragraphs[0]
        hp.text = f"  {title}"
        hp.font.size = Pt(15)
        hp.font.bold = True
        hp.font.color.rgb = WHITE

        btb = s1.shapes.add_textbox(cx + Inches(0.18), start_y + Inches(0.68), card_w - Inches(0.36), card_h - Inches(0.8))
        btf = btb.text_frame
        btf.word_wrap = True
        for b_i, line in enumerate(bullets):
            bp = btf.paragraphs[0] if b_i == 0 else btf.add_paragraph()
            bp.text = line
            bp.font.size = Pt(12.5)
            bp.font.color.rgb = DARK_SLATE
            bp.space_after = Pt(6)

    # Bottom Core Question Strip
    strip = add_rounded_card(s1, Inches(0.55), Inches(6.35), Inches(12.22), Inches(0.8), RGBColor(0xE8, 0xF0, 0xFE), NAVY)
    stf = strip.text_frame
    stf.word_wrap = True
    stf.vertical_anchor = MSO_ANCHOR.MIDDLE
    sp = stf.paragraphs[0]
    sp.alignment = PP_ALIGN.CENTER
    sp.text = "Core Operational Goal:  Predict WHICH check post and WHICH months will face high smuggling influx next year — so extra force strength can be deployed BEFORE the surge begins."
    sp.font.size = Pt(13)
    sp.font.bold = True
    sp.font.color.rgb = NAVY

    # =========================================================================
    # SLIDE 2: PROPOSED SOLUTION (Simple, Visual, Non-Technical)
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    bg2 = s2.background.fill
    bg2.solid()
    bg2.fore_color.rgb = LIGHT_BG

    # Top Navy Banner
    banner2 = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.25))
    banner2.fill.solid()
    banner2.fill.fore_color.rgb = NAVY
    banner2.line.fill.background()

    tb2 = s2.shapes.add_textbox(Inches(0.6), Inches(0.18), Inches(12.1), Inches(0.95))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.text = "Proposed Solution: AI-Assisted Deployment Planner (2027)"
    p.font.size = Pt(27)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p2 = tf2.add_paragraph()
    p2.text = "Turning 3 Years of Border Trends Into Clear Monthly Alerts & Force Deployment Guidance"
    p2.font.size = Pt(14)
    p2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    # Left Panel: Visual 2027 Risk Heatmap
    add_rounded_card(s2, Inches(0.5), Inches(1.5), Inches(6.95), Inches(4.85), WHITE, BORDER)
    s2.shapes.add_picture(str(HEATMAP_PNG), Inches(0.62), Inches(1.66), width=Inches(6.7))

    cap = s2.shapes.add_textbox(Inches(0.68), Inches(5.32), Inches(6.6), Inches(0.95))
    ctf = cap.text_frame
    ctf.word_wrap = True
    cp = ctf.paragraphs[0]
    cp.text = "At-a-Glance Risk Map:  Darker Red = Higher Smuggling Threat & Extra Strength Needed."
    cp.font.size = Pt(11.5)
    cp.font.bold = True
    cp.font.color.rgb = DARK_SLATE
    cp2 = ctf.add_paragraph()
    cp2.text = "2027 Peak Hotspots: March (Holi Drugs spike), Apr–May (By-Election FICN & Arms), and November (peak overlap with Diwali/Chhath). All assumptions are editable."
    cp2.font.size = Pt(10.5)
    cp2.font.color.rgb = MUTED
    cp2.space_before = Pt(3)

    # Right Panel: 3 Simple Non-Technical Solution Steps + Sample Output
    right_x = Inches(7.7)
    right_w = Inches(5.12)
    solution_blocks = [
        (
            "1. AI Learns Historical Patterns",
            TEAL,
            "Studies 3 years of past check-post data alongside elections, festivals, and monsoon seasons to forecast next year's monthly smuggling activity.",
        ),
        (
            "2. Leadership Weights Set Priority",
            NAVY,
            "Higher-threat items carry greater weight (Arms > FICN > Drugs > Contraband), automatically flagging each month as Low, Medium, High, or Critical risk.",
        ),
        (
            "3. Plain-English Action Briefings",
            AMBER,
            "Instead of complex tables, commanders receive clear sentences: e.g., \"Raxaul faces +64% influx in FICN & Arms during Apr–May 2027 — deploy 2.0x strength.\"",
        ),
        (
            "4. Ready-to-Use Planning Worksheet",
            CRIMSON,
            "Delivers a simple Excel workbook (4 tabs) + interactive Google Colab planner so officers can adjust weights or event dates anytime.",
        ),
    ]

    wy = Inches(1.5)
    wh = Inches(1.12)
    wgap = Inches(0.12)
    for title, accent, desc in solution_blocks:
        add_rounded_card(s2, right_x, wy, right_w, wh, WHITE, BORDER)
        bar = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, right_x, wy, Inches(0.12), wh)
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent
        bar.line.fill.background()

        wtb = s2.shapes.add_textbox(right_x + Inches(0.22), wy + Inches(0.08), right_w - Inches(0.32), wh - Inches(0.14))
        wtf = wtb.text_frame
        wtf.word_wrap = True
        wp1 = wtf.paragraphs[0]
        wp1.text = title
        wp1.font.size = Pt(12.5)
        wp1.font.bold = True
        wp1.font.color.rgb = accent
        wp2 = wtf.add_paragraph()
        wp2.text = desc
        wp2.font.size = Pt(11)
        wp2.font.color.rgb = DARK_SLATE
        wp2.space_before = Pt(3)

        wy += wh + wgap

    # Bottom Footer Bar with Clickable Colab & GitHub Links
    foot = add_rounded_card(s2, Inches(0.5), Inches(6.55), Inches(12.32), Inches(0.65), NAVY)
    ftf = foot.text_frame
    ftf.vertical_anchor = MSO_ANCHOR.MIDDLE
    fp = ftf.paragraphs[0]
    fp.alignment = PP_ALIGN.CENTER

    r1 = fp.add_run()
    r1.text = "Try the Interactive Planner (Google Colab)"
    r1.font.size = Pt(12.5)
    r1.font.bold = True
    r1.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)
    r1.hyperlink.address = "https://colab.research.google.com/github/veerendranayak/border-smuggling-forecast/blob/main/border_smuggling_forecast_2027.ipynb"

    r2 = fp.add_run()
    r2.text = "    |    "
    r2.font.size = Pt(12.5)
    r2.font.color.rgb = WHITE

    r3 = fp.add_run()
    r3.text = "All Project Files (Excel, CSV & Quiz): github.com/veerendranayak/border-smuggling-forecast"
    r3.font.size = Pt(12.5)
    r3.font.bold = True
    r3.font.color.rgb = WHITE
    r3.hyperlink.address = "https://github.com/veerendranayak/border-smuggling-forecast"

    prs.save(PPTX_PATH)
    print(f"Created 2-slide PowerPoint: {PPTX_PATH}")


def build_kahoot_quiz() -> None:
    """Create a Kahoot!-importable Excel workbook (official template layout)
    and a companion Facilitator Guide markdown file.
    """
    # Strict limits: Question <= 95 chars, Answers <= 60 chars, Time in {5,10,20,30,60,90,120,240}
    questions = [
        (
            "What is the main difference between AI and Machine Learning?",
            "AI is the broad field; ML learns patterns from data",
            "ML is older and broader than Artificial Intelligence",
            "AI only uses Excel; ML only uses robotics",
            "There is no difference; they are identical",
            20,
            1,
            "AI is the umbrella concept of smart machines; ML is a subset where systems learn patterns directly from historical data.",
        ),
        (
            "In our border project, what are FICN, Arms, Drugs, and Month?",
            "Features (inputs & tracked variables)",
            "Hardware components",
            "Hyperlinks",
            "Database passwords",
            20,
            1,
            "Features are the measurable attributes or variables (like event flags, check post, month) used by an ML model.",
        ),
        (
            "Learning from past data that already has known answers is called?",
            "Supervised Learning",
            "Unsupervised Learning",
            "Random Guessing",
            "Manual Coding",
            20,
            1,
            "Supervised learning trains on historical examples where the outcome (e.g., past smuggling counts or risk labels) is known.",
        ),
        (
            "Why do we assign higher weights to Arms (10) than Contraband (4)?",
            "To reflect higher security severity in the risk score",
            "Because Arms is alphabetically first",
            "Because Contraband is never smuggled",
            "To make the Excel file smaller",
            20,
            1,
            "Weights let domain experts encode operational priority so high-threat items carry greater impact in the Risk Score.",
        ),
        (
            "Predicting exact incident counts (e.g., 28 cases) is what ML task?",
            "Regression",
            "Clustering",
            "Image Filtering",
            "Text Translation",
            20,
            1,
            "Regression predicts continuous numerical values (like monthly incident counts), whereas Classification predicts categories.",
        ),
        (
            "Assigning a month to Low, Medium, High, or Critical risk is called?",
            "Classification (Labeling)",
            "Encryption",
            "Data Compression",
            "Web Scraping",
            20,
            1,
            "Grouping records into discrete categories or labels (Low/Medium/High/Critical) is a classification/labeling task.",
        ),
        (
            "Why did our AI predict a Drugs spike in March 2027?",
            "Historical 2024–2026 data showed Drugs surge during Holi",
            "The AI guessed a random month",
            "March has the most letters in its name",
            "Because check posts close in March",
            20,
            1,
            "ML models detect recurring seasonal & event correlations from historical training data and project them onto future calendars.",
        ),
        (
            "What happens if an ML model memorizes past data instead of patterns?",
            "Overfitting (poor accuracy on new future data)",
            "Super-intelligence",
            "Faster internet speed",
            "Automatic data cleaning",
            30,
            1,
            "Overfitting occurs when a model memorizes noise in training data and fails to generalize to unseen future months.",
        ),
        (
            "Why do we use Cross-Validation before trusting a 2027 forecast?",
            "To test model accuracy on unseen slices of past data",
            "To delete 50% of the Excel rows",
            "To change the font color of charts",
            "To skip training the model",
            30,
            1,
            "Cross-validation holds out parts of historical data to measure realistic prediction error (MAE / R²) before forecasting.",
        ),
        (
            "What is the best role for AI in border force deployment?",
            "Decision-support tool assisting human commanders",
            "Replacing all human officers completely",
            "Working without any historical data",
            "Making secret unexplainable guesses",
            20,
            1,
            "Effective AI augments human judgment with data-backed forecasts and explainable drivers, leaving final command to officers.",
        ),
    ]

    # Verify character limits strictly
    for i, (q, a1, a2, a3, a4, t, corr, _) in enumerate(questions, 1):
        assert len(q) <= 95, f"Q{i} too long ({len(q)} chars): {q}"
        for ans in (a1, a2, a3, a4):
            assert len(ans) <= 60, f"Q{i} answer too long ({len(ans)} chars): {ans}"
        assert t in (5, 10, 20, 30, 60, 90, 120, 240)

    # Build official Kahoot Spreadsheet Template structure (Headers on Row 8, Questions from Row 9)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"

    ws["B2"] = "Kahoot! Quiz Template — AI & Machine Learning Basics (Border Analytics Edition)"
    ws["B2"].font = Font(bold=True, size=13, color="46178F")
    ws["B4"] = "Upload this .xlsx file directly in Kahoot! Creator: Create -> Blank Canvas -> Add Question -> Import Spreadsheet."
    ws["B5"] = "All questions (<=95 chars) and answers (<=60 chars) are pre-validated for instant Kahoot! import."

    headers = [
        "",
        "Question - max 120 characters",
        "Answer 1 - max 75 characters",
        "Answer 2 - max 75 characters",
        "Answer 3 - max 75 characters",
        "Answer 4 - max 75 characters",
        "Time limit (sec) – 5, 10, 20, 30, 60, 90, 120, or 240 secs",
        "Correct answer(s) - choose at least one",
    ]
    header_fill = PatternFill(start_color="46178F", end_color="46178F", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=10)

    for col_idx, text in enumerate(headers, 1):
        cell = ws.cell(row=8, column=col_idx, value=text)
        if col_idx >= 2:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Shuffle answer positions cleanly so correct answers aren't always "1"!
    # Deterministic rotations per question:
    rotations = [0, 1, 2, 3, 1, 0, 2, 3, 1, 2]
    guide_lines = [
        "# Interactive Participant Exercise: Basics of AI & Machine Learning (Kahoot!)",
        "",
        "## How to Launch Live on Kahoot! (Takes ~2 Minutes)",
        "1. Go to **https://create.kahoot.it** and sign in (free account works).",
        "2. Click **Create → Kahoot → Blank canvas**.",
        "3. Click **Add question → Import spreadsheet** and upload **`kahoot_ai_ml_basics_quiz.xlsx`**.",
        "4. Click **Save → Host live**, and share the **Game PIN** with participants to join at **https://kahoot.it** from their phones or laptops.",
        "",
        "---",
        "",
        "## Quiz Questions, Correct Answers & Facilitator Talking Points",
        "",
    ]

    for idx, (q, a1, a2, a3, a4, t, _, expl) in enumerate(questions, 1):
        ans_list = [a1, a2, a3, a4]
        rot = rotations[idx - 1]
        # Place the correct answer (originally at index 0) at index `rot`
        rotated = ans_list[1:]
        rotated.insert(rot, ans_list[0])
        correct_num = rot + 1

        row_num = 8 + idx
        ws.cell(row=row_num, column=1, value=idx)
        ws.cell(row=row_num, column=2, value=q)
        ws.cell(row=row_num, column=3, value=rotated[0])
        ws.cell(row=row_num, column=4, value=rotated[1])
        ws.cell(row=row_num, column=5, value=rotated[2])
        ws.cell(row=row_num, column=6, value=rotated[3])
        ws.cell(row=row_num, column=7, value=t)
        ws.cell(row=row_num, column=8, value=correct_num)

        for c in range(2, 9):
            ws.cell(row=row_num, column=c).alignment = Alignment(vertical="center", wrap_text=True)

        guide_lines.append(f"### Q{idx}. {q} *({t}s)*")
        for opt_i, opt_text in enumerate(rotated, 1):
            marker = " ✅" if opt_i == correct_num else ""
            guide_lines.append(f"- **{opt_i}.** {opt_text}{marker}")
        guide_lines.append(f"- **Takeaway:** {expl}")
        guide_lines.append("")

    col_widths = {1: 5, 2: 52, 3: 32, 4: 32, 5: 32, 6: 32, 7: 18, 8: 16}
    for col_idx, width in col_widths.items():
        ws.column_dimensions[openpyxl.utils.get_column_letter(col_idx)].width = width
    ws.row_dimensions[8].height = 36

    wb.save(KAHOOT_XLSX)
    KAHOOT_GUIDE_MD.write_text("\n".join(guide_lines), encoding="utf-8")
    print(f"Created Kahoot Excel import file: {KAHOOT_XLSX}")
    print(f"Created Kahoot Facilitator Guide: {KAHOOT_GUIDE_MD}")


if __name__ == "__main__":
    render_heatmap_png()
    build_two_slide_ppt()
    build_kahoot_quiz()
