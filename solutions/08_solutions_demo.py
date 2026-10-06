#!/usr/bin/env python3
"""Article 08 — exercise solutions.

Generates
    assets/solutions/sol08_nongaussian.png   where chi^2_2 fails, and where it does not
    assets/solutions/sol08_sidelobe.png      roll-off rates, the unwindowed-Welch
                                            trap, and the overlap sweep
    assets/solutions/sol08_enbw_trade.png    ENBW against the single-bin reading
    assets/solutions/sol08_coherence.png     attribution, and the resolution near unity

Every number quoted in solutions/08_solutions.md is printed here. Ensemble
statistics use fixed Generator objects rather than the global seed, so each table
is reproducible regardless of how many draws the earlier sections made.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import coherence, get_window, periodogram, welch

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

FS = 1000.0
ONE_SIDED = 2.0 / FS                 # unit-variance white noise, per-Hz density
WHITE_DB = 10.0 * np.log10(ONE_SIDED)
PRETTY = {"boxcar": "Rectangular", "hann": "Hann", "hamming": "Hamming",
          "blackman": "Blackman"}
WINDOWS = theme.default_windows()
COLS = {"boxcar": theme.C_ERROR, "hann": theme.C_TRUTH, "hamming": theme.C_ESTIMATE,
        "blackman": theme.C_REFERENCE}
D_OCT = 20 * np.log10(2.0)           # 6.0206 dB per octave


def periodogram_seg(x, drop=0):
    """One-sided density periodogram of x: rectangular window, constant removed.

    scipy's scaling, 2|X|^2/L with the DC and Nyquist bins halved. A relative
    standard deviation is scale-free, so the constant cannot move any spread
    reported below -- which is the point part (b) of exercise 1 turns out to make.
    """
    seg = np.asarray(x[:x.size - drop], dtype=float)
    seg = seg - seg.mean()
    S = np.abs(np.fft.rfft(seg)) ** 2 / (FS * seg.size)
    S[1:] *= 2.0
    if seg.size % 2 == 0:
        S[-1] *= 0.5
    return S


def bin_slice(L):
    """Bin indices covering 40-460 Hz: away from DC and from Nyquist."""
    df = FS / L
    return slice(int(round(40.0 / df)), int(round(460.0 / df)))


def cv_of(tr):
    """Median over bins of the coefficient of variation across the ensemble.

    Measured bin by bin on purpose. Averaging the PSD across bins first divides
    the measured spread by sqrt(n_bins), which hides the effect under study.
    """
    return float(np.median(tr.std(axis=0, ddof=1) / tr.mean(axis=0)))


DISTS = [
    ("gaussian", 3.0, "Gaussian"),
    ("uniform", 1.8, "Uniform"),
    ("laplace", 6.0, "Laplace"),
    ("student_t3", np.inf, "Student t nu=3"),
]
KAPPA_TXT = {3.0: "3.0", 1.8: "1.8", 6.0: "6.0", np.inf: r"\infty"}
DCOL = {"gaussian": theme.C_MEASURED, "uniform": theme.C_TRUTH,
        "laplace": theme.C_ESTIMATE, "student_t3": theme.C_ERROR}


def kappa_str(kappa):
    return "inf" if not np.isfinite(kappa) else f"{kappa:.1f}"


TRUE_VAR = {"gaussian": 1.0, "uniform": 1.0 / 3.0, "laplace": 1.0,
            "student_t3": 1.5}       # scipy's standard_t(3) has var = df/(df-2)


def draw(kind, n, rng):
    if kind == "gaussian":
        return rng.standard_normal(n)
    if kind == "uniform":
        return rng.uniform(-1.0, 1.0, n)
    if kind == "laplace":
        return rng.laplace(0.0, 1.0 / np.sqrt(2.0), n)
    return rng.standard_t(3.0, size=n)


# ==========================================================================
# Exercise 1 — where does the periodogram's inconsistency break down?
# ==========================================================================
theme.exercise(1, "non-Gaussian records, and where chi^2_2 actually fails")

# The exercise's premise is that the chi-squared assumption "fails" for
# non-Gaussian i.i.d. samples, so a bin's variance must differ. The mechanism to
# test is the central limit theorem, because
#
#     X_k = sum_n x_n e^{-j 2 pi k n / L}
#
# is a sum of L INDEPENDENT terms whose fourth moment is kappa times the square of
# their second. Real and imaginary parts are each sums of L i.i.d. variables, so
# both are asymptotically Gaussian whatever kappa is; kappa enters only the
# O(1/L) correction. At L = 256 that correction is a fraction of a percent, well
# below the ensemble noise of the measurement itself. The regime where kappa
# DOES decide the variance is E|x|^4 = infinity.

N_REC = 10_000
L0 = 256
BLOCKS = 8
R = 400
B0 = bin_slice(L0)

print(f"\n  Records of {N_REC} samples; periodogram of nperseg = {L0} "
      f"(delta f = {FS / L0:.4f} Hz)")
print(f"  {R} independent records x {BLOCKS} non-overlapping blocks = "
      f"{R * BLOCKS} periodograms per distribution")
print(f"  spread measured bin by bin over the interior bins {B0.start}-"
      f"{B0.stop - 1}, then medianed over bins")


def ensemble(kind, drop=0, n_records=R, blocks=BLOCKS, length=L0, seed=20260518):
    rng = np.random.default_rng(seed)
    bs = bin_slice(length)
    tr = np.empty((n_records * blocks, bs.stop - bs.start))
    for r in range(n_records):
        rec = draw(kind, max(N_REC, blocks * length + drop), rng)
        for b in range(blocks):
            blk = rec[b * length:b * length + length]
            tr[r * blocks + b] = periodogram_seg(blk, drop=drop)[bs]
    return tr


ens = {kind: ensemble(kind) for kind, _, _ in DISTS}
theme.table(
    [[lab, kappa_str(kap), f"{cv_of(ens[kind]):.4f}"]
     for kind, kap, lab in DISTS],
    ["distribution", "kurtosis", "measured CV of one interior bin"])
print("\n  chi^2_2 predicts a relative standard deviation of 1.0000 for every")
print("  interior bin of every i.i.d. record with a finite variance, and the three")
print("  distributions with a finite fourth moment all read 1 to the precision the")
print("  ensemble can resolve. kappa moves the O(1/L) correction, not the limit;")
print(f"  the standard error of each estimate here is about "
      f"{100 / np.sqrt(2 * R * BLOCKS):.1f} %.")

# The mechanism behind that agreement: the CLT acts on the L-term weighted SUM, not
# on a single term, so kurtosis can only reach the variance through an O(1/L)
# correction. Print the correction and the ratio it predicts, next to what was
# measured, so the article can quote both.
print("\n  Mechanism: the CLT applies to the L-term weighted sum, so the complex")
print("  Gaussian limit -- and hence chi^2_2 -- holds whatever the input law is.")
print("  A real record splits into L/2 real and L/2 imaginary degrees of freedom,")
print("  which is where the factor 2 in the reference CV comes from.")
print(f"\n  {'distribution':<14}{'kappa':>8}{'2/sqrt(L)':>12}"
      f"{'(kappa-3)/2L':>14}{'predicted':>12}{'measured':>12}{'measured %':>12}")
for kind, kap, lab in DISTS:
    cv_ref = 2.0 / np.sqrt(L0)
    if not np.isfinite(kap):
        corr, pred = np.inf, np.inf
    else:
        corr = (kap - 3.0) / (2.0 * L0)
        pred = np.sqrt(1.0 + corr)
    meas = cv_of(ens[kind])
    print(f"  {lab:<14}{kappa_str(kap):>8}{cv_ref:>12.4f}"
          f"{('inf' if not np.isfinite(corr) else f'{100 * corr:.2f} %'):>14}"
          f"{('inf' if not np.isfinite(pred) else f'{pred:.4f}'):>12}"
          f"{meas:>12.4f}{100 * (meas / 1.0 - 1.0):>11.2f} %")
print("\n  So kurtosis does change the variance, but as an O(1/L) correction, never as")
print("  a change of the limit. The only record whose limit is not reachable is the")
print("  one with an infinite fourth moment.")

# (b) The DC-corrected version: drop one sample before the DFT and renormalise by
# hand. A coefficient of variation cannot move under a rescaling, and dropping one
# sample changes kappa by O(1/L), so nothing should move.
fixed = {k: ensemble(k, drop=1) for k, _, _ in DISTS}
refine = np.sqrt(L0 / (L0 - 1.0))          # what chi^2_2L would predict for L-1
theme.table(
    [[lab, kappa_str(kap), f"{cv_of(ens[kind]):.4f}", f"{cv_of(fixed[kind]):.4f}",
      f"{cv_of(fixed[kind]) / cv_of(ens[kind]):.5f}", f"{refine:.5f}"]
     for kind, kap, lab in DISTS],
    ["distribution", "kurtosis", "CV at L=256", "CV at L=255", "measured ratio",
     "chi^2_2L refines"])
print(f"\n  The measured ratio sits between {min(cv_of(fixed[k]) / cv_of(ens[k]) for k, _, _ in DISTS):.5f}")
print(f"  and {max(cv_of(fixed[k]) / cv_of(ens[k]) for k, _, _ in DISTS):.5f}, against the "
      f"{refine:.5f} that a chi^2_2L refinement of the finite-L law predicts.")
print("  Renormalisation cannot move a ratio by construction, so the whole effect")
print("  available to the DC correction is the single dropped sample, worth 0.2 %.")

# The one bin where the chi-squared law really does fail, and for a reason that
# has nothing to do with the distribution: the raw, un-centred DC bin is a sum of
# L copies of the SAME variable, so the central limit theorem never applies.
dc_trace, dc_pred = {}, {}
for kind, kappa, lab in DISTS:
    rng = np.random.default_rng(444)
    v = np.array([np.abs(np.sum(draw(kind, L0, rng))) ** 2 / L0
                  for _ in range(20000)])
    dc_trace[kind] = float(v.std(ddof=1) / v.mean())
    dc_pred[kind] = (np.inf if not np.isfinite(kappa)
                     else float(np.sqrt(2.0 + (kappa - 3.0) / L0)))
theme.table(
    [[lab, kappa_str(kap), f"{dc_trace[kind]:.4f}",
      "inf" if not np.isfinite(dc_pred[kind]) else f"{dc_pred[kind]:.4f}",
      f"{np.sqrt(2.0):.4f}"]
     for kind, kap, lab in DISTS],
    ["distribution", "kurtosis", "raw DC bin CV", "sqrt(2 + (k-3)/L)",
     "sqrt(2)"])
print(f"\n  The raw, un-centred DC bin reads about sqrt(2) = {np.sqrt(2.0):.4f}, not")
print("  1, for every distribution INCLUDING the Gaussian one, and the exact value")
print("  sqrt(2 + (kappa - 3)/L) only moves it in the third decimal. sum_n x_n is L")
print("  copies of one variable, so Var((sum x_n)^2) = 2 L^2 sigma^4 exactly and")
print("  the bin is chi^2_1, never chi^2_2. Subtracting the mean does not repair")
print("  it, it drives the bin to exactly zero. This is the only DC effect a")
print("  single-bin variance can show, and it is a property of the bin.")

# The regime where the fourth moment does decide: E|x|^4 = infinity. Then
# Var(|X_k|^2) is itself infinite, the estimator has no finite variance, and the
# measured spread keeps growing with the ensemble instead of converging.
ENS_SIZES = [100, 400, 1600, 6400]
ens_grow = {}
for kind, kappa, lab in DISTS:
    rng = np.random.default_rng(77)
    recs = np.array([periodogram_seg(draw(kind, L0, rng))[B0]
                     for _ in range(ENS_SIZES[-1])])
    ens_grow[kind] = [cv_of(recs[:q]) for q in ENS_SIZES]
theme.table(
    [[lab] + [f"{v:.4f}" for v in ens_grow[k]] for k, _, lab in DISTS],
    ["distribution", *[f"R = {q}" for q in ENS_SIZES]])
for kind, kappa, lab in DISTS:
    g = ens_grow[kind]
    print(f"  {lab:20s} CV changes by {g[-1] / g[0]:.4f}x from R = {ENS_SIZES[0]} "
          f"to R = {ENS_SIZES[-1]}"
          + ("   <- no finite variance, it keeps climbing"
             if not np.isfinite(kappa) else ""))

# (c) Raise N from 256 to 65536 and repeat.
N_SWEEP = [256, 1024, 4096, 65536]
R_SWEEP = 200
sweep_cv, sweep_tot, sweep_bin = {}, {}, {}
for L in N_SWEEP:
    for kind, kappa, lab in DISTS:
        tr = ensemble(kind, n_records=R_SWEEP, blocks=1, length=L, seed=31 + L)
        sweep_cv[(kind, L)] = cv_of(tr)
        # What converges is the INTEGRATED spectrum: by Parseval the sum over
        # every bin of |X_k|^2/N is exactly the record's own power, whose relative
        # error falls as 1/sqrt(2N). What does not converge is any single bin.
        rng = np.random.default_rng(31 + L)
        pw = np.array([np.mean(draw(kind, L, rng) ** 2) for _ in range(400)])
        sweep_tot[(kind, L)] = float(np.median(
            np.abs(pw / TRUE_VAR[kind] - 1.0)))
        sweep_bin[(kind, L)] = float(np.median(np.abs(
            tr.mean(axis=0) / ONE_SIDED - 1.0)))
    print(f"  nperseg = {L:6d} done")
print()
theme.table(
    [[f"{L:6d}"] + [f"{sweep_cv[(k, L)]:.4f}" for k, _, _ in DISTS]
     for L in N_SWEEP],
    ["nperseg"] + [lab for _, _, lab in DISTS])
theme.table(
    [[f"{L:6d}"] + [f"{sweep_tot[(k, L)]:.4f}" for k, _, _ in DISTS]
     for L in N_SWEEP],
    ["nperseg"] + [lab for _, _, lab in DISTS])
print("  upper table: relative standard deviation of ONE interior bin (does not move)")
print("  lower table: relative error of the INTEGRATED spectrum, i.e. of the")
print("  record's own power against the record's true variance, normalised away")
print(f"  i.e. {1 / np.sqrt(2 * N_SWEEP[0]):.4f} then {1 / np.sqrt(2 * N_SWEEP[-1]):.4f})")
print(f"  For reference the ensemble-averaged SINGLE bin sits at "
      f"{min(v for k, L in sweep_bin for v in [sweep_bin[(k, L)]]):.4f} to")
print(f"  {max(sweep_bin[(k, L)] for k, _, _ in DISTS for L in N_SWEEP):.4f}, because its")
print(f"  error is set by the ensemble size (1/sqrt({R_SWEEP}) = "
      f"{1 / np.sqrt(R_SWEEP):.3f}) and not by N at all.")
for kind, kappa, lab in DISTS:
    cvs = [sweep_cv[(kind, L)] for L in N_SWEEP]
    tots = [sweep_tot[(kind, L)] for L in N_SWEEP]
    print(f"  {lab:20s} CV {cvs[0]:.4f} -> {cvs[-1]:.4f} "
          f"({abs(cvs[-1] / cvs[0] - 1) * 100:.2f} % change)   "
          f"integrated error {tots[0]:.4f} -> {tots[-1]:.4f}")

fig, axes = plt.subplots(1, 3, figsize=(16.4, 5.0))

ax = axes[0]
grid = np.linspace(-8, 8, 801)
PDFS = {
    "gaussian": np.exp(-0.5 * grid ** 2) / np.sqrt(2 * np.pi),
    "uniform": (np.abs(grid) < 1).astype(float) * 0.5,
    "laplace": np.exp(-np.abs(grid) * np.sqrt(2.0)) / np.sqrt(2.0),
    "student_t3": 0.36755 * (1.0 + grid ** 2 / 3.0) ** -2.0,
}
for kind, kappa, lab in DISTS:
    ax.plot(grid, PDFS[kind], color=DCOL[kind], lw=1.7,
            label=f"{lab} ($\\kappa$ = {KAPPA_TXT[kappa]})")
ax.set_xlim(-8, 8)
ax.set_ylim(0, 0.78)
ax.set_xlabel("x")
ax.set_ylabel("density")
ax.set_title("(a) Four unit-variance records;\nonly one lacks a finite 4th moment")
ax.legend(loc="upper right", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
for kind, kappa, lab in DISTS:
    ax.loglog(ENS_SIZES, ens_grow[kind], marker="o", ms=5, color=DCOL[kind],
              lw=1.6, label=lab)
ax.axhline(1.0, color=theme.C_REFERENCE, ls="--", lw=1.3,
           label=r"$\chi^2_2$ law = 1")
for q, cv in zip(ENS_SIZES, ens_grow["student_t3"]):
    ax.annotate(f"{cv:.3f}", xy=(q, cv), xytext=(0, 8), textcoords="offset points",
                fontsize=7.6, color=theme.C_ERROR, ha="center")
ax.set_ylim(0.85, max(ens_grow["student_t3"]) * 1.5)
ax.set_xlabel("ensemble size (independent records)")
ax.set_ylabel("measured relative standard deviation")
ax.set_title("(b) Only the infinite-fourth-moment record\nkeeps moving; the rest sit on 1")
ax.legend(loc="upper left", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[2]
for kind, kappa, lab in DISTS:
    ax.loglog(N_SWEEP, [sweep_cv[(kind, L)] for L in N_SWEEP], marker="o", ms=5,
              color=DCOL[kind], lw=1.6, label=lab)
ax.axhline(1.0, color=theme.C_REFERENCE, ls="--", lw=1.3,
           label=r"$\chi^2_2$ law = 1")
ax.set_ylim(0.7, sweep_cv[("student_t3", N_SWEEP[-1])] * 1.6)
ax.set_xlabel("record length $N$ (bins)")
ax.set_ylabel("measured relative standard deviation")
ax.set_title("(c) 256 -> 65536 samples: the Gaussian row moves by "
             f"{abs(sweep_cv[('gaussian', N_SWEEP[-1])] / sweep_cv[('gaussian', N_SWEEP[0])] - 1) * 100:.2f} %,\nthe three finite-fourth-moment rows "
             "all stay on 1")
ax.legend(loc="lower left", fontsize=8.0, ncol=2)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle("Exercise 1 — the central limit theorem, not the kurtosis, sets a "
             "single periodogram bin's variance", fontsize=12.5, y=1.02)
p = theme.save(fig, "sol08_nongaussian.png", subdir="solutions")
print(f"\nSaved: {p}")

# ==========================================================================
# Exercise 2 — side-lobe roll-off, the unwindowed-Welch trap, ENBW, overlap
# ==========================================================================
theme.exercise(2, "side-lobe roll-off, unwindowed Welch, ENBW and overlap")

# A side-lobe roll-off needs a main lobe, and a main lobe needs a tone: a white
# record has none, every bin of it is statistically identical. So the probe is a
# tone landing exactly on a bin centre. It is a COMPLEX tone on purpose. A real
# sinusoid also puts an image at -f0, i.e. 2K bins away, and that image lands in
# the same side-lobe region and contaminates the measurement; a complex
# exponential has one frequency and reproduces the window's own |W| exactly.
NP_S = 1024
DF_S = FS / NP_S
K_TONE = 51
F_TONE_S = K_TONE * DF_S
OVERSAMPLE = 16
probe = np.exp(2j * np.pi * F_TONE_S * np.arange(NP_S) / FS)
ENV_LO = [4, 8, 16, 32]

print(f"\n  Probe: a complex tone at {F_TONE_S:.4f} Hz = bin {K_TONE} exactly "
      f"(delta f = {DF_S:.4f} Hz, nperseg = {NP_S}),")
print(f"  spectrum evaluated on a {OVERSAMPLE}x zero-padded grid, so the side-lobe")
print("  envelope is read in four octave bands [4,8) [8,16) [16,32) [32,64) bins.")


def window_moments(w, P=4):
    """Coefficients of w[n] = a0 + sum_p a_p cos(2 pi p n / N), and the moment sums.

    For a periodic window,
        W(v) = (sin(pi v) / N) * (N/pi) * sum_{k>=0} M_{2k} / v^{2k+1},
    with M_{2k} = sum_p a_p p^{2k} and M_0 = a_0 + sum_p a_p. The side-lobe
    envelope therefore falls as 1/v, 1/v^3 or 1/v^5 according to the LOWEST moment
    that fails to cancel -- not according to the window's polynomial degree.
    """
    N = w.size
    n = np.arange(N)
    a = np.array([w.mean()] + [(2.0 / N) * np.sum(w * np.cos(2 * np.pi * p * n / N))
                               for p in range(1, P + 1)])
    pw = np.arange(a.size)
    m0, m2, m4 = [(a * pw ** k).sum() for k in (0, 2, 4)]
    expo = 1 if abs(m0) > 1e-6 else (3 if abs(m2) > 1e-6 else 5)
    return a, (m0, m2, m4), expo


lobe = {}
print(f"\n  {'window':<13}{'octave 4-8':>12}{'8-16':>9}{'16-32':>9}{'32-64':>9}"
      f"{'fitted':>11}{'predicted':>11}{'peak side lobe':>16}")
for wname in WINDOWS:
    w = get_window(wname, NP_S, fftbins=True)
    Xz = np.abs(np.fft.fft(w * probe, OVERSAMPLE * NP_S))
    Xn = Xz / Xz.max()
    kk = int(Xz.argmax())
    u = (np.arange(Xz.size) - kk) / OVERSAMPLE
    env = [20 * np.log10(Xn[(u >= lo) & (u < 2 * lo)].max()) for lo in ENV_LO]
    slope = float(np.polyfit(np.log2(ENV_LO), env, 1)[0])
    # Peak side lobe: the first deep null is the main lobe's edge, so the
    # following three bins hold the first side lobe for all four windows.
    # Search forward from the peak only: the array also contains the probe's
    # negative-frequency image at v = -2K, which sits at a spectral null and would
    # otherwise be mistaken for the main lobe's edge.
    i_null = kk + int(np.argmax(Xn[kk:] < 1e-6))
    psl = float(20 * np.log10(Xn[i_null + 1:i_null + 3 * OVERSAMPLE + 1].max()))
    a, mom, expo = window_moments(w)
    enbw = NP_S * np.sum(w ** 2) / np.sum(w) ** 2
    lobe[wname] = dict(u=u, Xn=Xn, Xn_off=Xn[kk:], env=env, slope=slope,
                       psl=psl, a=a, mom=mom,
                       expo=expo, enbw=enbw, pred=-expo * D_OCT)
    print(f"  {PRETTY[wname]:<13}{env[0]:>12.2f}{env[1]:>9.2f}{env[2]:>9.2f}"
          f"{env[3]:>9.2f}{slope:>8.2f}dB/oct{-expo * D_OCT:>8.2f}dB/oct{psl:>13.2f} dB")
print("\n  The coefficients a_p of w[n] = a0 + sum_p a_p cos(2 pi p n / N), and the")
print("  moment sums that decide the decay of the side-lobe envelope:")
theme.table(
    [[PRETTY[w], "  ".join(f"{v:+.3f}" for v in lobe[w]["a"][:3]),
      f"{lobe[w]['mom'][0]:+.3e}", f"{lobe[w]['mom'][1]:+.3e}",
      f"{lobe[w]['mom'][2]:+.3e}", f"1/v^{lobe[w]['expo']}"]
     for w in WINDOWS],
    ["window", "a0 a1 a2", "M_0", "M_2", "M_4", "envelope"])
print("  The roll-off rate is set by the lowest window moment that fails to")
print("  cancel. Rectangular and Hamming both fail at order 0 (M_0 = 1 and 0.08),")
print("  so both decay as 1/v and both read near -6 dB per octave; Hann and the")
print("  three-term Blackman cancel M_0 and fail at order 2 (M_2 = -0.500 and")
print("  -0.180), so both decay as 1/v^3 and read near -18 dB per octave. The")
print("  often-quoted -30 dB per octave belongs to the four-term Blackman, which")
print("  scipy does not ship; its measured rate is -18, not -30.")

# (b) Segmented but unwindowed. The exercise predicts higher side lobes and MORE
# variance after segmentation. Both halves are checked.
N_W = 4096
BW = slice(int(40 / DF_S), int(460 / DF_S))


def spread_scipy(kind, window, nperseg, noverlap, n_real=500, seed=909):
    """Measured relative standard deviation of one interior bin.

    scipy's ``periodogram`` has no nperseg -- it always treats the whole record as
    one segment -- so a single-periodogram row is fed a record of exactly nperseg
    samples. That is the only way to make K = 1 mean K = 1.
    """
    rng = np.random.default_rng(seed)
    fn = periodogram if kind == "single" else welch
    tr = np.array([fn(rng.standard_normal(nperseg if kind == "single" else N_W),
                      fs=FS, window=window,
                      **({} if kind == "single"
                         else dict(nperseg=nperseg, noverlap=noverlap)))[1][BW]
                   for _ in range(n_real)])
    k = 1 if kind == "single" else 1 + (N_W - nperseg) // (nperseg - noverlap)
    return cv_of(tr), k


CASE_B = [("single", "boxcar", NP_S, 0, "single periodogram, boxcar"),
          ("single", "boxcar", 2048, 0, "single periodogram, boxcar, L=2048"),
          ("welch", "boxcar", NP_S, 0, "Welch boxcar, no overlap"),
          ("welch", "boxcar", NP_S, NP_S // 2, "Welch boxcar, 50 % overlap"),
          ("welch", "hann", NP_S, 0, "Welch Hann, no overlap"),
          ("welch", "hann", NP_S, NP_S // 2, "Welch Hann, 50 % overlap")]
print(f"\n  Segmented versus not: white record of {N_W} samples, nperseg = {NP_S}, "
      f"500 records per row")
print(f"  {'estimator':<36}{'K':>5}{'measured CV':>14}{'1/sqrt(K)':>12}"
      f"{'ratio':>8}{'effective K':>14}")
seg_rows = []
for kind, wname, nps, nov, lbl in CASE_B:
    cv, k = spread_scipy(kind, wname, nps, nov)
    seg_rows.append(dict(label=lbl, w=wname, k=k, cv=cv))
    print(f"  {lbl:<36}{k:>5d}{cv:>14.4f}{1 / np.sqrt(k):>12.4f}"
          f"{cv * np.sqrt(k):>8.3f}{1 / cv ** 2:>14.2f}")
by_label = {r["label"]: r for r in seg_rows}
cv_single = by_label["single periodogram, boxcar"]["cv"]
cv_box_50 = by_label["Welch boxcar, 50 % overlap"]["cv"]
print(f"\n  The window's side-lobe peak is untouched by segmentation: boxcar reads")
print(f"  {lobe['boxcar']['psl']:.2f} dB for the single periodogram and for the 50 %-")
print("  overlapped Welch alike, because both apply the same window to every")
print("  segment. What changes is the noise floor, and it goes DOWN, from")
print(f"  {cv_single:.4f} to {cv_box_50:.4f}: a factor {1 / cv_box_50:.2f}, against the")
print(f"  1/sqrt(7) = {1 / np.sqrt(7):.4f} that K = 7 independent segments would give.")
print(f"  The shortfall is the overlap: 50 %-overlapped unwindowed segments are")
print(f"  correlated enough that the effective count is "
      f"{1 / cv_box_50 ** 2:.2f}, not 7, and the same Welch with a Hann window")
print(f"  recovers {by_label['Welch Hann, 50 % overlap']['cv']:.4f} "
      f"(effective K = {1 / by_label['Welch Hann, 50 % overlap']['cv'] ** 2:.2f}).")
print(f"  So the exercise's prediction is half right: unwindowed segmentation does")
print(f"  give worse side lobes than a WINDOWED Welch ({lobe['boxcar']['psl']:.2f} dB")
print(f"  against {lobe['hann']['psl']:.2f} dB at identical K), and it gives less")
print("  variance, not more.")

# (c) The two-way trade: an off-bin tone exactly half a bin off a centre, so the
# largest bin integrated over one bin width is the fraction one bin reports.
OFF_TONE = (K_TONE + 0.5) * DF_S
probe_half = np.sin(2 * np.pi * OFF_TONE * np.arange(NP_S) / FS)
TRUE_POWER = 0.5
trade = []
for wname in WINDOWS:
    _, P_h = welch(probe_half, fs=FS, window=wname, nperseg=NP_S, noverlap=0)
    read = float(P_h.max() * DF_S / TRUE_POWER)
    # The probe spectrum is stored from the peak outwards, so the half-bin offset
    # lives at index 0.5*OVERSAMPLE of that array, not of the raw FFT output.
    scallop = float(np.interp(0.5 * OVERSAMPLE,
                              np.arange(lobe[wname]["Xn_off"].size),
                              lobe[wname]["Xn_off"]))
    trade.append(dict(w=wname, enbw=lobe[wname]["enbw"], scallop=scallop,
                      closed=scallop ** 2 / lobe[wname]["enbw"], read=read,
                      db=10 * np.log10(lobe[wname]["enbw"]),
                      sd=20 * np.log10(scallop)))
print(f"\n  Off-bin probe at {OFF_TONE:.4f} Hz (bin {K_TONE} + 0.5), A = 1, "
      f"true power {TRUE_POWER}, K = 1")
print(f"  {'window':<13}{'ENBW':>9}{'noise/bin':>13}{'scallop':>12}"
      f"{'closed frac':>13}{'measured frac':>16}")
for t in trade:
    print(f"  {PRETTY[t['w']]:<13}{t['enbw']:>9.3f}{t['db']:>10.2f} dB"
          f"{t['sd']:>9.2f} dB{t['closed']:>13.4f}{t['read']:>16.4f}")
print("  noise/bin is 10log10(ENBW). The single-bin reading moves the other way:")
print(f"  the rectangular window under-reads the most ({trade[0]['read'] * 100:.1f} % of")
print(f"  the tone's power) and has the noisiest bin ({trade[0]['enbw']:.3f} bins);")
print(f"  the deepest window reaches {max(t['read'] for t in trade) * 100:.1f} % and pays")
print(f"  {max(t['db'] for t in trade):+.2f} dB of extra noise variance per bin.")

# (d) Overlap sweep against 1/sqrt(K_eff), K_eff = N (1 - overlap)/L.
OVERLAPS = [0.0, 0.25, 0.5, 0.75, 0.875]
ov_rows = []
for frac in OVERLAPS:
    nov = int(round(NP_S * frac))
    cv, k = spread_scipy("welch", "boxcar", NP_S, nov)
    k_eff = N_W * (1.0 - frac) / NP_S
    ov_rows.append((frac, nov, k, k_eff, cv, 1 / np.sqrt(k), 1 / np.sqrt(k_eff),
                    cv / (1 / np.sqrt(k_eff)), 1 / cv ** 2))
theme.table(
    [[f"{f * 100:5.1f} %", f"{nov:6d}", f"{k:5d}", f"{k_eff:8.2f}", f"{cv:9.4f}",
      f"{inv:9.4f}", f"{kff:10.4f}", f"{dep:10.4f}", f"{ek:9.2f}"]
     for f, nov, k, k_eff, cv, inv, kff, dep, ek in ov_rows],
    ["overlap", "noverlap", "K", "K_eff", "measured CV", "1/sqrt(K)",
     "1/sqrt(K_eff)", "departure", "effective K"])
worst = max(ov_rows, key=lambda r: abs(r[7] - 1.0))
print(f"\n  The largest departure from 1/sqrt(K_eff) is at {worst[0] * 100:.1f} %")
print(f"  overlap: measured {worst[4]:.4f} against {worst[6]:.4f}, a ratio of")
print(f"  {worst[7]:.4f}. K_eff assumes independent segments; at 87.5 % overlap")
print(f"  neighbours share 7 of every 8 samples, K_eff = {worst[3]:.2f} is not even a")
print(f"  segment count while the real K is {worst[2]}, and the effective count")
print(f"  saturates at {max(r[8] for r in ov_rows):.2f} against {ov_rows[-1][2]} nominal")
print("  segments. Overlapping unwindowed segments stop buying independent")
print("  information long before K grows.")

fig, axes = plt.subplots(1, 3, figsize=(16.4, 5.0))

ax = axes[0]
off_fine = np.logspace(np.log10(ENV_LO[0]), np.log10(2 * ENV_LO[-1]), 200)
for wi, wname in enumerate(WINDOWS):
    d = lobe[wname]
    band = (d["u"] >= ENV_LO[0]) & (d["u"] < 2 * ENV_LO[-1])
    ax.semilogx(d["u"][band], 20 * np.log10(d["Xn"][band]), color=COLS[wname],
                lw=0.8, alpha=0.5, label=PRETTY[wname])
    ax.semilogx(np.array(ENV_LO) * 1.5, d["env"], "o", ms=8, mfc="none",
                color=COLS[wname], mew=1.8)
    ax.semilogx(off_fine, d["env"][0] + d["slope"] * np.log2(off_fine / (ENV_LO[0] * 1.5)),
                ls=":", lw=1.1, color=COLS[wname])
    ax.annotate(f"{PRETTY[wname]} {d['slope']:.1f}", xy=(ENV_LO[-1] * 1.5, d["env"][3]),
                xytext=(-6, -16 - 11 * wi), textcoords="offset points", fontsize=7.8,
                color=COLS[wname], ha="right")
ax.set_xlim(ENV_LO[0] * 0.92, 2 * ENV_LO[-1] * 1.3)
ax.set_ylim(-135, -8)
ax.set_xlabel("frequency offset from the tone (bins)")
ax.set_ylabel("measured side-lobe envelope (dB)")
ax.set_title("(a) Octave-band envelope and its fitted slope\ncircles = band maxima, "
             "dotted = fit")
ax.legend(loc="lower left", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
labels = [r["label"] for r in seg_rows]
vals = [r["cv"] for r in seg_rows]
cols = [theme.C_ERROR if "boxcar" in r["label"] else theme.C_TRUTH for r in seg_rows]
xi = np.arange(len(seg_rows))
ax.bar(xi, vals, width=0.6, color=cols)
ax.plot(xi, [1 / np.sqrt(r["k"]) for r in seg_rows], "k_", ms=26, mew=2.2,
        label=r"$1/\sqrt{K}$, independent segments")
for i, r in enumerate(seg_rows):
    ax.annotate(f"{r['cv']:.3f}", xy=(i, r["cv"]), xytext=(0, 4),
                textcoords="offset points", ha="center", fontsize=8.0)
ax.set_xticks(xi)
ax.set_xticklabels(labels, fontsize=7.4, rotation=28, ha="right")
ax.set_ylabel("measured relative standard deviation")
ax.set_ylim(0, 1.25)
ax.set_title("(b) Segmentation LOWERS the variance,\nand only the window lowers "
             "the side lobes")
ax.legend(loc="upper right", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[2]
ovx = [r[0] * 100 for r in ov_rows]
ax.plot(ovx, [r[4] for r in ov_rows], "o-", color=theme.C_MEASURED, lw=1.7,
        ms=6, label="measured CV (boxcar)")
ax.plot(ovx, [r[6] for r in ov_rows], "s--", color=theme.C_TRUTH, lw=1.4, ms=6,
        label=r"$1/\sqrt{K_{\mathrm{eff}}}$")
ax.plot(ovx, [r[5] for r in ov_rows], "^:", color=theme.C_ESTIMATE, lw=1.4,
        ms=6, label=r"$1/\sqrt{K}$")
for f, nov, k, k_eff, cv, inv, kff, dep, ek in ov_rows:
    ax.annotate(f"{dep:.3f}", xy=(f * 100, cv), xytext=(0, -15),
                textcoords="offset points", fontsize=7.6, ha="center",
                color=theme.C_AXIS)
ax.set_xlabel("segment overlap (%)")
ax.set_ylabel("relative standard deviation")
ax.set_title(f"(c) Overlap sweep; at {worst[0] * 100:.1f} % the departure from\n"
             f"$1/\\sqrt{{K_{{\\rm eff}}}}$ is a factor {worst[7]:.3f}")
ax.legend(loc="upper right", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle("Exercise 2 — the window sets the side lobes and the bin bandwidth; "
             "segmentation only averages them", fontsize=12.5, y=1.02)
p = theme.save(fig, "sol08_sidelobe.png", subdir="solutions")
print(f"\nSaved: {p}")

fig, axes = plt.subplots(1, 2, figsize=(13.6, 4.8))

ax = axes[0]
xb = np.arange(len(WINDOWS))
ax.bar(xb - 0.21, [t["enbw"] for t in trade], width=0.42, color=theme.C_MEASURED)
ax.set_ylabel("ENBW (bins)")
ax.set_xticks(xb)
ax.set_xticklabels([PRETTY[t["w"]] for t in trade], fontsize=9)
ax.set_ylim(0, 2.1)
for i, t in enumerate(trade):
    ax.annotate(f"{t['enbw']:.3f}", xy=(i - 0.21, t["enbw"]), xytext=(0, 4),
                textcoords="offset points", ha="center", fontsize=8.2)
axr = ax.twinx()
axr.bar(xb + 0.21, [t["db"] for t in trade], width=0.42, color=theme.C_ESTIMATE)
axr.set_ylabel("extra noise variance per bin (dB)")
axr.set_ylim(0, 6.5)
for i, t in enumerate(trade):
    axr.annotate(f"{t['db']:+.2f}", xy=(i + 0.21, t["db"]), xytext=(0, 4),
                 textcoords="offset points", ha="center", fontsize=8.2,
                 color=theme.C_ESTIMATE)
ax.set_title("(a) ENBW, and the extra noise each bin carries\nat one fixed tap count")
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
ax.plot([t["enbw"] for t in trade], [t["read"] * 100 for t in trade], "o-",
        color=theme.C_MEASURED, lw=1.8, ms=7, label="measured single-bin reading")
ax.plot([t["enbw"] for t in trade], [t["closed"] * 100 for t in trade], "s--",
        color=theme.C_TRUTH, lw=1.4, ms=6,
        label=r"closed form $\mathrm{scallop}^2/\mathrm{ENBW}$")
LABEL_OFFSETS = {"hamming": (10, 7), "hann": (6, -12), "blackman": (6, -12),
                 "boxcar": (6, -12)}
for t in trade:
    ax.annotate(f"{PRETTY[t['w']]} {t['read'] * 100:.1f} %",
                xy=(t["enbw"], t["read"] * 100),
                xytext=LABEL_OFFSETS.get(t["w"], (6, -12)),
                textcoords="offset points", fontsize=8.2,
                ha="left" if t["w"] == "hamming" else "left")
ax.set_xlabel("ENBW (bins)")
ax.set_ylabel("fraction of the tone power one bin reports (%)")
ax.set_title("(b) The two-way trade: a deeper window is quieter\npast the transition "
             "band and reads a bin more faithfully")
ax.legend(loc="lower right", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 2 — ENBW is the price of a deeper side-lobe floor, and it "
             "is paid twice", fontsize=12.5, y=1.02)
p = theme.save(fig, "sol08_enbw_trade.png", subdir="solutions")
print(f"\nSaved: {p}")

# ==========================================================================
# Exercise 3 — coherence: attribution, and its resolution near unity
# ==========================================================================
theme.exercise(3, "coherence — separating shared from independent")

# (a) A 20 Hz tone shared by two channels plus independent noise. nperseg is
# chosen so that 20 Hz lands exactly on a bin (10 Hz bins, tone in bin 2, no
# scalloping), and the expected coherence of that bin has a closed form.
NP_A = 100
DF_A = FS / NP_A
TONE_A, AMP_A = 20.0, 1.0
SIG_BIG = 0.5
NREP = 100
BIN_A = int(round(TONE_A / DF_A))


def tone_coherence(n_rec, nps=NP_A, sigma=SIG_BIG, n_rep=NREP, seed=1234):
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n_rep):
        tl = np.arange(n_rec) / FS
        c = AMP_A * np.sin(2 * np.pi * TONE_A * tl)
        a = c + sigma * rng.standard_normal(n_rec)
        b = c + sigma * rng.standard_normal(n_rec)
        out.append(coherence(a, b, fs=FS, nperseg=nps,
                             noverlap=0)[1][int(round(TONE_A / (FS / nps)))])
    return np.array(out)


def coherence_population(p, q):
    """Population magnitude-squared coherence: E|S_xy|^2 / (E S_xx E S_yy)."""
    return (p * p + p * q + q * q) / (p + q) ** 2


def coherence_plug_limit(p, q):
    """Where a plug-in magnitude-squared coherence actually converges.

    Averaging K segments, |S_xy|^2 = |mean_i X_i Y_i*|^2. Only |T|^2 = p is
    coherent across segments; every tone-noise and noise-noise cross term is
    tied to one segment's noise and averages down like 1/K. So
        E|S_xy|^2 = p^2 + (2 p q + q^2)/K   ->   p^2  as K -> infinity,
    while E[S_xx S_yy] = (p+q)^2 exactly. The estimator therefore converges to
    the SQUARE of the power ratio, not the ratio itself.
    """
    return (p / (p + q)) ** 2


def coherence_finite_k(p, q, k):
    return (p * p + (2.0 * p * q + q * q) / k) / (p + q) ** 2


def tone_coherence_closed_form(k, p, q):
    """E[C_xy] for a DETERMINISTIC tone plus independent noise, k disjoint segments.

    The probe tone is deterministic and nperseg is a whole number of its periods,
    so every segment's tone contribution is the SAME complex number T with
    |T|^2 = p and Var(|T|^2) = 0. Writing S_xy = A + T u + T* v + w with u, v, w
    the averaged noise terms,

        E|S_xy|^2     = p^2 + (2 p q + q^2)/k
        E[S_xx S_yy]  = (p + q)^2        (the two auto-spectra are uncorrelated)

    so the plug-in estimate converges not to the population coherence
    1 - pq/(p+q)^2 but to the SQUARE of the power ratio, (p/(p+q))^2: the
    estimator uses |E[S_xy]|^2 where the definition asks for E|S_xy|^2.
    """
    return coherence_finite_k(p, q, k)


P_C = float(welch(AMP_A * np.sin(2 * np.pi * TONE_A * np.arange(400) / FS),
                  fs=FS, window="hann", nperseg=NP_A, noverlap=0)[1][BIN_A])
Q_D = 2.0 * SIG_BIG ** 2 / FS             # white-noise density, per Hz
print(f"\n  (a) shared {TONE_A:.0f} Hz tone (A = {AMP_A}) plus independent noise "
      f"sigma = {SIG_BIG}")
print(f"  nperseg = {NP_A}, delta f = {DF_A:.4f} Hz, tone on bin {BIN_A}")
print(f"  tone power in that bin = {P_C:.6f};  white density = 2 sigma^2/fs = "
      f"{Q_D:.6f};  per-bin SNR = {P_C / Q_D:.1f}")
print(f"  the limit p/(p+q) = {P_C / (P_C + Q_D):.4f} is what K -> infinity gives")
a_rows = []
print(f"  nperseg {NP_A}, sigma = {SIG_BIG}: in-bin SNR {P_C / Q_D:.1f}, "
      f"p/(p+q) = {P_C / (P_C + Q_D):.4f}, (p/(p+q))^2 = "
      f"{(P_C / (P_C + Q_D)) ** 2:.4f}")
print(f"  {'N':>7}{'K':>7}{'measured':>11}{'closed form':>14}{'difference':>12}")
for n_rec in (100, 200, 400, 800, 1600, 6400, 25600):
    k = n_rec // NP_A
    meas = float(tone_coherence(n_rec, nps=NP_A, n_rep=NREP,
                                seed=1234 + n_rec).mean())
    closed = tone_coherence_closed_form(k, P_C, Q_D)
    a_rows.append((NP_A, k, P_C, Q_D, meas, closed))
    print(f"  {n_rec:>7d}{k:>7d}{meas:>11.4f}{closed:>14.4f}"
          f"{meas - closed:>+12.4f}")

c_perf = coherence(AMP_A * np.sin(2 * np.pi * TONE_A * np.arange(400) / FS),
                   AMP_A * np.sin(2 * np.pi * TONE_A * np.arange(400) / FS),
                   fs=FS, nperseg=NP_A, noverlap=0)[1][BIN_A]
c_sig = tone_coherence(400, nps=NP_A, n_rep=NREP, seed=1234)
print(f"\n  perfect sharing (n1 = n2 = 0) reads {c_perf:.6f} -- exactly 1, because")
print("  the cross-spectrum and both auto-spectra are then the same real number, so")
print("  the ratio is 1 at any K and with any window. That is algebra, not")
print("  statistics.")
print(f"  with independent noise sigma = {SIG_BIG} the reading is "
      f"{c_sig.mean():.4f} +- {c_sig.std(ddof=1):.4f} over {NREP} records, range")
print(f"  {c_sig.min():.4f} .. {c_sig.max():.4f}. K = 1 reads exactly 1.000000 for")
print("  ANY two real signals, because a single segment gives |X conj(Y)| = |X||Y|,")
print("  so the magnitude-squared coherence is identically 1. Averaging is not an")
print(f"  improvement here, it is the estimator: K = 4 already reads "
      f"{a_rows[2][4]:.4f} and the")
print(f"  sequence settles at {a_rows[-1][4]:.4f}, against the closed-form limit "
      f"(p/(p+q))^2 = {(P_C / (P_C + Q_D)) ** 2:.4f}.")

# (b) Sweep nperseg with a small independent noise. Two configurations, because
# the exercise's quoted truth 1/(1+sigma^2) is the truth only for a BROADBAND
# shared signal; with a tone the band average is dominated by empty bins.
N_LONG = 16384
NREP_B = 40
SIG_SMALL = 0.05
NP_B_SWEEP = [64, 128, 256, 512, 1024]
rng = np.random.default_rng(99)
tl = np.arange(N_LONG) / FS
tone_long = AMP_A * np.sin(2 * np.pi * TONE_A * tl)
print(f"\n  (b) sigma = {SIG_SMALL}, N = {N_LONG}, {NREP_B} records per row, "
      f"coherence averaged over the interior bins")
POP_B = coherence_population(1.0, SIG_SMALL ** 2)
LIM_B = coherence_plug_limit(1.0, SIG_SMALL ** 2)
print(f"  shared signal of power 1, own noise power {SIG_SMALL ** 2:.4f}: the")
print(f"  population coherence E|S_xy|^2/((p+q)^2) is {POP_B:.4f} = 1/(1+s^2), and")
print(f"  the plug-in estimator converges to (p/(p+q))^2 = {LIM_B:.4f}")
print(f"  {'nperseg':>8}{'K':>6}{'tone case':>12}{'broadband case':>17}"
      f"{'1/(1+s^2)':>12}{'(1/(1+s^2))^2':>15}{'1/(1-1/K)':>13}")
b_rows = []
for nps in NP_B_SWEEP:
    nov = nps // 2
    k = 1 + (N_LONG - nps) // (nps - nov)
    lo = slice(2, nps // 2 - 1)
    tone_means, wide_means = [], []
    for _ in range(NREP_B):
        a = tone_long + SIG_SMALL * rng.standard_normal(N_LONG)
        b = tone_long + SIG_SMALL * rng.standard_normal(N_LONG)
        tone_means.append(coherence(a, b, fs=FS, nperseg=nps, noverlap=nov)[1][lo].mean())
        cc = rng.standard_normal(N_LONG)
        a2 = cc + SIG_SMALL * rng.standard_normal(N_LONG)
        b2 = cc + SIG_SMALL * rng.standard_normal(N_LONG)
        wide_means.append(coherence(a2, b2, fs=FS, nperseg=nps, noverlap=nov)[1][lo].mean())
    b_rows.append((nps, k, float(np.mean(tone_means)), float(np.mean(wide_means))))
    print(f"  {nps:>8d}{k:>6d}{np.mean(tone_means):>12.4f}"
          f"{np.mean(wide_means):>17.4f}{POP_B:>12.4f}{LIM_B:>15.4f}"
          f"{1 / (1 - 1 / k):>13.4f}")
print(f"  The broadband column is the configuration the quoted truth describes, and")
print(f"  it reads {min(r[3] for r in b_rows):.4f} to "
      f"{max(r[3] for r in b_rows):.4f} for K from")
print(f"  {b_rows[0][1]} to {b_rows[-1][1]}. That is not an unexplained bias of")
print(f"  {POP_B - LIM_B:.4f}: it is EXACTLY (1/(1+s^2))^2 = {LIM_B:.4f}, the square of")
print(f"  the quoted truth {POP_B:.4f}. A plug-in magnitude-squared coherence")
print("  converges to the square of the power ratio, because only the shared part")
print("  is coherent across segments and every tone-noise cross term averages down")
print("  like 1/K. The gap therefore does not shrink with K, and it is not a")
print("  finite-sample artefact.")
print("  The tone column reads far lower, and that is not a failure: a tone puts")
print("  power in a handful of bins and the band average is dominated by bins that")
print("  hold independent noise only, where the coherence is genuinely near zero.")
print(f"  The bound 1/(1-1/K) reads {1 / (1 - 1 / b_rows[-1][1]):.4f} at K = "
      f"{b_rows[-1][1]}, which is")
print("  above 1: a magnitude-squared coherence is a ratio of measured spectra,")
print("  it cannot exceed 1, and a bound above 1 describes nothing measured.")

# (c) Two tones, 20 Hz at A = 1 and 45 Hz at A = 0.01, plus independent noise.
NP_C = 200
DF_C = FS / NP_C
N_C = 8000
SIG_C = 0.5
tc = np.arange(N_C) / FS
shared_c = (AMP_A * np.sin(2 * np.pi * 20.0 * tc)
            + 0.01 * np.sin(2 * np.pi * 45.0 * tc))
rng = np.random.default_rng(555)
# noverlap = 0 on purpose: 200 samples is a whole number of periods of both
# 20 Hz (50) and 45 Hz (22.22 -> 9 cycles), but 50 % overlap would start the odd
# segments half a period off the 45 Hz tone and cancel it.
f_c, C_C = coherence(shared_c + SIG_C * rng.standard_normal(N_C),
                     shared_c + SIG_C * rng.standard_normal(N_C),
                     fs=FS, nperseg=NP_C, noverlap=0)
K_C = 1 + (N_C - NP_C) // NP_C
i_low, i_high = int(round(20.0 / DF_C)), int(round(45.0 / DF_C))
_, P_shared = welch(shared_c, fs=FS, window="hann", nperseg=NP_C, noverlap=0)
_, P_own = welch(SIG_C * rng.standard_normal(N_C), fs=FS, window="hann",
                 nperseg=NP_C, noverlap=0)
theme.table(
    [["20 Hz, A = 1.00", f"{P_shared[i_low]:.4e}", f"{P_own[i_low]:.4e}",
      f"{P_shared[i_low] / P_own[i_low]:.2f}", f"{C_C[i_low]:.4f}"],
     ["45 Hz, A = 0.01", f"{P_shared[i_high]:.4e}", f"{P_own[i_high]:.4e}",
      f"{P_shared[i_high] / P_own[i_high]:.4f}", f"{C_C[i_high]:.4f}"]],
    ["component", "shared power in bin", "own power in bin", "in-bin SNR",
     "measured C"])
print(f"\n  (c) nperseg = {NP_C} (delta f = {DF_C:.2f} Hz, K = {K_C}), "
      f"sigma = {SIG_C} per channel")
print(f"  The 45 Hz tone sits {P_shared[i_low] / P_shared[i_high]:.0f} times below "
      f"the 20 Hz tone in the")
print(f"  spectrum, at an in-bin SNR of "
      f"{P_shared[i_high] / P_own[i_high]:.4f} against "
      f"{P_shared[i_low] / P_own[i_low]:.0f}, and reads")
print(f"  {C_C[i_high]:.4f} against {C_C[i_low]:.4f} at 20 Hz. Coherence fails in a "
      f"low-SNR bin long before")
print("  the tone stops being visible in a single-channel PSD.")

# (d) A shared broadband component plus each channel's own noise: a plateau whose
# height the exercise says is P_shared / (P_shared + P_own). Measured, it is the
# SQUARE of that ratio, for the reason given in coherence_plug_limit().
N_D = 16384
NP_D = 1024
SIG_D = 0.5
NREP_D = 20
P_D, Q_D_ = 1.0, SIG_D ** 2
POP_D = coherence_population(P_D, Q_D_)
LIM_D = coherence_plug_limit(P_D, Q_D_)
d_rows = []
rng = np.random.default_rng(888)
f_d = None
for nps in (1024, 512, 256, 128, 64):
    k = 1 + (N_D - nps) // nps
    acc = []
    for _ in range(NREP_D):
        cc = rng.standard_normal(N_D)
        a = cc + SIG_D * rng.standard_normal(N_D)
        b = cc + SIG_D * rng.standard_normal(N_D)
        f_d, c_d = coherence(a, b, fs=FS, nperseg=nps, noverlap=0)
        acc.append(c_d[8:-8])
    acc = np.array(acc)
    d_rows.append((nps, k, float(acc.mean()), coherence_finite_k(P_D, Q_D_, k)))
print(f"\n  (d) shared white (power {P_D:.0f}) + independent noise "
      f"(power {Q_D_:.2f}), N = {N_D}, {NREP_D} records, disjoint segments")
theme.table(
    [[f"{nps:8d}", f"{k:5d}", f"{meas:9.4f}", f"{cl:9.4f}", f"{meas - cl:+9.4f}"]
     for nps, k, meas, cl in d_rows],
    ["nperseg", "K", "measured plateau", "closed form", "difference"])
print(f"  the population coherence E|S_xy|^2/((p+q)^2) = "
      f"({P_D:.0f}^2 + {P_D:.0f}x{Q_D_:.2f} + {Q_D_:.4f})/{(P_D + Q_D_) ** 2:.4f} "
      f"= {POP_D:.4f},")
print(f"  which is the 1/(1+s^2) = {POP_D:.4f} the exercise quotes. The measurement")
print(f"  converges to (p/(p+q))^2 = {LIM_D:.4f} instead, leaving a gap of "
      f"{POP_D - d_rows[-1][2]:.4f} that")
print(f"  is still {POP_D - d_rows[-1][2]:.4f} at K = {d_rows[-1][1]} disjoint "
      f"segments and does not shrink.")
_, P_shared_w = welch(rng.standard_normal(N_D), fs=FS, window="hann",
                      nperseg=1024, noverlap=0)
print(f"  the shared PSD reads {10 * np.log10(np.median(P_shared_w[8:-8])):.2f} dB/Hz "
      f"against its own {10 * np.log10(2 * SIG_D ** 2 / FS):.2f} dB/Hz, a power ratio of "
      f"1 : {SIG_D ** 2:.2f}.")
# 50 % overlap at the article's own settings, for comparison
rng = np.random.default_rng(888)
ov = []
for _ in range(NREP_D):
    cc = rng.standard_normal(N_D)
    a = cc + SIG_D * rng.standard_normal(N_D)
    b = cc + SIG_D * rng.standard_normal(N_D)
    f_plateau, c_pl = coherence(a, b, fs=FS, nperseg=NP_D,
                                noverlap=NP_D // 2)
    f_plateau = f_plateau[8:-8]
    ov.append(c_pl[8:-8])
ov = np.array(ov)
K_OV = 1 + (N_D - NP_D) // (NP_D // 2)
print(f"  at the article's own nperseg = {NP_D} with 50 % overlap (K = {K_OV}) the "
      f"plateau reads {ov.mean():.4f}, only")
print(f"  {d_rows[0][2] - ov.mean():.4f} below the disjoint K = {d_rows[0][1]} case, "
      f"so the overlap is not what")
print(f"  costs {POP_D - ov.mean():.4f} -- taking the square is.")
plateau = ov

fig, axes = plt.subplots(2, 2, figsize=(15.6, 8.6))

ax = axes[0, 0]
ax.hist(c_sig, bins=24, color=theme.C_MEASURED, alpha=0.85, edgecolor="white",
        label=f"independent noise, mean {c_sig.mean():.4f}")
ax.axvline(P_C / (P_C + Q_D), color=theme.C_TRUTH, ls="--", lw=1.6,
           label=f"limit $p/(p+q)$ = {P_C / (P_C + Q_D):.4f}")
ax.axvline(c_perf, color=theme.C_ERROR, ls="-", lw=1.8,
           label=f"perfect sharing {c_perf:.6f}")
ax.set_xlabel(f"$C_{{xy}}$ at {TONE_A:.0f} Hz, nperseg = {NP_A}")
ax.set_ylabel("records")
ax.set_title(f"(a) {NREP} records at one bin: perfect sharing is 1\nexactly, "
             "independent noise is not")
ax.legend(loc="upper left", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[0, 1]
ks = [r[1] for r in a_rows]
ax.semilogx(ks, [r[4] for r in a_rows], "o-", color=theme.C_ESTIMATE, lw=1.8, ms=7,
            label="measured, coherent tone + noise")
ax.semilogx(ks, [r[5] for r in a_rows], "s--", color=theme.C_TRUTH, lw=1.4, ms=6,
            label=r"closed form for $K$ disjoint segments")
ax.semilogx(ks, [r[2] / (r[2] + r[3]) for r in a_rows], ":", color=theme.C_MEASURED,
            lw=1.6, label=r"population $p/(p+q)$")
for k, r in zip(ks, a_rows):
    ax.annotate(f"{r[4]:.4f}", xy=(k, r[4]), xytext=(0, 9),
                textcoords="offset points", fontsize=7.6, ha="center",
                color=theme.C_ESTIMATE)
ax.set_xlim(ks[0] * 0.7, ks[-1] * 1.6)
ax.set_ylim(0.93, 1.005)
ax.set_xlabel("number of averages $K$")
ax.set_ylabel(f"$C_{{xy}}$ at {TONE_A:.0f} Hz")
ax.set_title(f"(b) A coherent tone's coherence FALLS with K\nto "
             f"{(P_C / (P_C + Q_D)) ** 2:.4f}, the square of the power ratio")
ax.legend(loc="lower right", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[1, 0]
ks2 = [r[1] for r in b_rows]
ax.semilogx(ks2, [r[3] for r in b_rows], "o-", color=theme.C_TRUTH, lw=1.8, ms=7,
            label="measured, broadband shared")
theme.mark_truth_line(ax, POP_B, f"population $1/(1+s^2)$ = {POP_B:.4f}")
ax.semilogx(ks2, [1 / (1 - 1 / k) for k in ks2], "s:", color=theme.C_ERROR, lw=1.5,
            ms=6, label=r"$1/(1-1/K)$, the bound in circulation")
ax.semilogx(ks2, [LIM_B] * len(ks2), "-", color=theme.C_REFERENCE, lw=1.6,
            label=r"$(1/(1+s^2))^2$ = " + f"{LIM_B:.4f}")
ax.semilogx(ks2, [r[2] for r in b_rows], "^--", color=theme.C_ESTIMATE, lw=1.5,
            ms=6, label="measured, 20 Hz tone shared")
ax.set_ylim(0.0, 1.14)
ax.set_xlabel("number of averages $K$")
ax.set_ylabel("mean coherence over the band")
ax.set_title(f"(c) Near unity: K-independent gap {POP_B - b_rows[-1][3]:.4f},\n"
             f"which is the square of the power ratio, not a bias;\n"
             "the tone case collapses because most bins hold no tone")
ax.legend(loc="upper right", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "c")

ax = axes[1, 1]
ax.plot(f_c, C_C, color=theme.C_MEASURED, lw=1.2, label="(c) shared tone, own noise")
for f0, col, lab, dy in ((20.0, theme.C_TRUTH, f"20 Hz -> {C_C[i_low]:.4f}", 0),
                         (45.0, theme.C_ERROR, f"45 Hz -> {C_C[i_high]:.4f}", -0.16)):
    ax.axvline(f0, color=col, ls=":", lw=1.4)
    ax.annotate(lab, xy=(f0, 0.95 + dy), xytext=(f0 + 16, 0.95 + dy),
                fontsize=8.5, color=col, va="center")
ax.plot(f_plateau, plateau.mean(axis=0), color=theme.C_ESTIMATE, lw=1.9,
        label=f"(d) shared white + own noise, K = {K_OV}")
ax.plot(f_plateau, np.full_like(f_plateau, LIM_D), color=theme.C_REFERENCE,
        lw=1.3, ls="--", label=r"$(p/(p+q))^2$ = " + f"{LIM_D:.4f}")
ax.plot(f_plateau, np.full_like(f_plateau, POP_D), color=theme.C_TRUTH, lw=1.2,
        ls=":", label=r"$1/(1+s^2)$ = " + f"{POP_D:.4f}")
ax.annotate(f"measured plateau {plateau.mean():.4f}", xy=(430, plateau.mean()),
            xytext=(0, 14), textcoords="offset points", fontsize=8.5,
            color=theme.C_ESTIMATE, ha="center")
ax.set_xlim(0, 500)
ax.set_ylim(0, 1.12)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Magnitude-squared coherence")
ax.set_title("(d) Attribution: a shared broadband component\nsettles at the SQUARE "
             "of the power ratio")
ax.legend(loc="center right", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "d")

fig.suptitle("Exercise 3 — coherence answers attribution, and near unity it "
             "answers nothing finer than 1e-3", fontsize=12.5, y=1.02)
p = theme.save(fig, "sol08_coherence.png", subdir="solutions")
print(f"\nSaved: {p}")

# The reading rule the exercise's own numbers imply, printed so the takeaway can
# quote it: a reported coherence C is the SQUARE of the shared power ratio, so the
# ratio is sqrt(C).
print("\n  Reading rule implied by the three results above: a reported coherence C")
print("  is the square of the shared power ratio, so the ratio is sqrt(C), not C.")
for _c in (0.85, 0.9788, POP_D ** 2):
    print(f"    reported C = {_c:.4f} -> shared power ratio = {np.sqrt(_c):.4f}")

theme.banner("Article 08 exercise solutions complete")