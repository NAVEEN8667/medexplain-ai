"""Verify manuscript numbers, references and language against saved evidence."""
from pathlib import Path
from collections import Counter
import json
import re

HERE = Path(__file__).resolve().parent
BASELINE = HERE.parents[1] / "tmp/main_before_final_edits.tex"
tex = (HERE / "main.tex").read_text(encoding="utf-8")
before = BASELINE.read_text(encoding="utf-8")
metrics = json.loads((HERE / "verified_metrics.json").read_text(encoding="utf-8"))
bib = (HERE / "references.bib").read_text(encoding="utf-8")
body = tex.split(r"\begin{thebibliography}")[0]
prose = body[body.index(r"\begin{abstract}"):]
prose = re.sub(r"\\begin\{tikzpicture\}[\s\S]*?\\end\{tikzpicture\}", "", prose)
prose = re.sub(r"(?<!\\)%[^\n]*", "", prose)
prose = re.sub(r"\\(?:cite|ref|eqref|label)\{[^}]*\}", "", prose)
banned = ["we", "our", "us", "I", "group", "project"]
hits = {w: len(re.findall(r"\b" + w + r"\b", prose, re.I)) for w in banned}
full_hits = {}
for word in banned:
    full_hits[word] = [
        {"line": i, "text": line.strip()}
        for i, line in enumerate(tex.splitlines(), 1)
        if re.search(r"\b" + word + r"\b", line, re.I)
    ]
hedges = ["does not establish", "should not be interpreted",
          "remains unestablished", "rather than", "remain necessary to establish"]
hedge_hits = {w: body.lower().count(w) for w in hedges}
citations = list(dict.fromkeys(
    k.strip()
    for m in re.finditer(r"\\cite\{([^}]+)\}", body)
    for k in m[1].split(",")
))
refs = re.findall(r"\\bibitem\{([^}]+)\}", tex)
bibkeys = re.findall(r"@\w+\{([^,]+),", bib)

def tabulars(text):
    return re.findall(r"\\begin\{tabular\}[\s\S]*?\\end\{tabular\}", text)

def equations(text):
    return re.findall(r"\\begin\{equation\}[\s\S]*?\\end\{equation\}", text)

def numeric_tokens(text):
    content = text.split(r"\begin{thebibliography}")[0]
    content = content[content.index(r"\begin{abstract}"):]
    content = re.sub(r"\\begin\{figure\}[\s\S]*?\\end\{figure\}", "", content)
    content = re.sub(r"\\(?:cite|ref|eqref|label)\{[^}]*\}", "", content)
    return set(re.findall(r"\d+(?:[.,]\d+)*", content))

number_checks = {
    "all_four_table_bodies_identical": tabulars(tex) == tabulars(before) and len(tabulars(tex)) == 4,
    "all_three_equations_identical": equations(tex) == equations(before) and len(equations(tex)) == 3,
    "no_original_numeric_token_lost_outside_replaced_figure": not (numeric_tokens(before) - numeric_tokens(tex)),
}
for metric, name in [("ocr_s", "OCR"), ("clean_s", "Cleaning"),
                     ("llm_s", "Cascade"), ("total_s", "Measured-stage sum")]:
    vals = metrics["metrics"][metric]
    places = 3 if metric == "clean_s" else 2
    expected = (f'{name} & \u0024{vals["mean"]:.{places}f}\\pm{vals["sd"]:.{places}f}\u0024'
                f' & {vals["median"]:.{places}f} & {vals["iqr"]:.{places}f}')
    number_checks[f"saved_{metric}_statistics_match_table"] = expected in tex
for metric in ["fkgl", "fres"]:
    a, b, d = (metrics["metrics"][metric + "_orig"],
               metrics["metrics"][metric + "_ai"],
               metrics["paired"][metric]["difference"])
    expected = (f'{metric.upper()} & \u0024{a["mean"]:.2f}\\pm{a["sd"]:.2f}\u0024'
                f' & \u0024{b["mean"]:.2f}\\pm{b["sd"]:.2f}\u0024'
                f' & \u0024{d["mean"]:.2f}\\pm{d["sd"]:.2f}\u0024')
    number_checks[f"saved_{metric}_statistics_match_table"] = expected in tex
