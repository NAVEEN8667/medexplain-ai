"""
Range Validator Service - Rule-based clinical validation for lab/test results.

Exposes:
    validate_test_results(result: dict, language: str, report_text: str) -> dict

Validates test results against reference ranges to determine whether values are:
  - Normal
  - Mildly Abnormal
  - Seriously Abnormal (Critical)
  - Not Determined

Preserves LLM's original status as `llm_status`, marks rule-validated rows with
`status_source = "rule"` (or keeps `"llm"` on unit mismatch/missing range),
and flags life-threatening or critical values with `critical = True` while appending
an emergency warning to `emergency_signs`.

See services/REFERENCE_SOURCES.md for the citation and guideline source of every constant.
"""

import re
import logging
from typing import Any

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# CRITICAL_THRESHOLDS
# Format: (test_keyword): (min_critical, max_critical)
# Units documented in REFERENCE_SOURCES.md
# ---------------------------------------------------------------------------
CRITICAL_THRESHOLDS: dict[str, tuple[float | None, float | None]] = {
    # SOURCE: Commonly used critical values; vary by laboratory (verify against local policy)
    "hemoglobin":  (7.0, 20.0),
    "haemoglobin": (7.0, 20.0),   # UK spelling alias

    # SOURCE: Commonly used critical values; vary by laboratory (verify against local policy).
    # Note: 50,000/uL critical minimum is deliberately more cautious than many laboratories' panic values.
    "platelet":  (50000.0, 1000000.0),
    "platelets": (50000.0, 1000000.0),  # plural alias

    # SOURCE: TODO - needs verification
    #   Commonly used critical values; vary by laboratory (verify against local policy).
    "wbc":         (2000.0, 35000.0),
    "white blood": (2000.0, 35000.0),  # keyword alias

    # SOURCE: Commonly used critical values; vary by laboratory (verify against local policy)
    "potassium": (2.8, 6.2),

    # SOURCE: Commonly used critical values; vary by laboratory (verify against local policy)
    "sodium": (120.0, 160.0),

    # SOURCE: TODO - needs verification
    #   Commonly used critical values; vary by laboratory (verify against local policy).
    #   Panic ranges vary (<40-50 mg/dL and >400-500 mg/dL); 50/350 are conservative midpoints.
    "glucose":      (50.0, 350.0),
    "blood sugar":  (50.0, 350.0),  # keyword alias

    # SOURCE: TODO - needs verification
    #   Commonly used critical values; vary by laboratory (verify against local policy).
    "creatinine": (None, 4.0),

    # SOURCE: Commonly used critical values; vary by laboratory (verify against local policy)
    "calcium": (6.5, 13.0),

    # SOURCE: TODO - needs verification
    #   Commonly used critical values; vary by laboratory (verify against local policy).
    "bilirubin": (None, 15.0),
}

# ---------------------------------------------------------------------------
# STANDARD_RANGES - sex-neutral fallback when report has no range
# Format: key -> (low, high, unit)
# ---------------------------------------------------------------------------
STANDARD_RANGES: dict[str, tuple[float | None, float | None, str]] = {
    # SOURCE: Typical adult laboratory reference interval (combined male/female fallback)
    "hemoglobin":  (12.0, 17.5, "g/dl"),
    "haemoglobin": (12.0, 17.5, "g/dl"),

    # SOURCE: American Diabetes Association (ADA) Standards of Care in Diabetes (normal fasting glucose <100 mg/dL).
    # Note: 70 mg/dL lower bound is a conventional laboratory lower limit, not stated by ADA.
    "fasting glucose":      (70.0, 99.0, "mg/dl"),
    "fasting blood sugar":  (70.0, 99.0, "mg/dl"),
    "fbs":                  (70.0, 99.0, "mg/dl"),

    # SOURCE: American Diabetes Association (ADA) Standards of Care in Diabetes (normal HbA1c <5.7%).
    # Note: 4.0 lower bound is a conventional analytical lower limit.
    "hba1c": (4.0, 5.6, "%"),

    # SOURCE: NCEP ATP III classification (desirable <200 mg/dL).
    # Note: 2018 AHA/ACC guideline is risk-based and does not define a normal range.
    "total cholesterol": (None, 200.0, "mg/dl"),

    # SOURCE: NCEP ATP III classification (optimal <100 mg/dL).
    # Note: 2018 AHA/ACC guideline is risk-based and does not define a normal range.
    "ldl": (None, 100.0, "mg/dl"),

    # SOURCE: NCEP ATP III classification (normal <150 mg/dL).
    # Note: 2018 AHA/ACC guideline is risk-based and does not define a normal range.
    "triglycerides": (None, 150.0, "mg/dl"),

    # SOURCE: NCEP ATP III classification (<40 mg/dL low for men; <50 mg/dL low for women).
    # 40 mg/dL is used as a sex-neutral fallback when sex is unknown (lenient for women; see sex-specific table).
    "hdl": (40.0, None, "mg/dl"),

    # SOURCE: TODO - needs verification
    #   0.6-1.3 mg/dL widely quoted as combined male/female range;
    #   sex-specific values are preferred (see STANDARD_RANGES_SEX below).
    "creatinine": (0.6, 1.3, "mg/dl"),

    # SOURCE: Typical adult laboratory reference interval (135-145 mmol/L); varies by laboratory
    "sodium": (135.0, 145.0, "mmol/l"),

    # SOURCE: Typical adult laboratory reference interval (3.5-5.0 mmol/L); varies by laboratory
    "potassium": (3.5, 5.0, "mmol/l"),
}

