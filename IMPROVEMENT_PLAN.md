# Signal Processing Series — Improvement Plan

**Last reviewed**: after the full rewrite (see `CLAUDE.md` for Git history)

This file records what was fixed and what remains. The previous version of this
plan reported "9.5/10, publishable" while three articles contained hard factual
errors and two figures contradicted their own titles, so treat any quality score
here as unverified until the checks in the last section have been run.

---

## What the rewrite changed

The pre-rewrite series had 29 figures in matplotlib's default style with no shared
theme, and the audit below found defects in 8 of the 12 articles. All have been
addressed.

### Scientific errors corrected

| Article | Defect | Correction |
|---------|--------|------------|
| 07 | The "unstable system" example `a = [1, -1.5, 0.7]` has poles at abs 0.837 and **is stable**. The article claimed a pole near 1.05, an impulse response growing 100x, and the figure was titled "Unstable System" while showing a decay. | Replaced with `a = [1, -2.2, 1.32]`, poles 1.1 ± 0.332j, abs 1.149. Verified by two independent methods (root-finding and the Jury criterion). The impulse panel is now log-scale with the analytic envelope. |
| 12 | The two-channel "perfect reconstruction" bank had no low-band filter at all, reused `h1` as the synthesis filter, and had no delay compensation. Measured MSE 0.178; the article claimed 0.01. | Rebuilt on an orthonormal wavelet filter bank with correct delay compensation. MSE is now 1.6e-32, under one ulp of the signal power, verified across 5 wavelets. |
| 12 | The combined anti-alias cutoff was given as `min(fs/(2L), fs/(2M))`. For the article's own 1000→800 Hz example that yields 100 Hz where the correct answer is 400 Hz. The article was also self-contradictory. | Corrected to `min(fs/2, (L/M)·fs/2)`. The script now sweeps all 64 (L, M) pairs and reports that the old formula is too low in 56 of them. |
| 05 | Sigma was estimated from `coeffs[-1]`, which is `cA5`, the approximation containing the signal. The threshold (1.134) exceeded max abs(cD1), so **zero coefficients survived in all five detail bands and hard thresholding was bit-identical to soft thresholding**. | Sigma from `coeffs[1]` (cD1). Survivors now spread across all five bands, and the two methods differ by 2.42 dB NSNR, which is the article's actual subject. |
| 06 | Reported 72.3 BPM and RR stddev ~15 ms; actual output was 72.0 BPM and SDNN = 0.0000 ms, contradicting the committed `pipeline_report.json`. | ECG simulation now has respiratory sinus arrhythmia, giving a true SDNN of 25.36 ms. Measured RR is 838.38 ± 26.32 ms against a reference of 838.89 ± 25.73 ms. |
| 08 | Bartlett was promised in the abstract, the methods and the figure caption, and never called. | Implemented and called; the bias-variance figure now compares periodogram / Bartlett / Welch at matched resolution. |
| 11 | The article labelled its estimates Yule-Walker while the code called `scipy.signal.lpc`, which is Burg's method. | Both implemented and labelled by their real method, plus MA and ARMA, which the title promised and the code omitted. |
| 11 | AR(2) initialisation used `ar_sig[0]` twice instead of the previous sample, in the ground-truth generator the article validates against. | Fixed to `1.5*x[n-1] + w[n]`. |
| 09 | Stated that coefficient symmetry is the *necessary and sufficient* condition for linear phase. Antisymmetric FIRs (Types II–IV) are also linear phase. | Corrected to sufficient-but-not-necessary, with the Type I–IV classification added. |
| 08 | Argued the Fourier transform cannot be applied because it "requires finite signal energy". Every finite record has finite energy, and the periodogram *is* an FFT of one realisation. | Rewritten: the DFT of one realisation is an inconsistent estimator, not inapplicable. |

### Figures corrected

