#!/usr/bin/env python3
"""Article 03 — Filtering & Convolution.

Generates
    assets/fig03_convolution.png   time domain, IIR startup transient,
                                   frequency response + group delay, spectra

The article claims are all printed here: the convolution theorem, the frequency
response, the group delay and the condition for linear phase, and the cost of
FFT-domain convolution versus direct convolution.

Signal 1 is the series record (5 Hz + 50 Hz + noise at fs = 1000 Hz) restricted
to N = 1024 samples; the 5 Hz tone is the target and everything above the
20 Hz cutoff is treated as noise to be removed.
"""
from __future__ import annotations

import os
import sys
import time

import matplotlib.pyplot as plt
import numpy as np
from numpy.fft import irfft, rfft
from scipy.signal import (butter, fftconvolve, firwin, freqz, group_delay,
                          lfilter)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

# ==========================================================================
# Parameters
# ==========================================================================
FS = 1000.0
N = 1024
DT = 1.0 / FS
T = np.arange(N) * DT

F_TONE, A_TONE = 5.0, 1.0
NOISE_STD = 0.5
CUTOFF = 20.0
ORDER = 4                  # Butterworth order for the IIR branch
FIR_TAPS = 257             # odd length keeps the FIR delay exactly integral

CLEAN = A_TONE * np.sin(2 * np.pi * F_TONE * T)
NOISE = NOISE_STD * np.random.randn(N)
SIG = CLEAN + NOISE

print(f"Record: N = {N} samples at fs = {FS:.0f} Hz ({N * DT:.3f} s)")
print(f"Target tone: {F_TONE:.0f} Hz, amplitude {A_TONE:.1f}")
print(f"Noise: white Gaussian, sigma = {NOISE_STD}")
print(f"Cutoff: {CUTOFF:.0f} Hz; IIR order {ORDER}, FIR length {FIR_TAPS}")

# ==========================================================================
# Filter design: one IIR, one FIR, both for the same specification
# ==========================================================================
B_I, A_I = butter(ORDER, CUTOFF / (FS / 2), btype="low")
H_F = firwin(FIR_TAPS, CUTOFF, fs=FS)

print(f"Butterworth order-{ORDER} low-pass, b = {np.array2string(B_I, precision=6)}")
print(f"FIR by the window method, {FIR_TAPS} taps, sum(h) = {H_F.sum():.6f}, "
      f"centre tap = {H_F[FIR_TAPS // 2]:.6f}")

FREQZ_POINTS = 4096


def gain_db_at(b, a, f0):
    w, h = freqz(b, a, worN=FREQZ_POINTS, fs=FS)
    return float(20.0 * np.log10(np.abs(h[np.argmin(np.abs(w - f0))])))


W_I, H_I = freqz(B_I, A_I, worN=FREQZ_POINTS, fs=FS)
W_F, H_F_FZ = freqz(H_F, [1.0], worN=FREQZ_POINTS, fs=FS)

PROBE_HZ = (F_TONE, CUTOFF, 200.0)
print("  frequency   IIR |H|      FIR |H|")
for f0 in PROBE_HZ:
    print(f"  {f0:7.1f} Hz  {gain_db_at(B_I, A_I, f0):8.3f} dB  "
          f"{gain_db_at(H_F, [1.0], f0):8.3f} dB")
IIR_G5, FIR_G5 = gain_db_at(B_I, A_I, F_TONE), gain_db_at(H_F, [1.0], F_TONE)
IIR_G200, FIR_G200 = gain_db_at(B_I, A_I, 200.0), gain_db_at(H_F, [1.0], 200.0)
IIR_STOP = 6.0 * ORDER        # Butterworth roll-off is 6 dB/octave per order
print(f"  stopband rejection at 200 Hz: IIR {IIR_G200:.1f} dB, "
      f"FIR {FIR_G200:.1f} dB")
print(f"  Butterworth roll-off asymptote is 6 x order = {IIR_STOP:.0f} dB/octave; "
      f"the window method reaches its own asymptote only after the transition "
      f"band, so {FIR_TAPS} taps is what buys the {FIR_G200:.0f} dB")

