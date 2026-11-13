"""Consistency checks on Table A1 and Table 2 of PMC12526839 that need no random-number generator.

1. Do the standard deviations in Table A1 track the size of the means?
2. Ranges of the three standard-deviation columns, and how MAE sd relates to RMSE sd.
3. The text's claim that the 96 h input length is best "across all scenarios".
4. Table A1 at t = 96 against the PDM-iTransformer columns of Table 2.
5. The summary statistics the text reports for Table 2, recomputed.
6. Rows t = 80 and t = 160 of Table A1.

Run:  python checks.py
"""

import csv
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "table_a1.csv", encoding="utf-8")))
COLS = ["R2", "RMSE (mm)", "MAE (mm)"]
M = {c: np.array([float(r[c].split("±")[0]) for r in rows]) for c in COLS}
S = {c: np.array([float(r[c].split("±")[1]) for r in rows]) for c in COLS}
t = np.array([int(r["t"]) for r in rows])
combo = [r["Station"] + "-" + r["Axis"] for r in rows]
combos = sorted(set(combo))

print("1. Standard deviation against the mean (81 rows each)")
for c in COLS:
    rho, p = stats.spearmanr(M[c], S[c])
    cv = S[c] / M[c]
    print(f"   {c:10s} mean {M[c].min():.3f}-{M[c].max():.3f} ({M[c].max() / M[c].min():.1f}x range); "
          f"sd {S[c].min():.3f}-{S[c].max():.3f}; Spearman(mean, sd) = {rho:+.2f} (p = {p:.2f}); "
          f"sd/mean {100 * cv.min():.2f}%-{100 * cv.max():.2f}%")

print("\n2. Standard-deviation columns")
for c in COLS:
    print(f"   {c:10s} min {S[c].min():.3f}, max {S[c].max():.3f}, {len(set(S[c]))} distinct values")
d = np.round(S["RMSE (mm)"] - S["MAE (mm)"], 3)
print(f"   MAE sd <= RMSE sd in {int((S['MAE (mm)'] <= S['RMSE (mm)']).sum())} of 81 rows; "
      f"RMSE sd - MAE sd = {dict(sorted(Counter(d.tolist()).items()))}")
eq = S["RMSE (mm)"] == S["MAE (mm)"]
print(f"   the {int(eq.sum())} rows with equal sds all have RMSE sd = {sorted(set(float(x) for x in S['RMSE (mm)'][eq]))}; "
      f"rows with RMSE sd = 0.007: {int((S['RMSE (mm)'] == 0.007).sum())}")

print("\n3. 'the 96 h input length consistently yields the best prediction accuracy across all scenarios'")
n_best = 0
for g in combos:
    i = [j for j, s in enumerate(combo) if s == g]
    best = (t[i][np.argmax(M["R2"][i])], t[i][np.argmin(M["RMSE (mm)"][i])], t[i][np.argmin(M["MAE (mm)"][i])])
    n_best += best == (96, 96, 96)
print(f"   t = 96 has the highest R2 and the lowest RMSE and MAE in {n_best} of {len(combos)} station-axis combinations")

t2 = list(csv.DictReader(open(HERE / "table2_methods_comparison.csv", encoding="utf-8")))
print("\n4. Table A1 at t = 96 against the PDM-iTransformer columns of Table 2")
same = {"R2": 0, "RMSE (mm)": 0, "MAE (mm)": 0}
for r in t2:
    g, ax = r["Station"], r["Axis"]
    if g not in ("G2", "G5", "G8"):
        continue
    a = [x for x in rows if x["Station"] == g and x["Axis"] == ax and x["t"] == "96"][0]
    for c, k in zip(COLS, ("R2", "RMSE", "MAE")):
        same[c] += round(float(a[c].split("±")[0]), 2) == float(r[f"{k} PDM-iTransformer"])
print(f"   equal at two decimals (9 combinations): R2 {same['R2']}, RMSE {same['RMSE (mm)']}, MAE {same['MAE (mm)']}")
for g, ax in [("G2", "X"), ("G5", "Z"), ("G8", "Y")]:
    a = [x for x in rows if x["Station"] == g and x["Axis"] == ax and x["t"] == "96"][0]
    r = [x for x in t2 if x["Station"] == g and x["Axis"] == ax][0]
    print(f"   {g}-{ax}: A1 R2/RMSE/MAE {a['R2']} | {a['RMSE (mm)']} | {a['MAE (mm)']};  "
          f"Table 2 {r['R2 PDM-iTransformer']} | {r['RMSE PDM-iTransformer']} | {r['MAE PDM-iTransformer']}")
z96 = sum(x['R2'].split('±')[0].strip().endswith('0') for x in rows if x['t'] == '96')
z_other = sum(x['R2'].split('±')[0].strip().endswith('0') for x in rows if x['t'] != '96')
print(f"   R2 mean printed with a zero third decimal: {z96} of 9 rows at t = 96, {z_other} of 72 rows at other t")

print("\n5. Table 2 summaries quoted in the text (27 station-axis rows)")
names = ["PDM-iTransformer", "Transformer", "CNN-LSTM", "LSTM", "RF"]
V = {k: np.array([[float(r[f"{k} {n}"]) for n in names] for r in t2]) for k in ("R2", "RMSE", "MAE")}
print("   text: PDM-iTransformer R2 0.961, Transformer 0.918, CNN-LSTM 0.827, LSTM 0.792, RF 0.645; "
      "RMSE 0.770 mm, MAE 0.614 mm")
print("   recomputed mean R2:  " + ", ".join(f"{n} {v:.3f}" for n, v in zip(names, V["R2"].mean(0))))
print(f"   recomputed mean RMSE {V['RMSE'][:, 0].mean():.3f} mm, MAE {V['MAE'][:, 0].mean():.3f} mm (PDM-iTransformer)")
pmax = max(stats.ttest_rel(V[k][:, 0], V[k][:, j]).pvalue for k in V for j in range(1, 5))
print(f"   paired two-tailed t-tests, PDM-iTransformer vs each baseline, 3 metrics: largest p = {pmax:.1e} "
      f"(text: all p < 0.001)")

print("\n6. Rows t = 80 and t = 160 of Table A1: all three means within 0.0015 of each other")
for g in combos:
    i = [j for j, s in enumerate(combo) if s == g]
    a, b = [rows[j] for j in i if int(rows[j]["t"]) == 80][0], [rows[j] for j in i if int(rows[j]["t"]) == 160][0]
    if all(abs(float(a[c].split("±")[0]) - float(b[c].split("±")[0])) <= 0.0015 for c in COLS):
        print(f"   {g}: t=80 {a['R2']} | {a['RMSE (mm)']} | {a['MAE (mm)']};  t=160 {b['R2']} | {b['RMSE (mm)']} | {b['MAE (mm)']}")
