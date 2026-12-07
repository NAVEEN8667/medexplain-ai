"""
audit_latency_readability.py - Audit script for Task 4: Latency and Readability
"""

import sys
import os
from pathlib import Path
import pandas as pd
import numpy as np
import scipy.stats as stats

CSV_PATH = Path("testing/measured/latency_readability.csv")

def main():
    df = pd.read_csv(CSV_PATH)
    print(f"Loaded {len(df)} rows from {CSV_PATH}")

    # Check timestamps
    print("\n--- 4a. Timestamps / Date Range ---")
    print(f"Columns in CSV: {list(df.columns)}")
    has_timestamps = any('time' in c.lower() or 'date' in c.lower() for c in df.columns)
    print(f"Timestamps in CSV: {has_timestamps}")
    file_stat = os.stat(CSV_PATH)
    import datetime
    mtime = datetime.datetime.fromtimestamp(file_stat.st_mtime)
    ctime = datetime.datetime.fromtimestamp(file_stat.st_ctime)
    print(f"File Creation Time: {ctime}")
    print(f"File Modification Time: {mtime}")

    # 4b. Quantile methods
    print("\n--- 4b. Quantile Methods and IQRs ---")
    cols = ['ocr_s', 'clean_s', 'llm_s', 'total_s', 'fkgl_orig', 'fkgl_ai', 'fres_orig', 'fres_ai']
    methods = [
        'linear', 'lower', 'higher', 'midpoint', 'nearest',
        'weibull', 'inverted_cdf', 'averaged_inverted_cdf',
        'closest_observation', 'interpolated_inverted_cdf', 'hazen'
    ]

    # Target values from PAPER_FACTS / main.tex
    # PAPER_FACTS:
    # ocr_s: median 18.42, IQR 36.37 (Q25=15.22, Q75=51.59)
    # clean_s: median 0.00, IQR 0.00 (Q25=0.00, Q75=0.00)
    # llm_s: median 15.07, IQR 7.63 (Q25=11.24, Q75=18.86)
    # total_s: median 35.86, IQR 37.01 (Q25=31.14, Q75=68.16)
    # fkgl_orig: median 13.18, IQR 0.93 (Q25=12.83, Q75=13.77)
    # fkgl_ai: median 9.82, IQR 0.64 (Q25=9.38, Q75=10.02)
    # fres_orig: median 23.12, IQR 4.97 (Q25=21.08, Q75=26.05)
    # fres_ai: median 46.57, IQR 4.88 (Q25=45.58, Q75=50.46)
    #
    # main.tex line 121 had:
    # fkgl_orig: IQR = 0.95
    # fkgl_ai: IQR = 0.70
    # fres_orig: IQR = 5.27
    # fres_ai: IQR = 4.97

    print(f"{'Column':<12} | {'Method':<26} | {'Q25':<8} | {'Median':<8} | {'Q75':<8} | {'IQR':<8}")
    print("-" * 75)
    for c in cols:
        for m in methods:
            q25 = np.percentile(df[c], 25, method=m)
            med = np.percentile(df[c], 50, method=m)
            q75 = np.percentile(df[c], 75, method=m)
            iqr = q75 - q25
            print(f"{c:<12} | {m:<26} | {q25:<8.4f} | {med:<8.4f} | {q75:<8.4f} | {iqr:<8.4f}")
        print("-" * 75)

    # 4c. Wilcoxon Effect Size
    print("\n--- 4c. Wilcoxon Effect Size (FKGL & FRES) ---")
    # For FKGL (orig vs ai):
    diff_fkgl = df['fkgl_orig'] - df['fkgl_ai']
    # For FRES (ai vs orig):
    diff_fres = df['fres_ai'] - df['fres_orig']

    w_fkgl = stats.wilcoxon(df['fkgl_orig'], df['fkgl_ai'])
    w_fres = stats.wilcoxon(df['fres_orig'], df['fres_ai'])
    print(f"FKGL Wilcoxon: stat={w_fkgl.statistic}, p={w_fkgl.pvalue}")
    print(f"FRES Wilcoxon: stat={w_fres.statistic}, p={w_fres.pvalue}")

    # Matched-pairs rank-biserial correlation:
    # r_rb = (sum(pos_ranks) - sum(neg_ranks)) / sum(all_ranks)
    # Let's compute exact ranks using scipy
    def rank_biserial(x, y):
        d = np.array(x) - np.array(y)
        d = d[d != 0] # non-zero differences
        n = len(d)
        ranks = stats.rankdata(np.abs(d))
        pos_ranks = np.sum(ranks[d > 0])
        neg_ranks = np.sum(ranks[d < 0])
        total_ranks = np.sum(ranks)
        r_rb = (pos_ranks - neg_ranks) / total_ranks
        return r_rb, pos_ranks, neg_ranks, total_ranks, n

    r_rb_fkgl, pos_f, neg_f, tot_f, n_f = rank_biserial(df['fkgl_orig'], df['fkgl_ai'])
    r_rb_fres, pos_r, neg_r, tot_r, n_r = rank_biserial(df['fres_ai'], df['fres_orig'])

    print(f"FKGL: diff > 0 for {np.sum(diff_fkgl > 0)}/{len(diff_fkgl)} pairs")
    print(f"FKGL rank-biserial: r_rb = ({pos_f} - {neg_f}) / {tot_f} = {r_rb_fkgl}")

    print(f"FRES: diff > 0 for {np.sum(diff_fres > 0)}/{len(diff_fres)} pairs")
    print(f"FRES rank-biserial: r_rb = ({pos_r} - {neg_r}) / {tot_r} = {r_rb_fres}")

    # Also compute Z / sqrt(N) formulation
    # Z from normal approximation:
    z_fkgl = stats.norm.ppf(1 - w_fkgl.pvalue / 2)
    r_z_fkgl = z_fkgl / np.sqrt(len(df))
    z_fres = stats.norm.ppf(1 - w_fres.pvalue / 2)
    r_z_fres = z_fres / np.sqrt(len(df))
    print(f"Z-statistic effect size: FKGL r = {r_z_fkgl:.4f}, FRES r = {r_z_fres:.4f}")

    # 4d. Confirm 16 GPT-OSS rows
    print("\n--- 4d. 16 GPT-OSS Rows & LLM Time Confirmation ---")
    gpt_rows = df[df['tier'] == 'gpt-oss']
    gemini_rows = df[df['tier'] == 'gemini']
    print(f"Total rows: {len(df)}")
    print(f"Gemini rows: {len(gemini_rows)}")
    print(f"GPT-OSS rows: {len(gpt_rows)}")
    print(f"Other tiers: {len(df) - len(gemini_rows) - len(gpt_rows)}")

    # Check fallback events v2
    fb_df = pd.read_csv("testing/measured/real_fallback_events_v2.csv")
    print(f"Fallback events count: {len(fb_df)}")
    matching_filenames = set(gpt_rows['filename']) == set(fb_df['filename'])
    print(f"GPT-OSS filenames exactly match fallback filenames: {matching_filenames}")

    # 4e. Confirm readability computed on English output only & textstat call
    print("\n--- 4e. Readability Computation Details ---")
    print("Checked measure_real.py lines 343, 360-364, 190-202")

if __name__ == "__main__":
    main()