# ---------------------------------------------------------------------------
# STANDARD_RANGES_SEX - sex-specific overrides (preferred over STANDARD_RANGES)
# Format: key -> { "male": (low, high, unit), "female": (low, high, unit) }
# ---------------------------------------------------------------------------
STANDARD_RANGES_SEX: dict[str, dict[str, tuple[float | None, float | None, str]]] = {
    # SOURCE: Typical adult laboratory reference interval; WHO 2011 anemia cut-offs
    #         (13.0 men, 12.0 non-pregnant women) are related but not identical.
    "hemoglobin": {
        "male":   (13.5, 17.5, "g/dl"),
        "female": (12.0, 15.5, "g/dl"),
    },
    "haemoglobin": {
        "male":   (13.5, 17.5, "g/dl"),
        "female": (12.0, 15.5, "g/dl"),
    },
    # SOURCE: NCEP ATP III classification: low HDL <40 mg/dL for men, <50 mg/dL for women.
    "hdl": {
        "male":   (40.0, None, "mg/dl"),
        "female": (50.0, None, "mg/dl"),
    },
    # SOURCE: TODO - needs verification
    #   Typical laboratory reference value; varies by laboratory and assay calibration.
    "creatinine": {
        "male":   (0.7, 1.3, "mg/dl"),
        "female": (0.5, 1.1, "mg/dl"),
    },
}

# ---------------------------------------------------------------------------
# SCOPE_NOTE - shown once per analysis to clarify what the validator compares
# ---------------------------------------------------------------------------
SCOPE_NOTE = (
    "Status classifications above are based on general population reference ranges, "
    "not on your personal treatment targets or your doctor's specific instructions. "
    "Always follow your doctor's guidance."
)

# ---------------------------------------------------------------------------
# RANGE_NOTES - localised note shown when the standard fallback range is used
# Generated from a static dictionary (not the LLM) across 10 languages.
# ---------------------------------------------------------------------------
RANGE_NOTES: dict[str, str] = {
    'english'      : 'Compared with a general adult reference range because the report did not provide one. Your doctor will interpret this for you.',
    'hindi'        : 'यह मूल्यांकन एक सामान्य वयस्क संदर्भ सीमा से तुलना करके किया गया है, क्योंकि रिपोर्ट में कोई सीमा नहीं दी गई थी। आपके डॉक्टर इसकी व्याख्या करेंगे।',
    'tamil'        : 'இந்த அளவீடு, அறிக்கையில் குறிப்பிடப்படாத காரணத்தால், பொதுவான வயது வந்தோர் குறிப்பு வரம்புடன் ஒப்பிடப்பட்டுள்ளது. உங்கள் மருத்துவர் இதை விளக்குவார்.',
    'telugu'       : 'నివేదికలో సూచన పరిధి అందించబడలేదు కాబట్టి సాధారణ వయోజన సూచన పరిధితో పోల్చబడింది. మీ వైద్యుడు దీన్ని వివరిస్తారు.',
    'kannada'      : 'ವರದಿಯಲ್ಲಿ ಉಲ್ಲೇಖ ಶ್ರೇಣಿ ನೀಡಲಾಗಿಲ್ಲವಾದ್ದರಿಂದ ಸಾಮಾನ್ಯ ವಯಸ್ಕ ಉಲ್ಲೇಖ ಶ್ರೇಣಿಯೊಂದಿಗೆ ಹೋಲಿಕೆ ಮಾಡಲಾಗಿದೆ. ನಿಮ್ಮ ವೈದ್ಯರು ಇದನ್ನು ವಿವರಿಸುತ್ತಾರೆ.',
    'malayalam'    : 'റിപ്പോർട്ടിൽ റഫറൻസ് പരിധി നൽകിയിട്ടില്ലാത്തതിനാൽ പൊതുവായ മുതിർന്ന റഫറൻസ് പരിധിയുമായി താരതമ്യം ചെയ്തു. നിങ്ങളുടെ ഡോക്ടർ ഇത് വ്യക്തമാക്കും.',
    'bengali'      : 'প্রতিবেদনে কোনো রেফারেন্স পরিসর দেওয়া না থাকায় সাধারণ প্রাপ্তবয়স্ক রেফারেন্স পরিসরের সাথে তুলনা করা হয়েছে। আপনার ডাক্তার এটি ব্যাখ্যা করবেন।',
    'marathi'      : 'अहवालात संदर्भ श्रेणी दिलेली नसल्यामुळे सामान्य प्रौढ संदर्भ श्रेणीशी तुलना केली आहे. तुमचे डॉक्टर याचे स्पष्टीकरण देतील.',
    'gujarati'     : 'અહેવાલમાં સંદર્ભ શ્રેણી આપવામાં આવી ન હોવાથી સામાન્ય પ્રૌઢ સંદર્ભ શ્રેણી સાથે સરખામણી કરવામાં આવી છે. તમારા ડૉક્ટર તેનું અર્થઘটન કરશે.',
    'punjabi'      : 'ਰਿਪੋਰਟ ਵਿੱਚ ਹਵਾਲਾ ਸੀਮਾ ਨਾ ਦਿੱਤੇ ਜਾਣ ਕਾਰਨ ਆਮ ਬਾਲਗ ਹਵਾਲਾ ਸੀਮਾ ਨਾਲ ਤੁਲਨਾ ਕੀਤੀ ਗਈ ਹੈ। ਤੁਹਾਡੇ ਡਾਕਟਰ ਇਸਦੀ ਵਿਆਖਿਆ ਕਰਨਗੇ।',
}

