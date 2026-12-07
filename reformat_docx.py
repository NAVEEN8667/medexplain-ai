import win32com.client
import os
import re

def pt_to_mm(pt): return pt * 25.4 / 72 if pt else 0
def mm_to_pt(mm): return mm * 72 / 25.4

def reformat_document(filepath, out_filepath, out_pdf_path):
    abs_path = os.path.abspath(filepath)
    word = win32com.client.Dispatch('Word.Application')
    word.Visible = False
    doc = None
    try:
        doc = word.Documents.Open(abs_path)
        
        # 1. Text Replacements
        find_replace = [
            ("COMPUTER SCIENCE AND ENGINEERING", "COMPUTER SCIENCE AND DESIGN"),
            ("2025 - 2026", "2026 - 2027"),
            ("2025 - 2026.", "2026 - 2027.")
        ]
        for f_text, r_text in find_replace:
            for story in doc.StoryRanges:
                story.Find.Execute(FindText=f_text, ReplaceWith=r_text, Replace=2)
                while story.NextStoryRange:
                    story = story.NextStoryRange
                    story.Find.Execute(FindText=f_text, ReplaceWith=r_text, Replace=2)

        # 2. Page Setup
        for section in doc.Sections:
            ps = section.PageSetup
            ps.PageWidth = mm_to_pt(210)
            ps.PageHeight = mm_to_pt(297)
            ps.TopMargin = mm_to_pt(30)
            ps.BottomMargin = mm_to_pt(25)
            ps.LeftMargin = mm_to_pt(35)
            ps.RightMargin = mm_to_pt(20)
            ps.Orientation = 0
            
            # Position page number 20mm from top, right aligned.
            ps.HeaderDistance = mm_to_pt(20)

        # 3. Restyling & Spacing
        current_section = "PRELIM"
        in_toc_area = False
        toc_paragraphs_to_delete = []
        
        # References sorting prep
        in_references = False
        reference_paras = []

        for p in doc.Paragraphs:
            text = p.Range.Text.strip()
            if not text: continue
            
            # Font defaults
            p.Range.Font.Name = "Times New Roman"
            p.Range.Font.Size = 12
            p.Format.LineSpacingRule = 1 # 1.5 lines
            p.Format.Alignment = 3 # Justified for general text
            
            # Detect sections
            if text == "BONAFIDE CERTIFICATE": current_section = "BONAFIDE"
            elif text == "DECLARATION": current_section = "DECLARATION"
            elif text == "ABSTRACT": current_section = "ABSTRACT"
            elif text == "ACKNOWLEDGEMENT": current_section = "ACKNOWLEDGEMENT"
            elif text == "TABLE OF CONTENTS": 
                current_section = "TOC"
                in_toc_area = True
            elif text.startswith("CHAPTER 1"): current_section = "CHAPTERS"; in_toc_area = False
            elif text == "REFERENCES": current_section = "REFERENCES"; in_toc_area = False
            elif text.startswith("MAPPING"): current_section = "SDG"; in_toc_area = False
            
            # Spacing overrides
            if current_section in ["BONAFIDE", "DECLARATION", "ABSTRACT", "ACKNOWLEDGEMENT"]:
                p.Format.LineSpacingRule = 2 # Double spacing
                
            if current_section == "REFERENCES":
                p.Format.LineSpacingRule = 0 # Single spacing
                p.Format.Alignment = 0 # Left aligned
                if text != "REFERENCES" and len(text) > 5:
                    reference_paras.append(p)

            # Mark TOC lines for deletion
            if in_toc_area:
                toc_paragraphs_to_delete.append(p)
                
            # Heading styles
            if text in ["TABLE OF CONTENTS", "LIST OF TABLES", "LIST OF FIGURES", "LIST OF ABBREVIATIONS", "REFERENCES"] or text.startswith("MAPPING"):
                p.Style = doc.Styles("Heading 1")
                p.Format.Alignment = 1 # Centered
                p.Range.Font.Size = 14
            elif re.match(r"^CHAPTER \d+", text):
                p.Style = doc.Styles("Heading 1")
                p.Format.Alignment = 1 # Centered
            elif re.match(r"^\d+\.\d+ [A-Z]", text): # e.g. 1.1 INTRODUCTION
                p.Style = doc.Styles("Heading 2")
                p.Format.Alignment = 0 # Left
            elif re.match(r"^\d+\.\d+\.\d+ [A-Z]", text):
                p.Style = doc.Styles("Heading 3")
                p.Format.Alignment = 0 # Left

        # Delete manual TOC
        for p in reversed(toc_paragraphs_to_delete):
            if p.Range.Text.strip() != "TABLE OF CONTENTS": # Keep the title
                p.Range.Delete()
                
        # Insert Automatic TOC below TABLE OF CONTENTS
        for p in doc.Paragraphs:
            if p.Range.Text.strip() == "TABLE OF CONTENTS":
                rng = p.Range
                rng.Collapse(0) # end
                doc.TablesOfContents.Add(Range=rng, UseHeadingStyles=True, LowerHeadingLevel=3)
                break
                
        # Sort References
        if reference_paras:
            # We'll extract text, sort it, and write it back
            refs_text = [p.Range.Text for p in reference_paras]
            # Word sometimes groups numbering, so we strip numbers if they are manually typed
            refs_text.sort(key=lambda x: re.sub(r'^\d+\.\s*', '', x).strip())
            for i, p in enumerate(reference_paras):
                p.Range.Text = refs_text[i]
                p.Format.LineSpacingRule = 0
                p.Format.Alignment = 0

        # Section break for chapter 1
        for p in doc.Paragraphs:
            if p.Range.Text.strip().startswith("CHAPTER 1"):
                p.Range.InsertBreak(2) # wdSectionBreakNextPage
                break
                
        # Page Numbering
        if doc.Sections.Count >= 2:
            sec1 = doc.Sections(1)
            for h in sec1.Headers:
                if h.Exists:
                    h.PageNumbers.NumberStyle = 2 # Lowercase Roman
                    h.PageNumbers.RestartNumberingAtSection = True
                    h.PageNumbers.StartingNumber = 1
            sec1.PageSetup.DifferentFirstPageHeaderFooter = True
            
            for i in range(2, doc.Sections.Count + 1):
                sec = doc.Sections(i)
                for h in sec.Headers:
                    if h.Exists:
                        h.PageNumbers.NumberStyle = 0 # Arabic
                        h.PageNumbers.RestartNumberingAtSection = True
                        if i == 2: h.PageNumbers.StartingNumber = 1
            
            # Align page numbers right, remove punctuation
            for sec in doc.Sections:
                for h in sec.Headers:
                    for p in h.Range.Paragraphs:
                        p.Format.Alignment = 2 # Right

        # Ensure "CHAPTER" and the title below it are centered 50mm from top
        # Since TopMargin is 30mm, 50mm from top means 20mm SpaceBefore. 20mm = ~56.7 pt.
        for p in doc.Paragraphs:
            if p.Style.NameLocal == "Heading 1":
                p.Format.SpaceBefore = 56.7
                p.Format.SpaceAfter = 24
                
        doc.TablesOfContents(1).Update()

        # Save DOCX
        out_abs = os.path.abspath(out_filepath)
        doc.SaveAs2(out_abs, 16)
        
        # Save PDF
        pdf_abs = os.path.abspath(out_pdf_path)
        doc.SaveAs2(pdf_abs, 17)
        
        print("Document formatted successfully!")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if doc: doc.Close(False)
        word.Quit()

if __name__ == '__main__':
    reformat_document("MedExplain_AI_Project_Report_Final.docx", "MedExplain_AI_Project_Report_Final.docx", "MedExplain_AI_Project_Report_Final.pdf")
