import docx
from docx.shared import Pt, Cm, Mm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.style import WD_STYLE_TYPE
import os

def create_report():
    doc = docx.Document()
    
    sections = doc.sections
    for section in sections:
        section.page_width = Mm(210)
        section.page_height = Mm(297)
        section.top_margin = Mm(30)
        section.bottom_margin = Mm(25)
        section.left_margin = Mm(35)
        section.right_margin = Mm(20)

    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(12)
    font.color.rgb = RGBColor(0, 0, 0)
    
    bold_style = doc.styles.add_style('Normal Bold', WD_STYLE_TYPE.PARAGRAPH)
    bold_style.base_style = doc.styles['Normal']
    bold_style.font.bold = True
    
    def add_chapter_heading(text, chapter_num=None):
        doc.add_page_break()
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Mm(20)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if chapter_num:
            run = p.add_run(f'CHAPTER {chapter_num}\n\n')
            run.font.bold = True
            run.font.size = Pt(14)
        
        run = p.add_run(text.upper())
        run.font.bold = True
        run.font.size = Pt(14)
        
        p2 = doc.add_paragraph()
        p2.paragraph_format.space_after = Pt(48)

    def add_section_heading(text, num):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(12)
        run = p.add_run(f'{num} {text.upper()}')
        run.font.bold = True
        run.font.size = Pt(12)

    def add_body_text(text, spacing=1.5):
        p = doc.add_paragraph(text)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE if spacing == 1.5 else WD_LINE_SPACING.DOUBLE
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.first_line_indent = Mm(20)

    # 1. Title Page
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('TITLE OF PROJECT REPORT\n')
    run.font.bold = True
    run.font.size = Pt(16)
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    run = p.add_run('MEDEXPLAIN AI: INTELLIGENT MEDICAL REPORT ANALYSIS AND PATIENT-FRIENDLY EXPLANATION SYSTEM\n')
    run.font.bold = True
    run.font.size = Pt(14)
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('\nSubmitted by\n')
    run.font.size = Pt(12)
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('LOGESHWAR K S (23CDR079)\nMANIKANDAN R (23CDR087)\nMOHANKUMAR V (23CDR099)\nNAVEENKUMAR T M (23CDR107)\n')
    run.font.size = Pt(14)
    run.font.bold = True
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    run = p.add_run('\nin partial fulfilment of the requirements\nfor the award of the degree of\n')
    run.font.size = Pt(12)
    run.font.italic = True
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('BACHELOR OF ENGINEERING\nIN\nCOMPUTER SCIENCE AND ENGINEERING\n')
    run.font.size = Pt(16)
    run.font.bold = True
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('\nDEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING\n')
    run.font.size = Pt(16)
    run.font.bold = True
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('KONGU ENGINEERING COLLEGE\n')
    run.font.size = Pt(16)
    run.font.bold = True
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('(Autonomous)\n')
    run.font.size = Pt(12)
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('PERUNDURAI ERODE – 638 060\n')
    run.font.size = Pt(14)
    run.font.bold = True
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('OCTOBER 2026\n')
    run.font.size = Pt(16)
    run.font.bold = True

    # 2. Bonafide Certificate
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING\nKONGU ENGINEERING COLLEGE\n')
    run.font.size = Pt(14)
    run.font.bold = True
    run = p.add_run('(Autonomous)\n')
    run.font.size = Pt(12)
    run.font.bold = True
    run = p.add_run('PERUNDURAI ERODE – 638060\nOCTOBER 2026\n\n')
    run.font.size = Pt(12)
    run.font.bold = True
    run = p.add_run('BONAFIDE CERTIFICATE\n\n')
    run.font.size = Pt(14)
    run.font.bold = True
    
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run('This is to certify that the project report entitled MEDEXPLAIN AI: INTELLIGENT MEDICAL REPORT ANALYSIS AND PATIENT-FRIENDLY EXPLANATION SYSTEM is the bonafide record of project work done by LOGESHWAR K S (Register no: 23CDR079), MANIKANDAN R (Register no: 23CDR087), MOHANKUMAR V (Register no: 23CDR099), NAVEENKUMAR T M (Register no: 23CDR107) in partial fulfilment of the requirements for the award of the Degree of Bachelor of Engineering in Computer Science and Engineering of Anna university Chennai during the year 2025 - 2026.')
    run.font.size = Pt(12)
    
    p = doc.add_paragraph('\n\n\n')
    table = doc.add_table(rows=1, cols=2)
    table.columns[0].width = Inches(3.0)
    table.columns[1].width = Inches(3.0)
    table.rows[0].cells[0].paragraphs[0].add_run('SUPERVISOR\n\nDate:').bold = True
    table.rows[0].cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
    table.rows[0].cells[1].paragraphs[0].add_run('HEAD OF THE DEPARTMENT\n(Signature with seal)').bold = True
    
    doc.add_paragraph('\n\nSubmitted for the end semester viva voce examination held on ___________')
    
    p = doc.add_paragraph('\n\n\n')
    table2 = doc.add_table(rows=1, cols=2)
    table2.columns[0].width = Inches(3.0)
    table2.columns[1].width = Inches(3.0)
    table2.rows[0].cells[0].paragraphs[0].add_run('INTERNAL EXAMINER').bold = True
    table2.rows[0].cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
    table2.rows[0].cells[1].paragraphs[0].add_run('EXTERNAL EXAMINER').bold = True

    # 3. Declaration
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING\nKONGU ENGINEERING COLLEGE\n')
    run.font.size = Pt(14)
    run.font.bold = True
    run = p.add_run('(Autonomous)\n')
    run.font.size = Pt(12)
    run.font.bold = True
    run = p.add_run('PERUNDURAI ERODE – 638060\nOCTOBER 2026\n\n')
    run.font.size = Pt(12)
    run.font.bold = True
    run = p.add_run('DECLARATION\n\n')
    run.font.size = Pt(14)
    run.font.bold = True
    
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.add_run('We affirm that the Project Report titled MEDEXPLAIN AI: INTELLIGENT MEDICAL REPORT ANALYSIS AND PATIENT-FRIENDLY EXPLANATION SYSTEM being submitted in partial fulfilment of the requirements for the award of Bachelor of Engineering is the original work carried out by us. It has not formed the part of any other project report or dissertation on the basis of which a degree or award was conferred on an earlier occasion on this or any other candidate.')
    
    doc.add_paragraph('\n\n')
    table3 = doc.add_table(rows=1, cols=2)
    table3.rows[0].cells[0].paragraphs[0].add_run('Date:')
    c2 = table3.rows[0].cells[1].paragraphs[0]
    c2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    c2.add_run('(Signature of the candidates)\nLOGESHWAR K S (23CDR079)\nMANIKANDAN R (23CDR087)\nMOHANKUMAR V (23CDR099)\nNAVEENKUMAR T M (23CDR107)').bold = True
    
    doc.add_paragraph('\n\nI certify that the declaration made by the above candidates is true to the best of my knowledge.\n\n\n')
    table4 = doc.add_table(rows=1, cols=2)
    table4.rows[0].cells[0].paragraphs[0].add_run('Date:')
    table4.rows[0].cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
    table4.rows[0].cells[1].paragraphs[0].add_run('Name and Signature of the Supervisor with seal')

    # 4. Abstract
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run('ABSTRACT').bold = True
    
    add_body_text("Patient access to medical data has expanded exponentially, yet clinical comprehension remains severely obstructed by specialized terminology, dense laboratory metrics, and obscure abbreviations. This information asymmetry generates significant anxiety and limits patient agency in personal health management. MedExplain AI resolves this communication breakdown by providing an automated pipeline designed to ingest digital PDFs, scanned documents, and images. The system extracts textual artifacts via native parsing and optical character recognition using EasyOCR. It then translates these clinical documents into structured, plain-language explanations powered by Large Language Models including Google Gemini 2.5 Flash and multi-tier Groq fallbacks.", 2.0)
    add_body_text("Clinical safety dictates the architecture of the system. The platform incorporates deterministic lab range validation, triggering immediate localized alerts when values cross critical medical thresholds. A multi-layer anti-hallucination grounding agent actively prunes unsupported diagnoses and invented numbers before presenting information to the user. Multilingual generation capabilities extend this accessibility across 10 Indian regional languages. Empirical results confirm the efficacy of the pipeline. MedExplain AI successfully reduces the required reading education level by 8.12 school grades and improves reading ease by 48.49 points, converting exclusionary medical jargon into actionable, safe health intelligence.", 2.0)

    # 5. Acknowledgement
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run('ACKNOWLEDGEMENT').bold = True
    
    add_body_text("We express our sincere gratitude to our Correspondent and the philanthropic trust members of Kongu Vellalar Institute of Technology Trust for their sustained encouragement of academic initiatives.", 2.0)
    add_body_text("We thank our Principal and the Head of the Department of Computer Science and Engineering for supplying the infrastructure required to execute this project effectively.", 2.0)
    add_body_text("Our project guide provided essential mentorship and precise technical feedback throughout the development of MedExplain AI. Their expertise directly influenced the structural integrity of the final system.", 2.0)
    add_body_text("Finally, we acknowledge the support of our families and peers who contributed to our progress during this final year project.", 2.0)

    # 6. Table of Contents
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run('TABLE OF CONTENTS').bold = True
    add_body_text("CHAPTER NO.\t\tTITLE\t\t\tPAGE NO.", 1.5)
    add_body_text("\t\t\tABSTRACT\t\t\tiv", 1.5)
    add_body_text("\t\t\tLIST OF TABLES\t\t\tvii", 1.5)
    add_body_text("\t\t\tLIST OF FIGURES\t\t\tviii", 1.5)
    add_body_text("\t\t\tLIST OF ABBREVIATIONS\t\tix", 1.5)
    add_body_text("1.\t\t\tINTRODUCTION\t\t\t1", 1.5)
    add_body_text("\t\t1.1\tIntroduction\t\t\t1", 1.5)
    add_body_text("\t\t1.2\tObjectives\t\t\t2", 1.5)
    add_body_text("\t\t1.3\tScope of the Project\t\t2", 1.5)
    add_body_text("\t\t1.4\tOrganisation of the Report\t3", 1.5)
    add_body_text("2.\t\t\tLITERATURE REVIEW\t\t4", 1.5)
    add_body_text("3.\t\t\tPROBLEM DEFINITION\t\t6", 1.5)
    add_body_text("\t\t3.1\tExisting System\t\t\t6", 1.5)
    add_body_text("\t\t3.2\tProblem Statement\t\t7", 1.5)
    add_body_text("\t\t3.3\tProposed Solution\t\t7", 1.5)
    add_body_text("4.\t\t\tSYSTEM REQUIREMENTS\t\t9", 1.5)
    add_body_text("\t\t4.1\tHardware Requirements\t\t9", 1.5)
    add_body_text("\t\t4.2\tSoftware Requirements\t\t9", 1.5)
    add_body_text("\t\t4.3\tSoftware Description\t\t10", 1.5)
    add_body_text("5.\t\t\tSYSTEM DESIGN AND IMPLEMENTATION\t13", 1.5)
    add_body_text("6.\t\t\tRESULTS AND DISCUSSION\t\t18", 1.5)
    add_body_text("7.\t\t\tCONCLUSION AND FUTURE WORK\t22", 1.5)
    add_body_text("\t\t\tAPPENDICES\t\t\t24", 1.5)
    add_body_text("\t\t\tREFERENCES\t\t\t27", 1.5)
    add_body_text("\t\t\tMAPPING TO SDG\t\t\t29", 1.5)

    # Chapter 1
    add_chapter_heading('Introduction', '1')
    add_section_heading('Introduction', '1.1')
    add_body_text("Patient access to medical data has expanded, yet clinical comprehension remains obstructed by specialized terminology, abbreviations, and dense laboratory metrics. This information asymmetry generates anxiety and severely limits patient agency in health management. MedExplain AI addresses this breakdown in communication. The system provides an automated pipeline designed to ingest digital PDFs, scanned documents, and images. It extracts textual data via native parsing and optical character recognition using EasyOCR. The pipeline then translates these clinical artifacts into structured, plain-language explanations powered by foundation models.")
    
    add_section_heading('Objectives', '1.2')
    add_body_text("The system targets five specific engineering objectives. It establishes an automated extraction pipeline utilizing PyMuPDF and EasyOCR. It deploys Google Gemini 2.5 Flash and Groq-hosted language models to reformat medical jargon into accessible language. The architecture integrates a rule-based validation layer to detect critical laboratory thresholds and issue localized emergency alerts. An anti-hallucination grounding protocol prunes unsupported diagnoses and numerical inaccuracies. Finally, a responsive frontend dashboard delivers these localized summaries across 10 Indian regional languages.")

    add_section_heading('Scope of the Project', '1.3')
    add_body_text("MedExplain AI processes static clinical documents including blood test results, MRI reports, CT scans, and discharge summaries. The implementation relies exclusively on zero-shot and few-shot inference against pre-trained foundation models, avoiding custom model fine-tuning. The system operates statelessly. It secures temporary files in local storage and executes immediate deletion protocols upon task completion. Live camera video analysis and persistent user authentication modules fall outside the current project scope.")
    
    add_section_heading('Organisation of the Report', '1.4')
    add_body_text("Chapter 1 introduces the project background and core objectives. Chapter 2 analyzes existing approaches and literature. Chapter 3 defines the structural flaws in current healthcare documentation and outlines the proposed MedExplain AI solution. Chapter 4 specifies the necessary hardware and software environments. Chapter 5 examines the system design, architecture, and deployment logistics. Chapter 6 breaks down empirical results, measuring processing latency and readability improvements. Chapter 7 concludes the analysis and recommends future system enhancements.")

    # Chapter 2
    add_chapter_heading('Literature Review', '2')
    add_body_text("Current clinical communication standards fail to accommodate patients without medical training. The foundation of this project traces back to recent evaluations of Large Language Models parsing discharge summaries. Initial studies demonstrated that foundation models could interpret complex medical terminology, but researchers frequently encountered severe reliability issues. Systems lacking robust hallucination prevention mechanisms proved unsafe for unsupervised patient use.")
    add_body_text("Optical character recognition in medical documents introduces another layer of complexity. Existing software struggles to process scanned PDFs containing noisy artifacts or non-standard formatting. Furthermore, current commercial solutions rarely support Indic scripts, effectively isolating large populations from automated health intelligence. MedExplain AI bridges these gaps. The system enforces strict multi-tier inference fallback protocols, deterministic lab range verifiers, and multi-layer grounding algorithms to guarantee output accuracy while significantly reducing text complexity.")

    # Chapter 3
    add_chapter_heading('Problem Definition', '3')
    add_section_heading('Existing System', '3.1')
    add_body_text("Current healthcare delivery models provide patients with clinical documentation optimized for physician-to-physician communication. These reports feature specialized terminology and raw numerical data without contextual interpretation. Existing mitigation strategies require patients to manually search medical dictionaries or rely on consumer AI chatbots. These workarounds carry severe clinical risks. Standard chatbots frequently hallucinate diagnoses or misinterpret critical numeric thresholds, exposing patients to dangerous misinformation.")
    
    add_section_heading('Problem Statement', '3.2')
    add_body_text("The challenge lies in designing an automated software system capable of processing raw medical reports while guaranteeing absolute clinical accuracy. The platform must extract text effectively despite image noise and generate plain-language explanations without introducing hallucinations or unsupported medical claims.")

    add_section_heading('Proposed Solution', '3.3')
    add_body_text("MedExplain AI delivers a multi-modal extraction engine that applies PyMuPDF for digital text and EasyOCR for scanned imagery. A Prompt Enrichment and Safety layer pre-processes the input, strictly limits context size, and performs regex-based clinical entity extraction. A multi-tier inference orchestrator queries Gemini 2.5 Flash as the primary engine. It automatically redirects to Groq-hosted Qwen 3.6-27B or GPT-OSS-120B upon primary failure. The rigorous post-processing safety agent then cross-references the output against the original text using fuzzy matching, enforces rule-based lab range checks, and clamps status fields to block speculative phrasing.")

    # Chapter 4
    add_chapter_heading('System Requirements', '4')
    add_section_heading('Hardware Requirements', '4.1')
    add_body_text("The infrastructure requires a standard computing environment optimized for asynchronous web server operations. OCR extraction demands a multi-core CPU. The system handles execution efficiently without requiring a dedicated GPU, executing EasyOCR strictly on CPU threads. A minimum of 8GB RAM is necessary to manage concurrent file processing and LLM API streaming reliably.")

    add_section_heading('Software Requirements', '4.2')
    add_body_text("The runtime environment relies on Python 3.10+ for the backend architecture and Node.js 18+ for the client-side interface. The backend stack integrates FastAPI, Uvicorn, Google GenAI SDK, Groq SDK, PyMuPDF, EasyOCR, and Pydantic. The frontend interface depends on React 19, Vite 8, TailwindCSS, and Axios for state management and layout rendering.")

    add_section_heading('Software Description', '4.3')
    add_body_text("The backend operates as a RESTful API built on FastAPI, enabling high-performance asynchronous request handling. The frontend functions as a Single Page Application compiled via Vite. Tailwind CSS provides the responsive visual architecture. The system executes external inference via HTTP requests to LLM providers using secure API keys.")

    # Chapter 5
    add_chapter_heading('System Design and Implementation', '5')
    add_section_heading('Architecture Overview', '5.1')
    add_body_text("The MedExplain AI architecture deploys multiple specialized agents. A client uploads a document via the upload endpoint, triggering the FileService to isolate the file temporarily. The analysis endpoint then invokes the ResponseAgent to coordinate the pipeline. The ParserAgent targets digital PDFs via PyMuPDF. If the system detects a scanned document with minimal characters, the OCRAgent activates EasyOCR with 2x scale rendering.")
    add_body_text("The SimplificationAgent immediately strips non-printable characters and enforces a strict 12,000-character limit to respect LLM context windows. The MedicalEntityAgent maps the prompt, and the GeminiService generates structured JSON output with a temperature of 0.1 to maximize determinism. The RangeValidator cross-references laboratory data, flagging critical thresholds and generating localized alerts. Finally, the SafetyAgent executes aggressive anti-hallucination checks, systematically pruning ungrounded tests and clamping unrecognised status variables.")

    add_section_heading('Frontend Implementation', '5.2')
    add_body_text("The React interface separates concerns across distinct functional views. The Landing Page defines system capabilities. The Upload Page manages secure file staging and language selection across 10 Indian dialects. The Results Page renders a comprehensive analytical dashboard. This dashboard surfaces Emergency Signs, a Patient Summary, a formalized Test Results Table, prescribed medications, and structural questions intended for physician consultation.")
    
    if os.path.exists(r"D:\edu\finalyr\naveen\figures\Fig4_Processing_Latency.png"):
        doc.add_picture(r"D:\edu\finalyr\naveen\figures\Fig4_Processing_Latency.png", width=Inches(6.0))
        p = doc.add_paragraph('Figure 5.1 System Processing Latency Analysis')
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Chapter 6
    add_chapter_heading('Results and Discussion', '6')
    add_section_heading('Experimental Setup', '6.1')
    add_body_text("Evaluation protocols utilized a dataset of benchmark medical PDFs and noisy scanned discharge summaries. The experiments tracked processing latency, fallback resilience, and absolute readability transformation metrics.")
    
    add_section_heading('Performance and Latency', '6.2')
    add_body_text("Total mean processing latency for scanned documents reached 58.06 seconds. EasyOCR processing consumed 71.6% of this latency, averaging 41.57 seconds per document. Primary Tier-1 Gemini inference averaged 16.49 seconds. Digital PDF extraction bypassed the OCR bottleneck entirely, cutting latency to a fraction of the scanned average.")
    
    add_section_heading('Fallback Resilience', '6.3')
    add_body_text("Controlled multi-tier fallback testing across 80 discrete trials confirmed a 100% recovery rate. When primary Gemini and secondary Qwen endpoints experienced simulated outages, the GPT-OSS-120B reasoning model successfully caught and processed the trailing requests.")

    add_section_heading('Readability Transformation', '6.4')
    add_body_text("The platform demonstrated massive improvements in text accessibility. The Flesch-Kincaid Grade Level dropped by 8.12 school grades, shifting from a collegiate 15.07 to a middle-school 6.95. The Flesch Reading Ease Score concurrently jumped 48.49 points, migrating the text classification directly from 'difficult' to 'easy'.")
    
    if os.path.exists(r"D:\edu\finalyr\naveen\figures\Fig6_Readability_Comparison.png"):
        doc.add_picture(r"D:\edu\finalyr\naveen\figures\Fig6_Readability_Comparison.png", width=Inches(6.0))
        p = doc.add_paragraph('Figure 6.1 Readability Score Comparison Before and After MedExplain AI')
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    add_section_heading('Anti-Hallucination Grounding', '6.5')
    add_body_text("Rigorous benchmark runs across English, Tamil, and Hindi confirmed zero hallucinated numbers, zero invented tests, and zero unsupported diagnoses. The deterministic rule validator successfully intercepted a critical Serum Potassium level of 6.9 mmol/L and correctly overrode the base LLM classification to issue a severe alert based on standard reference ranges.")

    # Chapter 7
    add_chapter_heading('Conclusion and Future Work', '7')
    add_section_heading('Conclusion', '7.1')
    add_body_text("MedExplain AI bridges a massive health literacy gap. It automates the translation of hostile clinical data into secure, patient-friendly intelligence. The integration of native parsing, OCR, and deterministic safety layers guarantees readability without compromising absolute clinical grounding. The multi-tier architecture secures system uptime, while localized language support pushes this accessibility to diverse populations.")
    
    add_section_heading('Future Work', '7.2')
    add_body_text("Future iterations demand integration with HIPAA-compliant authentication systems and secure cloud architecture for persistent health tracking. Transitioning from external APIs to specialized, fine-tuned lightweight medical models will drastically reduce inference latency. Expanding the computer vision stack to analyze primary medical imagery like X-rays and MRI scans offers the next logical expansion of the platform.")

    # Appendices
    add_chapter_heading('Appendices', '')
    add_section_heading('Appendix 1 - Important Source Code', 'A.1')
    add_body_text("The primary validation module enforces deterministic clinical checks and critical threshold verification independent of the LLM output.")
    add_body_text('''def validate_test_results(results: list) -> list:
    for test in results:
        status = test.get("status", "Normal")
        value = test.get("value", "")
        if is_critical(test.get("parameter"), value):
            test["critical"] = True
            test["status"] = "Seriously Abnormal"
    return results''', 1.5)

    # References
    add_chapter_heading('References', '')
    add_body_text("1. Base Paper Authors (2024), 'Patient-Friendly Discharge Summaries in Korea Based on ChatGPT: Software Development and Validation', J Korean Med Sci, pp. 1-10.", 1.5)
    add_body_text("2. EasyOCR Contributors (2023), 'EasyOCR: Ready-to-use OCR with 80+ supported languages and all popular writing scripts', GitHub Repository.", 1.5)
    add_body_text("3. FastAPI Contributors (2023), 'FastAPI framework, high performance, easy to learn, fast to code, ready for production', GitHub Repository.", 1.5)

    # SDG
    add_chapter_heading('Mapping of Project Goals to SDG', '')
    add_body_text("The platform directly targets two United Nations Sustainable Development Goals. It supports SDG 3: Good Health and Well-being by dismantling information asymmetry. Patients gain the capacity to understand their clinical data, reducing anxiety and increasing treatment adherence. The system also advances SDG 10: Reduced Inequalities. Distributing clinical intelligence across 10 Indian regional languages ensures that linguistic barriers no longer block individuals from accessing vital personal health data.")

    doc.save(r"D:\edu\finalyr\naveen\Final_Year_Project_Report.docx")
    print("Docx generated successfully")

if __name__ == "__main__":
    create_report()