# Indic digits mapping to ASCII '0'-'9'
INDIC_ZERO_CODES = (
    0x0966,  # Devanagari (Hindi, Marathi)
    0x09E6,  # Bengali
    0x0A66,  # Gurmukhi (Punjabi)
    0x0AE6,  # Gujarati
    0x0B66,  # Oriya
    0x0BE6,  # Tamil
    0x0C66,  # Telugu
    0x0CE6,  # Kannada
    0x0D66,  # Malayalam
)


def normalise_indic_digits(text: str) -> str:
    """Convert any Indic numerals (Devanagari, Tamil, Bengali, etc.) to 0-9."""
    if not text:
        return ""
    chars = []
    for ch in text:
        cp = ord(ch)
        replaced = False
        for zero in INDIC_ZERO_CODES:
            if zero <= cp <= zero + 9:
                chars.append(str(cp - zero))
                replaced = True
                break
        if not replaced:
            chars.append(ch)
    return "".join(chars)


def clean_number_str(s: str) -> str:
    """Normalise digits and strip formatting commas."""
    s = normalise_indic_digits(s)
    # Remove thousands commas between digits (e.g. 7,200 -> 7200, 1,50,000 -> 150000)
    return re.sub(r"(?<=\d),(?=\d)", "", s)


def is_count_test(param: str) -> bool:
    """Return True if the test is a cellular count parameter (platelets, WBC, TLC, RBC, etc.)."""
    if not param:
        return False
    p = param.lower()
    return any(k in p for k in ("platelet", "wbc", "white blood", "leukocyte", "tlc", "rbc", "red blood"))


def extract_unit(text: str) -> str:
    """Extract standard unit string from a value or range description."""
    if not text:
        return ""
    cleaned = clean_number_str(text).lower()
    # Match standard medical units
    match = re.search(
        r"(mg/dl|mmol/l|g/dl|g/l|iu/l|u/l|ng/ml|pg/ml|meq/l|cells/cumm|cells/mm3|cells/mm|cells/ul|/cumm|/mm3|/ul|lakhs?/cumm|lacs?/cumm|mm/hr|%|fl|pg|umol/l|µmol/l|mcmol/l)",
        cleaned,
    )
    if match:
        unit = match.group(1).replace(" ", "")
        if unit in ("cells/mm3", "cells/mm", "cells/ul", "/cumm", "/mm3", "/ul", "lakh/cumm", "lakhs/cumm", "lac/cumm", "lacs/cumm"):
            return "cells/cumm"
        return unit
    return ""


