"""
Medical Entity Agent – Identifies and categorises key medical entities
from extracted report text (diseases, medicines, lab parameters, diagnoses).
This agent performs lightweight pre-processing BEFORE sending to Gemini,
to help the Simplification Agent and Safety Agent do their jobs better.
"""

import re
from dataclasses import dataclass, field


@dataclass
class MedicalEntities:
    """Container for categorised medical entities found in the report."""
    raw_text: str
    word_count: int = 0
    has_lab_values: bool = False
    has_medicine_names: bool = False
    has_diagnoses: bool = False
    detected_sections: list[str] = field(default_factory=list)


# Common patterns that suggest lab results are present
LAB_VALUE_PATTERNS = [
    r"\b\d+\.?\d*\s*(mg/dl|mmol/l|g/dl|iu/l|u/l|ng/ml|pg/ml|meq/l|mEq/L|%|cells/mm|mm/hr)\b",
    r"\b(hemoglobin|hematocrit|wbc|rbc|platelet|glucose|creatinine|bun|sodium|potassium|chloride|hba1c)\b",
    r"\b(normal|abnormal|high|low|elevated|decreased|within range)\b",
]

# Common section headers in medical reports
SECTION_HEADERS = [
    "diagnosis", "impression", "findings", "conclusion", "medications",
    "prescription", "laboratory results", "blood test", "mri", "ct scan",
    "discharge summary", "clinical notes", "assessment", "plan",
    "chief complaint", "history of present illness",
]

# Common medicine suffix patterns
MEDICINE_PATTERNS = [
    r"\b\w+(cillin|mycin|cycline|prazole|sartan|statin|olol|pril|dipine|mab|nib)\b",
    r"\b(tablet|capsule|syrup|injection|mg|mcg|ml)\b",
    r"\b(twice daily|once daily|od|bd|tds|qid|sos|prn)\b",
]


class MedicalEntityAgent:
    """
    Performs lightweight medical entity detection on report text.
    This agent does NOT call the LLM – it uses pattern matching to
    add metadata that improves prompt quality and safety checks.
    """

    def analyse(self, text: str) -> MedicalEntities:
        """
        Analyse extracted report text and return detected entity metadata.

        Args:
            text: Raw extracted text from the report.

        Returns:
            MedicalEntities dataclass with detection flags.
        """
        text_lower = text.lower()
        entities = MedicalEntities(raw_text=text)
        entities.word_count = len(text.split())

        # Detect lab values
        for pattern in LAB_VALUE_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                entities.has_lab_values = True
                break

        # Detect medicine names
        for pattern in MEDICINE_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                entities.has_medicine_names = True
                break

        # Detect diagnosis mentions
        if re.search(r"\b(diagnosis|diagnosed|impression|assessment)\b", text_lower):
            entities.has_diagnoses = True

        # Detect which medical sections are present
        for header in SECTION_HEADERS:
            if header in text_lower:
                entities.detected_sections.append(header)

        return entities

    def enrich_prompt_context(self, entities: MedicalEntities) -> str:
        """
        Generate a context hint string to prepend to the main prompt,
        helping Gemini focus on the right parts of the report.

        Args:
            entities: Detected entity metadata from analyse().

        Returns:
            A short context hint string.
        """
        hints: list[str] = []

        if entities.has_lab_values:
            hints.append("This report contains laboratory test values.")
        if entities.has_medicine_names:
            hints.append("This report contains medication/prescription information.")
        if entities.has_diagnoses:
            hints.append("This report contains diagnosis or clinical assessment information.")
        if entities.detected_sections:
            sections = ", ".join(entities.detected_sections[:5])
            hints.append(f"Detected report sections: {sections}.")

        return " ".join(hints) if hints else "General medical document."
