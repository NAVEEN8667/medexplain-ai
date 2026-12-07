import win32com.client
import os

def fix_section(filepath):
    abs_path = os.path.abspath(filepath)
    word = win32com.client.Dispatch('Word.Application')
    word.Visible = False
    doc = None
    try:
        doc = word.Documents.Open(abs_path)
        
        # Insert Section Break
        rng = doc.Content
        rng.Find.Execute("CHAPTER 1", Forward=True)
        if rng.Find.Found:
            # We found CHAPTER 1. Let's see if it's the TOC entry or the actual chapter.
            # Usually TOC is first, Chapter is second. Let's find the second one.
            rng.Collapse(0) # end of first match
            rng.Find.Execute("CHAPTER 1", Forward=True)
            if rng.Find.Found:
                rng.Collapse(1) # Start of second match
                rng.InsertBreak(2) # wdSectionBreakNextPage
            else:
                # If only one was found? Maybe the TOC didn't have "CHAPTER 1"
                rng = doc.Content
                rng.Find.Execute("CHAPTER 1", Forward=True)
                rng.Collapse(1)
                rng.InsertBreak(2)

        # Check sections again
        if doc.Sections.Count >= 2:
            # Section 1: Roman numerals
            sec1 = doc.Sections(1)
            for header in sec1.Headers:
                if header.Exists:
                    header.PageNumbers.NumberStyle = 2 # wdPageNumberStyleLowercaseRoman
                    header.PageNumbers.RestartNumberingAtSection = True
                    header.PageNumbers.StartingNumber = 1
            sec1.PageSetup.DifferentFirstPageHeaderFooter = True
            
            # Section 2: Arabic numerals
            sec2 = doc.Sections(2)
            for header in sec2.Headers:
                if header.Exists:
                    header.PageNumbers.NumberStyle = 0 # wdPageNumberStyleArabic
                    header.PageNumbers.RestartNumberingAtSection = True
                    header.PageNumbers.StartingNumber = 1
                    
        doc.TablesOfContents(1).Update()
        doc.Save()
        doc.SaveAs2(abs_path.replace(".docx", ".pdf"), 17)
        print("Fixed sections! Total sections:", doc.Sections.Count)
    except Exception as e:
        print("Error:", e)
    finally:
        if doc: doc.Close(False)
        word.Quit()

if __name__ == '__main__':
    fix_section("MedExplain_AI_Project_Report_Final.docx")