def parse_numeric_value(val_str: str) -> tuple[float | None, str]:
    """
    Extract floating-point numeric value and unit from a string.
    Handles count multipliers:
      - 'lakh' / 'lakhs' (x100,000)
      - 'x10^3', 'x10e3', '10*3', '10^3', 'thousand' (x1,000)
    """
    if not val_str:
        return None, ""
    cleaned = clean_number_str(val_str).strip()
    cleaned_lower = cleaned.lower()
    unit = extract_unit(cleaned)

    # Check for count multiplier notations
    is_lakh = bool(re.search(r"\b(?:lakhs?|lacs?)\b", cleaned_lower))
    is_thousand = bool(re.search(r"(?:x\s*10\^?3|x\s*10e3|\b10\*3\b|\b10\^3\b|\bthousands?\b)", cleaned_lower))

    # Strip exponent multiplier patterns before number extraction to avoid capturing 10 or 3
    num_str = re.sub(r"(?:x\s*10\^?3|x\s*10e3|\b10\*3\b|\b10\^3\b)", "", cleaned)
    match = re.search(r"[-+]?\d+(?:\.\d+)?", num_str.replace(",", ""))
    if not match:
        return None, unit

    try:
        val = float(match.group(0))
        if is_lakh:
            return val * 100000.0, unit or "cells/cumm"
        if is_thousand:
            return val * 1000.0, unit or "cells/cumm"
        return val, unit
    except ValueError:
        return None, unit


def parse_reference_range(range_str: str) -> tuple[float | None, float | None, str, bool]:
    """
    Parse reference range string into (low, high, unit, is_valid).
    Supports multipliers ('1.5 - 4.1 lakh/cumm', '150 - 450 x10^3/uL', etc.).
    """
    if not range_str:
        return None, None, "", False

    cleaned = clean_number_str(range_str).strip()
    cleaned_lower = cleaned.lower()

    if any(
        phrase in cleaned_lower
        for phrase in (
            "not mentioned",
            "not provided",
            "n/a",
            "none",
            "unknown",
            "unspecified",
        )
    ):
        return None, None, "", False

    unit = extract_unit(cleaned)

    is_lakh = bool(re.search(r"\b(?:lakhs?|lacs?)\b", cleaned_lower))
    is_thousand = bool(re.search(r"(?:x\s*10\^?3|x\s*10e3|\b10\*3\b|\b10\^3\b|\bthousands?\b)", cleaned_lower))
    mult = 100000.0 if is_lakh else (1000.0 if is_thousand else 1.0)

    # Strip exponent patterns so re.search doesn't treat 10 or 3 as range bounds
    cleaned_range = re.sub(r"(?:x\s*10\^?3|x\s*10e3|\b10\*3\b|\b10\^3\b)", "", cleaned).replace(",", "")

    # Pattern: low - high (or low to high)
    range_match = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:-|–|—|to)\s*(\d+(?:\.\d+)?)", cleaned_range
    )
    if range_match:
        try:
            low = float(range_match.group(1)) * mult
            high = float(range_match.group(2)) * mult
            eff_unit = unit or ("cells/cumm" if (is_lakh or is_thousand) else "")
            return low, high, eff_unit, True
        except ValueError:
            pass

    # Pattern: < X or <= X
    less_match = re.search(r"(?:<|<=|less than|up to)\s*(\d+(?:\.\d+)?)", cleaned_range, re.IGNORECASE)
    if less_match:
        try:
            high = float(less_match.group(1)) * mult
            eff_unit = unit or ("cells/cumm" if (is_lakh or is_thousand) else "")
            return None, high, eff_unit, True
        except ValueError:
            pass

    # Pattern: > Y or >= Y
    greater_match = re.search(r"(?:>|>=|greater than|more than)\s*(\d+(?:\.\d+)?)", cleaned_range, re.IGNORECASE)
    if greater_match:
        try:
            low = float(greater_match.group(1)) * mult
            eff_unit = unit or ("cells/cumm" if (is_lakh or is_thousand) else "")
            return low, None, eff_unit, True
        except ValueError:
            pass

    return None, None, unit, False


def are_units_compatible(val_unit: str, range_unit: str) -> bool:
    """Return True if units match, or if one is unspecified."""
    if not val_unit or not range_unit:
        return True
    u1 = val_unit.lower().replace(" ", "")
    u2 = range_unit.lower().replace(" ", "")
    count_aliases = {"cells/cumm", "cells/mm3", "cells/mm", "cells/ul", "/cumm", "/mm3", "/ul", "cumm", "ul"}
    if u1 in count_aliases and u2 in count_aliases:
        return True
    return u1 == u2


def is_clinically_critical(
    param_name: str,
    val: float,
    low: float | None,
    high: float | None,
) -> tuple[bool, bool]:
    """
    Check if a value is seriously abnormal or critical based on known medical thresholds
    or severe percentage deviation from reference ranges.
    Returns: (is_seriously_abnormal, is_critical)
    """
    param_lower = param_name.lower()
    
    is_critical = False
    is_seriously_abnormal = False

    # 1. Check against known high-risk clinical thresholds
    for key, (crit_min, crit_max) in CRITICAL_THRESHOLDS.items():
        if key in param_lower:
            if crit_min is not None and val < crit_min:
                is_critical = True
                is_seriously_abnormal = True
            if crit_max is not None and val > crit_max:
                is_critical = True
                is_seriously_abnormal = True

    # 2. General rule for unknown tests or tests that didn't hit critical thresholds:
    # severe deviation (>50% above high, or <40% of low)
    if high is not None and high > 0 and val >= high * 1.5:
        is_seriously_abnormal = True
    if low is not None and low > 0 and val <= low * 0.6:
        is_seriously_abnormal = True

    return is_seriously_abnormal, is_critical


