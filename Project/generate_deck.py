import os
import sys
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

# Black and White / Clean Grey Professional Palette
BG_COLOR = colors.HexColor("#FFFFFF")       # Pure White
PANEL_COLOR = colors.HexColor("#F8FAFC")    # Very Light Grey/Slate-50
TEXT_COLOR = colors.HexColor("#0F172A")     # Charcoal-900 (Main text)
MUTED_TEXT = colors.HexColor("#475569")     # Slate-600 (Secondary text)
BORDER_COLOR = colors.HexColor("#E2E8F0")   # Light Slate-200 (Borders)
ACCENT_BLACK = colors.HexColor("#000000")   # Pure Black (Highlights/Title)

class SlideCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.pages = []

    def showPage(self):
        self.pages.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        page_count = len(self.pages)
        for page in self.pages:
            self.__dict__.update(page)
            self.draw_slide_decorations(page_count)
            super().showPage()
        super().save()

    def draw_slide_decorations(self, page_count):
        # Draw pure white background
        self.setFillColor(BG_COLOR)
        self.rect(0, 0, 792, 612, fill=1, stroke=0)
        
        # Subtle horizontal divider line at the bottom
        self.setStrokeColor(BORDER_COLOR)
        self.setLineWidth(1)
        self.line(36, 40, 756, 40)
        
        # Extremely clean, minimal slide number (no watermark text)
        self.setFont("Helvetica", 9)
        self.setFillColor(MUTED_TEXT)
        self.drawRightString(756, 20, f"Page {self._pageNumber} of {page_count}")