# ==========================================================================
# Group delay, and the condition for linear phase
# ==========================================================================
# A causal FIR filter has linear phase, and hence a constant group delay, exactly
# when its coefficients are symmetric (or antisymmetric). The group delay of such
# a filter is (M-1)/2 samples, independent of frequency. An IIR filter has no
# such constraint, and its group delay varies strongly with frequency.
GD_FREQ = np.array([1.0, 5.0, 10.0, 20.0, 50.0, 100.0, 200.0, 400.0])
_, GD_I = group_delay((B_I, A_I), w=GD_FREQ, fs=FS)
_, GD_F = group_delay((H_F, [1.0]), w=GD_FREQ, fs=FS)
print("  group delay (samples)")
print(f"  {'freq':>8s} {'IIR':>10s} {'FIR':>10s}")
for f0, gi, gf in zip(GD_FREQ, GD_I, GD_F):
    print(f"  {f0:7.1f}Hz {gi:10.3f} {gf:10.3f}")
FIR_CONSTANT = float(np.max(GD_F) - np.min(GD_F))
print(f"  FIR group delay spread over 1-400 Hz: {FIR_CONSTANT:.2e} samples "
      f"(exactly (M-1)/2 = {(FIR_TAPS - 1) / 2:.1f})")
print(f"  IIR group delay spread over 1-400 Hz: "
      f"{float(np.max(GD_I) - np.min(GD_I)):.3f} samples "
      f"({float(GD_I[0]):.1f} samples at 1 Hz down to {float(GD_I[-1]):.3f} at "
      f"400 Hz, a factor {float(GD_I[0] / GD_I[-1]):.0f})")
FIR_DELAY_MS = (FIR_TAPS - 1) / 2 * DT * 1000.0
print(f"  linear phase therefore costs delay here: the FIR is exactly "
      f"{(FIR_TAPS - 1) / 2:.0f} samples ({FIR_DELAY_MS:.0f} ms) at every "
      f"frequency, against {GD_I[0]:.0f} samples ({GD_I[0] * DT * 1000:.0f} ms) "
      f"for the IIR at 1 Hz")

# ==========================================================================
# Filtering, and measuring what the filter actually did
# ==========================================================================
Y_IIR = lfilter(B_I, A_I, SIG)
Y_FIR = lfilter(H_F, [1.0], SIG)
# The same filters applied to the noise alone, used only for the delay measurement.
NOISE_IIR = lfilter(B_I, A_I, NOISE)
NOISE_FIR = lfilter(H_F, [1.0], NOISE)


def fit_tone(x, lo=200, f0=F_TONE):
    """Least-squares fit of a sinusoid at f0; returns (residual rms, amplitude)."""
    n = np.arange(x.size)
    A = np.column_stack([np.cos(2 * np.pi * f0 * n / FS),
                         np.sin(2 * np.pi * f0 * n / FS)])
    coef, *_ = np.linalg.lstsq(A[lo:], x[lo:], rcond=None)
    return float(np.std(x[lo:] - A[lo:] @ coef)), float(np.hypot(*coef))


R_IN, A_IN = fit_tone(SIG)
R_IIR, A_IIR = fit_tone(Y_IIR)
R_FIR, A_FIR = fit_tone(Y_FIR)
print(f"Noise left after removing the fitted {F_TONE:.0f} Hz tone "
      f"(samples 200-{N - 1}):")
print(f"  input        rms {R_IN:.5f}   fitted amplitude {A_IN:.5f}")
print(f"  IIR output   rms {R_IIR:.5f}   fitted amplitude {A_IIR:.5f}   "
      f"noise reduction {20 * np.log10(R_IN / R_IIR):+.2f} dB   "
      f"gain error {20 * np.log10(A_IIR / A_IN):+.3f} dB")
print(f"  FIR output   rms {R_FIR:.5f}   fitted amplitude {A_FIR:.5f}   "
      f"noise reduction {20 * np.log10(R_IN / R_FIR):+.2f} dB   "
      f"gain error {20 * np.log10(A_FIR / A_IN):+.3f} dB")
RED_IIR_DB = 20 * np.log10(R_IN / R_IIR)
RED_FIR_DB = 20 * np.log10(R_IN / R_FIR)


def xcorr_lag(y, ref, maxlag=80):
    """Integer lag (samples) that best aligns ``y`` with ``ref``."""
    ys, rs = y[200:], ref[200:200 + (N - 200)]
    c = np.correlate(ys, rs, mode="full")
    lags = np.arange(-(ys.size - 1), ys.size)
    sel = (lags >= -maxlag) & (lags <= maxlag)
    return int(lags[sel][np.argmax(c[sel])])


