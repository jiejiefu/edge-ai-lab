#!/usr/bin/env python3
"""Article 01 — Signal processing fundamentals: sampling, aliasing, FFT.

Generates
    assets/fig01_sampling_aliasing.png   time domain, spectrum, aliasing
    assets/fig01_reconstruction.png      interpolation vs. sinc reconstruction
    assets/fig01_windowing.png           window leakage teaser

The signal is deliberately the same one used throughout the series: 5 Hz plus
50 Hz plus white noise, at fs = 1000 Hz. Article 02 then decomposes the
spectrum; this article only establishes that the two domains are two views of
one object and that sampling rate is a hard ceiling on what can be recovered.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import get_window

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

# ==========================================================================
# Parameters
# ==========================================================================
FS = 1000.0                 # sampling frequency (Hz)
N = 2048                    # record length (samples)
DT = 1.0 / FS
T = np.arange(N) * DT

F1, A1 = 5.0, 1.0           # slow component
F2, A2 = 50.0, 0.5          # faster component
NOISE_STD = 0.25

FREQ, MAG = np.fft.rfftfreq(N, DT), None     # filled after the signal is built

print(f"Sampling frequency : {FS:.0f} Hz")
print(f"Nyquist frequency  : {FS / 2:.0f} Hz")
print(f"Record length      : {N} samples ({N * DT:.3f} s)")
print(f"Components         : {F1:.0f} Hz (A={A1}), {F2:.0f} Hz (A={A2})")
print(f"Noise              : white Gaussian, sigma={NOISE_STD}")

# ==========================================================================
# Signal
# ==========================================================================
CLEAN = A1 * np.sin(2 * np.pi * F1 * T) + A2 * np.sin(2 * np.pi * F2 * T)
NOISE = NOISE_STD * np.random.randn(N)
SIG = CLEAN + NOISE

FREQ, MAG = theme.single_sided_mag(SIG, FS)
FREQ_C, MAG_C = theme.single_sided_mag(CLEAN, FS)

# Measured resolution of this record: the bin spacing that sets how finely
# two nearby tones can be told apart.
BIN_HZ = FS / N
print(f"Frequency resolution: fs/N = {BIN_HZ:.4f} Hz")

# ==========================================================================
# Aliasing: sample the SAME analogue signal at three rates
# ==========================================================================
# The point of this section is that undersampling is not a property of the
# spectrum plot but of the sampling operation itself. So all three cases below
# derive from one continuous-time signal sampled at different rates.
CONT = np.linspace(0, 2.0, 20001)
SIG_C = (A1 * np.sin(2 * np.pi * F1 * CONT)
         + A2 * np.sin(2 * np.pi * F2 * CONT))


def resample_analogue(fs_new: float):
    """Sample the analogue signal at ``fs_new`` and return its one-sided spectrum."""
    n = int(np.floor(CONT[-1] * fs_new)) + 1
    t_new = np.arange(n) / fs_new
    x = (A1 * np.sin(2 * np.pi * F1 * t_new)
         + A2 * np.sin(2 * np.pi * F2 * t_new))
    f, a = theme.single_sided_mag(x, fs_new)
    return t_new, x, f, a


FS_GOOD, FS_MARGINAL, FS_BAD = 1000.0, 120.0, 60.0
CASES = [
    (FS_GOOD, f"fs = {FS_GOOD:.0f} Hz  (fs > 2 x {F2:.0f} Hz: no aliasing)"),
    (FS_MARGINAL, f"fs = {FS_MARGINAL:.0f} Hz  (fs = 2 x {F2:.0f} Hz: at the limit)"),
    (FS_BAD, f"fs = {FS_BAD:.0f} Hz  (fs < 2 x {F2:.0f} Hz: aliased)"),
]

# Where the 50 Hz component lands once folded into [0, fs/2].
ALIAS = abs(F2 - round(F2 / FS_BAD) * FS_BAD)
print(f"Aliasing: {F2:.0f} Hz sampled at fs = {FS_BAD:.0f} Hz "
      f"folds to {ALIAS:.0f} Hz ({F2:.0f} - {round(F2 / FS_BAD)} x {FS_BAD:.0f})")

for fs_new, _ in CASES:
    _, _, f, a = resample_analogue(fs_new)
    peaks = [p for p in (F1, F2) if np.any((f >= p - 2) & (f <= p + 2))]
    aliased = []
    if fs_new < 2 * F2:
        for p in (F1, F2):
            fa = abs(p - round(p / fs_new) * fs_new)
            if not any(abs(fa - q) < 1.0 for q in list(peaks) + aliased):
                aliased.append(fa)
    print(f"  fs={fs_new:6.0f} Hz -> visible components at "
          f"{[round(p) for p in peaks] + [round(a_) for a_ in aliased]} Hz")

# ==========================================================================
# Figure 1 — time domain, spectrum, aliasing
# ==========================================================================
theme.banner("Figure 1: time domain, spectrum, and the sampling-rate ceiling")

fig, axes = plt.subplots(2, 2, figsize=(12.5, 8.2))

# (a) Time domain. A short window so individual cycles are visible; the
# 5 Hz period is 200 ms, so 60 ms shows a third of a cycle of the slow tone
# plus several of the fast one.
ax = axes[0, 0]
sl = slice(0, 60)
ax.plot(T[sl], SIG[sl], color=theme.C_MEASURED, lw=1.2, label="noisy $x[n]$")
ax.plot(T[sl], CLEAN[sl], color=theme.C_REFERENCE, ls="--", lw=1.6,
        label="clean $s[n]$")
ax.axhline(0, color=theme.C_AXIS, lw=0.6)
ax.set_xlabel("Time (s)")
ax.set_ylabel("Amplitude")
ax.set_title("(a) Time domain: 5 Hz + 50 Hz + noise")
ax.legend(loc="upper right")
theme.style_axes(ax)
theme.panel_label(ax, "a")

# (b) Full single-sided spectrum with the noise floor visible. dB scale is
# what makes the floor and the peaks legible in one panel.
ax = axes[0, 1]
ax.plot(FREQ, theme.mag_db(MAG), color=theme.C_MEASURED, lw=1.0,
        label="noisy")
ax.plot(FREQ, theme.mag_db(MAG_C), color=theme.C_REFERENCE, ls="--", lw=1.4,
        label="clean")
ax.set_xlim(0, 120)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Amplitude (dB)")
ax.set_title("(b) Spectrum: two tones above a noise floor")
for f0, a0, lbl in ((F1, A1, f"{F1:.0f} Hz"), (F2, A2, f"{F2:.0f} Hz")):
    i = np.argmin(np.abs(FREQ - f0))
    theme.annotate_peak(ax, f0, theme.mag_db(MAG)[i], lbl,
                         dx=6, dy=10, color=theme.C_ERROR)
ax.legend(loc="upper right")
theme.style_axes(ax)
theme.panel_label(ax, "b")

# (c) Aliasing sweep. Three spectra on shared axes with a shared dB scale so
# the folding is directly comparable rather than autoscaled per panel.
ax = axes[1, 0]
colors = [theme.C_TRUTH, theme.C_ESTIMATE, theme.C_ERROR]
for (fs_new, label), col in zip(CASES, colors):
    _, _, f, a = resample_analogue(fs_new)
    ax.plot(f, theme.mag_db(a), color=col, lw=1.3, label=label)
ax.axvline(F1, color=theme.C_AXIS, ls=":", lw=1.2)
ax.axvline(ALIAS, color=theme.C_ERROR, ls="--", lw=1.2)
ax.set_xlim(0, 40)
ax.set_ylim(-80, 22)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Amplitude (dB)")
ax.set_title("(c) Same signal, three sampling rates")
# Place the annotations in the empty upper-left region, clear of the curves.
ax.annotate(f"true {F1:.0f} Hz component", xy=(F1, -3), xytext=(11, 6),
            fontsize=9, color=theme.C_AXIS,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_AXIS, lw=1.0))
ax.annotate(f"aliased {F2:.0f} Hz lands here ({ALIAS:.0f} Hz)",
            xy=(ALIAS, -3), xytext=(15, 15),
            fontsize=9, color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.2))
ax.legend(loc="lower left", fontsize=8.5, bbox_to_anchor=(0.02, 0.06))
theme.style_axes(ax)
theme.panel_label(ax, "c")

# (d) Why the anti-alias filter exists. An interferer sitting well above
# Nyquist is invisible in the sampled record: it does not appear at its own
# frequency, it appears folded down. The two curves show that folding, and the
# shaded region is the band the analogue front end has to suppress.
ax = axes[1, 1]
FS_NY = 900.0                      # interferer, well above fs/2 = 500 Hz
x_hi = SIG + 0.4 * np.sin(2 * np.pi * FS_NY * T)
_, a_hi = theme.single_sided_mag(x_hi, FS)
ax.plot(FREQ, theme.mag_db(a_hi), color=theme.C_ERROR, lw=1.1,
        label=f"signal + {FS_NY:.0f} Hz interferer")
ax.plot(FREQ, theme.mag_db(MAG), color=theme.C_MEASURED, lw=1.1,
        label="signal only")
f_fold = abs(FS_NY - round(FS_NY / FS) * FS)
ax.axvspan(FS / 2, 520, color=theme.C_NOISE, alpha=0.30, zorder=0,
           label="above Nyquist")
ax.axvline(FS / 2, color=theme.C_REFERENCE, ls="--", lw=1.4,
           label=f"Nyquist = {FS / 2:.0f} Hz")
ax.axvline(f_fold, color=theme.C_ERROR, ls=":", lw=1.4,
           label=f"interferer folds to {f_fold:.0f} Hz")
ax.annotate(f"spurious peak at {f_fold:.0f} Hz\n(not a real 100 Hz component)",
            xy=(f_fold, theme.mag_db(a_hi)[np.argmin(np.abs(FREQ - f_fold))]),
            xytext=(f_fold + 55, -18), fontsize=9, color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.2))
ax.set_xlim(0, 520)
ax.set_ylim(-75, 12)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Amplitude (dB)")
ax.set_title("(d) Out-of-band content folds back")
ax.legend(loc="lower left", fontsize=8, ncol=2)
theme.style_axes(ax)
theme.panel_label(ax, "d")

p1 = theme.save(fig, "fig01_sampling_aliasing.png")
print(f"Saved: {p1}")

# ==========================================================================
# Figure 2 — reconstruction: why sampling above Nyquist is sufficient
# ==========================================================================
theme.banner("Figure 2: reconstruction from samples (linear vs. ideal sinc)")

# Sample the 5 Hz tone densely, then rebuild it three ways.
#
# The tone is made exactly periodic over the record (F0 * duration = 10 whole
# cycles), which is what lets band-limited interpolation reproduce it to
# numerical precision. The 20 samples per cycle is deliberately generous: the
# point is that "above Nyquist" is necessary but nowhere near sufficient for
# good practical reconstruction.
F0 = 5.0
FS_R = 100.0
N_R = 200
DUR = N_R / FS_R                  # 2.0 s
F0 = round(F0 * DUR) / DUR        # exactly periodic across the record
t_r = np.arange(N_R) / FS_R
x_r = np.sin(2 * np.pi * F0 * t_r)
print(f"Reconstruction test: {F0:.0f} Hz over {DUR:.2f} s "
      f"({F0 * DUR:.0f} whole cycles, {FS_R / F0:.0f} samples/cycle)")

t_fine = np.linspace(0, t_r[-1], 1200)
truth_fine = np.sin(2 * np.pi * F0 * t_fine)

# (a) Linear interpolation: connect adjacent samples with straight lines.
lin_interp = np.interp(t_fine, t_r, x_r)

# (b) Ideal sinc interpolation, the Shannon reconstruction formula
#
#     x(t) = sum_k x[k] sinc((t - k*Ts) / Ts),    Ts = 1/fs
#
# np.sinc is the normalised kernel sin(pi u)/(pi u), so the argument must be in
# units of the sampling interval: (t - k*Ts)/Ts = t*fs - k.
#
# The sum is evaluated over several periods of the (periodic) signal with
# wrapped sample indices. Truncating at the record edge leaves a large end
# transient that is an artefact of the finite record, not a property of the
# interpolator, so it is avoided by summing past both ends.
PERIODS = 4
half = PERIODS * N_R // 2
sinc_rec = np.zeros_like(t_fine)
for kk in range(-half, half):
    sinc_rec += x_r[kk % N_R] * np.sinc(t_fine * FS_R - kk)

# (c) Zero-order hold: hold each sample until the next. This is what a real
# D/A converter produces, and it is the dominant error in practice.
zoh = x_r[np.minimum((t_fine * FS_R).astype(int), N_R - 1)]

err_lin = float(np.max(np.abs(lin_interp - truth_fine)))
err_sinc = float(np.max(np.abs(sinc_rec - truth_fine)))
err_zoh = float(np.max(np.abs(zoh - truth_fine)))
print("Reconstruction error against the continuous-time tone:")
print(f"  ideal sinc           : {err_sinc:.2e}   (exact reconstruction)")
print(f"  linear interpolation : {err_lin:.2e}")
print(f"  zero-order hold      : {err_zoh:.2e}")

fig, axes = plt.subplots(1, 3, figsize=(12.8, 4.0))

ax = axes[0]
ax.plot(t_fine, truth_fine, color=theme.C_REFERENCE, lw=2.4, alpha=0.30,
        label="true $x(t)$")
ax.plot(t_fine, sinc_rec, color=theme.C_TRUTH, lw=1.5, ls="--",
        label="sinc (exact)")
ax.plot(t_r, x_r, "o", color=theme.C_MEASURED, ms=3.5, label="samples")
ax.set_xlim(0, 0.4)
ax.set_xlabel("Time (s)")
ax.set_ylabel("Amplitude")
ax.set_title("(a) Shannon reconstruction\nis exact when $f < f_s/2$")
ax.legend(loc="lower right")
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
ax.plot(t_fine, truth_fine, color=theme.C_REFERENCE, lw=2.4, alpha=0.30,
        label="true $x(t)$")
ax.plot(t_fine, lin_interp, color=theme.C_ESTIMATE, lw=1.6,
        label="linear interpolation")
ax.plot(t_fine, zoh, color=theme.C_ERROR, lw=1.2, ls="-.",
        label="zero-order hold")
ax.plot(t_r, x_r, "o", color=theme.C_MEASURED, ms=3.5, label="samples")
ax.set_xlim(0.06, 0.16)
ax.set_xlabel("Time (s)")
ax.set_title(f"(b) Practical D/A options\nmax error "
             f"{err_lin:.3f} and {err_zoh:.3f}")
ax.legend(loc="lower right")
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[2]
ax.semilogy(t_fine, np.abs(zoh - truth_fine) + 1e-16, color=theme.C_ERROR,
            lw=1.3, label="zero-order hold")
ax.semilogy(t_fine, np.abs(lin_interp - truth_fine) + 1e-16,
            color=theme.C_ESTIMATE, lw=1.3, label="linear interpolation")
ax.semilogy(t_fine, np.abs(sinc_rec - truth_fine) + 1e-16, color=theme.C_TRUTH,
            lw=1.3, label="ideal sinc")
ax.set_xlim(0, 0.4)
ax.set_ylim(1e-6, 1.0)
ax.set_xlabel("Time (s)")
ax.set_ylabel("|error|")
ax.set_title("(c) Error over the whole record")
ax.legend(loc="lower left", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle(f"Reconstructing a {F0:.0f} Hz tone from {FS_R:.0f} Hz samples "
             f"({FS_R / F0:.0f} samples per cycle)",
             fontsize=12.5, y=1.04)

p2 = theme.save(fig, "fig01_reconstruction.png")
print(f"Saved: {p2}")

# ==========================================================================
# Figure 3 — windowing teaser (full analysis in Article 02)
# ==========================================================================
theme.banner("Figure 3: window leakage teaser (full treatment in Article 02)")

# Leakage only appears when the tone is not on a bin centre. With N = 1024 at
# fs = 1000 Hz the bin spacing is 0.9766 Hz, so 400 Hz lands exactly on bin 410
# and every window looks equally good. 397 Hz sits half a bin away, which is
# enough to expose the rectangular window's slow sidelobe decay while staying
# safely below Nyquist.
N_W = 1024
BIN_W = FS / N_W
# Place the tone exactly between two adjacent bins, which is the worst case for
# spectral leakage: the DFT energy splits evenly between neighbours and no window
# can undo the resulting scalloping loss.
K_TONE = 406                                  # bin index
F_TONE = (K_TONE + 0.5) * BIN_W               # 396.97 Hz, half a bin off centre
tone = np.sin(2 * np.pi * F_TONE * np.arange(N_W) / FS)
print(f"Window teaser: N = {N_W}, bin spacing {BIN_W:.4f} Hz, "
      f"tone at {F_TONE:.2f} Hz sits exactly between bins {K_TONE} and {K_TONE + 1}")

FW = np.fft.rfftfreq(N_W, 1 / FS)
# Measure the sidelobe floor beyond the main lobe, which for a rectangular
# window spans +/- one bin and for Hann +/- two.
MAINLOBE_BINS = {"boxcar": 1.5, "hann": 2.5, "hamming": 2.5, "blackman": 3.5}
SPAN = 30.0

fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.4), sharey=True)

peaks = {}
for ax, wname in zip(axes, theme.default_windows()[:2]):
    w = get_window(wname, N_W)
    aw = (2.0 / N_W) * np.abs(np.fft.rfft(tone * w))
    aw = aw / max(w.sum() / N_W, 1e-12)      # coherent-gain normalisation
    db = theme.mag_db(aw)
    ax.plot(FW, db, color=theme.C_MEASURED, lw=1.1)
    ax.axvline(F_TONE, color=theme.C_ERROR, ls=":", lw=1.4)

    d = np.abs(FW - F_TONE)
    far = (d > MAINLOBE_BINS[wname] * BIN_W) & (d < SPAN)
    floor_db = db[far].max()
    ax.axhline(floor_db, color=theme.C_ERROR, ls="--", lw=1.0, alpha=0.8)
    ax.annotate(f"sidelobe floor {floor_db:.0f} dB",
                xy=(F_TONE + 20, floor_db), xytext=(F_TONE + 22, floor_db - 14),
                fontsize=9, color=theme.C_ERROR,
                arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.0))

    ax.set_xlim(F_TONE - 32, F_TONE + 32)
    ax.set_ylim(-110, 8)
    ax.set_xlabel("Frequency (Hz)")
    ax.set_title(f"({'ab'[list(theme.default_windows()).index(wname)]}) "
                 f"{wname} window")
    theme.style_axes(ax)
    peaks[wname] = (db.max(), floor_db)

axes[0].set_ylabel("Amplitude (dB)")
theme.panel_label(axes[0], "a")
theme.panel_label(axes[1], "b")
fig.suptitle("A single tone exactly between two DFT bins — the window decides "
             "how fast that energy decays away",
             fontsize=12.5, y=1.03)

p3 = theme.save(fig, "fig01_windowing.png")
print(f"Saved: {p3}")
for wname, (pk, floor) in peaks.items():
    print(f"  {wname:8s} peak {pk:6.1f} dB   sidelobe floor {floor:7.1f} dB")

theme.banner("Article 01 figures complete")