def build_critical_alert(param: str, value: str, normal_range: str, language: str) -> str:
    """Generate emergency sign warning text across all 10 supported regional languages."""
    lang = language.lower() if language else "english"
    if "tamil" in lang:
        return f"\u0b85\u0bb5\u0b9a\u0bb0 \u0bae\u0bb0\u0bc1\u0ba4\u0bcd\u0ba4\u0bc1\u0bb5 \u0b8e\u0b9a\u0bcd\u0b9a\u0bb0\u0bbf\u0b95\u0bcd\u0b95\u0bc8: {param} \u0bae\u0ba4\u0bbf\u0baa\u0bcd\u0baa\u0bc1 {value} (\u0b87\u0baf\u0bb2\u0bcd\u0baa\u0bc1 \u0bb5\u0bb0\u0bae\u0bcd\u0baa\u0bc1: {normal_range}). \u0b89\u0b9f\u0ba9\u0b9f\u0bbf\u0baf\u0bbe\u0b95 \u0bae\u0bb0\u0bc1\u0ba4\u0bcd\u0ba4\u0bc1\u0bb5\u0bb0\u0bc8 \u0b85\u0ba3\u0bc1\u0b95\u0bb5\u0bc1\u0bae\u0bcd."
    if "hindi" in lang:
        return f"\u0906\u092a\u093e\u0924\u0915\u093e\u0932\u0940\u0928 \u091a\u093f\u0915\u093f\u0924\u094d\u0938\u093e \u091a\u0947\u0924\u093e\u0935\u0928\u0940: {param} \u0915\u093e \u092e\u093e\u0928 {value} \u0939\u0948 (\u0938\u093e\u092e\u093e\u0928\u094d\u092f \u0938\u0940\u092e\u093e: {normal_range})\u0964 \u0924\u0924\u094d\u0915\u093e\u0932 \u0921\u0949\u0915\u094d\u091f\u0930 \u0938\u0947 \u092a\u0930\u093e\u092e\u0930\u094d\u0936 \u0932\u0947\u0902\u0964"
    if "telugu" in lang:
        return f"\u0c05\u0c24\u0c4d\u0c2f\u0c35\u0c38\u0c30 \u0c35\u0c48\u0c26\u0c4d\u0c2f \u0c39\u0c46\u0c1a\u0c4d\u0c1a\u0c30\u0c3f\u0c15: {param} \u0c35\u0c3f\u0c32\u0c41\u0c35 {value} (\u0c38\u0c3e\u0c27\u0c3e\u0c30\u0c23 \u0c2a\u0c30\u0c3f\u0c27\u0c3f: {normal_range}). \u0c35\u0c46\u0c02\u0c1f\u0c28\u0c47 \u0c35\u0c48\u0c26\u0c4d\u0c2f\u0c41\u0c21\u0c3f\u0c28\u0c3f \u0c38\u0c02\u0c2a\u0c4d\u0c30\u0c26\u0c3f\u0c02\u0c1a\u0c02\u0c21\u0c3f."
    if "kannada" in lang:
        return f"\u0ca4\u0cc1\u0cb0\u0ccd\u0ca4\u0cc1 \u0cb5\u0cc8\u0ca6\u0ccd\u0caf\u0c95\u0cc0\u0caf \u0c8e\u0c9a\u0ccd\u0c9a\u0cb0\u0cbf\u0c95\u0cc6: {param} \u0cae\u0ccc\u0cb2\u0ccd\u0caf {value} (\u0cb8\u0cbe\u0cae\u0cbe\u0ca8\u0ccd\u0caf \u0cb6\u0ccd\u0cb0\u0cc7\u0ca3\u0cbf: {normal_range}). \u0ca4\u0c95\u0ccd\u0cb7\u0ca3 \u0cb5\u0cc8\u0ca6\u0ccd\u0caf\u0cb0\u0ca8\u0ccd\u0ca8\u0cc1 \u0cb8\u0c82\u0caa\u0cb0\u0ccd\u0c95\u0cbf\u0cb8\u0cbf."
    if "malayalam" in lang:
        return f"\u0d05\u0d1f\u0d3f\u0d2f\u0d28\u0d4d\u0d24\u0d30 \u0d2e\u0d46\u0d21\u0d3f\u0d15\u0d4d\u0d15\u0d7d \u0d2e\u0d41\u0d28\u0d4d\u0d28\u0d31\u0d3f\u0d2f\u0d3f\u0d2a\u0d4d\u0d2a\u0d4d: {param} \u0d2e\u0d42\u0d32\u0d4d\u0d2f\u0d02 {value} (\u0d38\u0d3e\u0d27\u0d3e\u0d30\u0d23 \u0d2a\u0d30\u0d3f\u0d27\u0d3f: {normal_range}). \u0d09\u0d1f\u0d7b \u0d24\u0d28\u0d4d\u0d28\u0d46 \u0d21\u0d4b\u0d15\u0d4d\u0d1f\u0d7c \u0d38\u0d2e\u0d40\u0d2a\u0d3f\u0d15\u0d4d\u0d15\u0d41\u0d15."
    if "bengali" in lang:
        return f"\u099c\u09b0\u09c1\u09b0\u09bf \u099a\u09bf\u0995\u09bf\u09ce\u09b8\u09be \u09b8\u09a4\u09b0\u09cd\u0995\u09a4\u09be: {param} \u098f\u09b0 \u09ae\u09be\u09a8 {value} (\u09b8\u09cd\u09ac\u09be\u09ad\u09be\u09ac\u09bf\u0995 \u09aa\u09b0\u09bf\u09b8\u09b0: {normal_range})\u0964 \u0985\u09ac\u09bf\u09b2\u09ae\u09cd\u09ac\u09c7 \u099a\u09bf\u0995\u09bf\u09ce\u09b8\u0995\u09c7\u09b0 \u09aa\u09b0\u09be\u09ae\u09b0\u09cd\u09b6 \u09a8\u09bf\u09a8\u0964"
    if "marathi" in lang:
        return f"\u0924\u093e\u0924\u0921\u0940\u091a\u093e \u0935\u0948\u0926\u094d\u092f\u0915\u0940\u092f \u0907\u0936\u093e\u0930\u093e: {param} \u091a\u0947 \u092e\u0942\u0932\u094d\u092f {value} (\u0938\u093e\u092e\u093e\u0928\u094d\u092f \u0936\u094d\u0930\u0947\u0923\u0940: {normal_range}) \u0906\u0939\u0947. \u0924\u094d\u0935\u0930\u093f\u0924 \u0921\u0949\u0915\u094d\u091f\u0930\u093e\u0902\u091a\u093e \u0938\u0932\u094d\u0932\u093e \u0918\u094d\u092f\u093e."
    if "gujarati" in lang:
        return f"\u0aa4\u0abe\u0a95\u0ac0\u0aa6\u0aa8\u0ac0 \u0aa4\u0aac\u0ac0\u0aac\u0ac0 \u0a9a\u0ac7\u0aa4\u0ab5\u0aa3\u0ac0: {param} \u0aa8\u0ac1\u0a82 \u0aae\u0ac2\u0ab2\u0acd\u0aaf {value} (\u0ab8\u0abe\u0aae\u0abe\u0aa8\u0acd\u0aaf \u0aae\u0ab0\u0acd\u0aaf\u0abe\u0aa6\u0abe: {normal_range}) \u0a9b\u0ac7. \u0aa4\u0abe\u0aa4\u0acd\u0a95\u0abe\u0ab2\u0abf\u0a95 \u0aa1\u0ac9\u0a95\u0acd\u0a9f\u0ab0\u0aa8\u0ac0 \u0ab8\u0ab2\u0abe\u0ab9 \u0ab2\u0acb."
    if "punjabi" in lang:
        return f"\u0a10\u0a2e\u0a30\u0a1c\u0a48\u0a02\u0a38\u0a40 \u0a2e\u0a48\u0a21\u0a40\u0a15\u0a32 \u0a1a\u0a47\u0a24\u0a3e\u0a35\u0a28\u0a40: {param} \u0a26\u0a3e \u0a2e\u0a41\u0a71\u0a32 {value} (\u0a06\u0a2e \u0a38\u0a40\u0a2e\u0a3e: {normal_range}) \u0a39\u0a48\u0964 \u0a24\u0a41\u0a30\u0a02\u0a24 \u0a21\u0a3e\u0a15\u0a1f\u0a30 \u0a28\u0a3e\u0a32 \u0a38\u0a70\u0a2a\u0a30\u0a15 \u0a15\u0a30\u0a4b\u0964"
    return f"Critical Lab Alert: {param} is {value} (Reference: {normal_range}). Immediate medical evaluation recommended."


