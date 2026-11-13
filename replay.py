"""Regenerate the "±" standard deviations of Appendix A Table A1 in PMC12526839 from one seeded
NumPy random stream and compare them cell by cell.

Paper: Wu J., Cao C., Fei L., Han X., Wang Y., Chan T.O., "A Hybrid Framework Integrating Past
Decomposable Mixing and Inverted Transformer for GNSS-Based Landslide Displacement Prediction",
Sensors 25(19), 6041 (2025). https://doi.org/10.3390/s25196041

Table A1 has 81 rows (3 stations x 3 axes x 9 input lengths t); each of the R2, RMSE (mm) and
MAE (mm) cells reads "mean ± standard deviation". The 243 standard deviations equal the output
of NumPy's legacy generator seeded with 42 (np.random.seed(42)), rounded to three decimals:

    rs  = np.random.RandomState(42)
    u   = rs.random_sample(162)           # draws 0-161
    R2 sd   = 0.008 + 0.006 * u[0:81]     # uniform on [0.008, 0.014)
    RMSE sd = 0.007 + 0.005 * u[81:162]   # uniform on [0.007, 0.012)
    MAE sd  = max(RMSE draw - 0.001, 0.007)   # reuses the RMSE draws

The means are not reproduced by any generator (see README, "Not explained").

Run:  python replay.py      (needs only numpy; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sci = lambda d: "0" if d == 0 else f"{d:.2e}"   # published minus generated

# --- the generating recipe ---------------------------------------------------------------
rs = np.random.RandomState(42)            # np.random.seed(42)
u = rs.random_sample(162)                 # legacy uniform draws, in table order
r2_sd = 0.008 + 0.006 * u[0:81]           # i.e. rs.uniform(0.008, 0.014, 81)
rmse_draw = 0.007 + 0.005 * u[81:162]     # i.e. rs.uniform(0.007, 0.012, 81)
rmse_sd = rmse_draw
mae_sd = np.maximum(rmse_draw - 0.001, 0.007)   # lower bound 0.007, same draws as RMSE
# every standard deviation is printed with three decimals
GEN = {"R2": r2_sd, "RMSE (mm)": rmse_sd, "MAE (mm)": mae_sd}

# --- compare with the published table ----------------------------------------------------
rows = list(csv.DictReader(open(HERE / "table_a1.csv", encoding="utf-8")))
assert len(rows) == 81
out, n_ok, n = [], 0, 0
per_col = {c: 0 for c in GEN}
for i, r in enumerate(rows):
    row = {"row": i + 1, "Station": r["Station"], "Axis": r["Axis"], "t": r["t"]}
    for col, g in GEN.items():
        cell = r[col]                              # e.g. "0.913 ± 0.010"
        pub_sd = cell.split("±")[1].strip()        # "0.010"
        p = float(pub_sd)
        ok = f"{g[i]:.3f}" == pub_sd               # printed = round(generated, 3)
        n_ok += ok
        per_col[col] += ok
        n += 1
        key = col.replace(" (mm)", "")
        row[f"{key}_sd_published"] = pub_sd
        row[f"{key}_sd_generated"] = repr(float(g[i]))
        row[f"{key}_sd_diff"] = sci(p - g[i])
    out.append(row)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print(f"{'row':>3} {'stn':>3} {'ax':>2} {'t':>3} | {'R2 sd pub/gen':>15} | {'RMSE sd pub/gen':>17} | {'MAE sd pub/gen':>16}")
for i in list(range(3)) + list(range(78, 81)):
    r = out[i]
    print(f"{r['row']:>3} {r['Station']:>3} {r['Axis']:>2} {r['t']:>3} | "
          f"{r['R2_sd_published']:>7} {GEN['R2'][i]:>7.3f} | "
          f"{r['RMSE_sd_published']:>8} {GEN['RMSE (mm)'][i]:>8.3f} | "
          f"{r['MAE_sd_published']:>7} {GEN['MAE (mm)'][i]:>8.3f}")
for col, k in per_col.items():
    print(f"  {col}: {k} of 81 standard deviations reproduced")
print(f"\n{n_ok} of {n} published standard deviations (81 rows x 3 columns) reproduced exactly at 3 decimals.")
sys.exit(0 if n_ok == n else 1)
