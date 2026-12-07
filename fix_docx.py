import win32com.client
import os

def pt_to_mm(pt): return pt * 25.4 / 72 if pt else 0
def mm_to_pt(mm): return mm * 72 / 25.4

def fix_document(filepath, out_filepath, out_pdf_path):
    abs_path = os.path.abspath(filepath)
    word = win32com.client.Dispatch('Word.Application')
    word.Visible = False
    doc = None
    try:
        doc = word.Documents.Open(abs_path)
        
        # 1. Text replacements (Engineering -> Design, year 2025 - 2026 -> 2026 - 2027)
        # Using Find and Replace
        find_replace = [
            ("COMPUTER SCIENCE AND ENGINEERING", "COMPUTER SCIENCE AND DESIGN"),
            ("2025 - 2026", "2026 - 2027")
        ]
        
        for f_text, r_text in find_replace:
            # We must loop through all story ranges to replace in headers/footers as well
            for story in doc.StoryRanges:
                story.Find.Execute(FindText=f_text, ReplaceWith=r_text, Replace=2) # wdReplaceAll=2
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
            ps.Orientation = 0 # wdOrientPortrait

        # 3. Insert Section Breaks and handle page numbering
        # We need a section break before Chapter 1 to restart numbering.
        # Find "CHAPTER 1" and insert a section break (wdSectionBreakNextPage = 2)
        chapter_1_found = False
        for p in doc.Paragraphs:
            if p.Range.Text.strip().startswith("CHAPTER 1"):
                # Insert Section Break
                p.Range.InsertBreak(2)
                chapter_1_found = True
                break

        # Assuming Section 1 is preliminary pages, Section 2 is Chapters
        if doc.Sections.Count >= 2:
            # Section 1: Roman numerals
            sec1 = doc.Sections(1)
            for header in sec1.Headers:
                if header.Exists:
                    header.PageNumbers.NumberStyle = 2 # wdPageNumberStyleLowercaseRoman
                    header.PageNumbers.RestartNumberingAtSection = True
                    header.PageNumbers.StartingNumber = 1
                    # Remove number from first page (Title Page)
                    sec1.PageSetup.DifferentFirstPageHeaderFooter = True
            
            # Section 2: Arabic numerals
            sec2 = doc.Sections(2)
            for header in sec2.Headers:
                if header.Exists:
                    header.PageNumbers.NumberStyle = 0 # wdPageNumberStyleArabic
                    header.PageNumbers.RestartNumberingAtSection = True
                    header.PageNumbers.StartingNumber = 1

        # 4. Font and Spacing
        for p in doc.Paragraphs:
            try:
                p.Range.Font.Name = "Times New Roman"
                p.Range.Font.ColorIndex = 1 # wdBlack
                # Line spacing 1.5 default
                p.Format.LineSpacingRule = 1 # wdLineSpace1pt5
            except:
                pass
                
        # Update TOC
        if doc.TablesOfContents.Count > 0:
            doc.TablesOfContents(1).Update()
        else:
            # Maybe insert TOC?
            pass

        # Save DOCX
        out_abs = os.path.abspath(out_filepath)
        doc.SaveAs2(out_abs, 16) # wdFormatDocumentDefault
        
        # Save PDF
        pdf_abs = os.path.abspath(out_pdf_path)
        doc.SaveAs2(pdf_abs, 17) # wdFormatPDF
        
        print("Document fixed successfully!")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if doc: doc.Close(False)
        word.Quit()

if __name__ == '__main__':
    fix_document("MedExplain_AI_Project_Report_Final.docx", "MedExplain_AI_Project_Report_Final_v2.docx", "MedExplain_AI_Project_Report_Final_v2.pdf")
