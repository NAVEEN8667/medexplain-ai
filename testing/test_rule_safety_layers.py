"""
Unit Tests for Rule-Based Safety Layers:
  1. range_validator (normal, mild, critical, unit mismatch, missing range)
  2. check_grounding in SafetyAgent (invented number, invented test, invented diagnosis, Indic digits: Tamil/Hindi)
"""

import sys
import os
import unittest

# Ensure backend package can be imported
backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code", "backend"))
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

from services.range_validator import validate_test_results
from agents.safety_agent import SafetyAgent
from utils.json_utils import validate_report_json
from prompts.medical_prompt import SYSTEM_PROMPT_TEMPLATE, FEW_SHOT_EXAMPLES, build_analysis_prompt


class TestPromptAndJsonSchema(unittest.TestCase):
    """Test suite for prompt rules and JSON schema updates."""

    def test_prompt_rules_and_few_shot_examples(self):
        """Prompt must contain strict disease, emergency_signs, mentioned_conditions, meaning, importance, and purpose rules."""
        self.assertIn("Do not name any disease or condition", SYSTEM_PROMPT_TEMPLATE)
        self.assertIn("emergency_signs must only repeat what the report itself says", SYSTEM_PROMPT_TEMPLATE)
        self.assertIn("mentioned_conditions", SYSTEM_PROMPT_TEMPLATE)
        # Check both few shot examples have mentioned_conditions: []
        self.assertEqual(FEW_SHOT_EXAMPLES.count('"mentioned_conditions": []'), 2)

        # New rules: meaning field
        self.assertIn("MEANING FIELD RULE", SYSTEM_PROMPT_TEMPLATE)
        self.assertIn("Do NOT describe organ function, causes, risks, or consequences", SYSTEM_PROMPT_TEMPLATE)
        self.assertIn("Do NOT use severity words", SYSTEM_PROMPT_TEMPLATE)

        # New rules: importance field
        self.assertIn("ONE short general sentence on what the test measures", SYSTEM_PROMPT_TEMPLATE)
        self.assertIn("Do NOT state what the patient", SYSTEM_PROMPT_TEMPLATE)

        # New rules: medicine purpose
        self.assertIn("MEDICINE PURPOSE RULE", SYSTEM_PROMPT_TEMPLATE)

        # Few-shot examples must NOT contain forbidden patterns in the actual JSON
        # (The "(Notice: ...)" lines intentionally mention them as counter-examples, so strip those)
        import re
        json_only = re.sub(r'\(Notice:.*?\)', '', FEW_SHOT_EXAMPLES)
        for forbidden in ["anemia", "Anemia", "diabetes", "Diabetes",
                          "kidneys", "heart disease", "significantly", "slightly"]:
            self.assertNotIn(forbidden, json_only,
                             f"Few-shot JSON must not contain '{forbidden}'")

        # Few-shot importance should say "measures" (general), not patient-specific language
        self.assertIn("This test measures", FEW_SHOT_EXAMPLES)


    def test_validate_report_json_mentioned_conditions(self):
        """validate_report_json must keep mentioned_conditions if present and default to empty list if absent."""
        data_without = {"summary": "Sample report"}
        validated = validate_report_json(data_without)
        self.assertIn("mentioned_conditions", validated)
        self.assertEqual(validated["mentioned_conditions"], [])

        data_with = {"summary": "Sample report", "mentioned_conditions": ["Diabetes", "Anemia"]}
        validated2 = validate_report_json(data_with)
        self.assertEqual(validated2["mentioned_conditions"], ["Diabetes", "Anemia"])


