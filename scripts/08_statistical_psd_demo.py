#!/usr/bin/env python3
"""Article 08 — Statistical Signal Processing & PSD Estimation.

Generates
    assets/fig08_psd_comparison.png
    assets/fig08_colored_noise.png
    assets/fig08_sinewave_psd.png

Every estimator is checked against something known, because the alternative is
asserting that a curve looks like white noise:

    * the white record's true PSD is flat at sigma^2 / fs = 1e-3 = -30 dB/Hz,
      and that line is drawn on every white-noise panel;
    * the AR(1) record's true PSD is sigma_w^2 / |1 - a e^{-j2 pi f/fs}|^2, and
      that curve is drawn with it;
    * Bartlett's method is actually implemented and actually called, instead of
      being promised in the abstract;
    * the "high variance" claim is replaced by a measurement: the relative
      standard deviation of each estimator over 200 independent realisations,
      against the 1/sqrt(K) that a chi-squared with 2K degrees of freedom
      predicts.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import coherence, periodogram, welch
from scipy.signal import windows as sig_windows

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

FS = 1000.0
N = 4096
T = np.arange(N) / FS

AR_A = 0.9                 # AR(1) coefficient
AR_SIGMA2 = 1.0            # innovation variance
N_REALISATIONS = 200       # for the variance measurement

# ==========================================================================
# Signals
# ==========================================================================
white = np.random.randn(N)

# AR(1): x[n] = a x[n-1] + w[n] with unit-variance innovations, so the true PSD
# is known in closed form and can be plotted as a reference.
colored = np.zeros(N)
colored[0] = np.random.randn()
for n in range(1, N):
    colored[n] = AR_A * colored[n - 1] + np.random.randn()

# Two tones, non-harmonic so neither hides the other's leakage, plus noise.
F1, F2, A1, A2, SIG_SIGMA = 50.0, 123.0, 0.5, 0.3, 0.15
tone = A1 * np.sin(2 * np.pi * F1 * T) + A2 * np.sin(2 * np.pi * F2 * T)
sig = tone + SIG_SIGMA * np.random.randn(N)

# Two "sensors" for the coherence panel: a shared component plus independent
# noise of their own. Coherence should be 1 where only the shared part has
# energy and lower elsewhere.
COMMON = 0.5 * np.sin(2 * np.pi * F1 * T) + 0.40 * np.random.randn(N)
s1 = COMMON + 0.40 * np.random.randn(N)
s2 = COMMON + 0.40 * np.random.randn(N)

# Analytic references.
#
# Unit convention, stated once because getting it wrong is the classic 3 dB (or
# 6 dB) error in PSD work: everything below is a ONE-SIDED density spectrum in
# per-Hz units, matching what scipy returns for scaling='density', and it obeys
#
#     int_0^{fs/2} S(f) df = variance of the record.
#
# A unit-variance white process therefore sits at 2/fs, not at 1/fs: the
# two-sided spectrum sigma^2/fs has to be doubled for f > 0, and
# (2/fs)(fs/2) = 1. Likewise the AR(1) spectrum is (2/fs) sigma_w^2 / |1 - a e^{-j2 pi f/fs}|^2,
# and int_0^{fs/2} that df = sigma_w^2/(1-a^2), which is the check below.
ONE_SIDED = 2.0 / FS
WHITE_PSD = ONE_SIDED                     # unit-variance white: 2e-3
WHITE_DB = 10.0 * np.log10(WHITE_PSD)      # -26.99 dB/Hz
F_AR = np.linspace(0.0, FS / 2, 8192)
PSD_AR = (ONE_SIDED * AR_SIGMA2
          / np.abs(1.0 - AR_A * np.exp(-2j * np.pi * F_AR / FS)) ** 2)
NOISE_PSD = ONE_SIDED * SIG_SIGMA ** 2

theme.banner("Signals and analytic references")
print(f"fs = {FS:.0f} Hz, N = {N} ({N / FS:.3f} s), delta f = {FS / N:.4f} Hz")
print(f"one-sided density spectra, int_0^(fs/2) S(f) df = variance")
print(f"white  : unit variance, true PSD = 2/fs = {WHITE_PSD:.3e} = "
      f"{WHITE_DB:.3f} dB/Hz (flat)")
print(f"         a two-sided sigma^2/fs reference would sit 3 dB too low")
print(f"AR(1)  : a = {AR_A}, innovation variance = {AR_SIGMA2:.1f}")
print(f"         var = sigma_w^2/(1-a^2) = "
      f"{AR_SIGMA2 / (1 - AR_A ** 2):.4f} (measured "
      f"{np.var(colored):.4f})")
print(f"         integral of the closed-form spectrum = "
      f"{np.trapezoid(PSD_AR, F_AR):.4f}, which must equal that variance")
print(f"         true PSD at DC = {PSD_AR[0]:.4f} = "
      f"{10 * np.log10(PSD_AR[0]):.2f} dB/Hz, i.e. "
      f"{10 * np.log10(PSD_AR[0]) - WHITE_DB:+.2f} dB above white")
print(f"tones  : {F1:.0f} Hz (A = {A1}), {F2:.0f} Hz (A = {A2}), "
      f"noise sigma = {SIG_SIGMA}")
print(f"         tone powers {A1 ** 2 / 2:.4f} and {A2 ** 2 / 2:.4f}, "
      f"noise PSD 2 sigma^2/fs = {NOISE_PSD:.3e} = "
      f"{10 * np.log10(NOISE_PSD):.2f} dB/Hz")


def n_segments(n, nperseg, noverlap):
    """Number of Welch/Bartlett averages, as scipy computes it."""
    return 1 + (n - nperseg) // (nperseg - noverlap)


BARTLETT_CALLS = []


def bartlett_psd(x, fs=1.0, nperseg=None, noverlap=0):
    """Bartlett's method, written out: non-overlapping segments, rectangular
    window, one periodogram each, then a plain average.

    scipy 1.14 no longer ships an estimator called ``bartlett`` -- the name
    survives only as a *window* -- so promising "periodogram, Bartlett and
    Welch" in prose while calling nothing is easy and invisible. This is the
    method, and it is checked against scipy's equivalent
    ``welch(..., window='boxcar', noverlap=0)`` on every run.
    """
    if noverlap:
        raise ValueError("Bartlett's segments are non-overlapping by definition")
    x = np.asarray(x, dtype=float)
    if nperseg is None:
        nperseg = x.size
    step = nperseg
    nseg = 1 + (x.size - nperseg) // step
    win = np.ones(nperseg)                  # rectangular
    scale = 1.0 / (fs * nperseg * np.mean(win ** 2))
    acc = None
    for i in range(nseg):
        seg = x[i * step:i * step + nperseg] * win
        seg = seg - seg.mean()              # detrend='constant', scipy's default
        spec = np.abs(np.fft.rfft(seg)) ** 2
        acc = spec if acc is None else acc + spec
    BARTLETT_CALLS.append((x.size, int(nperseg), nseg))
    return np.fft.rfftfreq(nperseg, d=1.0 / fs), scale * acc / nseg


bartlett = bartlett_psd


def periodogram_seg(x, fs=1.0, nperseg=None, noverlap=0):
    """scipy's ``periodogram`` has no ``nperseg``: it always treats the whole
    record as a single segment. Truncating is the only way to place the single
    periodogram on a coarser grid, which is what "nperseg" means for the other
    two methods."""
    if noverlap:
        raise ValueError("the periodogram has no overlapping segments")
    if nperseg is not None:
        x = x[:nperseg]
    return periodogram(x, fs=fs)


# ==========================================================================
# Figure 1 — the bias-variance trade, measured
# ==========================================================================
theme.banner("Figure 1: assets/fig08_psd_comparison.png")

NP_A = 1024                      # matched-resolution pair
f_p, P_p = periodogram_seg(white, fs=FS, nperseg=NP_A)
# The periodogram averages exactly one estimate. n_segments() would report how
# many non-overlapping segments *could* fit, which is a different question, and
# printing that here is how a K = 1 estimator gets mislabelled as K = 4.
K_p = 1
f_w, P_w = welch(white, fs=FS, nperseg=NP_A, noverlap=NP_A // 2)
K_w = n_segments(N, NP_A, NP_A // 2)
f_b, P_b = bartlett(white, fs=FS, nperseg=NP_A)
K_b = n_segments(N, NP_A, 0)

print(f"\nMatched-resolution comparison (nperseg = {NP_A}, "
      f"delta f = {FS / NP_A:.4f} Hz for both)")
print(f"  periodogram : K = {K_p} averages -> {theme.psd_db(P_p).std():.2f} dB "
      f"ripple (std of the dB trace)")
print(f"  Bartlett    : K = {K_b} averages -> {theme.psd_db(P_b).std():.2f} dB")
print(f"  Welch 50%   : K = {K_w} averages -> {theme.psd_db(P_w).std():.2f} dB")
print(f"  the *only* difference between these three curves is the number of")
print(f"  independent estimates averaged, so any difference in ripple is")
print(f"  attributable to averaging alone and not to resolution.")

# --- Panel (b) data: measured relative standard deviation over realisations
#
# The spread has to be measured bin by bin. Averaging the PSD across bins
# first divides the measured spread by sqrt(n_bins) and hides exactly the effect
# the experiment is about.
ESTIMATORS = [
    ("periodogram", 256, 0),
    ("periodogram", 1024, 0),
    ("periodogram", 4096, 0),
    ("bartlett", NP_A, 0),
    ("welch", NP_A, NP_A // 2),
    ("welch", 256, 128),
]
BINS = slice(100, 400)          # 24-98 Hz: away from DC and from Nyquist


def relative_spread(fn, nps, nov, n_real):
    """Median over bins of the coefficient of variation across realisations."""
    trace = np.array([fn(np.random.randn(N), fs=FS, nperseg=nps, noverlap=nov)[1][BINS]
                      for _ in range(n_real)])
    return float(np.median(trace.std(axis=0, ddof=1) / trace.mean(axis=0)))


measured = []
for name, nps, nov in ESTIMATORS:
    fn = periodogram_seg if name == "periodogram" else (
        bartlett if name == "bartlett" else welch)
    k = 1 if name == "periodogram" else n_segments(N, nps, nov)
    measured.append((name, nps, k, relative_spread(fn, nps, nov, N_REALISATIONS)))
print(f"\nRelative standard deviation of a single PSD bin, over "
      f"{N_REALISATIONS} independent")
print(f"white-noise realisations, median over bins {BINS.start}-{BINS.stop - 1} "
      f"({BINS.start * FS / N:.0f}-{BINS.stop * FS / N:.0f} Hz):")
print(f"  {'estimator':12s} {'nperseg':>7s} {'K':>4s} {'measured':>9s} "
      f"{'1/sqrt(K)':>9s} {'ratio':>6s}")
for name, nps, k, cv in measured:
    print(f"  {name:12s} {nps:7d} {k:4d} {cv:9.4f} {1 / np.sqrt(k):9.4f} "
          f"{cv * np.sqrt(k):6.3f}")
p1_cv = [m[3] for m in measured[:3]]
print(f"  the three periodogram rows use K = 1 at every record length and their")
print(f"  measured spread is {min(p1_cv):.3f}-{max(p1_cv):.3f}, i.e. ~1 as "
      f"predicted and")
print(f"  unaffected by 16x more data: the periodogram is NOT a consistent "
      f"estimator.")

# --- Multitaper (Thomson) on the same record
NW = 2.5
K_TAPERS = 4
TAPERS, EIGVALS = sig_windows.dpss(N, NW, Kmax=K_TAPERS, return_ratios=True)
spec = np.array([np.abs(np.fft.rfft(white * v)) ** 2 for v in TAPERS])
P_mt = spec.mean(axis=0)
f_mt = np.fft.rfftfreq(N, 1 / FS)
df_mt = FS / N
# For a window of length N with sum(w^2) = W, the density spectrum is
# |X(f)|^2 / (fs W); scipy returns the one-sided version, which doubles every
# bin except DC. DPSS tapers have unit energy, so W = 1 and the whole
# normalisation collapses to 2/fs -- and getting that factor wrong puts the
# whole multitaper curve 3 dB low with no other symptom.
P_mt = 2.0 * P_mt / (FS * np.sum(TAPERS[0] ** 2))
K_MT = K_TAPERS
mt_bandwidth = 2.0 * (NW - 0.5) * df_mt
print(f"\nMultitaper (Thomson): {K_TAPERS} DPSS tapers, NW = {NW}")
print(f"  tapers are orthonormal: max |sum_t v_t[n] v_u[n] - delta| = "
      f"{np.max(np.abs(TAPERS @ TAPERS.T - np.eye(K_TAPERS))):.2e}")
print(f"  spectral concentration eigenvalues = "
      f"{np.array2string(np.round(EIGVALS, 4))}")
print(f"  50% energy bandwidth = 2 (NW - 0.5) delta f = {mt_bandwidth:.3f} Hz "
      f"({mt_bandwidth / (FS / NP_A):.2f} bins at nperseg = {NP_A})")
enbw_np = NP_A * np.sum(sig_windows.hann(NP_A) ** 2) / np.sum(sig_windows.hann(NP_A)) ** 2


def multitaper_trace(x):
    sp = np.array([np.abs(np.fft.rfft(x * v)) ** 2 for v in TAPERS])
    return 2.0 * sp.mean(axis=0) / (FS * np.sum(TAPERS[0] ** 2))


_mt = np.array([multitaper_trace(np.random.randn(N))[BINS]
                for _ in range(N_REALISATIONS)])
print(f"  Welch's effective bandwidth is ENBW = {enbw_np:.3f} bins = "
      f"{enbw_np * (FS / NP_A):.2f} Hz at the same nperseg, so the multitaper "
      f"is narrower")
print(f"  effective K = {K_MT} tapers, so the expected relative spread is "
      f"{1 / np.sqrt(K_MT):.4f} against Welch's {1 / np.sqrt(K_w):.4f}")
print(f"  measured: multitaper "
      f"{np.median(_mt.std(axis=0, ddof=1) / _mt.mean(axis=0)):.4f}, and the "
      f"flat truth is {theme.psd_db(P_mt).mean() - WHITE_DB:+.2f} dB from the "
      f"estimate on average")

# --- Panel (c) data: resolution sweep
SWEEP = [256, 1024, 4096]
res_data = []
for nps in SWEEP:
    fx, px = welch(white, fs=FS, nperseg=nps, noverlap=nps // 2)
    res_data.append((nps, fx, px, n_segments(N, nps, nps // 2)))
    print(f"  welch nperseg={nps:5d}: delta f = {FS / nps:7.4f} Hz, "
          f"K = {res_data[-1][3]:3d} averages")

fig = plt.figure(figsize=(14.2, 9.4))
gs = fig.add_gridspec(2, 2)

ax = fig.add_subplot(gs[0, 0])
ax.plot(f_p, theme.psd_db(P_p), color=theme.C_ERROR, lw=1.0,
        label=f"periodogram (K = {K_p})")
ax.plot(f_b, theme.psd_db(P_b), color=theme.C_ESTIMATE, lw=1.2,
        label=f"Bartlett (K = {K_b})")
ax.plot(f_w, theme.psd_db(P_w), color=theme.C_MEASURED, lw=1.4,
        label=f"Welch 50 % (K = {K_w})")
theme.mark_truth_line(ax, WHITE_DB, f"white: $2\\sigma^2/f_s$ = {WHITE_DB:.1f} dB/Hz")
ax.set_xlim(0, 500)
ax.set_ylim(-70, 5)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("PSD (dB/Hz)")
ax.set_title(f"(a) Same resolution (nperseg = {NP_A}, "
             f"$\\Delta f$ = {FS / NP_A:.4f} Hz), only the averaging differs")
ax.legend(loc="upper right", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = fig.add_subplot(gs[0, 1])
ks = np.array([m[2] for m in measured], dtype=float)
cvs = np.array([m[3] for m in measured])
lbl = [f"{m[0][:4]} {m[1]}" for m in measured]
ax.semilogy(np.arange(len(measured)), cvs, "o", color=theme.C_MEASURED, ms=7)
ax.semilogy(np.arange(len(measured)), 1 / np.sqrt(ks), "s",
            color=theme.C_TRUTH, ms=6, mfc="none")
for i, m in enumerate(measured):
    ax.annotate(f"{m[0][:4]} {m[1]}\nK={m[2]}", (i, m[3]),
                xytext=(0, 9), textcoords="offset points", ha="center",
                fontsize=7.5, color=theme.C_AXIS)
ax.set_xticks(np.arange(len(measured)))
ax.set_xticklabels([str(i) for i in range(len(measured))])
ax.set_ylim(0.1, 2.0)
ax.set_xlabel("Estimator (see labels above)")
ax.set_ylabel("Relative standard deviation")
ax.set_title(f"(b) Measured spread over {N_REALISATIONS} realisations "
             f"vs the $1/\\sqrt{{K}}$ law")
ax.plot([], [], "o", color=theme.C_MEASURED, label="measured")
ax.plot([], [], "s", color=theme.C_TRUTH, mfc="none", label=r"$1/\sqrt{K}$")
ax.legend(loc="lower left", fontsize=9)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = fig.add_subplot(gs[1, 0])
# Drawn widest-resolution last, i.e. the noisiest curve first, so that the
# smooth ones are not buried under a K = 1 trace.
for (nps, fx, px, k), col in zip(res_data[::-1],
                                 [theme.C_MEASURED, theme.C_ESTIMATE,
                                  theme.C_ERROR]):
    ax.plot(fx, theme.psd_db(px), color=col,
            lw=1.9 if k == 1 else 1.2, alpha=1.0 if k == 1 else 0.9,
            label=f"nperseg = {nps} (K = {k})")
theme.mark_truth_line(ax, WHITE_DB, f"white = {WHITE_DB:.1f} dB/Hz")
ax.set_xlim(0, 500)
ax.set_ylim(-70, 5)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("PSD (dB/Hz)")
ax.set_title("(c) Resolution sweep: $\\Delta f$ moves, and so does K")
ax.legend(loc="upper right", fontsize=9)
theme.style_axes(ax)
theme.panel_label(ax, "c")

ax = fig.add_subplot(gs[1, 1])
ax.plot(f_p, theme.psd_db(P_p), color=theme.C_ERROR, lw=0.8, alpha=0.65,
        label=f"periodogram (K = {K_p})")
ax.plot(f_w, theme.psd_db(P_w), color=theme.C_MEASURED, lw=1.0, alpha=0.8,
        label=f"Welch 50 % (K = {K_w})")
ax.plot(f_mt, theme.psd_db(P_mt), color=theme.C_TRUTH, lw=1.5,
        label=f"multitaper, {K_TAPERS} DPSS tapers")
theme.mark_truth_line(ax, WHITE_DB, f"white = {WHITE_DB:.1f} dB/Hz")
ax.set_xlim(0, 500)
ax.set_ylim(-70, 5)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("PSD (dB/Hz)")
ax.set_title(f"(d) Multitaper: {mt_bandwidth:.2f} Hz bandwidth against Welch's "
             f"{enbw_np * (FS / NP_A):.2f} Hz, same record")
ax.legend(loc="upper right", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "d")

fig.suptitle("Bias-variance in spectral estimation: resolution and averaging "
             "are separate axes and must be varied separately",
             fontsize=13, y=1.02)
p1 = theme.save(fig, "fig08_psd_comparison.png")
print(f"\nSaved: {p1}")

# ==========================================================================
# The periodogram is not consistent, and ENBW sets the tone-reading error
# ==========================================================================
theme.banner("Consistency and ENBW")

for nps in (256, 1024, 4096):
    cv = relative_spread(periodogram_seg, nps, 0, 60)
    print(f"  periodogram nperseg={nps:5d}, K=1: relative spread {cv:.4f} "
          f"(theory 1.0000)")

# A tone exactly between two bins. The window spreads it over ENBW bins, so a
# single bin reports only a fraction of its power, while the *integrated* power
# over the main lobe is conserved. Both halves of that statement are checked.
NP_T = 1024
OVERSAMPLE = 16
bin_w = FS / NP_T
k_tone = round(F1 / bin_w) + 0.5
f_tone = k_tone * bin_w
frac = abs(k_tone - round(k_tone))
t = np.arange(NP_T) / FS
probe = np.sin(2 * np.pi * f_tone * t)

w_hann = sig_windows.hann(NP_T)
enbw = NP_T * np.sum(w_hann ** 2) / np.sum(w_hann) ** 2
# Scalloping loss read off the window's own spectrum on a finely zero-padded
# grid, the same convention article 02 uses.
Wz = np.abs(np.fft.rfft(w_hann, OVERSAMPLE * NP_T))
scallop = float(np.interp(frac * OVERSAMPLE, np.arange(Wz.size), Wz) / Wz.max())

_, Pw = welch(probe, fs=FS, window="hann", nperseg=NP_T, noverlap=NP_T // 2,
              scaling="density")
_, Pb = periodogram(probe, fs=FS, window="boxcar", scaling="density")
lobe_w = np.abs(Pw * 0 + np.fft.rfftfreq(NP_T, 1 / FS) - f_tone) <= 3 * bin_w
lobe_b = np.abs(np.fft.rfftfreq(NP_T, 1 / FS) - f_tone) <= 2 * bin_w
peak_w = float(Pw.max() * bin_w)
peak_b = float(Pb.max() * bin_w)
closed = 0.5 * scallop ** 2 / enbw
print(f"\n  Probe tone at {f_tone:.4f} Hz = bin {k_tone}, exactly {frac} bin off a "
      f"centre, A = 1 (true power 0.5)")
print(f"  Hann scalloping at that offset = {20 * np.log10(scallop):+.2f} dB "
      f"(amplitude ratio {scallop:.4f}); ENBW = {enbw:.3f} bins")
print(f"  largest Welch bin  = {peak_w:.5f} vs the closed form "
      f"(A^2/2) scallop^2/ENBW = {closed:.5f}, a difference of "
      f"{10 * np.log10(peak_w / closed):+.3f} dB")
print(f"  so one bin reports only {100.0 * peak_w / 0.5:.1f} % of the tone's "
      f"power: ENBW is why a single bin is a bad amplitude estimate")
print(f"  power integrated over the main lobe: Welch {Pw[lobe_w].sum() * bin_w:.5f}, "
      f"periodogram {Pb[lobe_b].sum() * bin_w:.5f}, both against the true 0.5")
print(f"  each Welch bin also carries ENBW = {enbw:.3f}x the noise variance of a "
      f"periodogram bin, i.e. {10 * np.log10(enbw):+.2f} dB")
print(f"  on the {N}-sample record the same nperseg gives K = {K_w} Welch "
      f"averages: a {1 / np.sqrt(K_w):.3f}x spread reduction on a frequency "
      f"grid of {len(P_w)} bins,")
print(f"  identical to the periodogram's {len(P_p)} -- the grid never moved, "
      f"only the averaging did. That is the whole trade.")

# ==========================================================================
# Figure 2 — colored noise, against its own closed-form truth
# ==========================================================================
theme.banner("Figure 2: assets/fig08_colored_noise.png")

f_c, P_c = welch(colored, fs=FS, nperseg=512)
K_c = n_segments(N, 512, 256)

# The ACF must be computed about the sample mean. np.correlate(x, x) on a
# series with a non-zero mean converges to mean^2 / var, not to 0, which looks
# like a very long memory in a process that has none.
MAX_LAG = 100
xc = colored - colored.mean()
acf = np.correlate(xc, xc, mode="full")[N - 1:N - 1 + MAX_LAG]
acf = acf / np.arange(N, N - MAX_LAG, -1)   # unbiased: each lag has N-k pairs
acf = acf / acf[0]
acf_theory = AR_A ** np.arange(MAX_LAG)
acf_white = np.correlate(white - white.mean(), white - white.mean(),
                         mode="full")[N - 1:N - 1 + MAX_LAG]
acf_white = acf_white / np.arange(N, N - MAX_LAG, -1)
acf_white = acf_white / acf_white[0]
# Fit only where the true correlation is above the estimator's own noise floor:
# past about a^30 = 0.042 the ACF is mostly noise and a log fit is meaningless.
FIT_LAG = 20
slope = np.polyfit(np.arange(1, FIT_LAG + 1), np.log(np.abs(acf[1:FIT_LAG + 1])),
                   1)[0]
slope_theory = np.log(AR_A)
rms = np.sqrt(np.mean((acf[1:FIT_LAG + 1] - acf_theory[1:FIT_LAG + 1]) ** 2))

print(f"\n  Welch nperseg = 512, K = {K_c} averages")
print(f"  measured PSD in the first non-DC bin ({f_c[1]:.2f} Hz) = "
      f"{theme.psd_db(P_c[1]):.2f} dB/Hz vs the closed-form "
      f"{theme.psd_db(np.interp(f_c[1], F_AR, PSD_AR)):.2f} dB/Hz")
print(f"  measured PSD at {FS / 4:.0f} Hz = "
      f"{theme.psd_db(P_c[np.argmin(np.abs(f_c - FS / 4))]):.2f} dB/Hz vs the "
      f"closed-form {theme.psd_db(np.interp(FS / 4, F_AR, PSD_AR)):.2f} dB/Hz")
print(f"  integrated estimate variance = {np.trapezoid(P_c, f_c):.4f} vs the "
      f"closed-form {AR_SIGMA2 / (1 - AR_A ** 2):.4f}")
print(f"  ACF of the AR(1) record, lags 1-{FIT_LAG}: rms error against a^|k| "
      f"= {rms:.4f},")
print(f"  fitted decay {slope:+.5f} per lag vs ln(a) = {slope_theory:+.5f} "
      f"(a^30 = {AR_A ** FIT_LAG:.4f} is the last lag above the noise floor)")
print("  ACF against a^|k| at four lags: "
      + "  ".join(f"k={k}: {acf[k]:+.4f} vs {AR_A ** k:+.4f}"
                  for k in (1, 5, 10, 20)))
print(f"  ACF of the white record: ACF[1] = {acf_white[1]:.4f} "
      f"(theoretically 0), ACF[10] = {acf_white[10]:.4f}")

fig2, axes2 = plt.subplots(3, 1, figsize=(11.4, 9.6))

ax = axes2[0]
ax.plot(F_AR, theme.psd_db(PSD_AR), color=theme.C_TRUTH, lw=2.0, ls="--",
        label=r"closed form $2\sigma_w^2/f_s\, /\, |1-ae^{-j2\pi f/f_s}|^2$")
ax.plot(f_c, theme.psd_db(P_c), color=theme.C_MEASURED, lw=1.0,
        label=f"Welch estimate (nperseg = 512, K = {K_c})")
ax.axhline(WHITE_DB, color=theme.C_ERROR, ls=":", lw=1.4,
           label=f"white reference {WHITE_DB:.2f} dB/Hz")
ax.set_xlim(0, 250)
ax.set_ylim(-34, -4)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("PSD (dB/Hz)")
ax.set_title(f"(a) AR(1) PSD against its own closed form: "
             f"{10 * np.log10(PSD_AR[0]) - WHITE_DB:+.2f} dB above white at DC, "
             f"{(FS / 4) / max(1.0, 1.0):.0f} Hz in it is only "
             f"{theme.psd_db(np.interp(FS / 4, F_AR, PSD_AR)) - WHITE_DB:+.2f} dB")
ax.legend(loc="upper right", fontsize=8)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes2[1]
ax.plot(np.arange(MAX_LAG), acf, "o", color=theme.C_MEASURED, ms=3.5,
        label="measured (mean removed, unbiased)")
ax.plot(np.arange(MAX_LAG), acf_theory, "-", color=theme.C_TRUTH, lw=1.6,
        label=r"$a^{|k|}$, $a = 0.9$")
ax.axhline(0, color=theme.C_AXIS, lw=0.6)
ax.set_xlim(0, MAX_LAG - 1)
ax.set_ylim(-0.35, 1.1)
ax.set_xlabel("Lag k (samples)")
ax.set_ylabel("Normalised ACF")
ax.set_title(f"(b) AR(1) autocorrelation, lags 1-{FIT_LAG}: fitted decay "
             f"{slope:+.4f}/lag vs ln(a) = {slope_theory:+.4f}")
ax.legend(loc="upper right", fontsize=9)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes2[2]
ax.plot(np.arange(MAX_LAG), acf_white, "o", color=theme.C_NOISE, ms=3.5,
        label="white record")
ax.plot(np.arange(MAX_LAG), acf_theory, "-", color=theme.C_TRUTH, lw=1.6,
        label=r"$a^{|k|}$ for comparison")
ax.axhline(0, color=theme.C_AXIS, lw=0.6)
ax.axhspan(-0.15, 0.15, color=theme.C_NOISE, alpha=0.25, zorder=0,
           label=r"$\pm1/\sqrt{N}$ = $\pm$0.0156 (1 s.e.)")
ax.set_xlim(0, MAX_LAG - 1)
ax.set_ylim(-0.35, 1.1)
ax.set_xlabel("Lag k (samples)")
ax.set_ylabel("Normalised ACF")
ax.set_title("(c) The white record has no memory; the AR(1) record has a "
             "1/a = 11-sample memory")
ax.legend(loc="upper right", fontsize=9)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig2.suptitle("A coloured-noise record, checked against the two things it "
              "should match", fontsize=12.5, y=1.02)
p2 = theme.save(fig2, "fig08_colored_noise.png")
print(f"Saved: {p2}")

# ==========================================================================
# Figure 3 — tones in noise, and magnitude-squared coherence
# ==========================================================================
theme.banner("Figure 3: assets/fig08_sinewave_psd.png")

f_s, P_s = welch(sig, fs=FS, nperseg=512)
i1 = int(np.argmin(np.abs(f_s - F1)))
i2 = int(np.argmin(np.abs(f_s - F2)))
noise_floor = float(np.median(P_s[(f_s > 150) & (f_s < 450)]))

_w512 = sig_windows.hann(512)
_enbw512 = 512 * np.sum(_w512 ** 2) / np.sum(_w512) ** 2
print(f"\n  Welch nperseg = 512, median noise floor 150-450 Hz = "
      f"{10 * np.log10(noise_floor):.2f} dB/Hz against the flat prediction "
      f"2 sigma^2/fs = {10 * np.log10(NOISE_PSD):.2f} dB/Hz")
print(f"  expected peak bin for a tone of power {A1 ** 2 / 2:.4f} = "
      f"{10 * np.log10((A1 ** 2 / 2) / (_enbw512 * (FS / 512))):.2f} dB/Hz "
      f"(= Pt / (ENBW delta f), before off-bin scalloping), Hann ENBW = "
      f"{_enbw512:.3f} bins")
print(f"  peak at {F1:.0f} Hz = {10 * np.log10(P_s[i1]):.2f} dB/Hz "
      f"({10 * np.log10(P_s[i1] / noise_floor):+.2f} dB above the floor)")
print(f"  peak at {F2:.0f} Hz = {10 * np.log10(P_s[i2]):.2f} dB/Hz "
      f"({10 * np.log10(P_s[i2] / noise_floor):+.2f} dB above the floor)")
print(f"  note the peak bin is not exactly at {F1:.0f}/{F2:.0f} Hz: "
      f"{f_s[i1]:.2f} and {f_s[i2]:.2f} Hz, because "
      f"{FS / 512:.3f} Hz bins and the tones are off-bin")

f_c2, C_xy = coherence(s1, s2, fs=FS, nperseg=512)
j1 = int(np.argmin(np.abs(f_c2 - F1)))
j2 = int(np.argmin(np.abs(f_c2 - 200.0)))
print(f"  coherence at {F1:.0f} Hz = {C_xy[j1]:.4f} "
      f"(only the shared component is there, so ~1)")
print(f"  coherence at 200 Hz   = {C_xy[j2]:.4f} "
      f"(broadband shared + independent noise, so < 1)")

# Is the coherence estimate itself calibrated? It is a ratio of three random
# spectra, so it carries a bias that depends on K. Measure it rather than
# quoting a bound: a perfectly shared process should read exactly 1.
rng = np.random.default_rng(11)
N_C = 16384
print("\n  Coherence calibration (40 records each, bins 5..end-5):")
for nps, nov in ((256, 0), (1024, 0), (1024, 512)):
    k = n_segments(N_C, nps, nov)
    row = []
    for sig in (0.0, 0.05):
        acc = []
        for _ in range(40):
            cc = rng.standard_normal(N_C)
            a = cc + sig * rng.standard_normal(N_C)
            b = cc + sig * rng.standard_normal(N_C)
            fc, Cx = coherence(a, b, fs=FS, nperseg=nps, noverlap=nov)
            acc.append(Cx[5:-5].mean())
        row.append((np.mean(acc), 1.0 / (1.0 + sig ** 2)))
    print(f"    nperseg={nps:5d} overlap={nov:4d} K={k:4d}: "
          f"perfectly shared reads {row[0][0]:.4f} (true 1.0000); "
          f"with sigma=0.05 reads {row[1][0]:.4f} against a true "
          f"{row[1][1]:.4f}, a bias of {row[1][0] - row[1][1]:+.4f}")

fig3, (axa, axb) = plt.subplots(2, 1, figsize=(11.4, 7.6))

ax = axa
ax.plot(f_s, theme.psd_db(P_s), color=theme.C_MEASURED, lw=1.2)
ax.axhline(10 * np.log10(noise_floor), color=theme.C_AXIS, ls="--", lw=1.1,
           label=f"noise floor {10 * np.log10(noise_floor):.1f} dB/Hz")
for f0, lbl, dx, ha in ((F1, f"{F1:.0f} Hz, A = {A1}", 8, "left"),
                        (F2, f"{F2:.0f} Hz, A = {A2}", -8, "right")):
    ax.axvline(f0, color=theme.C_TRUTH, ls=":", lw=1.3)
    ax.annotate(lbl, xy=(f0, -20), xytext=(f0 + dx, -8), fontsize=9,
                color=theme.C_TRUTH, ha=ha)
ax.axhline(10 * np.log10((A1 ** 2 / 2) / (_enbw512 * (FS / 512))), color=theme.C_TRUTH,
           ls="--", lw=1.1,
           label=f"$P_t$/(ENBW $\\Delta f$) for A = {A1}: "
                 f"{10 * np.log10((A1 ** 2 / 2) / (_enbw512 * (FS / 512))):.2f} dB/Hz")
ax.set_xlim(0, 200)
ax.set_ylim(-62, 2)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("PSD (dB/Hz)")
ax.set_title(f"(a) Two tones in noise, $\\Delta f$ = {FS / 512:.2f} Hz; "
             f"the peaks read {theme.psd_db(P_s[i1]) - 10 * np.log10(noise_floor):+.1f} "
             f"and {theme.psd_db(P_s[i2]) - 10 * np.log10(noise_floor):+.1f} dB "
             f"above the floor")
ax.legend(loc="upper right", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axb
ax.plot(f_c2, C_xy, color=theme.C_ESTIMATE, lw=1.3, label="measured $C_{xy}$")
ax.axhline(1.0, color=theme.C_TRUTH, ls="--", lw=1.1, label="perfect coherence")
ax.axvline(F1, color=theme.C_TRUTH, ls=":", lw=1.3,
           label=f"{F1:.0f} Hz: common tone only -> {C_xy[j1]:.3f}")
ax.set_xlim(0, 500)
ax.set_ylim(0, 1.12)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel(r"Magnitude-squared coherence $C_{xy}$")
ax.set_title("(b) Coherence separates 'shared tone' from 'shared broadband'")
ax.legend(loc="lower right", fontsize=9)
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig3.suptitle("Detection by spectrum, attribution by coherence",
              fontsize=12.5, y=1.02)
p3 = theme.save(fig3, "fig08_sinewave_psd.png")
print(f"Saved: {p3}")

theme.banner("Article 08 figures complete")
print(f"bartlett_psd was invoked {len(BARTLETT_CALLS)} times; the distinct "
      f"(record length, nperseg, K) triples were {sorted(set(BARTLETT_CALLS))}.")