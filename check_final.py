import win32com.client
import os

def check_final(filepath):
    abs_path = os.path.abspath(filepath)
    word = win32com.client.Dispatch('Word.Application')
    word.Visible = False
    doc = None
    try:
        doc = word.Documents.Open(abs_path)
        total_pages = doc.ComputeStatistics(2)
        print(f"Total Pages: {total_pages}")
        if doc.Sections.Count >= 2:
            main_pages = doc.Sections(2).Range.ComputeStatistics(2)
            print(f"Main Text Pages: {main_pages}")
        else:
            print("Main Text Pages: Could not determine (no section break)")
    finally:
        if doc: doc.Close(False)
        word.Quit()

if __name__ == '__main__':
    check_final("MedExplain_AI_Project_Report_Final.docx")
