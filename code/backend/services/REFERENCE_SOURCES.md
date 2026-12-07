# Clinical Reference Sources

This file documents every constant in `range_validator.py` — its value, unit,
and the guideline or reference it is taken from.

Entries marked **TODO – needs verification** must be reviewed by a qualified
laboratory professional before the system is used in any medical context.

---

## CRITICAL_THRESHOLDS

These are panic/critical cut-offs: values outside these limits are classified
as `critical = True` and trigger an emergency alert.

| Test keyword  | Min critical | Max critical | Unit           | Source |
|---------------|-------------|-------------|----------------|--------|
| hemoglobin    | 7.0         | 20.0        | g/dL           | Commonly used critical values; vary by laboratory (verify against local policy) |
| haemoglobin   | 7.0         | 20.0        | g/dL           | Commonly used critical values; vary by laboratory (spelling alias) |
| platelet      | 50 000      | 1 000 000   | cells/cumm     | Commonly used critical values; vary by laboratory (verify against local policy). Note: 50,000/µL critical minimum is deliberately more cautious than many laboratories' panic values (which often use 20,000–30,000/µL). |
| platelets     | 50 000      | 1 000 000   | cells/cumm     | Same as platelet (plural alias) |
| wbc           | 2 000       | 35 000      | cells/cumm     | SOURCE: TODO – needs verification. Commonly used critical values; vary by laboratory (verify against local policy). |
| white blood   | 2 000       | 35 000      | cells/cumm     | SOURCE: TODO – needs verification. Keyword alias for wbc; same note. |
| potassium     | 2.8         | 6.2         | mEq/L (mmol/L) | Commonly used critical values; vary by laboratory (verify against local policy) |
| sodium        | 120.0       | 160.0       | mEq/L (mmol/L) | Commonly used critical values; vary by laboratory (verify against local policy) |
| glucose       | 50.0        | 350.0       | mg/dL          | SOURCE: TODO – needs verification. Commonly used critical values; vary by laboratory (verify against local policy). Many labs use <40 and >400–500 mg/dL; chosen values are conservative midpoints. |
| blood sugar   | 50.0        | 350.0       | mg/dL          | SOURCE: TODO – needs verification. Keyword alias for glucose; same note. |
| creatinine    | N/A         | 4.0         | mg/dL          | SOURCE: TODO – needs verification. Commonly used critical values; vary by laboratory (verify against local policy). Acute-on-chronic distinction matters. |
| calcium       | 6.5         | 13.0        | mg/dL          | Commonly used critical values; vary by laboratory (verify against local policy) |
| bilirubin     | N/A         | 15.0        | mg/dL          | SOURCE: TODO – needs verification. Commonly used critical values; vary by laboratory (verify against local policy). Context-dependent (neonatal vs adult, hepatic vs haemolytic). |

---

## STANDARD_RANGES (general adult fallback)

These are population-level reference ranges used **only** when the patient's
report does not print its own reference interval. They are NOT personalised
treatment targets.

### Sex-neutral ranges

| Test keyword        | Low   | High  | Unit   | Source |
|---------------------|-------|-------|--------|--------|
| fasting glucose     | 70.0  | 99.0  | mg/dL  | American Diabetes Association (ADA) Standards of Care in Diabetes (normal fasting glucose <100 mg/dL). Note: 70 mg/dL lower bound is a conventional laboratory lower limit, not stated by ADA. |
| fasting blood sugar | 70.0  | 99.0  | mg/dL  | Same as fasting glucose (keyword alias) |
| fbs                 | 70.0  | 99.0  | mg/dL  | Same as fasting glucose (keyword alias) |
| hba1c               | 4.0   | 5.6   | %      | American Diabetes Association (ADA) Standards of Care in Diabetes (normal HbA1c <5.7%). Note: 4.0 lower bound is a conventional analytical lower limit. |
| total cholesterol   | N/A   | 200.0 | mg/dL  | NCEP ATP III classification (desirable cut-off <200 mg/dL). Note: 2018 AHA/ACC guideline is risk-based and does not define a normal range. |
| ldl                 | N/A   | 100.0 | mg/dL  | NCEP ATP III classification (optimal cut-off <100 mg/dL). Note: 2018 AHA/ACC guideline is risk-based and does not define a normal range. |
| triglycerides       | N/A   | 150.0 | mg/dL  | NCEP ATP III classification (normal cut-off <150 mg/dL). Note: 2018 AHA/ACC guideline is risk-based and does not define a normal range. |
| hdl                 | 40.0  | N/A   | mg/dL  | NCEP ATP III classification (<40 mg/dL low for men; <50 mg/dL low for women). 40 mg/dL is used as a sex-neutral fallback when sex is unknown (lenient for women; see sex-specific table). |
| sodium              | 135.0 | 145.0 | mmol/L | Typical adult laboratory reference interval; varies by laboratory |
| potassium           | 3.5   | 5.0   | mmol/L | Typical adult laboratory reference interval; varies by laboratory |