number_checks["sample_and_tiers"] = (
    metrics["n"] == 30 and metrics["unique"] == 30 and metrics["errors"] == 0
    and metrics["tiers"] == {"gemini": 14, "gpt-oss": 16}
    and metrics["image_count"] == 500 and metrics["seed_matches_csv"]
)
number_checks["binary_label_agreement"] = metrics["binary_status"] == {
    "n": 14, "llm_status": 12, "final_status": 14}
number_checks["ocr_share"] = f'{metrics["ocr_share_percent"]:.1f}' == "68.8"
number_checks["p_values"] = (
    f'{metrics["paired"]["fkgl"]["asymptotic_two_sided_no_continuity"]:.2e}' == "1.73e-06"
    and f'{metrics["paired"]["fres"]["extreme_sign_permutation_p"]:.2e}' == "1.86e-09")
image_flags = metrics["saved_safety"]["testing/measured/ai"]
panel_flags = metrics["saved_safety"]["testing/outputs"]
number_checks["grounding_counts"] = (
    len(image_flags) == 30
    and sum(v["counts"].get("unsupported_diagnoses", 0) for v in image_flags) == 7
    and sum(any(v["counts"].values()) for v in image_flags) == 5
    and len(panel_flags) == 9
    and all(not any(v["counts"].values()) for v in panel_flags)
)
number_checks["dictionary_alias_counts"] = metrics["rule_key_counts"] == [13, 13]
retry = metrics["retry_records"]
number_checks["selected_retry_counts"] = (
    len(retry) == 5
    and sum(v["retry_count"] == 0 for v in retry) == 1
    and sum(v["retry_count"] == 1 for v in retry) == 4
    and sum(v["retry_count"] == 1 and not v["flags_after"] for v in retry) == 1
    and sum(bool(v["flags_after"]) for v in retry) == 3
)
scenarios = metrics["fault_scenarios"]
number_checks["mocked_assertions"] = (
    len(scenarios) == 9 and all(v["status"] == "PASS" for v in scenarios)
)
abstract = re.search(r"\\begin\{abstract\}([\s\S]*?)\\end\{abstract\}", tex)[1]
result = {
    "banned_words_in_prose": hits,
    "full_source_word_hits": full_hits,
    "full_source_explanation": "The reference author initial I. in I. Ong is a proper name. Rendered IEEE Roman section/table numbers are structural, not first-person pronouns.",
    "removed_hedging_phrases": hedge_hits,
    "abstract_words": len(abstract.split()),
    "reference_count": len(refs),
    "citation_count_unique": len(citations),
    "missing_references": sorted(set(citations) - set(refs)),
    "uncited_references": sorted(set(refs) - set(citations)),
    "duplicate_reference_keys": [k for k, n in Counter(refs).items() if n > 1],
    "first_citation_order_matches_bibliography": citations == refs,
    "bibtex_keys_match_inline_references": set(bibkeys) == set(refs),
    "number_checks": number_checks,
    "missing_original_numeric_tokens": sorted(numeric_tokens(before) - numeric_tokens(tex)),
    "new_numeric_tokens": sorted(numeric_tokens(tex) - numeric_tokens(before)),
    "verify_citation_flags": re.findall(r"\[VERIFY CITATION[^\]]*\]", tex),
}
logpath = HERE / "main.log"
pdfpath = HERE / "main.pdf"
if logpath.exists():
    log = logpath.read_text(encoding="utf-8", errors="replace")
    result["latex_log_warnings"] = re.findall(
        r"^.*(?:Warning|Overfull|Underfull|^!|undefined references|undefined citations).*$",
        log, re.M)
if pdfpath.exists():
    from pypdf import PdfReader
    pdf = PdfReader(pdfpath)
    result["pdf_pages"] = len(pdf.pages)
    result["pdf_text_characters"] = sum(len(p.extract_text()) for p in pdf.pages)
result["pass"] = (
    not any(hits.values()) and not any(hedge_hits.values())
    and all(number_checks.values()) and citations == refs
    and set(bibkeys) == set(refs) and 20 <= len(refs) <= 25
    and not result["missing_references"] and not result["uncited_references"]
    and not result["duplicate_reference_keys"]
)
(HERE / "final_checks.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
print(json.dumps(result, indent=2))
raise SystemExit(0 if result["pass"] else 1)