def build_pdf(filename="explain_approach.pdf"):
    # Target size: letter landscape (792 x 612 pts)
    doc = SimpleDocTemplate(
        filename,
        pagesize=landscape(letter),
        leftMargin=36,
        rightMargin=36,
        topMargin=45,
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    # Custom Typography Styles
    title_style = ParagraphStyle(
        'SlideTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=34,
        leading=40,
        textColor=ACCENT_BLACK,
        alignment=1, # Center
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'SlideSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=18,
        leading=24,
        textColor=MUTED_TEXT,
        alignment=1, # Center
        spaceAfter=40
    )
    
    header_style = ParagraphStyle(
        'SlideHeader',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=ACCENT_BLACK,
        spaceAfter=15
    )
    
    body_style = ParagraphStyle(
        'SlideBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=17,
        textColor=TEXT_COLOR,
        spaceAfter=10
    )
    
    code_style = ParagraphStyle(
        'SlideCode',
        parent=styles['Code'],
        fontName='Courier-Bold',
        fontSize=11,
        leading=14,
        textColor=ACCENT_BLACK,
        backColor=colors.HexColor("#F1F5F9"),
        borderColor=BORDER_COLOR,
        borderWidth=1,
        borderPadding=10,
        spaceAfter=10
    )

    bold_body_style = ParagraphStyle(
        'SlideBoldBody',
        parent=body_style,
        fontName='Helvetica-Bold'
    )
    
    story = []
    
    # ==================== SLIDE 1: TITLE SLIDE ====================
    story.append(Spacer(1, 120))
    story.append(Paragraph("BUILDING A BETTER RECRUITER", title_style))
    story.append(Paragraph("A Multi-Stage Candidate Discovery & Heuristic Ranking System", subtitle_style))
    story.append(Spacer(1, 40))
    
    # Clean Metadata Block
    metadata_data = [
        [
            Paragraph("<b>Participant:</b> Nivas P", body_style),
            Paragraph("<b>Team:</b> Antigravity-Ranker", body_style),
            Paragraph("<b>Target Role:</b> Senior AI Engineer", body_style)
        ]
    ]
    t_meta = Table(metadata_data, colWidths=[240, 240, 240])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), PANEL_COLOR),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 12),
        ('TOPPADDING', (0,0), (-1,-1), 12),
        ('BOX', (0,0), (-1,-1), 1, BORDER_COLOR),
    ]))
    story.append(t_meta)
    story.append(PageBreak())
    
    # ==================== SLIDE 2: THE PROBLEM & TRAPS ====================
    story.append(Paragraph("The Problem & Trap Analysis", header_style))
    story.append(Paragraph("Recruiters face thousands of resumes with synthetic anomalies, keyword-stuffing strategies, and unavailable candidates. Simple keyword matches or vector databases index on empty keywords. Our ranker addresses 4 primary traps built into the dataset:", body_style))
    story.append(Spacer(1, 15))
    
    trap_data = [
        [
            Paragraph("<b>1. Honeypots (Subtly Impossible Profiles)</b>", bold_body_style),
            Paragraph("Candidates claiming 8 years of experience at a company founded 3 years ago, or holding multiple 'expert' skills with 0 months used. We run strict cross-field calendar calculations to filter these to score = 0.", body_style)
        ],
        [
            Paragraph("<b>2. Keyword Stuffers</b>", bold_body_style),
            Paragraph("Profiles like 'Marketing Managers' claiming advanced expertise in RAG, Pinecone, or PyTorch to trick semantic search. We filter out candidates with irrelevant current titles from ranking.", body_style)
        ],
        [
            Paragraph("<b>3. Services-Only Backgrounds</b>", bold_body_style),
            Paragraph("Candidates who have worked solely at IT consulting and outsourcing firms (TCS, Infosys, Wipro, etc.). The job description explicitly disqualifies these; we verify at least one product-company job exists.", body_style)
        ],
        [
            Paragraph("<b>4. Availability and Ghosting</b>", bold_body_style),
            Paragraph("Inactive profiles with low recruiter response rates or 120-day notice periods. We apply these platform engagement metrics as a multiplicative modifier on top of technical fit scores.", body_style)
        ]
    ]
    t_trap = Table(trap_data, colWidths=[220, 500])
    t_trap.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), PANEL_COLOR),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('BOX', (0,0), (-1,-1), 1, BORDER_COLOR),
    ]))
    story.append(t_trap)
    story.append(PageBreak())
    
    # ==================== SLIDE 3: SYSTEM ARCHITECTURE ====================
    story.append(Paragraph("System Architecture & Ranking Pipeline", header_style))
    story.append(Paragraph("Our system implements a three-stage sequential filtering and scoring pipeline to rank candidates. This architecture runs completely offline, CPU-only, and utilizes deterministic rules that capture recruiter intent.", body_style))
    story.append(Spacer(1, 15))
    
    arch_data = [
        [
            Paragraph("<b>STAGE 1: HARD FILTERS</b>", bold_body_style),
            Paragraph("<b>STAGE 2: TECHNICAL FIT SCORING</b>", bold_body_style),
            Paragraph("<b>STAGE 3: BEHAVIORAL MODULATION</b>", bold_body_style)
        ],
        [
            Paragraph("• Honeypots / date-span mismatches filtered out<br/>• Expert skill anomalies filtered<br/>• Services-only candidates filtered<br/>• Disqualified non-tech titles filtered", body_style),
            Paragraph("• <b>Title Match (40%):</b> Current AI engineer or technical title gets up to 1.0<br/>• <b>Experience Fit (20%):</b> Grades YoE (target: 5-9 years)<br/>• <b>Skills (40%):</b> Scores core tools (RAG, vector DBs, Python, eval) & bonuses", body_style),
            Paragraph("Applied on technical score:<br/>• Recruiter response rate (weighted)<br/>• Notice period <=30 days (highest weight)<br/>• Noida/Pune location (preferred location)<br/>• Open to work status (positive modifier)<br/>• Active in last month (recency modifier)", body_style)
        ]
    ]
    t_arch = Table(arch_data, colWidths=[230, 240, 250])
    t_arch.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PANEL_COLOR),
        ('BACKGROUND', (0,1), (-1,1), PANEL_COLOR),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('BOX', (0,0), (-1,-1), 1, BORDER_COLOR),
    ]))
    story.append(t_arch)
    story.append(Spacer(1, 20))
    story.append(Paragraph("<b>Key System Choice:</b> We chose a rule-based deterministic scoring model rather than expensive vector embeddings or local LLMs. This guarantees zero hallucination, runs instantly, requires zero GPU, and handles specific edge cases (such as notice periods and locations) perfectly.", body_style))
    story.append(PageBreak())
    
    # ==================== SLIDE 4: SCORING FORMULATION ====================
    story.append(Paragraph("Detailed Scoring & Heuristic Formulation", header_style))
    story.append(Paragraph("Our mathematical framework for candidate ranking combines structural profile metrics with platform signals:", body_style))
    story.append(Spacer(1, 10))
    
    formula_text = (
        "<b>Score Formula:</b><br/>"
        "Score = [ 0.70 * TechnicalScore ] + [ 0.30 * BehavioralScore ]<br/><br/>"
        "• <b>TechnicalScore</b> = 0.40 * TitleFit + 0.20 * YoEFit + 0.40 * SkillFit<br/>"
        "  - <i>TitleFit:</i> Current Senior/Lead AI Title = 1.0; General AI Title = 0.9; Backend/Data SWE = 0.5; Non-Tech = 0.0.<br/>"
        "  - <i>YoEFit:</i> 5-9 Years = 1.0; 4-5 or 9-12 Years = 0.8; 3-4 or 12-15 Years = 0.4; others = 0.0.<br/>"
        "  - <i>SkillFit:</i> Embeddings + Vector DB + Python + Eval = 1.0 (Core); LoRA/Fine-tuning/NLP = +0.20 (Bonus).<br/>"
        "• <b>BehavioralScore</b> = 0.30 * ResponseVal + 0.30 * NoticeVal + 0.20 * LocationVal + 0.10 * ActivityVal + 0.10 * OtwVal<br/>"
        "  - <i>NoticeVal:</i> <=30 days = 1.0; 31-60 days = 0.8; 61-90 days = 0.5; >90 days = 0.2.<br/>"
        "  - <i>LocationVal:</i> Pune/Noida = 1.0; Bangalore/Hyd/Delhi = 0.9; other India (relocatable) = 0.8; non-India = 0.1."
    )
    story.append(Paragraph(formula_text, ParagraphStyle('Formula', parent=body_style, backColor=PANEL_COLOR, borderPadding=12, borderWidth=1, borderColor=BORDER_COLOR)))
    
    story.append(Spacer(1, 15))
    story.append(Paragraph("<b>Dynamic Reasoning Generator:</b> A key review check is candidate-specific reasoning. Our ranker dynamically generates 2-3 sentence summaries referencing exact Candidate Title, YoE, specific matching skills, recruiter response rates, notice periods, and locations to provide rich, honest, and non-templated feedback.", body_style))
    story.append(PageBreak())
    
    # ==================== SLIDE 5: PERFORMANCE & RESULTS ====================
    story.append(Paragraph("Performance, Results & Verification", header_style))
    story.append(Paragraph("Our ranker is engineered for high performance, ease of use, and quick replication. Below are the execution characteristics and top candidate findings:", body_style))
    story.append(Spacer(1, 10))
    
    perf_data = [
        [
            Paragraph("<b>Metric</b>", bold_body_style),
            Paragraph("<b>Measurement</b>", bold_body_style),
            Paragraph("<b>Compliance Status</b>", bold_body_style)
        ],
        [
            Paragraph("Dataset Size", body_style),
            Paragraph("100,000 candidates (~487 MB uncompressed)", body_style),
            Paragraph("✅ In Scope", body_style)
        ],
        [
            Paragraph("Ranking Runtime", body_style),
            Paragraph("~7.5 seconds (single-threaded CPU)", body_style),
            Paragraph("✅ PASS (Limit: 5 minutes)", body_style)
        ],
        [
            Paragraph("Memory Usage", body_style),
            Paragraph("~170 MB RAM", body_style),
            Paragraph("✅ PASS (Limit: 16 GB)", body_style)
        ],
        [
            Paragraph("GPU / Network dependency", body_style),
            Paragraph("None (100% offline, local heuristics)", body_style),
            Paragraph("✅ PASS (Limit: CPU only, offline)", body_style)
        ],
        [
            Paragraph("Top Ranked Candidate", body_style),
            Paragraph("CAND_0002025 (Apple, Aganitha) — Senior AI Engineer", body_style),
            Paragraph("✅ Evaluated (Pune/Noida relocation fit)", body_style)
        ]
    ]
    t_perf = Table(perf_data, colWidths=[200, 320, 200])
    t_perf.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PANEL_COLOR),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('BOX', (0,0), (-1,-1), 1, BORDER_COLOR),
    ]))
    story.append(t_perf)
    
    story.append(Spacer(1, 15))
    story.append(Paragraph("<b>Reproduction Command:</b>", bold_body_style))
    story.append(Paragraph("python rank.py --candidates ./candidates.jsonl --out ./submission.csv", code_style))
    
    doc.build(story, canvasmaker=SlideCanvas)
    print("PDF Deck generated successfully.")

if __name__ == "__main__":
    build_pdf()
