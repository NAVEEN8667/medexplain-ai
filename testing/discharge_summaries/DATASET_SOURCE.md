# Dataset Source: Noisy Medical Document Images (OCR)

- **Title**: Noisy Medical Document Images (OCR)
- **Author**: Devkumar Patel (Kaggle: devp1866)
- **Publisher**: Kaggle (2026)
- **DOI**: 10.34740/KAGGLE/DSV/16402426
- **URL**: https://www.kaggle.com/datasets/devp1866/noisy-medical-document-images-ocr
- **License**: Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)
- **Data Nature**: Synthetic, generated programmatically using ReportLab, pypdfium2, opencv-python, and numpy (per dataset documentation).
- **Downloaded Content**: Document images only (`med_doc_discharge_summary_<id>_noisy.jpg`); no ground-truth OCR text or JSON annotations were downloaded.
- **Images Used**: 500 discharge-summary images (`med_doc_discharge_summary_200001_noisy.jpg` to `med_doc_discharge_summary_200500_noisy.jpg`).
- **Evaluation Sample**: 30 images sampled deterministically using Python `random.Random(42).sample(all_files, 30)` (saved in `testing/measured/sample_list.txt`).
- **Download Date**: Downloaded 10 July 2026.