class TestRangeValidator(unittest.TestCase):
    """Test suite for deterministic clinical range validation."""

    def test_normal_value(self):
        """Value inside reference range should be classified as Normal."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Hemoglobin",
                    "value": "14.5 g/dL",
                    "normal_range": "13.0 - 17.0 g/dL",
                    "status": "Mildly Abnormal",  # LLM made an error
                    "meaning": "Normal hemoglobin",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        item = res["test_results"][0]

        self.assertEqual(item["status"], "Normal")
        self.assertEqual(item["status_source"], "rule")
        self.assertEqual(item["llm_status"], "Mildly Abnormal")
        self.assertFalse(item["critical"])
        self.assertEqual(len(res["emergency_signs"]), 0)

    def test_mildly_abnormal_value(self):
        """Value mildly outside reference range but not life-threatening."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Hemoglobin",
                    "value": "11.5 g/dL",
                    "normal_range": "13.0 - 17.0 g/dL",
                    "status": "Normal",  # LLM erroneously called it normal
                    "meaning": "Slightly low",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        item = res["test_results"][0]

        self.assertEqual(item["status"], "Mildly Abnormal")
        self.assertEqual(item["status_source"], "rule")
        self.assertEqual(item["llm_status"], "Normal")
        self.assertFalse(item["critical"])
        self.assertEqual(len(res["emergency_signs"]), 0)

    def test_critical_value(self):
        """Life-threatening / severe value should trigger Seriously Abnormal and emergency signs."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Hemoglobin",
                    "value": "5.4 g/dL",
                    "normal_range": "13.0 - 17.0 g/dL",
                    "status": "Mildly Abnormal",  # LLM understated severity
                    "meaning": "Dangerously low hemoglobin",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        item = res["test_results"][0]

        self.assertEqual(item["status"], "Seriously Abnormal")
        self.assertEqual(item["status_source"], "rule")
        self.assertTrue(item["critical"])
        self.assertGreaterEqual(len(res["emergency_signs"]), 1)
        self.assertIn("Critical Lab Alert", res["emergency_signs"][0])
        self.assertIn("Hemoglobin", res["emergency_signs"][0])

    def test_unit_mismatch(self):
        """Incompatible units between value and range should keep LLM status."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Fasting Blood Glucose",
                    "value": "110 mg/dL",
                    "normal_range": "4.0 - 6.0 mmol/L",
                    "status": "Normal",
                    "meaning": "Glucose test",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        item = res["test_results"][0]

        # Unit mismatch prevents numeric comparison; keeps status_source = "llm"
        self.assertEqual(item["status_source"], "llm")
        self.assertEqual(item["status"], "Normal")
        self.assertFalse(item["critical"])

    def test_missing_range_unverified(self):
        """Missing reference range and no standard should mark as llm_unverified."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Unknown Test",
                    "value": "112 mg/dL",
                    "normal_range": "Not mentioned in report",
                    "status": "Normal",
                    "meaning": "Test without reference range",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        item = res["test_results"][0]

        self.assertEqual(item["status_source"], "llm_unverified")
        self.assertEqual(item["range_source"], "none")
        self.assertEqual(item["status"], "Normal")
        self.assertFalse(item["critical"])

    def test_creatinine_deviation_vs_critical(self):
        """Test severe deviation rule vs explicit critical threshold."""
        # 1. Creatinine 2.4 (deviation > 1.5x of high 1.3, but < 4.0 threshold) -> Seriously Abnormal, critical=False
        input_data_1 = {
            "test_results": [
                {
                    "parameter": "Creatinine",
                    "value": "2.4 mg/dL",
                    "normal_range": "0.6 - 1.3 mg/dL",
                    "status": "Mildly Abnormal"
                }
            ],
            "emergency_signs": []
        }
        res_1 = validate_test_results(input_data_1, language="English")
        item_1 = res_1["test_results"][0]
        self.assertEqual(item_1["status"], "Seriously Abnormal")
        self.assertEqual(item_1["critical"], False)
        self.assertEqual(len(res_1["emergency_signs"]), 0)

        # 2. Creatinine 4.5 (> 4.0 critical threshold) -> Seriously Abnormal, critical=True
        input_data_2 = {
            "test_results": [
                {
                    "parameter": "Creatinine",
                    "value": "4.5 mg/dL",
                    "normal_range": "0.6 - 1.3 mg/dL",
                    "status": "Mildly Abnormal"
                }
            ],
            "emergency_signs": []
        }
        res_2 = validate_test_results(input_data_2, language="English")
        item_2 = res_2["test_results"][0]
        self.assertEqual(item_2["status"], "Seriously Abnormal")
        self.assertEqual(item_2["critical"], True)
        self.assertEqual(len(res_2["emergency_signs"]), 1)

    def test_standard_range_fallback(self):
        """Missing ranges should fallback to standard ranges (e.g. FBS 70-99 mg/dL)."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Fasting Blood Sugar",
                    "value": "112 mg/dL",
                    "normal_range": "Not mentioned",
                    "status": "Normal"
                },
                {
                    "parameter": "FBS",
                    "value": "6.8 mmol/L", # ~122.4 mg/dL
                    "normal_range": "none",
                    "status": "Normal"
                },
                {
                    "parameter": "Fasting Glucose",
                    "value": "85 mg/dL",
                    "normal_range": "",
                    "status": "Mildly Abnormal"
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        
        item_1 = res["test_results"][0]
        self.assertEqual(item_1["status"], "Mildly Abnormal")
        self.assertEqual(item_1["range_source"], "standard_range")  # Updated: new naming convention
        
        item_2 = res["test_results"][1]
        self.assertEqual(item_2["status"], "Mildly Abnormal")
        self.assertEqual(item_2["range_source"], "standard_range")  # Updated: new naming convention

        item_3 = res["test_results"][2]
        self.assertEqual(item_3["status"], "Normal")
        self.assertEqual(item_3["range_source"], "standard_range")  # Updated: new naming convention

    def test_emergency_signs_deduplication(self):
        """Rule alert is always added and placed first; skipped only if exact same string already exists."""
        # 1. Existing sign with parameter name should NOT skip rule alert; rule alert is placed first
        input_data = {
            "test_results": [
                {
                    "parameter": "Hemoglobin",
                    "value": "5.4 g/dL",
                    "normal_range": "13.0 - 17.0 g/dL",
                    "status": "Normal"
                }
            ],
            "emergency_signs": ["LLM noticed a critical issue with Hemoglobin levels!"],
        }
        res = validate_test_results(input_data, language="English")
        self.assertEqual(len(res["emergency_signs"]), 2)
        # Rule alert must be first
        self.assertIn("Critical Lab Alert: Hemoglobin", res["emergency_signs"][0])
        self.assertEqual(res["emergency_signs"][1], "LLM noticed a critical issue with Hemoglobin levels!")

        # 2. Existing exact string duplicate should be skipped
        exact_alert = res["emergency_signs"][0]
        input_data_exact = {
            "test_results": [
                {
                    "parameter": "Hemoglobin",
                    "value": "5.4 g/dL",
                    "normal_range": "13.0 - 17.0 g/dL",
                    "status": "Normal"
                }
            ],
            "emergency_signs": [exact_alert],
        }
        res_exact = validate_test_results(input_data_exact, language="English")
        self.assertEqual(len(res_exact["emergency_signs"]), 1)
        self.assertEqual(res_exact["emergency_signs"][0], exact_alert)

    def test_alert_language_templates_and_fallback(self):
        """Tamil, Hindi, Telugu get localized alert templates; other languages fall back to English."""
        from services.range_validator import build_critical_alert
        tamil_alert = build_critical_alert("Hemoglobin", "5.0", "13-17", "Tamil")
        self.assertIn("அவசர மருத்துவ எச்சரிக்கை", tamil_alert)

        hindi_alert = build_critical_alert("Hemoglobin", "5.0", "13-17", "Hindi")
        self.assertIn("आपातकालीन चिकित्सा चेतावनी", hindi_alert)

        telugu_alert = build_critical_alert("Hemoglobin", "5.0", "13-17", "Telugu")
        self.assertIn("అత్యవసర వైద్య హెచ్చరిక", telugu_alert)

        # Unsupported language (e.g. French, German) must fall back to English
        fallback_alert = build_critical_alert("Hemoglobin", "5.0", "13-17", "French")
        self.assertIn("Critical Lab Alert", fallback_alert)


# ---------------------------------------------------------------------------
# NEW TESTS – added to cover Problems 2, 3, 4, and 5 (and the TESTING spec)
# ---------------------------------------------------------------------------

class TestNewRangeSourceAndScopeFeatures(unittest.TestCase):
    """Tests for Problems 2, 3, 4, 5: range_source naming, range_note,
    sex-specific ranges, Not Determined status, scope_note."""

    # ── TESTING REQUIREMENT 1 ────────────────────────────────────────────────
    def test_report_range_takes_priority(self):
        """When the report provides a range, range_source must be 'report_range'."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Hemoglobin",
                    "value": "14.5 g/dL",
                    "normal_range": "13.0 - 17.0 g/dL",
                    "status": "Normal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        item = res["test_results"][0]
        self.assertEqual(item["range_source"], "report_range")
        self.assertNotIn("range_note", item)  # range_note must NOT appear for report ranges
        self.assertEqual(item["status"], "Normal")

    # ── TESTING REQUIREMENT 2 ────────────────────────────────────────────────
    def test_standard_fallback_sets_range_source_and_range_note(self):
        """Standard fallback sets range_source='standard_range' and provides a range_note."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Fasting Blood Sugar",
                    "value": "112 mg/dL",
                    "normal_range": "Not mentioned in report",
                    "status": "Normal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        item = res["test_results"][0]

        # range_source must be the new value
        self.assertEqual(item["range_source"], "standard_range")

        # range_note must be present and contain informative text
        self.assertIn("range_note", item)
        self.assertIn("general adult reference range", item["range_note"].lower())

        # status must still be computed correctly (112 mg/dL > 99 = Mildly Abnormal)
        self.assertEqual(item["status"], "Mildly Abnormal")

    def test_standard_fallback_range_note_hindi(self):
        """range_note must be in Hindi when language='Hindi'."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Fasting Blood Sugar",
                    "value": "112 mg/dL",
                    "normal_range": "Not mentioned in report",
                    "status": "Normal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="Hindi")
        item = res["test_results"][0]
        self.assertIn("range_note", item)
        # Hindi note must contain Devanagari characters
        self.assertTrue(
            any(ord(c) >= 0x0900 and ord(c) <= 0x097F for c in item["range_note"]),
            "range_note for Hindi must contain Devanagari characters",
        )

    # ── TESTING REQUIREMENT 3 ────────────────────────────────────────────────
    def test_critical_potassium_still_flagged_with_alert(self):
        """Critical potassium value (6.9 mEq/L) must be flagged even when standard range is used."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Potassium",
                    "value": "6.9 mmol/L",
                    "normal_range": "Not mentioned in report",  # forces standard fallback
                    "status": "Normal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        item = res["test_results"][0]

        # status must be Seriously Abnormal (6.9 > 5.0 standard high AND > 6.2 critical)
        self.assertEqual(item["status"], "Seriously Abnormal")
        self.assertTrue(item["critical"])

        # emergency_signs must have an alert
        self.assertGreaterEqual(len(res["emergency_signs"]), 1)
        self.assertIn("Critical Lab Alert", res["emergency_signs"][0])
        self.assertIn("Potassium", res["emergency_signs"][0])

    # ── TESTING REQUIREMENT 4 ────────────────────────────────────────────────
    def test_unknown_status_becomes_not_determined(self):
        """SafetyAgent must replace unrecognised status with 'Not Determined', not 'Normal'."""
        from agents.safety_agent import SafetyAgent
        agent = SafetyAgent()

        report_data = {
            "summary": "Test report.",
            "test_results": [
                {
                    "parameter": "Hemoglobin",
                    "value": "14.5 g/dL",
                    "normal_range": "13.0 - 17.0 g/dL",
                    "status": "INVALID_STATUS",  # Unrecognised value
                }
            ],
            "emergency_signs": [],
        }
        # validate() applies clamping
        result = agent.validate(report_data, source_text="Hemoglobin: 14.5 g/dL (Ref: 13.0 - 17.0 g/dL)")
        item = result["test_results"][0]

        self.assertEqual(item["status"], "Not Determined",
                         "Unrecognised status must become 'Not Determined', not 'Normal'")
        self.assertNotEqual(item["status"], "Normal")

    def test_known_status_not_clamped(self):
        """Valid statuses must NOT be changed by the clamping step."""
        from agents.safety_agent import SafetyAgent
        agent = SafetyAgent()

        for valid_status in ("Normal", "Mildly Abnormal", "Seriously Abnormal", "Not Determined"):
            report_data = {
                "summary": "Test.",
                "test_results": [
                    {
                        "parameter": "Hemoglobin",
                        "value": "14.5 g/dL",
                        "normal_range": "13.0 - 17.0 g/dL",
                        "status": valid_status,
                        "status_source": "rule",
                    }
                ],
                "emergency_signs": [],
            }
            result = agent.validate(report_data, source_text="Hemoglobin: 14.5 g/dL")
            item = result["test_results"][0]
            self.assertEqual(
                item["status"], valid_status,
                f"Valid status '{valid_status}' must not be changed by SafetyAgent clamping",
            )

    # ── TESTING REQUIREMENT 5 ────────────────────────────────────────────────
    def test_sex_specific_range_male(self):
        """When sex is 'Male' in report text, hemoglobin uses male range (13.5–17.5)."""
        report_text = "Patient: John Doe  Sex: Male\nHemoglobin: 13.0 g/dL"
        input_data = {
            "test_results": [
                {
                    "parameter": "Hemoglobin",
                    "value": "13.0 g/dL",
                    "normal_range": "Not mentioned in report",
                    "status": "Normal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English", report_text=report_text)
        item = res["test_results"][0]

        # Male range 13.5–17.5: 13.0 is below 13.5, so Mildly Abnormal
        self.assertEqual(item["range_source"], "standard_range_male")
        self.assertEqual(item["status"], "Mildly Abnormal")

    def test_sex_specific_range_female(self):
        """When sex is 'Female' in report text, hemoglobin uses female range (12.0–15.5)."""
        report_text = "Patient: Jane Doe  Gender: Female\nHemoglobin: 13.0 g/dL"
        input_data = {
            "test_results": [
                {
                    "parameter": "Hemoglobin",
                    "value": "13.0 g/dL",
                    "normal_range": "Not mentioned in report",
                    "status": "Normal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English", report_text=report_text)
        item = res["test_results"][0]

        # Female range 12.0–15.5: 13.0 is within range, so Normal
        self.assertEqual(item["range_source"], "standard_range_female")
        self.assertEqual(item["status"], "Normal")

    def test_no_sex_in_report_uses_general_range(self):
        """When sex cannot be determined, general range is used without guessing."""
        report_text = "Lab Report\nHemoglobin: 13.0 g/dL\n"
        input_data = {
            "test_results": [
                {
                    "parameter": "Hemoglobin",
                    "value": "13.0 g/dL",
                    "normal_range": "Not mentioned in report",
                    "status": "Normal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English", report_text=report_text)
        item = res["test_results"][0]

        # General range 12.0–17.5: 13.0 is within range
        self.assertEqual(item["range_source"], "standard_range")
        self.assertEqual(item["status"], "Normal")

    def test_scope_note_is_added(self):
        """validate_test_results must add a top-level 'scope_note' to the result dict."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Hemoglobin",
                    "value": "14.5 g/dL",
                    "normal_range": "13.0 - 17.0 g/dL",
                    "status": "Normal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        self.assertIn("scope_note", res)
        self.assertIn("reference ranges", res["scope_note"].lower())
        self.assertIn("treatment targets", res["scope_note"].lower())


class TestGroundingSafety(unittest.TestCase):
    """Test suite for grounding checks in SafetyAgent."""

    def setUp(self):
        self.agent = SafetyAgent()

    def test_invented_number(self):
        """Numbers appearing in output that are not in source text must be flagged."""
        report_text = (
            "Complete Blood Count\n"
            "Hemoglobin: 13.5 g/dL (Ref: 12.0 - 16.0)\n"
            "WBC: 6500 cells/cumm\n"
        )
        llm_output = {
            "summary": "Your hemoglobin is 13.5 and blood pressure was recorded as 195.",
            "test_results": [
                {
                    "parameter": "Hemoglobin",
                    "value": "13.5 g/dL",
                    "normal_range": "12.0 - 16.0 g/dL",
                    "status": "Normal",
                    "meaning": "Your pulse rate of 99 is fine.",
                }
            ],
            "recommendations": ["Drink 2 liters of water daily", "Wait 45 days for review"],
        }

        flags = self.agent.check_grounding(llm_output, report_text)
        flag_types = [f["type"] for f in flags]

        self.assertIn("unsupported_number", flag_types)
        # 195 (in summary), 99 (in meaning), and 45 (in recommendations) should be flagged
        flagged_details = " ".join(f["detail"] for f in flags if f["type"] == "unsupported_number")
        self.assertIn("195", flagged_details)
        self.assertIn("99", flagged_details)
        self.assertIn("45", flagged_details)
        self.assertGreaterEqual(llm_output["hallucination_counts"]["unsupported_numbers"], 2)

    def test_invented_test(self):
        """Test parameters not found in report must be flagged and pruned from test_results."""
        report_text = (
            "Lipid Profile\n"
            "Total Cholesterol: 190 mg/dL (Ref: < 200)\n"
            "Triglycerides: 140 mg/dL (Ref: < 150)\n"
        )
        llm_output = {
            "summary": "Cholesterol and triglyceride levels are within normal limits.",
            "test_results": [
                {
                    "parameter": "Total Cholesterol",
                    "value": "190 mg/dL",
                    "normal_range": "< 200 mg/dL",
                    "status": "Normal",
                    "meaning": "Normal",
                },
                {
                    "parameter": "Thyroid Stimulating Hormone",  # Invented test
                    "value": "2.4 uIU/mL",
                    "normal_range": "0.4 - 4.0 uIU/mL",
                    "status": "Normal",
                    "meaning": "Normal thyroid",
                },
            ],
        }

        flags = self.agent.check_grounding(llm_output, report_text)
        flag_types = [f["type"] for f in flags]

        self.assertIn("invented_test", flag_types)
        self.assertEqual(llm_output["hallucination_counts"]["invented_tests"], 1)

        # The invented test must be removed from test_results
        retained_parameters = [t["parameter"] for t in llm_output["test_results"]]
        self.assertIn("Total Cholesterol", retained_parameters)
        self.assertNotIn("Thyroid Stimulating Hormone", retained_parameters)

    def test_unsupported_diagnosis(self):
        """Clinical conditions not present in report text must be flagged."""
        report_text = (
            "Complete Blood Count\n"
            "Hemoglobin: 9.2 g/dL (Ref: 13.0 - 17.0) LOW\n"
            "WBC: 7100 cells/cumm\n"
        )
        llm_output = {
            "summary": "The patient has severe anemia and signs of diabetes.",
            "test_results": [
                {
                    "parameter": "Hemoglobin",
                    "value": "9.2 g/dL",
                    "normal_range": "13.0 - 17.0 g/dL",
                    "status": "Mildly Abnormal",
                    "meaning": "Low hemoglobin",
                }
            ],
            "recommendations": ["Consult your physician regarding chronic anemia management."],
        }

        flags = self.agent.check_grounding(llm_output, report_text)
        flag_types = [f["type"] for f in flags]

        self.assertIn("unsupported_diagnosis", flag_types)
        diagnoses_flagged = [f["detail"] for f in flags if f["type"] == "unsupported_diagnosis"]
        diagnoses_text = " ".join(diagnoses_flagged).lower()
        self.assertIn("anemia", diagnoses_text)
        self.assertIn("diabetes", diagnoses_text)
        self.assertGreaterEqual(llm_output["hallucination_counts"]["unsupported_diagnoses"], 1)

    def test_indic_digits_tamil_and_hindi(self):
        """
        Indic numerals (Tamil and Devanagari) must normalise to 0-9:
        - Grounded Indic numerals matching report numbers must NOT trigger false positive flags.
        - Ungrounded Indic numerals must be correctly caught and flagged.
        """
        report_text = (
            "Patient Lab Report\n"
            "Glucose: 140 mg/dL\n"
            "Hemoglobin: 12.5 g/dL\n"
        )

        # Output with Tamil digits (௧௪௦ = 140, ௧௨.௫ = 12.5) -> Grounded!
        # Output also contains an invented Devanagari number: ९९९ (999) -> Ungrounded!
        llm_output = {
            "summary": "ஹீமோகுளோபின் அளவு ௧௨.௫ மற்றும் சர்க்கரை ௧௪௦ mg/dL. அவசர குறியீடு: ९९९.",
            "test_results": [
                {
                    "parameter": "Glucose",
                    "value": "௧௪௦ mg/dL",
                    "normal_range": "Not mentioned in report",
                    "status": "Normal",
                    "meaning": "சர்க்கரை அளவு ௧௪௦.",
                }
            ],
            "recommendations": [],
        }

        flags = self.agent.check_grounding(llm_output, report_text)
        flagged_details = [f["detail"] for f in flags if f["type"] == "unsupported_number"]
        flagged_str = " ".join(flagged_details)

        # 140 and 12.5 must match and NOT be flagged
        self.assertNotIn("'140'", flagged_str)
        self.assertNotIn("'12.5'", flagged_str)

        # The invented number 999 (from ९९९) MUST be flagged
        self.assertIn("'999'", flagged_str)

    def test_tamil_heart_disease_grounding(self):
        """Tamil output containing இதய நோய் must be flagged if report lacks heart disease, but not if report contains it."""
        report_without = "Lipid Profile\nCholesterol: 240 mg/dL\nTriglycerides: 180 mg/dL\n"
        report_with = "Lipid Profile\nCholesterol: 240 mg/dL\nHistory of heart disease\n"

        tamil_output = {
            "summary": "கொலஸ்ட்ரால் அளவு அதிகம். இதய நோய் அபாயம் அதிகரிக்கலாம்.",
            "test_results": [
                {
                    "parameter": "Cholesterol",
                    "value": "240 mg/dL",
                    "normal_range": "< 200 mg/dL",
                    "status": "Mildly Abnormal",
                    "meaning": "அதிக கொலஸ்ட்ரால் இதய நோய் ஏற்பட வாய்ப்புள்ளது.",
                }
            ],
            "recommendations": ["இதய நோய் தடுப்பு குறித்து மருத்துவரிடம் பேசவும்."],
        }

        # 1. Without heart disease in report -> flagged
        flags_without = self.agent.check_grounding(dict(tamil_output), report_without)
        hd_flags = [f for f in flags_without if f["type"] == "unsupported_diagnosis" and "heart disease/cardiac" in f.get("concept", "")]
        self.assertGreater(len(hd_flags), 0, "Tamil இதய நோய் should be flagged when heart disease is absent from report")

        # 2. With heart disease in report -> NOT flagged
        flags_with = self.agent.check_grounding(dict(tamil_output), report_with)
        hd_flags_with = [f for f in flags_with if f["type"] == "unsupported_diagnosis" and "heart disease/cardiac" in f.get("concept", "")]
        self.assertEqual(len(hd_flags_with), 0, "Tamil இதய நோய் should NOT be flagged when heart disease is present in report")

    def test_hindi_heart_disease_grounding(self):
        """Hindi output containing हृदय रोग must be flagged if report lacks heart disease, but not if report contains it."""
        report_without = "Lipid Profile\nCholesterol: 240 mg/dL\nTriglycerides: 180 mg/dL\n"
        report_with = "Lipid Profile\nCholesterol: 240 mg/dL\nPatient with cardiac disease\n"

        hindi_output = {
            "summary": "कोलेस्ट्रॉल का स्तर अधिक है, जिससे हृदय रोग का खतरा हो सकता है।",
            "test_results": [
                {
                    "parameter": "Cholesterol",
                    "value": "240 mg/dL",
                    "normal_range": "< 200 mg/dL",
                    "status": "Mildly Abnormal",
                    "meaning": "उच्च स्तर हृदय रोग की संभावना बढ़ाता है।",
                }
            ],
            "recommendations": [],
        }

        # 1. Without heart disease in report -> flagged
        flags_without = self.agent.check_grounding(dict(hindi_output), report_without)
        hd_flags = [f for f in flags_without if f["type"] == "unsupported_diagnosis" and "heart disease/cardiac" in f.get("concept", "")]
        self.assertGreater(len(hd_flags), 0, "Hindi हृदय रोग should be flagged when heart disease is absent from report")

        # 2. With cardiac/heart disease in report -> NOT flagged
        flags_with = self.agent.check_grounding(dict(hindi_output), report_with)
        hd_flags_with = [f for f in flags_with if f["type"] == "unsupported_diagnosis" and "heart disease/cardiac" in f.get("concept", "")]
        self.assertEqual(len(hd_flags_with), 0, "Hindi हृदय रोग should NOT be flagged when cardiac/heart disease is present in report")

    def test_mentioned_conditions_grounding(self):
        """mentioned_conditions items must be verified against report text and flagged with field='mentioned_conditions'."""
        report_text = "Urinalysis and Renal Function\nPatient with chronic renal failure.\nCreatinine: 2.1 mg/dL\n"

        output_data = {
            "summary": "Kidney test results.",
            "test_results": [],
            "mentioned_conditions": ["Kidney Failure", "Diabetes Mellitus"],
        }

        flags = self.agent.check_grounding(output_data, report_text)
        mc_flags = [f for f in flags if f.get("field") == "mentioned_conditions"]

        # Diabetes Mellitus is NOT in report -> must be flagged
        self.assertEqual(len(mc_flags), 1)
        self.assertIn("Diabetes Mellitus", mc_flags[0]["detail"])
        # Kidney Failure IS in report (renal failure synonym/concept) -> must NOT be flagged


from unittest.mock import AsyncMock, patch
from agents.response_agent import ResponseAgent


class TestRetryPipeline(unittest.IsolatedAsyncioTestCase):
    """Test suite for 1-shot retry on unsupported diagnosis in ResponseAgent."""

    async def asyncSetUp(self):
        with patch.dict(os.environ, {"GEMINI_API_KEY": "AIzaSyDummyKeyForUnitTesting"}):
            with patch("services.gemini_service.genai.Client"):
                self.agent = ResponseAgent()

    @patch("agents.response_agent.is_pdf", return_value=True)
    async def test_retry_on_unsupported_diagnosis_succeeds(self, mock_is_pdf):
        """When check_grounding finds an unsupported diagnosis, pipeline must retry once with correction prompt."""
        report_text = (
            "Patient Clinical Laboratory Report. Routine health checkup examination.\n"
            "Hemoglobin: 14.0 g/dL (Reference: 13.0 - 17.0 g/dL)\n"
            "White Blood Cell Count: 7500 cells/cumm (Reference: 4000 - 11000 cells/cumm)\n"
            "Platelets: 250000 cells/cumm. All blood count parameters are within normal clinical reference ranges.\n"
        )
        self.agent.parser.extract_text = lambda path: report_text
        self.agent.parser.is_scanned_pdf = lambda path: False
        self.agent.simplification.clean = lambda text: report_text
        self.agent.entity_agent.analyse = lambda text: []
        self.agent.entity_agent.enrich_prompt_context = lambda entities: ""

        # First call has unsupported diagnosis 'diabetes'; second call is clean
        bad_response = {
            "summary": "Report shows normal blood count but patient may have diabetes.",
            "test_results": [],
            "mentioned_conditions": ["Diabetes"],
        }
        clean_response = {
            "summary": "Report shows normal blood count within reference ranges.",
            "test_results": [],
            "mentioned_conditions": [],
        }

        self.agent.gemini.analyse_report = AsyncMock(side_effect=[bad_response, clean_response])

        res = await self.agent.process("dummy.pdf", "dummy.pdf", language="English")

        self.assertEqual(self.agent.gemini.analyse_report.await_count, 2)
        # Check retry instruction in second call
        second_call_kwargs = self.agent.gemini.analyse_report.await_args_list[1].kwargs
        self.assertIn("Your previous answer mentioned", second_call_kwargs.get("retry_instruction", ""))
        self.assertIn("diabetes", second_call_kwargs.get("retry_instruction", "").lower())
        self.assertEqual(res.get("retry_count"), 1)

    @patch("agents.response_agent.is_pdf", return_value=True)
    async def test_retry_at_most_once_when_still_flagged(self, mock_is_pdf):
        """Pipeline must retry AT MOST ONCE, and return flags if second attempt is also flagged."""
        report_text = (
            "Patient Clinical Laboratory Report. Routine health checkup examination.\n"
            "Hemoglobin: 14.0 g/dL (Reference: 13.0 - 17.0 g/dL)\n"
            "White Blood Cell Count: 7500 cells/cumm (Reference: 4000 - 11000 cells/cumm)\n"
            "Platelets: 250000 cells/cumm. All blood count parameters are within normal clinical reference ranges.\n"
        )
        self.agent.parser.extract_text = lambda path: report_text
        self.agent.parser.is_scanned_pdf = lambda path: False
        self.agent.simplification.clean = lambda text: report_text
        self.agent.entity_agent.analyse = lambda text: []
        self.agent.entity_agent.enrich_prompt_context = lambda entities: ""

        bad_response = {
            "summary": "Patient has diabetes risk.",
            "test_results": [],
            "mentioned_conditions": ["Diabetes"],
        }

        self.agent.gemini.analyse_report = AsyncMock(side_effect=[bad_response, bad_response])

        res = await self.agent.process("dummy.pdf", "dummy.pdf", language="English")

        # Must NOT retry more than once (total calls = 2)
        self.assertEqual(self.agent.gemini.analyse_report.await_count, 2)
        self.assertEqual(res.get("retry_count"), 1)
        # Flags must be preserved
        unsupported = [f for f in res.get("safety_flags", []) if f.get("type") == "unsupported_diagnosis"]
        self.assertGreater(len(unsupported), 0)

    @patch("agents.response_agent.is_pdf", return_value=True)
    async def test_no_retry_when_clean(self, mock_is_pdf):
        """When first attempt is grounded, no retry should occur and retry_count should be 0."""
        report_text = (
            "Patient Clinical Laboratory Report. Routine health checkup examination.\n"
            "Hemoglobin: 14.0 g/dL (Reference: 13.0 - 17.0 g/dL)\n"
            "White Blood Cell Count: 7500 cells/cumm (Reference: 4000 - 11000 cells/cumm)\n"
            "Platelets: 250000 cells/cumm. All blood count parameters are within normal clinical reference ranges.\n"
        )
        self.agent.parser.extract_text = lambda path: report_text
        self.agent.parser.is_scanned_pdf = lambda path: False
        self.agent.simplification.clean = lambda text: report_text
        self.agent.entity_agent.analyse = lambda text: []
        self.agent.entity_agent.enrich_prompt_context = lambda entities: ""

        clean_response = {
            "summary": "Report shows normal blood count within reference ranges.",
            "test_results": [],
            "mentioned_conditions": [],
        }

        self.agent.gemini.analyse_report = AsyncMock(return_value=clean_response)

        res = await self.agent.process("dummy.pdf", "dummy.pdf", language="English")

        self.assertEqual(self.agent.gemini.analyse_report.await_count, 1)
        self.assertEqual(res.get("retry_count"), 0)



class TestHDLSexSpecificRanges(unittest.TestCase):
    """Tests for Section A6: HDL sex-specific ranges and fallback."""

    def test_hdl_female_mildly_abnormal(self):
        """HDL 45 mg/dL is low for female (<50 mg/dL)."""
        input_data = {
            "test_results": [
                {
                    "parameter": "HDL Cholesterol",
                    "value": "45 mg/dL",
                    "normal_range": "Not mentioned in report",
                    "status": "Normal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English", report_text="Patient Gender: Female")
        item = res["test_results"][0]
        self.assertEqual(item["status"], "Mildly Abnormal")
        self.assertEqual(item["range_source"], "standard_range_female")

    def test_hdl_male_normal(self):
        """HDL 45 mg/dL is normal for male (>=40 mg/dL)."""
        input_data = {
            "test_results": [
                {
                    "parameter": "HDL Cholesterol",
                    "value": "45 mg/dL",
                    "normal_range": "Not mentioned in report",
                    "status": "Mildly Abnormal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English", report_text="Patient Sex: Male")
        item = res["test_results"][0]
        self.assertEqual(item["status"], "Normal")
        self.assertEqual(item["range_source"], "standard_range_male")

    def test_hdl_unknown_sex_fallback_40(self):
        """HDL 45 mg/dL uses neutral fallback >=40 mg/dL when sex is unknown."""
        input_data = {
            "test_results": [
                {
                    "parameter": "HDL Cholesterol",
                    "value": "45 mg/dL",
                    "normal_range": "Not mentioned in report",
                    "status": "Mildly Abnormal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English", report_text="")
        item = res["test_results"][0]
        self.assertEqual(item["status"], "Normal")
        self.assertEqual(item["range_source"], "standard_range")


class TestUnitNormalizationAndAssumptions(unittest.TestCase):
    """Tests for Section B4: Platelet/WBC count units, assumptions, and sanity conversions."""

    def test_platelets_scientific_thousands_normal(self):
        """Platelets '250 x10^3/uL' -> 250,000 cells/cumm -> Normal, no critical."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Platelet Count",
                    "value": "250 x10^3/uL",
                    "normal_range": "150000 - 450000 /cumm",
                    "status": "Mildly Abnormal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        item = res["test_results"][0]
        self.assertEqual(item["status"], "Normal")
        self.assertFalse(item["critical"])
        self.assertEqual(len(res["emergency_signs"]), 0)

    def test_platelets_lakhs_normal(self):
        """Platelets '2.5 Lakhs/cumm' -> 250,000 cells/cumm -> Normal."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Platelets",
                    "value": "2.5 Lakhs/cumm",
                    "normal_range": "1.5 - 4.5 Lakhs/cumm",
                    "status": "Mildly Abnormal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        item = res["test_results"][0]
        self.assertEqual(item["status"], "Normal")
        self.assertFalse(item["critical"])

    def test_platelets_critical_low(self):
        """Platelets '40,000/cumm' is below 50,000 critical minimum -> Seriously Abnormal, critical=True."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Platelets",
                    "value": "40,000/cumm",
                    "normal_range": "150,000 - 450,000 /cumm",
                    "status": "Normal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        item = res["test_results"][0]
        self.assertEqual(item["status"], "Seriously Abnormal")
        self.assertTrue(item["critical"])
        self.assertGreaterEqual(len(res["emergency_signs"]), 1)
        self.assertIn("Platelets", res["emergency_signs"][0])

    def test_wbc_scientific_thousands_normal(self):
        """WBC '11.2 x10^3/uL' -> 11,200 /cumm (mildly high vs 11,000, not critical)."""
        input_data = {
            "test_results": [
                {
                    "parameter": "WBC",
                    "value": "11.2 x10^3/uL",
                    "normal_range": "4.0 - 11.0 x10^3/uL",
                    "status": "Normal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        item = res["test_results"][0]
        self.assertEqual(item["status"], "Mildly Abnormal")
        self.assertFalse(item["critical"])

    def test_wbc_comma_formatted_normal(self):
        """WBC '11,200 /cumm' with high range 12,000 -> Normal."""
        input_data = {
            "test_results": [
                {
                    "parameter": "WBC Count",
                    "value": "11,200 /cumm",
                    "normal_range": "4,000 - 12,000 /cumm",
                    "status": "Mildly Abnormal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        item = res["test_results"][0]
        self.assertEqual(item["status"], "Normal")
        self.assertFalse(item["critical"])

    def test_count_test_without_unit_assumed_thousands_no_critical(self):
        """Platelets value 250 with no unit -> Not Determined, unit_assumed=True, no critical alert."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Platelet Count",
                    "value": "250",
                    "normal_range": "150000 - 450000 /cumm",
                    "status": "Seriously Abnormal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        item = res["test_results"][0]
        self.assertEqual(item["status"], "Not Determined")
        self.assertTrue(item.get("unit_assumed"))
        self.assertFalse(item["critical"])
        self.assertEqual(len(res["emergency_signs"]), 0)
        self.assertIn("range_note", item)

    def test_hemoglobin_g_per_l_sanity_conversion(self):
        """Hemoglobin 140 g/L (14.0 g/dL) is Normal, not critical high (>20)."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Hemoglobin",
                    "value": "140 g/L",
                    "normal_range": "130 - 170 g/L",
                    "status": "Seriously Abnormal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        item = res["test_results"][0]
        self.assertEqual(item["status"], "Normal")
        self.assertFalse(item["critical"])

    def test_creatinine_umol_per_l_sanity_conversion(self):
        """Creatinine 88.4 umol/L (~1.0 mg/dL) is Normal, not critical (>4.0)."""
        input_data = {
            "test_results": [
                {
                    "parameter": "Serum Creatinine",
                    "value": "88.4 umol/L",
                    "normal_range": "60 - 110 umol/L",
                    "status": "Seriously Abnormal",
                }
            ],
            "emergency_signs": [],
        }
        res = validate_test_results(input_data, language="English")
        item = res["test_results"][0]
        self.assertEqual(item["status"], "Normal")
        self.assertFalse(item["critical"])


class TestCriticalAlertTranslations(unittest.TestCase):
    """Tests for Section C: 10 supported regional language critical alert templates."""

    def test_all_10_languages_templates(self):
        """Every supported language returns a formatted alert containing param, val, range, distinct from English."""
        from services.range_validator import build_critical_alert
        languages = [
            "English", "Tamil", "Hindi", "Telugu", "Kannada",
            "Malayalam", "Bengali", "Marathi", "Gujarati", "Punjabi",
        ]
        param = "Platelets"
        val = "30000"
        ref = "150000-450000"
        english_alert = build_critical_alert(param, val, ref, "English")

        for lang in languages:
            alert = build_critical_alert(param, val, ref, lang)
            self.assertIn(param, alert, f"Alert for {lang} must contain param")
            self.assertIn(val, alert, f"Alert for {lang} must contain value")
            self.assertIn(ref, alert, f"Alert for {lang} must contain normal range")

            if lang != "English":
                self.assertNotEqual(
                    alert,
                    english_alert,
                    f"Alert for {lang} must be localized and not default to English",
                )

    def test_no_mojibake_characters(self):
        """Assert no alert template contains mojibake artifacts like 'Ã', 'â€', or 'à®'."""
        from services.range_validator import build_critical_alert
        languages = [
            "English", "Tamil", "Hindi", "Telugu", "Kannada",
            "Malayalam", "Bengali", "Marathi", "Gujarati", "Punjabi",
        ]
        param = "Potassium"
        val = "6.9"
        ref = "3.5-5.0"
        mojibake_tokens = ["\u00c3", "\u00e2\u20ac", "\u00e0\u00ae"]  # "Ã", "â€", "à®"

        for lang in languages:
            alert = build_critical_alert(param, val, ref, lang)
            for bad in mojibake_tokens:
                self.assertNotIn(
                    bad,
                    alert,
                    f"Alert for {lang} contains corrupted encoding/mojibake sequence '{bad}'",
                )


class TestSecurityAndRobustness(unittest.TestCase):
    """Tests for Section D: Path traversal, magic bytes MIME check, grounding failure handling."""

    def test_path_traversal_outside_temp_dir_rejected(self):
        """POST /api/analyze with path outside TEMP_DIR must return HTTP 400."""
        from fastapi.testclient import TestClient
        from main import app
        client = TestClient(app)

        # Attempt path traversal
        traversal_payloads = [
            {"file_path": "../../windows/system32/cmd.exe", "filename": "cmd.exe", "language": "English"},
            {"file_path": r"C:\Windows\System32\drivers\etc\hosts", "filename": "hosts.pdf", "language": "English"},
            {"file_path": r"/etc/passwd", "filename": "passwd.pdf", "language": "English"},
        ]
        for payload in traversal_payloads:
            response = client.post("/api/analyze", json=payload)
            self.assertEqual(response.status_code, 400, f"Payload {payload} should be rejected with 400")

    def test_pdf_extension_with_png_content_rejected(self):
        """Upload of a .pdf file containing PNG magic bytes must be rejected with HTTP 400."""
        from fastapi.testclient import TestClient
        from main import app
        client = TestClient(app)

        # Fake PNG content with .pdf filename
        fake_png_data = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00"
        files = {
            "file": ("suspicious_report.pdf", fake_png_data, "application/pdf")
        }
        response = client.post("/api/upload", files=files)
        self.assertEqual(response.status_code, 400)
        self.assertIn("File signature mismatch", response.json().get("detail", ""))

    def test_grounding_failure_sets_grounding_check_failed(self):
        """When check_grounding encounters an error, grounding_check_failed must be set to True."""
        agent = SafetyAgent()
        report_data = {
            "summary": "Routine CBC test report.",
            "test_results": [
                {
                    "parameter": "Hemoglobin",
                    "value": "14.5 g/dL",
                    "normal_range": "13.0 - 17.0 g/dL",
                    "status": "Normal",
                }
            ],
            "emergency_signs": [],
        }

        # Mock check_grounding to raise an unexpected runtime error
        with patch.object(agent, "check_grounding", side_effect=RuntimeError("OCR tokenizer failure")):
            validated = agent.validate(report_data, source_text="Sample report source text")
            self.assertTrue(validated.get("grounding_check_failed"))


if __name__ == "__main__":
    unittest.main()


