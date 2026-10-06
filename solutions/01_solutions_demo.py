#!/usr/bin/env python3
"""Article 01 — exercise solutions.

Generates
    assets/solutions/sol01_reconstruction_error.png   error scaling with fs
    assets/solutions/sol01_quantisation.png           oversampling vs bit depth
    assets/solutions/sol01_roc.png                    when the DFT has no meaning

Every number quoted in solutions/01_solutions.md is printed here.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

F0 = 5.0            # the tone the article reconstructs
DURATION = 2.0      # seconds, so the record holds a whole number of cycles


# ==========================================================================
# Exercise 1 — how the reconstruction error scales with the sampling rate
# ==========================================================================
theme.exercise(1, "reconstruction error vs samples per cycle")

# Linear interpolation is a piecewise-linear approximation and so converges at
# the rate of a first-order Taylor remainder; the zero-order hold is piecewise
# constant and so is zeroth-order. The prediction is therefore a factor of two
# in the *exponent*, which shows up as a 2:1 slope ratio on a log-log plot.
# Put concretely, if e ~ (f0/fs)^p then log2(e) = p log2(f0/fs) + c, so doubling
# fs buys p * 20 dB of error reduction.

def reconstruction_errors(fs: float):
    """Max |error| of each reconstruction kernel against the continuous tone."""
    n = int(round(fs * DURATION))
    f0_snapped = round(F0 * DURATION) / DURATION      # exactly periodic
    t = np.arange(n) / fs
    x = np.sin(2 * np.pi * f0_snapped * t)

    t_fine = np.linspace(0, t[-1], 4000)
    truth = np.sin(2 * np.pi * f0_snapped * t_fine)

    lin = np.interp(t_fine, t, x)
    zoh = x[np.minimum((t_fine * fs).astype(int), n - 1)]

    # Shannon reconstruction. The record is periodic, so the kernel sum is
    # evaluated over several periods with wrapped indices; truncating at the
    # record edge would leave an end transient that is an artefact of the
    # finite record rather than a property of the interpolator.
    periods = 4
    half = periods * n // 2
    sinc = np.zeros_like(t_fine)
    for k in range(-half, half):
        sinc += x[k % n] * np.sinc(t_fine * fs - k)

    return (float(np.max(np.abs(lin - truth))),
            float(np.max(np.abs(zoh - truth))),
            float(np.max(np.abs(sinc - truth))),
            fs / f0_snapped)


RATES = [100.0, 200.0, 400.0, 800.0]
rows = [reconstruction_errors(fs) for fs in RATES]

theme.table(
    [[f"{spc:.0f}", f"{lin:.3e}", f"{zoh:.3e}", f"{sinc:.3e}",
      f"{-20 * np.log10(lin):.2f}", f"{-20 * np.log10(zoh):.2f}"]
     for lin, zoh, sinc, spc in rows],
    ["samples/cyc", "linear", "ZOH", "ideal sinc", "linear (dB)", "ZOH (dB)"])

# The slope, fitted in log2 space. For a kernel of order p the error goes as
# fs^-p, so log2(error) = -p * log2(samples per cycle) + c. A least-squares fit
# over all four rates is steadier than reading the endpoints.
s_pc = -20 * np.log10([r[0] for r in rows])
s_zoh = -20 * np.log10([r[1] for r in rows])
log_x = np.log2([r[3] for r in rows])


def _fit_slope(logx, logy):
    return float(np.polyfit(logx, logy, 1)[0])


slope_lin = _fit_slope(log_x, s_pc)
slope_zoh = _fit_slope(log_x, s_zoh)
print(f"\n  error improvement per doubling of fs (dB):")
print(f"    linear interpolation : {slope_lin:7.3f}   (theory 20log10(2^2) = 12.04)")
print(f"    zero-order hold      : {slope_zoh:7.3f}   (theory 20log10(2^1) =  6.02)")
print(f"    ratio                : {abs(slope_lin / slope_zoh):7.3f}   (predicted 2.000)")
for i in range(1, len(rows)):
    print(f"      {rows[i - 1][3]:5.0f} -> {rows[i][3]:5.0f} samples/cycle:"
          f"  linear {s_pc[i - 1] - s_pc[i]:6.2f} dB   ZOH {s_zoh[i - 1] - s_zoh[i]:6.2f} dB")

lin_err, zoh_err, sinc_err, spc_max = rows[-1]
print(f"\n  at {spc_max:.0f} samples per cycle ({RATES[-1]:.0f} Hz):")
print(f"    ideal sinc error : {sinc_err:.3e}")
print(f"    linear           : {lin_err:.3e}")
print(f"    ZOH              : {zoh_err:.3e}")
print(f"    ZOH / sinc       : {zoh_err / sinc_err:.1f}x   (the exercise asks for > 100x)")

fig, axes = plt.subplots(1, 2, figsize=(12.6, 4.6))

ax = axes[0]
x = np.array([r[3] for r in rows])
for vals, lbl, col, mk in ((np.array([r[1] for r in rows]), "linear interpolation", theme.C_ESTIMATE, "s"),
                            (np.array([r[2] for r in rows]), "zero-order hold", theme.C_ERROR, "o"),
                            (np.array([r[3] for r in rows]), "ideal sinc", theme.C_TRUTH, "^")):
    ax.loglog(x, vals, marker=mk, color=col, lw=1.6, ms=6, label=lbl)
# Reference lines with the theoretical exponents, anchored at the finest rate.
base = rows[0][2]
for p, lbl in ((1, "reference  fs^-1"), (2, "reference  fs^-2")):
    ax.loglog(x, base * (x[0] / x) ** p, ls=":", color=theme.C_AXIS, lw=1.2, label=lbl)
ax.set_xlabel("samples per cycle  ($f_s / f_0$)")
ax.set_ylabel("max |reconstruction error|")
ax.set_title("(a) Error falls as $f_s^{-2}$ for linear, $f_s^{-1}$ for hold")
ax.legend(fontsize=8.5, loc="lower left")
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
w_lin = np.log10(np.array([r[1] for r in rows]))
w_zoh = np.log10(np.array([r[2] for r in rows]))
ax.semilogx(x, s_pc, marker="s", color=theme.C_ESTIMATE, lw=1.6, label="linear")
ax.semilogx(x, s_zoh, marker="o", color=theme.C_ERROR, lw=1.6, label="ZOH")
ax.set_xlabel("samples per cycle  ($f_s / f_0$)")
ax.set_ylabel("error (dB)")
ax.set_title(f"(b) Slope ratio {abs(slope_lin / slope_zoh):.2f}, predicted 2.00")
for xv, yv in ((x[0], s_pc[0]), (x[-1], s_pc[-1])):
    ax.annotate(f"{yv:.0f} dB", xy=(xv, yv), xytext=(0, 8), textcoords="offset points",
                fontsize=8.5, color=theme.C_ESTIMATE, ha="center")
for xv, yv in ((x[0], s_zoh[0]), (x[-1], s_zoh[-1])):
    ax.annotate(f"{yv:.0f} dB", xy=(xv, yv), xytext=(0, -14), textcoords="offset points",
                fontsize=8.5, color=theme.C_ERROR, ha="center")
ax.legend(fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 1 — the reconstruction kernel's order is visible in the slope",
             fontsize=12.5, y=1.03)
theme.save(fig, "sol01_reconstruction_error.png", subdir="solutions")
print("\nSaved: assets/solutions/sol01_reconstruction_error.png")


# ==========================================================================
# Exercise 2 — oversampling versus extra bits
# ==========================================================================
theme.exercise(2, "oversampling versus bit depth")

# A full-scale-referenced quantiser: step size q = 2*V_fs / 2^b, and the
# quantisation error is uniform on [-q/2, q/2], so its variance is q^2/12.
# That single line is the whole exercise, and it has no f_s in it at all.
def quantise(x, n_bits, v_fs):
    """Mid-tread uniform quantiser with a hard clip at the rails."""
    levels = 2 ** n_bits
    q = 2.0 * v_fs / levels
    return np.clip(np.round(x / q) * q, -v_fs, v_fs - q), q


V_FS = 5.0
SIGMA = 0.25
BITS = 12
FS_BASE = 1000.0
OS_FACTORS = [1, 2, 4, 8, 16, 32, 64]

# The ideal SQNR for a full-scale sinusoid: 6.02*b + 1.76 dB.
SQNR_IDEAL = 6.02 * BITS + 1.76
print(f"\n  12-bit converter, +/-{V_FS:.0f} V full scale")
print(f"  step size q = 2*V_fs/2^b = {2 * V_FS / 2 ** BITS:.6e} V")
print(f"  predicted quantisation noise power q^2/12 = "
      f"{(2 * V_FS / 2 ** BITS) ** 2 / 12:.6e} V^2")
print(f"  ideal SQNR = 6.02*{BITS} + 1.76 = {SQNR_IDEAL:.2f} dB")

np.random.seed(42)
N_OS = 200_000
t_long = np.arange(N_OS) / (FS_BASE * max(OS_FACTORS))
tone = SIGMA * np.sin(2 * np.pi * F0 * t_long)

os_rows = []
for osr in OS_FACTORS:
    fs = FS_BASE * osr
    step = int(round(N_OS / (fs * (FS_BASE * max(OS_FACTORS))) * N_OS / N_OS)) or 1
    m = int(N_OS * fs / (FS_BASE * max(OS_FACTORS)))
    m -= m % osr                      # keep the record a whole number of periods
    x = tone[:m]
    xq, _ = quantise(x, BITS, V_FS)
    err = xq - x
    # Discard the first period so the measurement is not contaminated by the
    # discontinuity at t = 0.
    burn = osr * 2
    err = err[burn:]
    noise_rms = float(np.sqrt(np.mean(err ** 2)))
    sig_rms = float(np.sqrt(np.mean(x[burn:] ** 2)))
    sqnr = 20 * np.log10(sig_rms / noise_rms)
    # In-band noise: only the fraction 2*bw/fs of the total quantisation noise
    # power falls inside the signal band.
    bw = 5.0
    inband = noise_rms ** 2 * min(1.0, 2 * bw / fs)
    sqnr_inband = 20 * np.log10(sig_rms / np.sqrt(inband))
    os_rows.append((osr, fs, noise_rms, sqnr, sqnr_inband, 2 * bw / fs))

theme.table(
    [[f"{r[0]:3d}", f"{r[1]:9.0f}", f"{r[2]:.4e}", f"{r[3]:7.2f}", f"{r[4]:7.2f}",
      f"{r[5]:.5f}"] for r in os_rows],
    ["OSR", "fs (Hz)", "noise rms", "SQNR (dB)", "SQNR in-band", "2*bw/fs"])

print(f"\n  per doubling of fs, the in-band SQNR rises by "
      f"{os_rows[2][4] - os_rows[1][4]:.2f} dB "
      f"(theoretical 3.01 dB for white quantisation noise)")
print(f"  total rise {os_rows[0][0]}x -> {os_rows[-1][0]}x oversampling: "
      f"{os_rows[-1][4] - os_rows[0][4]:.2f} dB over "
      f"{3 * np.log2(os_rows[-1][0] / os_rows[0][0]):.1f} doublings")

# Bit-depth sweep at a fixed rate. This is the control: the quantiser's noise
# depends on the bits and not at all on fs.
bit_rows = []
for b in (8, 10, 12, 14, 16):
    fs = FS_BASE
    m = int(N_OS * fs / (FS_BASE * max(OS_FACTORS)))
    x = tone[:m]
    xq, _ = quantise(x, b, V_FS)
    err = xq - x
    burn = 2000
    nr = float(np.sqrt(np.mean(err[burn:] ** 2)))
    sr = float(np.sqrt(np.mean(x[burn:] ** 2)))
    bw = 5.0
    inband = nr ** 2 * min(1.0, 2 * bw / fs)
    bit_rows.append((b, 2 * V_FS / 2 ** b, nr, 20 * np.log10(sr / nr),
                     20 * np.log10(sr / np.sqrt(inband)), 6.02 * b + 1.76))

theme.table(
    [[f"{r[0]:2d}", f"{r[1]:.4e}", f"{r[2]:.4e}", f"{r[3]:7.2f}", f"{r[4]:7.2f}",
      f"{r[5]:7.2f}"] for r in bit_rows],
    ["bits", "q (V)", "noise rms", "SQNR (dB)", "SQNR in-band", "6.02b+1.76"])

print(f"\n  bit-depth effect at a fixed fs = {FS_BASE:.0f} Hz:")
print(f"    8 -> 16 bits: {bit_rows[-1][4] - bit_rows[0][4]:.2f} dB over 8 bits "
      f"= {(bit_rows[-1][4] - bit_rows[0][4]) / 8:.2f} dB/bit "
      f"(theoretical 6.02 dB per bit)")
print(f"    oversampling buys {os_rows[-1][4] - os_rows[0][4]:.2f} dB for "
      f"{os_rows[-1][0]}x the samples,")
print(f"    4 extra bits buys {bit_rows[-1][4] - bit_rows[0][4]:.2f} dB for "
      f"{2 ** 4}x the bit rate. Same dB, different bill.")

fig, axes = plt.subplots(1, 2, figsize=(12.6, 4.4))

ax = axes[0]
ax.semilogx([r[1] for r in os_rows], [r[4] for r in os_rows], marker="o",
            color=theme.C_MEASURED, lw=1.7, label="in-band SQNR (measured)")
ideal_curve = [SQNR_IDEAL + 3.01 * np.log2(r[0]) for r in os_rows]
ax.semilogx([r[1] for r in os_rows], ideal_curve, ls="--", color=theme.C_TRUTH,
            lw=1.4, label=r"$6.02b+1.76+3.01\log_2(\mathrm{OSR})$")
for r in os_rows[:2]:
    ax.annotate(f"{r[4]:.1f} dB", xy=(r[1], r[4]), xytext=(0, 9),
                textcoords="offset points", fontsize=8.5, ha="center",
                color=theme.C_MEASURED)
ax.set_xlabel("sampling rate (Hz)")
ax.set_ylabel("SQNR (dB)")
ax.set_title("(a) Oversampling: +3 dB per doubling, same 12 bits")
ax.legend(fontsize=8.5, loc="lower right")
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
ax.semilogx([r[0] for r in bit_rows], [r[4] for r in bit_rows], marker="s",
            color=theme.C_MEASURED, lw=1.7, label="in-band SQNR (measured)")
ax.semilogx([r[0] for r in bit_rows], [r[5] for r in bit_rows], ls="--",
            color=theme.C_TRUTH, lw=1.4, label=r"ideal $6.02b+1.76$")
slope_bits = (bit_rows[-1][4] - bit_rows[0][4]) / (bit_rows[-1][0] - bit_rows[0][0])
print(f"  measured slope of SQNR against bit depth: {slope_bits:.2f} dB/bit")
ax.set_xlabel("bit depth")
ax.set_ylabel("SQNR (dB)")
ax.set_title(f"(b) Bits: {slope_bits:.2f} dB per bit, independent of $f_s$")
ax.legend(fontsize=8.5, loc="lower right")
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 2 — oversampling and extra bits buy the same dB for "
             "different money", fontsize=12.5, y=1.03)
theme.save(fig, "sol01_quantisation.png", subdir="solutions")
print("\nSaved: assets/solutions/sol01_quantisation.png")


# ==========================================================================
# Exercise 3 — the ROC decides whether the DTFT means anything
# ==========================================================================
theme.exercise(3, "when the DFT has no physical meaning")

# The DTFT is X(e^{jw}) = sum_n x[n] e^{-jwn}, and it converges absolutely only
# when sum |x[n]| is finite. For x[n] = A r^n e^{j w0 n} u[n] with r < 1 it does,
# and X is an ordinary function. At r = 1 the series sum_n e^{-j(w-w0)n} does not
# converge for any w, so there is no X on the unit circle at all.
#
# What the DFT computes anyway, for any N, is the truncated sum
#
#     (1/N) sum_{n=0}^{N-1} A e^{-j(w - w0) n}   =   (A/N) D_N(w - w0)
#
# i.e. the Dirichlet kernel. Its peak is A/N times 1 wherever the grid lands on
# w0, and it falls off like 1/(N sin((w-w0)/2)) everywhere else. A bin that reads
# 0.98 therefore says nothing about the signal; it says the grid nearly hit w0.
#
# Note where the dividing line actually falls. It is NOT at a particular
# frequency: both r = 1 sequences below are marginal, whatever w0 is, and the
# only difference between them is where their grid happens to land.

DECAY = 0.9
W0 = 0.9

# (label, amplitude of the r^n factor, w0) -- r = 1 means marginally stable.
CASES = [
    ("0.9^n e^{j0.9n}", DECAY, W0),
    ("e^{j0.9n}", 1.0, W0),
    ("e^{j1.5n}", 1.0, 1.5),
]

print(f"\n  Convergence of sum_n |x[n]|^2 over the first 4096 terms:")
for label, r, w0 in CASES:
    n = np.arange(4096)
    e = float(np.sum(np.abs(r ** n) ** 2))
    stable = r < 1.0
    print(f"    {label:16s} sum = {e:10.1f}   "
          f"{'|x[n]| decays -> DTFT exists' if stable else '|x[n]| = 1 -> series does not converge'}")

# The analytic DTFT at w = w0, for the decaying case only. It is the geometric
# sum evaluated where every term is in phase, so it is just A / (1 - r) with the
# complex phase carried by the exponential.
print(f"\n  analytic value at w = w0 for the decaying sequence:")
print(f"    0.9^n e^(j*{W0}n):  sum_n 0.9^n = 1/(1 - 0.9) = {1 / (1 - DECAY):.4f}")

LENGTHS = [16, 64, 256, 1024, 4096, 16384]
rows = []
for label, r, w0 in CASES:
    A = 1.0
    peak, miss = [], []
    for N in LENGTHS:
        n = np.arange(N)
        x = r ** n * np.exp(1j * w0 * n)
        X = np.fft.fft(x)
        w = 2 * np.pi * np.arange(N) / N
        k = int(np.argmax(np.abs(X)))
        # Normalised by the amplitude only, never by N. The decaying sequence's
        # X converges to a finite value; the marginal one's grows like N, because
        # what it computes is (A/N) D_N times N. Dividing by N would hide that.
        peak.append(float(np.abs(X[k]) / A))
        miss.append(float(abs(w[k] - w0)))
    rows.append((label, r, w0, peak, miss))

theme.table(
    [[f"{label:16s}", *[f"{v:11.3f}" for v in peak]] for label, _, _, peak, _ in rows],
    ["max |X[k]| / A", *[f"N={N}" for N in LENGTHS]])
theme.table(
    [[f"{label:16s}", *[f"{v:8.4f}" for v in miss]] for label, _, _, _, miss in rows],
    ["grid miss |w-w0|", *[f"N={N}" for N in LENGTHS]])

print(f"\n  The decaying sequence settles at {1 / (1 - DECAY):.2f}, which is the analytic")
print(f"  value of its DTFT at w = w0. The two marginal sequences do not settle at")
print(f"  anything: their largest bin grows like N and then oscillates, because what")
print(f"  they compute is (A/N) x |D_N| at whichever grid point came closest to w0,")
print(f"  and whether the grid lands on w0 at all is a coincidence of N against w0.")
for label, r, w0, peak, miss in rows:
    conv = f"settles at {peak[-1]:.2f}" if r < 1 else "no limit, tracks N"
    print(f"    {label:16s} {min(peak):10.2f} .. {max(peak):10.2f}"
          f"   smallest grid miss {min(miss):.4f}   {conv}")

# The sharpest demonstration: one sequence, several lengths, different answers.
print(f"\n  x[n] = e^{{j1.5n}} at three record lengths:")
for N in (16, 32, 128, 512):
    n = np.arange(N)
    x = np.exp(1j * 1.5 * n)
    w = 2 * np.pi * np.arange(N) / N
    D = np.abs(np.fft.fft(x)) / N
    k = int(np.argmax(D))
    nearest = w[int(np.argmin(np.abs(w - 1.5)))]
    print(f"    N={N:4d}  spacing {2 * np.pi / N:.4f}  nearest grid point to 1.5 is "
          f"{nearest:.4f}  ->  largest bin {D[k]:.4f} at w = {w[k]:.4f}")
print(f"  Nothing about the signal changed. What changed is the grid.")

fig, axes = plt.subplots(1, 2, figsize=(13.0, 4.6))

ax = axes[0]
colors = [theme.C_TRUTH, theme.C_ERROR, theme.C_ERROR]
marks = ["o", "s", "^"]
for (label, r, w0, peak, miss), col, mk in zip(rows, colors, marks):
    ax.loglog(LENGTHS, peak, marker=mk, color=col, lw=1.7, ms=6, label=label)
ax.loglog(LENGTHS, LENGTHS, ls=":", color=theme.C_AXIS, lw=1.3,
          label=r"$|X[k]| \propto N$ (no DTFT)")
ax.axhline(1 / (1 - DECAY), color=theme.C_TRUTH, ls="--", lw=1.4)
ax.annotate(f"analytic $1/(1-0.9) = {1 / (1 - DECAY):.1f}$",
            xy=(LENGTHS[0], 1 / (1 - DECAY)), xytext=(16, 6.2), fontsize=8.5,
            color=theme.C_TRUTH,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_TRUTH, lw=1.1))
ax.set_xlabel("DFT length $N$")
ax.set_ylabel(r"$\max_k |X[k]| / A$")
ax.set_title("(a) Only the decaying sequence converges")
ax.legend(fontsize=8.5, loc="upper right")
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
for N, col, ls in ((16, theme.C_MEASURED, "-"), (128, theme.C_ESTIMATE, "--"),
                   (512, theme.C_REFERENCE, ":")):
    n = np.arange(N)
    x = np.exp(1j * 1.5 * n)
    w = 2 * np.pi * np.arange(N) / N
    D = np.abs(np.fft.fft(x)) / N
    ax.semilogy(w, np.maximum(D, 1e-4), color=col, lw=1.5, ls=ls, label=f"$N = {N}$")
ax.axvline(1.5, color=theme.C_ERROR, ls="-.", lw=1.6)
ax.annotate(r"$\omega_0 = 1.5$, where the DTFT does not exist", xy=(1.5, 1.0),
            xytext=(2.5, 2.2), fontsize=8.5, color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.1))
ax.annotate("each curve peaks where the grid\nlands nearest 1.5 -- that is the grid,\nnot the signal",
            xy=(3.0, 0.35), fontsize=8.5, color=theme.C_MEASURED)
ax.set_xlim(0, 2 * np.pi)
ax.set_ylim(1e-4, 8)
ax.set_xlabel(r"$\omega$ (rad/sample)")
ax.set_ylabel(r"$|X[k]| / N$")
ax.set_title("(b) Same signal, three answers")
ax.legend(fontsize=8.5, loc="upper left")
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 3 — the DFT prints numbers whether or not the DTFT exists",
             fontsize=12.5, y=1.03)
theme.save(fig, "sol01_roc.png", subdir="solutions")
print("\nSaved: assets/solutions/sol01_roc.png")

theme.banner("Article 01 exercise solutions complete")
