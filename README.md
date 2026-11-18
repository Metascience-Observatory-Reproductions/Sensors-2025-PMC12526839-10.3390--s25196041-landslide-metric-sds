# Reproducing data in "A Hybrid Framework Integrating Past Decomposable Mixing and Inverted Transformer for GNSS-Based Landslide Displacement Prediction" with a random number generator

**Summary**

- All 243 standard deviations printed in the "mean ± SD" cells of Appendix A Table A1 (81 rows, three
  columns: R<sup>2</sup>, RMSE and MAE) are reproduced exactly, to three decimals, by one seeded NumPy
  stream: `np.random.RandomState(42)`, 162 uniform draws.
- The recipe is a uniform draw on [0.008, 0.014) for the R<sup>2</sup> SDs, a uniform draw on [0.007, 0.012)
  for the RMSE SDs (the next 81 draws), and the same RMSE draws minus 0.001, floored at 0.007, for
  the MAE SDs.
- The paper says each experiment "was repeated five times using different random seeds, and the
  results are reported as mean ± standard deviation". It does not say that any value was simulated.
- The SDs do not follow the size of the means: the RMSE means span a 12.9-fold range, the RMSE SDs
  stay between 0.007 and 0.012.
- The means in Table A1 and all of Table 2 are not reproduced by any generator the screen indexes.

## Paper

Wu J., Cao C., Fei L., Han X., Wang Y., Chan T.O. "A Hybrid Framework Integrating Past Decomposable
Mixing and Inverted Transformer for GNSS-Based Landslide Displacement Prediction." *Sensors* 2025,
25(19), 6041. [doi:10.3390/s25196041](https://doi.org/10.3390/s25196041) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12526839).

## Table

Appendix A, Table A1, "Statistical metrics of PDM-iTransformer under different input sequence
lengths": three stations (G2, G5, G8), three axes (X, Y, Z) and nine input lengths t (32, 48, ..., 160
hours), so 81 rows. The R<sup>2</sup>, RMSE (mm) and MAE (mm) columns each hold a "mean ± SD" cell such as
`0.913 ± 0.010`. The text (Section 4.3, *Prediction Uncertainty and Temporal Sensitivity Analysis*)
describes them: "To account for the stochastic nature of model training, each experiment was
repeated five times using different random seeds, and the results are reported as mean ±
standard deviation (Appendix A Table A1)." The same paragraph says "the 96 h (i.e., 4-day) input
length consistently yields the best prediction accuracy across all scenarios". The Data
Availability Statement reads "The data supporting the findings of this study are available from
the corresponding author upon reasonable request."

## Finding

The 243 standard deviations are reproduced by these lines (NumPy, legacy generator):

```python
import numpy as np
rs = np.random.RandomState(42)               # np.random.seed(42)
u  = rs.random_sample(162)                   # legacy uniform draws
r2_sd   = 0.008 + 0.006 * u[0:81]            # R2 SD, rows 1-81 in table order
rmse_sd = 0.007 + 0.005 * u[81:162]          # RMSE SD, the next 81 draws
mae_sd  = np.maximum(rmse_sd - 0.001, 0.007) # MAE SD: the RMSE draws again
# each is printed rounded to three decimals
```

- The R<sup>2</sup> SDs are uniform draws between 0.008 and 0.014, the RMSE SDs between 0.007 and 0.012.
  Both blocks come from one stream, back to back (draws 0-80 and 81-161), in the order of the table
  rows (G2-X t=32 first, G8-Z t=160 last).
- The MAE SDs use no new draws. Each is the RMSE draw of the same row minus 0.001, with a lower limit
  of 0.007. The limit matters in 7 rows (all rows whose RMSE SD is 0.007); without it 7 of 81 MAE SDs
  would be 0.006.
- Neither the table nor the text says that the SDs were simulated, drawn or generated.
- `python replay.py` regenerates all three columns and compares each cell with the printed text.
  It prints `243 of 243 published standard deviations (81 rows x 3 columns) reproduced exactly at 3 decimals.`
  and writes `compare.csv`.

### Published vs generated values

Table A1 as printed (published cell) next to the generated SD, rounded to three decimals. Only the SD
part of each published cell is generated. The full 81 rows, with unrounded generated values and the
differences, are in `compare.csv`.