def get_range_note(language: str) -> str:
    """Return the localised range_note for the standard fallback range."""
    lang = language.lower() if language else "english"
    for key in RANGE_NOTES:
        if key in lang:
            return RANGE_NOTES[key]
    return RANGE_NOTES["english"]


def extract_patient_sex(report_text: str) -> str | None:
    """
    Conservatively extract patient sex from the report text.
    Looks for patterns like:
      Sex: Male / Gender: F / Sex: Female / Gender: Male
    Returns 'male', 'female', or None (never guesses).
    """
    if not report_text:
        return None
    pattern = re.compile(
        r"\b(?:sex|gender)\s*[:/]?\s*([MF](?:ale|emale)?)\b",
        re.IGNORECASE,
    )
    match = pattern.search(report_text)
    if not match:
        return None
    raw = match.group(1).strip().lower()
    if raw in ("m", "male"):
        return "male"
    if raw in ("f", "female"):
        return "female"
    return None


def lookup_standard_range(
    param: str, val_num: float, val_unit: str, patient_sex: str | None = None
) -> tuple[float | None, float | None, str, str]:
    """
    Fallback to standard reference ranges if no range is in the report.

    Returns:
        (low, high, unit, range_source_suffix)
        where range_source_suffix is "" for neutral, "male" or "female" for sex-specific.
    """
    if not param or val_num is None:
        return None, None, "", ""
        
    param_lower = param.lower()
    
    # Try sex-specific table first (only if sex is known)
    if patient_sex in ("male", "female"):
        for key, sex_dict in STANDARD_RANGES_SEX.items():
            if key in param_lower:
                entry = sex_dict.get(patient_sex)
                if entry:
                    std_low, std_high, std_unit = entry
                    if val_unit and std_unit and not are_units_compatible(val_unit, std_unit):
                        return None, None, "", ""
                    return std_low, std_high, std_unit, patient_sex
                break  # key matched but sex not in dict - fall through to neutral

    # Find matching neutral standard range
    matched_key = None
    for key in STANDARD_RANGES:
        if key in param_lower:
            matched_key = key
            break
            
    if not matched_key:
        return None, None, "", ""
        
    std_low, std_high, std_unit = STANDARD_RANGES[matched_key]
    
    # Convert glucose
    if "glucose" in matched_key or "sugar" in matched_key or "fbs" in matched_key:
        if val_unit == "mmol/l":
            val_num = val_num * 18.0
            val_unit = "mg/dl"
            
    # Unit check
    if val_unit and std_unit and not are_units_compatible(val_unit, std_unit):
        return None, None, "", ""
        
    return std_low, std_high, std_unit, ""