### Sex-specific ranges (STANDARD_RANGES_SEX)

| Test keyword | Sex    | Low  | High | Unit  | Source |
|--------------|--------|------|------|-------|--------|
| hemoglobin   | male   | 13.5 | 17.5 | g/dL  | Typical adult laboratory reference interval; WHO 2011 anemia cut-offs (13.0 men, 12.0 non-pregnant women) are related but not identical. |
| hemoglobin   | female | 12.0 | 15.5 | g/dL  | Typical adult laboratory reference interval; WHO 2011 anemia cut-offs (13.0 men, 12.0 non-pregnant women) are related but not identical. |
| haemoglobin  | male   | 13.5 | 17.5 | g/dL  | Same as hemoglobin male (spelling alias) |
| haemoglobin  | female | 12.0 | 15.5 | g/dL  | Same as hemoglobin female (spelling alias) |
| hdl          | male   | 40.0 | N/A  | mg/dL | NCEP ATP III classification: low HDL <40 mg/dL for men |
| hdl          | female | 50.0 | N/A  | mg/dL | NCEP ATP III classification: low HDL <50 mg/dL for women |
| creatinine   | male   | 0.7  | 1.3  | mg/dL | SOURCE: TODO – needs verification. Typical laboratory reference value; varies by laboratory and assay calibration. |
| creatinine   | female | 0.5  | 1.1  | mg/dL | SOURCE: TODO – needs verification. Typical laboratory reference value; varies by laboratory and assay calibration. |

---

## Unverified Values

The following entries require manual verification by a qualified laboratory
professional against local laboratory policy before this system is used in a
medical context:

| Entry | Category | Issue |
|-------|----------|-------|
| `wbc` critical min 2,000 / max 35,000 cells/cumm | CRITICAL_THRESHOLDS | Upper panic cut-off varies by institution (30,000–35,000 range). Confirm against target lab/hospital policy. |
| `white blood` critical min/max | CRITICAL_THRESHOLDS | Alias of wbc; same issue. |
| `glucose` critical min 50 / max 350 mg/dL | CRITICAL_THRESHOLDS | Many labs use <40 and >400–500 mg/dL; chosen values are conservative midpoints and need institutional sign-off. |
| `blood sugar` critical min/max | CRITICAL_THRESHOLDS | Alias of glucose; same issue. |
| `creatinine` critical max 4.0 mg/dL | CRITICAL_THRESHOLDS | Acute-on-chronic distinction matters; validate with nephrology / local policy. |
| `bilirubin` critical max 15.0 mg/dL | CRITICAL_THRESHOLDS | Context-dependent (neonatal vs adult, hepatic vs haemolytic); validate with local policy. |
| `creatinine` male standard range 0.7–1.3 mg/dL | STANDARD_RANGES | Assay-specific (Jaffe vs enzymatic); confirm with local lab. |
| `creatinine` female standard range 0.5–1.1 mg/dL | STANDARD_RANGES | Same assay-calibration caveat. |

---

## Changes Made (Audit Pass)

1. **Footer line**: Replaced "clinical audit pass" statement with "Compiled from published references; not clinically validated."
2. **Hemoglobin citation**: Replaced unsupported ICMR 2023 claim with note that values represent typical adult lab reference intervals and that WHO 2011 defines anemia cut-offs (13.0 men, 12.0 women) rather than full reference intervals.
3. **Lipid profile citations**: Replaced AHA/ACC 2018 citations for total cholesterol (<200), LDL (<100), triglycerides (<150), and HDL (>40/50) with NCEP ATP III classifications; noted that 2018 AHA/ACC guideline is risk-based and does not define normal ranges.
4. **Fasting glucose citation**: Removed WHO 1999 citation; cited ADA Standards of Care only (<100 mg/dL); noted 70 mg/dL lower bound is a conventional lab lower limit.
5. **HbA1c citation**: Clarified that only the upper limit (<5.7%) is guideline-based (ADA), and 4.0 is a conventional analytical lower limit.
6. **HDL sex-specific ranges**: Added HDL (male >= 40 mg/dL, female >= 50 mg/dL) to `STANDARD_RANGES_SEX`. Documented that 40 mg/dL sex-neutral fallback is lenient for women.
7. **Panic/critical value claims**: Replaced specific "AACC / Tietz 6th ed." assertions across hemoglobin, platelets, potassium, sodium, and calcium with "Commonly used critical values; vary by laboratory (verify against local policy)".
8. **Platelet caution note**: Added explicit note that platelet critical minimum (50,000/µL) is deliberately more cautious than many laboratories' panic values (often 20,000–30,000/µL).

---

*Compiled from published references; not clinically validated.*
*All values are for **general adult population reference only** and are
NOT a substitute for clinician judgment, local laboratory reference intervals,
or patient-specific treatment targets.*