| Article | Defect | Correction |
|---------|--------|------------|
| 01 | Panels (b) and (c) plotted identical data at two x-ranges. The aliasing panel added no noise while the others did. | (c) is now a three-rate sweep from one continuous-time signal on a shared dB scale. Added a reconstruction figure. |
| 02 | The "resolution limit" figure used tones 4.1 bins apart, which resolve trivially, so it demonstrated no limit. | Three separations at 1.5, 2.5 and 12 bins, with the valley depth reported for each. |
| 03 | Panels (c) and (d) used different spectral conventions (dB vs raw `rfft`) side by side. | Unified through `theme.single_sided_mag`. Panel (b) replaced with the IIR startup transient. |
| 04 | `shading='gouraud'` interpolated a 5-column STFT grid into a smooth gradient that misrepresented the actual resolution. Three independent colorbars squeezed each panel. | Cell-level rendering with the grid dimensions annotated, one shared colormap and colorbar. |
| 12 | The "imaging artifacts" panel was plotted to `xlim(0, 1000)` when the images live at 1950, 1850 and 1700 Hz, so no artifact was visible. | Axis opened to 0–2000 Hz. |
| 12 | Four panels of one 2×2 grid used three different horizontal scales. | One shared axis. |
| 09 | The transition band occupied ~5% of the plotted width; the linear-phase panel was an unwrapped phase ramp reaching −6000°. | Zoomed transition with a full-range inset; group delay replaces phase. |
| 10 | The y-axis labelled "MSE" was the unaveraged `e[n]²`; the step-size sweep never crossed the stability bound, so no divergence was shown. | Running MSE with the noise floor marked; sweep extended past the bound; coloured input so LMS/NLMS/RLS actually differ. |
| 11 | `fig11_order_selection` plotted no criterion and largely duplicated `fig11_short_data`. | AIC/BIC plus held-out error, which is what exposes the overfitting at p = 32 on N = 64. |
| 08 | No estimator was validated against a known truth, though the signal was provably white. | 0 dB reference line for white, closed-form AR(1) curve overlaid. |

### Consistency and infrastructure

- `scripts/theme.py` added and imported by all 12 scripts: one typography scale,
  one grid weight, semantic colours with fixed meaning series-wide, one
  colormap, one amplitude-spectrum convention.
- 8 control characters removed from `02-fft.md`. They were `0x07` where
  `\approx` belonged and `0x0C` where `\frac` belonged, so the Parseval display
  blocks did not render at all.
- Article 01 said the series had six articles. Now twelve, with all twelve
  listed.
- Article 06's missing next-article link added; the chain 01→12 is unbroken.
- Language-mixing bugs fixed (`直观ly`, `叠加ing`).
- The Blackman side-lobe figure was −74 dB in articles 04 and 09 but −58 dB in
  article 02. The correct value for 3-term `scipy.signal.blackman` is −58 dB;
  −74 dB is the 4-term Blackman-Harris or a filter stopband figure.
- All 12 articles now have 3 bilingual exercise pairs (items 1–3 Chinese,
  4–6 English). Previously 4 articles had no exercises and 8 had only one
  language.
- `tools/build_series.sh` enumerated articles 01–06 by name and silently skipped
  07–12. Now discovers `articles/*.md`, passes a CJK font to XeLaTeX, and
  reports a missing engine as `[no xelatex]` instead of failing silently.
- `requirements.txt` dropped pandas and pyyaml (never imported) and raised the
  matplotlib floor to 3.9 and scipy to 1.9, which are where the APIs the scripts
  use actually landed.

---

## Exercise solutions (added after the rewrite)

Every one of the 36 exercises now has a worked solution in `solutions/`, with a
runnable script that prints every number the solution quotes and writes a figure
to `assets/solutions/`. The solutions are bilingual on the same convention as the
articles, and each exercise is structured as 做法 / 量測結果 / 為什麼 / 陷阱
followed by the English Method / Measured results / Why / Pitfalls.

**Writing them was itself an audit.** Eleven of the 36 exercises stated a numeric
prediction that measurement contradicts, and two more contained a factual error.
In every case the solution reports what was measured and says so explicitly.