def validate_test_results(
    result: dict[str, Any],
    language: str = "English",
    report_text: str = "",
) -> dict[str, Any]:
    """
    Examine each lab result row against reference ranges using deterministic clinical rules.

    Modifies in-place & returns `result`:
      - Preserves original status in `llm_status`
      - Sets `status` to 'Normal' | 'Mildly Abnormal' | 'Seriously Abnormal' | 'Not Determined'
      - Sets `status_source` to 'rule' (or 'llm' if missing range or unit mismatch)
      - Sets `range_source` to 'report_range' | 'standard_range' |
        'standard_range_male' | 'standard_range_female' | 'none'
      - Sets `range_note` (localised) when range_source starts with 'standard_range'
      - Sets `critical` to True / False
      - Sets `unit_assumed` to True if a count test unit had to be assumed
      - Appends warning to `emergency_signs` for critical rows
      - Sets top-level `scope_note` once
    """
    if not isinstance(result, dict):
        return result

    test_results = result.get("test_results")
    if not isinstance(test_results, list):
        return result

    emergency_signs = result.get("emergency_signs")
    if not isinstance(emergency_signs, list):
        emergency_signs = []
        result["emergency_signs"] = emergency_signs

    # Add scope_note once at the top level
    result.setdefault("scope_note", SCOPE_NOTE)

    # Extract patient sex conservatively from report text
    patient_sex = extract_patient_sex(report_text) if report_text else None

    for item in test_results:
        if not isinstance(item, dict):
            continue

        param = item.get("parameter", "").strip()
        val_raw = item.get("value", "")
        range_raw = item.get("normal_range", "")
        llm_status = item.get("status", "Normal")

        # Guarantee fields exist on every item
        item["llm_status"] = llm_status
        item["status_source"] = "llm"
        item["critical"] = False

        # Parse value and reference range
        val_num, val_unit = parse_numeric_value(str(val_raw))
        low, high, range_unit, has_range = parse_reference_range(str(range_raw))

        # Check B2: Count test unit assumption check
        is_count = is_count_test(param)
        if is_count:
            # If no unit was stated or determined and value < 1000:
            # treat it as thousands, flag unit_assumed = True,
            # mark status "Not Determined" and do not produce critical alert.
            val_clean = clean_number_str(str(val_raw)).lower()
            has_count_unit = bool(re.search(r"(?:cells/cumm|cells/mm3|cells/mm|/cumm|/mm3|/ul|cells/ul|cumm|ul|lakhs?|lacs?|thousands?|10\^?3|10\*3)", val_clean))
            if not has_count_unit and val_num is not None and val_num < 1000:
                item["unit_assumed"] = True
                item["status"] = "Not Determined"
                item["status_source"] = "rule"
                item["critical"] = False
                item["range_source"] = "none"
                item["range_note"] = "Unit was not specified in report; value cannot be verified safely."
                continue

        # Check B3: Sanity conversions when unit IS stated
        param_lower = param.lower()
        if ("hemoglobin" in param_lower or "haemoglobin" in param_lower):
            if val_unit == "g/l" and (not range_unit or range_unit == "g/l"):
                val_num = val_num / 10.0 if val_num is not None else None
                val_unit = "g/dl"
                if range_unit == "g/l":
                    low = low / 10.0 if low is not None else None
                    high = high / 10.0 if high is not None else None
                    range_unit = "g/dl"

        if ("glucose" in param_lower or "sugar" in param_lower or "fbs" in param_lower):
            if val_unit == "mmol/l" and range_unit == "mmol/l":
                val_num = val_num * 18.0 if val_num is not None else None
                val_unit = "mg/dl"
                low = low * 18.0 if low is not None else None
                high = high * 18.0 if high is not None else None
                range_unit = "mg/dl"

        if "creatinine" in param_lower:
            umol_units = ("umol/l", "\u00b5mol/l", "\u03bcmol/l", "mcmol/l")
            if val_unit in umol_units and (not range_unit or range_unit in umol_units):
                val_num = round(val_num / 88.4, 2) if val_num is not None else None
                val_unit = "mg/dl"
                if range_unit in umol_units:
                    low = round(low / 88.4, 2) if low is not None else None
                    high = round(high / 88.4, 2) if high is not None else None
                    range_unit = "mg/dl"
        
        # Default: range came from the report
        range_source = "report_range"

        # Check: Missing range - try standard range fallback
        if not has_range or val_num is None:
            std_low, std_high, std_unit, sex_suffix = lookup_standard_range(
                param, val_num, val_unit, patient_sex
            )
            if std_low is not None or std_high is not None:
                low, high, range_unit = std_low, std_high, std_unit
                range_source = "standard_range" + (f"_{sex_suffix}" if sex_suffix else "")
                
                # if we converted unit internally for glucose, ensure we use the converted val_num
                if (
                    ("glucose" in param_lower or "sugar" in param_lower or "fbs" in param_lower)
                    and val_unit == "mmol/l"
                ):
                    val_num = val_num * 18.0
                    val_unit = "mg/dl"
            else:
                # Cannot validate by rule; retain LLM status
                item["status"] = llm_status
                item["status_source"] = "llm_unverified"
                item["critical"] = (llm_status == "Seriously Abnormal")
                item["range_source"] = "none"
                continue

        # Check: Unit mismatch
        if val_unit and range_unit and not are_units_compatible(val_unit, range_unit):
            logger.info(
                "Unit mismatch for '%s': value unit '%s' vs range unit '%s'. Keeping LLM status.",
                param,
                val_unit,
                range_unit,
            )
            item["status"] = llm_status
            item["status_source"] = "llm"
            item["critical"] = (llm_status == "Seriously Abnormal")
            item["range_source"] = range_source
            continue
            
        item["range_source"] = range_source

        # Add range_note when standard fallback is used
        if range_source.startswith("standard_range"):
            item["range_note"] = get_range_note(language)

        # Rule evaluation
        is_normal = True
        if low is not None and val_num < low:
            is_normal = False
        if high is not None and val_num > high:
            is_normal = False

        if is_normal:
            item["status"] = "Normal"
            item["status_source"] = "rule"
            item["critical"] = False
        else:
            # Check if mildly abnormal or seriously abnormal (critical)
            is_seriously_abnormal, is_crit = is_clinically_critical(param, val_num, low, high)
            if is_seriously_abnormal:
                item["status"] = "Seriously Abnormal"
                item["status_source"] = "rule"
                item["critical"] = is_crit

                # Add critical alert to emergency_signs if not already present
                if is_crit:
                    alert = build_critical_alert(param, str(val_raw), str(range_raw), language)
                    # Only skip if the exact same string already exists, and put rule alerts first
                    if alert not in emergency_signs:
                        emergency_signs.insert(0, alert)
            else:
                item["status"] = "Mildly Abnormal"
                item["status_source"] = "rule"
                item["critical"] = False

    return result
