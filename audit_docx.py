import win32com.client
import os

def pt_to_mm(pt):
    return pt * 25.4 / 72 if pt else 0

def get_spacing(rule):
    if rule == 0: return "Single"
    if rule == 1: return "1.5 lines"
    if rule == 2: return "Double"
    if rule == 3: return "At least"
    if rule == 4: return "Exactly"
    if rule == 5: return "Multiple"
    return str(rule)

def audit_docx(filepath):
    abs_path = os.path.abspath(filepath)
    word = win32com.client.Dispatch('Word.Application')
    word.Visible = False
    doc = None
    try:
        doc = word.Documents.Open(abs_path)
        
        print(f"Total Pages: {doc.ComputeStatistics(2)}") # wdStatisticPages = 2
        print(f"Total Sections: {doc.Sections.Count}")
        
        for i, section in enumerate(doc.Sections):
            page_setup = section.PageSetup
            print(f"\\n--- Section {i+1} ---")
            print(f"Page Width: {pt_to_mm(page_setup.PageWidth):.2f} mm")
            print(f"Page Height: {pt_to_mm(page_setup.PageHeight):.2f} mm")
            print(f"Top Margin: {pt_to_mm(page_setup.TopMargin):.2f} mm")
            print(f"Bottom Margin: {pt_to_mm(page_setup.BottomMargin):.2f} mm")
            print(f"Left Margin: {pt_to_mm(page_setup.LeftMargin):.2f} mm")
            print(f"Right Margin: {pt_to_mm(page_setup.RightMargin):.2f} mm")
            print(f"Header Distance: {pt_to_mm(page_setup.HeaderDistance):.2f} mm")
            print(f"Footer Distance: {pt_to_mm(page_setup.FooterDistance):.2f} mm")
            
            # Check page numbering
            for header in section.Headers:
                if header.Exists:
                    page_numbers = header.PageNumbers
                    if page_numbers.Count > 0:
                        print(f"Header {header.Index} Page Number Format: {page_numbers.NumberStyle}, Restart: {page_numbers.RestartNumberingAtSection}, StartAt: {page_numbers.StartingNumber}")
            
        print("\\n--- Paragraph Styles Sample ---")
        for i in range(1, min(20, doc.Paragraphs.Count)):
            p = doc.Paragraphs(i)
            print(f"Para {i}: Style='{p.Style.NameLocal}', Font='{p.Range.Font.Name}', Size={p.Range.Font.Size}, SpacingRule={get_spacing(p.Format.LineSpacingRule)}")
            
    finally:
        if doc: doc.Close(False)
        word.Quit()

if __name__ == '__main__':
    audit_docx("MedExplain_AI_Project_Report_Final.docx")