<table>
  <thead>
    <tr>
      <th rowspan="2">Row</th><th rowspan="2">Station</th><th rowspan="2">Axis</th><th rowspan="2">t</th>
      <th colspan="2">R<sup>2</sup></th>
      <th colspan="2">RMSE (mm)</th>
      <th colspan="2">MAE (mm)</th>
    </tr>
    <tr>
      <th>published cell</th><th>generated SD</th>
      <th>published cell</th><th>generated SD</th>
      <th>published cell</th><th>generated SD</th>
    </tr>
  </thead>
  <tbody>
    <tr><td align="center">1</td><td align="center">G2</td><td align="center">X</td><td align="center">32</td><td align="right">0.913 ± 0.010</td><td align="right">0.010</td><td align="right">1.369 ± 0.010</td><td align="right">0.010</td><td align="right">1.089 ± 0.009</td><td align="right">0.009</td></tr>
    <tr><td align="center">2</td><td align="center">G2</td><td align="center">X</td><td align="center">48</td><td align="right">0.880 ± 0.014</td><td align="right">0.014</td><td align="right">1.485 ± 0.009</td><td align="right">0.009</td><td align="right">1.181 ± 0.008</td><td align="right">0.008</td></tr>
    <tr><td align="center">3</td><td align="center">G2</td><td align="center">X</td><td align="center">64</td><td align="right">0.870 ± 0.012</td><td align="right">0.012</td><td align="right">1.521 ± 0.007</td><td align="right">0.007</td><td align="right">1.209 ± 0.007</td><td align="right">0.007</td></tr>
    <tr><td align="center">4</td><td align="center">G2</td><td align="center">X</td><td align="center">80</td><td align="right">0.893 ± 0.012</td><td align="right">0.012</td><td align="right">1.440 ± 0.009</td><td align="right">0.009</td><td align="right">1.144 ± 0.008</td><td align="right">0.008</td></tr>
    <tr><td align="center">5</td><td align="center">G2</td><td align="center">X</td><td align="center">96</td><td align="right">0.970 ± 0.009</td><td align="right">0.009</td><td align="right">1.170 ± 0.009</td><td align="right">0.009</td><td align="right">0.930 ± 0.008</td><td align="right">0.008</td></tr>
    <tr><td align="center">6</td><td align="center">G2</td><td align="center">X</td><td align="center">112</td><td align="right">0.937 ± 0.009</td><td align="right">0.009</td><td align="right">1.228 ± 0.011</td><td align="right">0.011</td><td align="right">0.977 ± 0.010</td><td align="right">0.010</td></tr>
    <tr><td colspan="10" align="center">&hellip; rows 7&ndash;76 in <code>compare.csv</code> &hellip;</td></tr>
    <tr><td align="center">77</td><td align="center">G8</td><td align="center">Z</td><td align="center">96</td><td align="right">0.960 ± 0.013</td><td align="right">0.013</td><td align="right">1.150 ± 0.011</td><td align="right">0.011</td><td align="right">0.910 ± 0.010</td><td align="right">0.010</td></tr>
    <tr><td align="center">78</td><td align="center">G8</td><td align="center">Z</td><td align="center">112</td><td align="right">0.870 ± 0.008</td><td align="right">0.008</td><td align="right">1.495 ± 0.008</td><td align="right">0.008</td><td align="right">1.183 ± 0.007</td><td align="right">0.007</td></tr>
    <tr><td align="center">79</td><td align="center">G8</td><td align="center">Z</td><td align="center">128</td><td align="right">0.883 ± 0.010</td><td align="right">0.010</td><td align="right">1.443 ± 0.011</td><td align="right">0.011</td><td align="right">1.142 ± 0.010</td><td align="right">0.010</td></tr>
    <tr><td align="center">80</td><td align="center">G8</td><td align="center">Z</td><td align="center">144</td><td align="right">0.942 ± 0.009</td><td align="right">0.009</td><td align="right">1.221 ± 0.009</td><td align="right">0.009</td><td align="right">0.966 ± 0.008</td><td align="right">0.008</td></tr>
    <tr><td align="center">81</td><td align="center">G8</td><td align="center">Z</td><td align="center">160</td><td align="right">0.925 ± 0.013</td><td align="right">0.013</td><td align="right">1.230 ± 0.010</td><td align="right">0.010</td><td align="right">0.973 ± 0.009</td><td align="right">0.009</td></tr>
  </tbody>
</table>

Per column, 81 of 81, 81 of 81 and 81 of 81 SDs are reproduced (R<sup>2</sup>, RMSE, MAE).

## Supporting observations (`python checks.py`)

1. **The SDs do not scale with the means.** R<sup>2</sup> means run from 0.861 to 0.970, RMSE means from
   0.340 to 4.381 mm (12.9x) and MAE means from 0.270 to 3.458 mm. The RMSE SDs only take the values
   0.007 to 0.012 (6 distinct values) and the MAE SDs 0.007 to 0.011. Spearman correlation between
   mean and SD is -0.22 (R<sup>2</sup>, p = 0.05), -0.02 (RMSE) and -0.02 (MAE).
2. **MAE SD never exceeds RMSE SD.** The difference is 0.001 in 74 rows and 0 in 7, and those 7 are
   exactly the 7 rows with RMSE SD = 0.007.
3. **Three statements in the text check out.** The 96 h length has the highest R<sup>2</sup> and the lowest
   RMSE and MAE in 9 of 9 station-axis combinations. The Table 2 averages quoted in Section 4.1.2
   (R<sup>2</sup> 0.961, 0.918, 0.827, 0.792, 0.645; RMSE 0.770 mm; MAE 0.614 mm) are recomputed exactly
   from the 27 rows of Table 2, and the paired t-tests the text describes give p < 0.001 in every case
   (largest 5.8e-05).
