# MedExplain AI - Quick Review Cheat Sheet

## 📌 1. What is it? (The Purpose)
**MedExplain AI** is an intelligent web application that converts complex medical reports (PDFs, scans, images) into plain-language, structured explanations that patients can easily understand. 
**Why:** To reduce patient confusion, anxiety, and bridge the knowledge gap caused by technical medical jargon.

## 🛠 2. Technologies Used
- **Backend:** Python 3.10+, FastAPI
- **AI Models:** Google Gemini 2.5 Flash (Primary), Groq Qwen 3.6-27B & GPT-OSS-120B (Fallbacks)
- **Extraction Tools:** PyMuPDF (digital PDFs), EasyOCR (images/scans)
- **Frontend:** React 19, Vite, Tailwind CSS

## ⚙️ 3. How It Works (The Pipeline)
1. **Upload & Extract:** User uploads a report. System uses PyMuPDF or EasyOCR to extract text.
2. **AI Processing:** Text is sent to Gemini (or Groq if Gemini fails) to simplify and structure the data into JSON.
3. **Clinical Validation:** A deterministic rule-based system checks lab results against standard reference ranges and triggers emergency alerts for critical values.
4. **Safety & Anti-Hallucination:** Post-processing checks ensure the AI didn't invent numbers, tests, or diagnoses.
5. **Output:** Results are presented in an interactive UI with translations available in 10 Indian regional languages.

## 🔥 4. Key Highlights / Important Points
- **Multi-Tier Fallback:** 100% resilience. If Gemini fails, it seamlessly falls back to Groq models.
- **Strict Anti-Hallucination:** Grounding rules prevent the AI from making up fake diagnoses or numbers.
- **Critical Alerts:** Automatically detects life-threatening lab values and warns the patient.
- **Proven Readability:** Drops text difficulty from college level (15th grade) to middle school level (7th grade).
- **Privacy First:** Uploaded files are deleted immediately after analysis.