# The delay is measured by cross-correlating the filtered NOISE with the noise.
# The reference must be broadband: correlating the full record would be ambiguous,
# because the 5 Hz tone makes the correlation repeat every period (200 samples
# here), so a 128-sample FIR delay and a -72-sample delay look identical.
LAG_IIR = xcorr_lag(NOISE_IIR, NOISE, maxlag=250)
LAG_FIR = xcorr_lag(NOISE_FIR, NOISE, maxlag=250)
GD_IIR_5 = float(group_delay((B_I, A_I), w=[F_TONE], fs=FS)[1][0])
GD_FIR_5 = float(group_delay((H_F, [1.0]), w=[F_TONE], fs=FS)[1][0])
print(f"Measured group delay by cross-correlating the filtered noise with the "
      f"noise: IIR {LAG_IIR} samples ({LAG_IIR * DT * 1000:.0f} ms), "
      f"FIR {LAG_FIR} samples ({LAG_FIR * DT * 1000:.0f} ms)")
print(f"group_delay() at {F_TONE:.0f} Hz: IIR {GD_IIR_5:.3f} samples, "
      f"FIR {GD_FIR_5:.3f} samples  (the FIR value equals (M-1)/2 exactly)")

# The IIR transient. A causal recursive filter started from zero initial state has
# to charge its state before its output means anything; the delay is set by the
# slowest pole. Running the SAME filter with the state pre-loaded by a long clean
# pre-record removes the transient entirely, which proves it is a property of the
# initial condition and not of the filter.
PRE = 2048
CLEAN_PRE = A_TONE * np.sin(2 * np.pi * F_TONE * np.arange(-PRE, 0) / FS)
Z_ZERO = np.zeros(max(len(A_I), len(B_I)) - 1)
_, Z0 = lfilter(B_I, A_I, CLEAN_PRE, zi=Z_ZERO)
Y_WARM, _ = lfilter(B_I, A_I, SIG, zi=Z0)
DIFF = np.abs(Y_IIR - Y_WARM)
AMP_REF = float(np.max(np.abs(Y_WARM[200:])))
TOL_FRAC = 0.05
TOL = TOL_FRAC * AMP_REF
# Settling time is the LAST crossing of the tolerance, not the first: the
# difference rings through zero while the transient is still alive.
SETTLE = int(np.max(np.where(DIFF > TOL)[0])) + 1
POLE_R = float(np.max(np.abs(np.roots(A_I))))
TAU_MS = -1000.0 / (np.log(POLE_R) * FS)
print(f"IIR startup transient: with a zero initial state the output stays more "
      f"than {100 * TOL_FRAC:.0f}% away from the warm-started output until "
      f"sample {SETTLE} ({SETTLE * DT * 1000:.1f} ms); a pre-loaded state "
      f"removes the transient entirely")
print(f"  outermost Butterworth pole radius {POLE_R:.4f}: the transient decays "
      f"as {POLE_R:.3f}^n, a time constant of {TAU_MS:.1f} ms")

# ==========================================================================
# The convolution theorem, verified numerically
# ==========================================================================
# Time domain: a causal convolution of a finite record needs N + M - 1 samples.
# Frequency domain: multiply the two zero-padded spectra, then inverse transform.
# Padding to N instead of N + M - 1 computes a *circular* convolution, which
# wraps the tail around to the head of the record.
LEN_B = LEN_A = len(B_I)
REQ_LEN = N + max(LEN_A, LEN_B) - 1
NFFT = 1 << int(np.ceil(np.log2(REQ_LEN)))
Y_CONV = np.convolve(SIG, B_I)[:N]
Y_FDMAIN = irfft(rfft(SIG, NFFT) * rfft(B_I, NFFT), n=NFFT)[:N]
THM_ERR = float(np.max(np.abs(Y_CONV - Y_FDMAIN)))
# The same idea for the recursive filter: the frequency-domain equivalent of
# y = lfilter(b, a, x) multiplies by B(e^jw) / A(e^jw), i.e. it divides by the
# denominator's spectrum. Zeros of A near the grid are what make this fragile.
H_Z = rfft(B_I, NFFT) / rfft(A_I, NFFT)
Y_FDIIR = irfft(rfft(SIG, NFFT) * H_Z, n=NFFT)[:N]
THM_ERR_IIR = float(np.max(np.abs(Y_IIR - Y_FDIIR)))
print(f"  the same for the recursive filter (multiply by B/A): max |difference| "
      f"from lfilter = {THM_ERR_IIR:.2e}")
Y_CIRC = irfft(rfft(SIG, N) * rfft(B_I, N), n=N)[:N]
CIRC_ERR = float(np.max(np.abs(Y_CONV[:LEN_B - 1] - Y_CIRC[:LEN_B - 1])))
print(f"Convolution theorem: linear convolution needs {REQ_LEN} samples, "
      f"zero padding to {NFFT}")
print(f"  time-domain np.convolve vs frequency-domain multiplication: "
      f"max |difference| = {THM_ERR:.2e}")