| Article / exercise | The exercise predicted | Measured |
|---|---|---|
| 01 / 3 | $e^{j0.9n}u[n]$ has an ROC containing the unit circle | $\lvert z\rvert < 1$ **excludes** it, so that sequence has no DTFT either. The article's own body text had this right; the exercise contradicted the body and has been corrected. |
| 02 / 2 | a 0.3 Hz pair needs $N = 65536$ to separate | it separates at $N = 16384$ (16.4 s, −29.3 dB); 65536 is 4x more observation than needed |
| 03 / 1 | rolling the coefficients restores linear phase | a circular roll does not. A pure causal delay does (+1 sample → 128.999 samples, p-p 0.0298) |
| 03 / 3 | at $N = 512$ with a 257-tap kernel the error spreads across the record | the tail wraps exactly once and the error still sits in samples 0–255. Every sample is wrong only once $N < M-1$ |
| 04 / 3 | amplitude ripple appears at *high* overlap | for a Hann window it appears at *low* overlap; $R \ge 0.75$ is exactly flat, and the safe set is not monotone in $R$ |
| 05 / 2 | the MSE-optimal $\lambda/\sigma$ is "clearly below 1" | 3.131 (hard), 1.707 (soft) |
| 05 / 3 | `get_level(3, 'greedy')` selects the best tree | pywt 1.8 accepts only `natural` and `freq`; the best basis is hand-implemented |
| 06 / 2 | the detector finds 13 of 13 beats with the ectopic one | 12 of 13; the ectopic beat is lost to the expanding threshold |
| 07 / 1 | the Chebyshev denominator is "much larger" than Butterworth's | 4.9 % larger, and the stopband is 1.40 dB *worse* at the same 20 Hz label |
| 10 / 2 | $\mathrm{trace}(\lvert P - P^{\mathsf{T}}\rvert)$ measures the symmetry loss | identically zero, because `trace` takes the diagonal of a skew-symmetric matrix |
| 10 / 3 | raising $\sigma_v$ 100x offsets the two dB curves by $20\log_{10}100$ | $20\log_{10}100 = 40$ dB, and misadjustment is a ratio so the correct prediction is 0 dB; measured −0.04 to +0.34 dB |
| 11 / 1 | the AR SNR threshold "agrees exactly" with the $2f_s/N$ Rayleigh criterion | it resolves 3.68x finer. Rayleigh predicts the $1/N$ scaling, not the constant |
| 11 / 3 | at $p = 60$ on $N = 64$, $\lvert k_m\rvert$ approaches 1 and the guard refuses | $\max\lvert k_m\rvert$ saturates at 0.888 and is identical for every $p$ from 32 to 63 |
| 12 / 1 | the reachable 50 Hz amplitude range is $[1.3, 1.7]$ | 1.7 is impossible; the triangle inequality caps the phasor sum at 1.5. Measured [0.5067, 1.5083] against the analytic [0.5, 1.5] |

Two further items were reported rather than silently fixed, because the fix
belongs in the article rather than in a solution: article 09's exercise 2 asks
for a $\beta$ at which two stopband figures coincide, and no such $\beta$ exists;
article 06's exercise 3 needs `wfdb`, which is not installed, so its solution runs
a labelled synthetic stand-in and marks the real-record path untested.

## Build

`build_series.sh` now builds three things into `build/`: `articles/` (12 pages),
`solutions/` (13 pages including the index), and `pdf/`. They are separate
directories because their link depths differ — a solution page links sideways to
its neighbours and up into the articles, an article links down into its solution.

`tools/fix_links.py` rewrites the intra-series `.md` links to `.html` in the
generated pages only, so the sources stay navigable on GitHub while the build
resolves. A link is rewritten only when its target was actually built, so a
genuinely missing page still shows up as broken rather than being repointed at
nothing.

## Verified current state

Re-run these rather than trusting the numbers above.

| Check | Result |
|-------|--------|
| Scripts running clean | 12/12, no warnings, no deprecation notices |
| Scripts importing `theme` | 12/12 |
| `np.random.seed(42)` | 12/12 |
| Control characters in articles | 0 |
| Figures referenced but missing | none |
| Figures present but unreferenced | none |
| Dangling internal links | none |
| Navigation chain | 01→12 unbroken |
| Article figures | 30, all regenerated |
| Solution figures | 37, all regenerated and all referenced |
| Solution documents | 12 markdown + 12 scripts, all run clean |
| Bilingual sections in solutions | every exercise balanced zh/en |
| Dangling `.md` links | none, articles or solutions |
| Internal `.md` links rewritten at build | 153 |

---

## Known limitations

These are properties of the environment, not defects to fix:

- **PDF output needs xelatex**, which is not installed here. HTML builds fine
  for all 12 articles.
- **`scripts/experiments/`** holds ~20 MB of unrelated media plus four scripts
  that predate the series. Gitignored and unused.
- **Wall-clock timings** in articles 02 and 03 vary between runs. Those articles
  quote operation counts and ratio trends rather than milliseconds for this
  reason. Do not "correct" them by pasting in one run's numbers.
- **Article 06's HRV figures** depend on the RSA model in the script. Changing
  the noise or beat model invalidates the printed SDNN/RMSSD values.

## Not yet verified

- Article 09's Type III/IV forced-zero table is derived and measured internally
  (−306 to −329 dB) but was not cross-checked against a primary reference.
- No external reader has checked the English prose in any article.
- Articles have not been built to PDF, so LaTeX-level rendering of the display
  math is unconfirmed. The 8 control characters that were removed were invisible
  to a text read but fatal to a renderer, which is the argument for building a
  PDF once xelatex is available.