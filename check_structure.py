import win32com.client
import os

def check_structure(filepath):
    abs_path = os.path.abspath(filepath)
    word = win32com.client.Dispatch('Word.Application')
    word.Visible = False
    doc = None
    try:
        doc = word.Documents.Open(abs_path)
        
        for i, p in enumerate(doc.Paragraphs):
            text = p.Range.Text.strip()
            if text and len(text) < 50:
                print(f"Para {i+1}: {text}")
            if "CHAPTER 1" in text:
                print(f">>>> FOUND CHAPTER 1 at Para {i+1}")
            if "APPENDIX 1" in text:
                print(f">>>> FOUND APPENDIX 1 at Para {i+1}")
            if "REFERENCES" in text:
                print(f">>>> FOUND REFERENCES at Para {i+1}")
                
    finally:
        if doc: doc.Close(False)
        word.Quit()

if __name__ == '__main__':
    check_structure("tmp/Project_Report.docx")