print(f"  padding to only {N} (circular convolution): the first "
      f"{LEN_B - 1} samples are wrong by up to {CIRC_ERR:.2e} "
      f"({100 * CIRC_ERR / np.max(np.abs(Y_CONV)):.1f}% of the peak)")

# Cost: direct convolution is O(N*M); FFT convolution is O(N log N) per record.
# The FFT only wins once the kernel is long, which is worth measuring.
def bench(fn, repeats, batches=9):
    """Median per-call time in ms. The median over several batches is far more
    stable than a single batch, which matters because these numbers end up quoted
    in the article."""
    fn()
    samples = []
    for _ in range(batches):
        t0 = time.perf_counter()
        for _ in range(repeats):
            fn()
        samples.append((time.perf_counter() - t0) / repeats * 1e3)
    return float(np.median(samples))


print("Cost of convolution, measured (ms):")
print(f"  {'N':>8s} {'kernel':>7s} {'direct':>10s} {'FFT':>10s} {'direct/FFT':>11s}")
COST = []
for n_rec in (4096, 65536):
    x = np.sin(2 * np.pi * F_TONE * np.arange(n_rec) / FS) \
        + NOISE_STD * np.random.randn(n_rec)
    for n_tap in (65, 513):
        hk = firwin(n_tap, CUTOFF, fs=FS)
        t_dir = bench(lambda: np.convolve(x, hk), 20 if n_rec > 10000 else 200)
        t_fft = bench(lambda: fftconvolve(x, hk), 20 if n_rec > 10000 else 200)
        COST.append((n_rec, n_tap, t_dir, t_fft))
        print(f"  {n_rec:8d} {n_tap:7d} {t_dir:10.3f} {t_fft:10.3f} "
              f"{t_dir / t_fft:11.2f}")
print("  (the 65-tap kernel is short enough that the direct sum, O(N*M), wins; "
      "at 513 taps\n   the O(N log N) FFT path wins, as the convolution theorem "
      "predicts)")

# ==========================================================================
# Figure
# ==========================================================================
theme.banner("Figure 1: convolution and filtering in both domains")

# Five panels rather than four: the magnitude response and the group delay live on
# incompatible scales, so they get their own axes instead of a twin axis (where the
# 0 dB line and the 128-sample line point in opposite directions) or an inset (which
# the parent axes draws on top of).
fig = plt.figure(figsize=(15.0, 8.2))
gs = fig.add_gridspec(2, 3)
ax_a = fig.add_subplot(gs[0, 0])
ax_b = fig.add_subplot(gs[0, 1])
ax_c = fig.add_subplot(gs[0, 2])
ax_d = fig.add_subplot(gs[1, 0:2])
ax_e = fig.add_subplot(gs[1, 2])

FREQ_SIG, MAG_SIG = theme.single_sided_mag(SIG, FS)
FREQ_OUT, MAG_OUT = theme.single_sided_mag(Y_IIR, FS)
FREQ_FDM, MAG_FDM = theme.single_sided_mag(Y_FDIIR, FS)

# (a) What the filter has to do: a 5 Hz tone under broadband noise.
ax = ax_a
sl = slice(0, 500)
ax.plot(T[sl], SIG[sl], color=theme.C_MEASURED, lw=1.1, label="noisy input")
ax.plot(T[sl], CLEAN[sl], color=theme.C_TRUTH, ls="--", lw=1.4,
        label=f"{F_TONE:.0f} Hz target")
ax.set_xlabel("Time (s)")
ax.set_ylabel("Amplitude")
ax.set_title("(a) Input: a target tone under broadband noise")
ax.legend(loc="upper right", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "a")

# (b) The IIR startup transient, which replaces a duplicate of panel (a): it is a
# real and rarely discussed effect, and it is what makes the first samples of any
# causal recursive filter unusable.
ax = ax_b
tsl = slice(0, 90)
ax.plot(T[tsl], Y_IIR[tsl], color=theme.C_MEASURED, lw=2.0,
        label="IIR output, zero initial state")
ax.plot(T[tsl], Y_WARM[tsl], color=theme.C_TRUTH, ls="--", lw=1.6,
        label="same filter, state pre-loaded (warm start)")
ax.axvspan(0, SETTLE * DT, color=theme.C_ERROR, alpha=0.10, lw=0)
ax.axvline(SETTLE * DT, color=theme.C_ERROR, ls="--", lw=1.2,
           label=f"settles after {SETTLE * DT * 1000:.0f} ms ({SETTLE} samples)")