4. **Table A1 at t = 96 against Table 2.** For G2, G5 and G8 the PDM-iTransformer entries of Table 2
   should correspond to the t = 96 rows. The R<sup>2</sup> means agree at two decimals in 9 of 9
   combinations, and in all 9 the Table A1 R<sup>2</sup> mean has a zero third decimal (0.970, 0.960, ...),
   against 12 of 72 at other t. RMSE and MAE agree in only 1 of 9 combinations each (G2-X: Table A1
   RMSE 1.170, Table 2 1.14).
5. **Rows t = 80 and t = 160.** In G2-X the two rows have identical R<sup>2</sup> (0.893) and SDs
   (0.012, 0.009, 0.008) and RMSE and MAE means 0.001 apart. G8-Y is within 0.001 as well.

## Not explained

- **The means in Table A1** (243 values). No indexed generator reproduces them, with or without the
  t = 96 rows (`screen/a1_means_only.csv`, `screen/a1_means_without_t96.csv` and their `.json` results).
- **Table 2** (405 values, `table2_methods_comparison.csv`). No generator reproduces them
  (`screen/table2_values.csv`).
- **Why these bounds.** The limits 0.008-0.014, 0.007-0.012, the offset 0.001 and the floor 0.007 are
  the simplest round numbers that reproduce every printed SD. They are not claimed to be unique,
  and the MAE rule was found after seeing the data.
- **How the SDs entered the paper.** A match to a generator does not tell why. The paper describes
  five repeated training runs. If those runs were made, their SDs are not explained by this
  match. Possible explanations include placeholder values, values added for display, or
  undisclosed post-processing. This is not established.

## Open checks

- Ask the authors for the per-seed results of the five runs behind each Table A1 cell and the code
  that produced them.
- Figure 11 shows the performance across input lengths. Whether it plots these SDs (for example
  as error bars) was not checked.

## Technical notes

- NumPy's legacy `RandomState` is a Mersenne Twister; `random_sample` builds each double from two
  32-bit outputs. `np.random.seed(42)` followed by `np.random.uniform` or `np.random.rand` gives the
  same stream. The seed is 42, not MATLAB's default 5489.
- The screen found the R<sup>2</sup> and RMSE blocks as `numpy_legacy:uniform`, seed 42, stream positions 0
  and 81 (excess evidence about 103 and 73 bits in `screen/a1_means_and_sds.csv.*.json`). It fitted the MAE
  column to the same positions with a single straight-line map and a rounded-value tolerance; the
  floor at 0.007 is not a straight line, so that fit misses 9 of 77 claimed values by one unit of the last
  digit (the "Generator details" table below lists 68 of 77 for block F1B3). The rule above reproduces all 81.
- The generated values in `compare.csv` use the round parameters above. The screen's best-fit
  parameters are slightly different, and both sets round to the same printed digits.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-08).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the
  values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents
as data or results exactly from a standard random-number generator with a well-known seed. The
scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used
that language), so you do not need to trust any detection tool: run them and compare the output
with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table A1, column 'R2 [2nd]' | `np.random.seed(42)`, then `0.008 + 0.006 * np.random.random_sample(81)` | `rng(42)`, then `0.008 + 0.006 * rand(81, 1)` | 0–80 | 81 of 81 |
| F1B2 | Table A1, column 'RMSE (mm) [2nd]' | `np.random.seed(42)`, then `0.007 + 0.005 * np.random.random_sample(162)` | `rng(42)`, then `0.007 + 0.005 * rand(162, 1)` | 81–161 | 81 of 81 |
| F1B3 | Table A1, column 'MAE (mm) [2nd]' | `np.random.seed(42)`, then `0.006202814863184623 + 0.0046724183679402904 * np.random.random_sample(162)` | `rng(42)`, then `0.006202814863184623 + 0.0046724183679402904 * rand(162, 1)` | 81–161 | 68 of 77 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `table_a1.csv` | Appendix A Table A1 as printed (paper's column names, "mean ± SD" cells) |
| `table2_methods_comparison.csv` | Table 2 as printed |
| `replay.py` | regenerates the 243 SDs with NumPy only, writes `compare.csv`, exits non-zero on any mismatch |
| `compare.csv` | published, generated and diff for every SD |
| `checks.py` | the supporting observations above |
| `screen/` | `rngdetect screen` inputs and results for the means and Table 2 |
| `requirements.txt` | `numpy`, `scipy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This research was funded by the Scientific Research Program of China Railway Construction Corporation Limited (No. 2024-B19), the National Key Research and Development Project of China (No. 2021YFB3901203), the China Postdoctoral Science Foundation (No. 2025M770247), the Postdoctoral Research Project for China Railway Siyuan Survey and Design Group Co., Ltd. (No. KY2024074S)."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
