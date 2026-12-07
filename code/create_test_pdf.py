from reportlab.pdfgen import canvas

def create_pdf(filename):
    c = canvas.Canvas(filename)
    text = """Sample Medical Report (Fictional)
Disclaimer: This is a fictional report generated for software testing and demonstration purposes
only. It must not be used for medical decisions.
Patient Information
Name: Rahul Sharma
Age: 46 years
Gender: Male
Patient ID: MR-2026-10458
Date: 17 July 2026
Clinical History
Patient reports frequent thirst, increased urination, fatigue, and occasional blurred vision over the
past three months.
Laboratory Findings
Fasting Blood Glucose: 186 mg/dL (Normal: 70–99) HbA1c: 8.4% (Normal: <5.7%) Random Blood
Sugar: 248 mg/dL Total Cholesterol: 218 mg/dL Blood Pressure: 148/92 mmHg
Impression
Findings are suggestive of Type 2 Diabetes Mellitus with suboptimal glycemic control. Mild
hypercholesterolemia and elevated blood pressure are also noted. Clinical correlation and
physician evaluation are recommended.
Medications (Example)
Metformin 500 mg – Twice daily after meals Lifestyle modification including diet and exercise
Physician Notes
Follow-up in 4 weeks with repeat fasting glucose and HbA1c assessment. Monitor blood pressure
regularly."""
    y = 800
    for line in text.split('\n'):
        c.drawString(50, y, line)
        y -= 20
    c.save()

if __name__ == '__main__':
    create_pdf('test_report.pdf')