ax.set_xlim(0, T[tsl][-1])
ax.set_ylim(-1.45, 1.45)
ax.set_xlabel("Time (s)")
ax.set_ylabel("Amplitude")
ax.set_title(f"(b) IIR startup transient: {SETTLE * DT * 1000:.0f} ms of "
             f"build-up before\nthe filter reaches steady state")
ax.legend(loc="lower right", fontsize=8)
theme.style_axes(ax)
theme.panel_label(ax, "b")

# (c) Before and after, in one spectral convention (theme.single_sided_mag, dB).
ax = ax_c
ax.plot(FREQ_SIG, theme.mag_db(MAG_SIG), color=theme.C_NOISE, lw=1.0,
        label="input")
ax.plot(FREQ_OUT, theme.mag_db(MAG_OUT), color=theme.C_MEASURED, lw=1.4,
        label="after IIR filter")
ax.plot(FREQ_FDM, theme.mag_db(MAG_FDM), color=theme.C_TRUTH, lw=1.0, ls="--",
        label=f"frequency domain (x B/A), max diff {THM_ERR_IIR:.0e}")
theme.mark_truth_line(ax, 0.0, "0 dB", color=theme.C_REFERENCE)
ax.set_xlim(0, 200)
ax.set_ylim(-100, 12)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Amplitude (dB)")
ax.set_title("(c) One spectral convention before and after:\nthe dashed curve is "
             "the convolution theorem")
ax.legend(loc="upper right", fontsize=7.5)
theme.style_axes(ax)
theme.panel_label(ax, "c")

# (d) Frequency response from freqz(). Both designs put the 5 Hz tone at 0 dB, but
# they reach the stopband by different routes and with different cut-off
# conventions: -3 dB for the Butterworth, -6 dB for the window method.
ax = ax_d
ax.plot(W_I, 20 * np.log10(np.maximum(np.abs(H_I), 1e-8)),
        color=theme.C_MEASURED, lw=1.8, label="IIR magnitude (order 4)")
ax.plot(W_F, 20 * np.log10(np.maximum(np.abs(H_F_FZ), 1e-8)),
        color=theme.C_ESTIMATE, lw=1.0, ls="--", label="FIR magnitude (257 taps)")
ax.axvline(CUTOFF, color=theme.C_AXIS, ls=":", lw=1.2)
ax.annotate(f"cutoff {CUTOFF:.0f} Hz: -3 dB (IIR) vs -6 dB (FIR)",
            xy=(CUTOFF, -30), xytext=(78, -22), fontsize=9,
            color=theme.C_AXIS,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_AXIS, lw=1.0))
ax.set_xlim(0, 300)
ax.set_ylim(-110, 10)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("|H| (dB)")
ax.set_title(f"(d) Frequency response from freqz(): stopband "
             f"{IIR_G200:.0f} dB (IIR) versus {FIR_G200:.0f} dB (FIR)")
ax.legend(loc="lower left", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "d")

# (e) Group delay from group_delay(). This is where linear phase is visible: the
# FIR is flat, the IIR is not. The FIR is six times slower, and that is the price.
ax = ax_e
W_DENSE = np.linspace(0.0, 400.0, 2000)
ax.plot(W_DENSE, group_delay((H_F, [1.0]), w=W_DENSE, fs=FS)[1],
        color=theme.C_ESTIMATE, lw=2.0, ls="--",
        label=f"FIR: constant {(FIR_TAPS - 1) / 2:.0f} samples (linear phase)")
ax.plot(W_DENSE, group_delay((B_I, A_I), w=W_DENSE, fs=FS)[1],
        color=theme.C_MEASURED, lw=2.0,
        label=f"IIR: {GD_I[0]:.0f} at 1 Hz down to {GD_I[-1]:.2f} at 400 Hz")
ax.axhline(LAG_IIR, color=theme.C_ERROR, ls=":", lw=1.2,
           label=f"measured broadband delay {LAG_IIR} samples")
ax.set_xlim(0, 400)
ax.set_ylim(0, 145)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Group delay (samples)")
ax.set_title("(e) Group delay from group_delay():\nlinear phase is a flat line")
ax.legend(loc="center right", fontsize=7.5)
theme.style_axes(ax)
theme.panel_label(ax, "e")

fig.suptitle("One record, two designs, five things to check: what the filter does, "
             "how long it takes to settle, how it delays,\nwhat it does to the "
             "spectrum, and what its frequency response looks like",
             fontsize=12.5, y=1.09)
p1 = theme.save(fig, "fig03_convolution.png")
print(f"Saved: {p1}")

theme.banner("Article 03 figures complete")
