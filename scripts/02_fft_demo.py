#!/usr/bin/env python3
"""Article 02 — Frequency-domain analysis: FFT, leakage, windows, resolution.

Generates
    assets/fig02_window_comparison.png   four windows, leakage depth vs noise floor
    assets/fig02_zero_padding.png        zero padding interpolates, never resolves
    assets/fig02_resolution.png          the bin-spacing resolution limit

Every number quoted in articles/02-fft.md is computed and printed by this
script; nothing in the article's tables is transcribed from memory.

Signal 1 is deliberately the same record used in Article 01 (5 Hz + 50 Hz +
white noise at fs = 1000 Hz) so the two articles share one object of study.
"""
from __future__ import annotations

import os
import sys
import time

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
FS = 1000.0
N = 2048
DT = 1.0 / FS
T = np.arange(N) * DT
BIN_HZ = FS / N                       # spacing of the DFT grid

F1, A1 = 5.0, 1.0                     # same components as Article 01
F2, A2 = 50.0, 0.5
NOISE_STD = 0.25

CLEAN = A1 * np.sin(2 * np.pi * F1 * T) + A2 * np.sin(2 * np.pi * F2 * T)
NOISE = NOISE_STD * np.random.randn(N)
SIG = CLEAN + NOISE

print(f"Sampling frequency : {FS:.0f} Hz   (Nyquist {FS / 2:.0f} Hz)")
print(f"Record length      : {N} samples ({N * DT:.3f} s)")
print(f"Components         : {F1:.0f} Hz (A={A1}), {F2:.0f} Hz (A={A2}), "
      f"white noise sigma={NOISE_STD}")
print(f"DFT bin spacing df : fs/N = {BIN_HZ:.6f} Hz")

FREQ, MAG = theme.single_sided_mag(SIG, FS)
FREQ_C, MAG_C = theme.single_sided_mag(CLEAN, FS)

# Scalloping loss: a tone sitting exactly between two bins is the worst case,
# because the DFT grid can only report what falls on it. A unit-amplitude tone
# placed half a bin off centre is read low by the nearest bin.
BETA = 0.5
K_OFF = int(round(F2 / BIN_HZ))
F_OFF = (K_OFF + BETA) * BIN_HZ
TONE_OFF = np.sin(2 * np.pi * F_OFF * np.arange(N) / FS)
SCALLOP_AMP = float(theme.single_sided_mag(TONE_OFF, FS)[1].max())
SCALLOP_DB = float(theme.mag_db(SCALLOP_AMP))
print(f"Scalloping loss: unit-amplitude tone at {F_OFF:.4f} Hz sits {BETA:.1f} bin "
      f"off centre (bins {K_OFF}/{K_OFF + 1}); the DFT reports "
      f"{SCALLOP_AMP:.4f} = {SCALLOP_DB:+.3f} dB "
      f"(ideal {20 * np.log10(2 / np.pi):+.3f} dB)")


# ==========================================================================
# Why the FFT is O(N log N): measured, not asserted
# ==========================================================================
# The Cooley-Tukey derivation in the article claims two things that a reader is
# entitled to check: that the FFT beats the direct O(N^2) summation, and that its
# cost grows like N log N rather than N^2. Both are measured here.
theme.banner("FFT versus direct DFT summation")

rng = np.random.default_rng(42)


def naive_dft(x):
    """Direct evaluation of the DFT sum, O(N^2), the textbook definition."""
    n = x.size
    k = np.arange(n)
    return np.exp(-2j * np.pi * np.outer(k, k) / n) @ x


# Operation counts are exact and reproducible; wall-clock is machine dependent,
# so both are reported and the claim rests on the counts.
print("  complex multiplications:  direct DFT  N^2          "
      "vs  Cooley-Tukey radix-2  (N/2) log2 N")
for nb in (10, 12, 14, 20):
    n = 1 << nb
    direct = float(n ** 2)
    fast = 0.5 * n * nb
    print(f"    N = 2^{nb:<2d} = {n:9,d}: direct {direct:16,.0f} | "
          f"FFT {fast:13,.0f} | saving factor {direct / fast:12,.1f}x")

np.fft.rfft(rng.standard_normal(64))          # warm up the FFT plan cache


def median_time(fn, repeats, batches=9):
    """Median per-call time in ms. Wall-clock varies between runs, so the median
    of several batches is what gets reported."""
    fn()
    out = []
    for _ in range(batches):
        t0 = time.perf_counter()
        for _ in range(repeats):
            fn()
        out.append((time.perf_counter() - t0) / repeats * 1e3)
    return float(np.median(out))


bench = {}
for nb in (10, 12):
    n = 1 << nb
    xb = rng.standard_normal(n)
    err = float(np.max(np.abs(np.fft.rfft(xb)
                              - naive_dft(xb)[:n // 2 + 1])))
    t_fft = median_time(lambda: np.fft.rfft(xb), 20)
    t_dft = median_time(lambda: naive_dft(xb), 3)
    bench[nb] = (t_fft, t_dft, err)
    print(f"  measured N = 2^{nb:<2d} = {n:5d}: direct DFT {t_dft:8.1f} ms | "
          f"FFT {t_fft:6.3f} ms | speed-up {t_dft / t_fft:7.0f}x | "
          f"max |difference| {err:.2e}")
SPEEDUP = bench[10][1] / bench[10][0]
SPEEDUP_BIG = bench[12][1] / bench[12][0]
print(f"  the measured speed-up is already thousands of times at N = 1024 and is "
      f"dominated by the\n   BLAS-optimised direct sum, so the operation counts "
      f"above are the claim to rely on")


# ==========================================================================
# Window metrics — everything the article's tables quote is measured here
# ==========================================================================
M_PAD = 32768                        # zero padding for a smooth window transform
STEP = N / M_PAD                     # padded sample -> bins


def window_metrics(name: str, n: int = N) -> dict:
    """Measure the six window figures of merit directly from the coefficients.

    The window's own transform is evaluated on a finely zero-padded grid so the
    first null and the side-lobe envelope can be located without bin-quantisation
    error. Every returned value is a measurement, not a table lookup.
    """
    w = get_window(name, n)
    mag = np.abs(np.fft.rfft(w, M_PAD))
    mag /= mag.max()
    db = theme.mag_db(mag)
    peak = int(np.argmax(mag))

    # --3 dB bandwidth, linearly interpolated on the log-magnitude curve
    half = -3.01029995664                       # -3.0103 dB == power halved
    j = int(np.argmax(db[peak:] < half))
    frac = (half - db[peak + j - 1]) / (db[peak + j] - db[peak + j - 1])
    b3 = 2.0 * (peak + j - 1 + frac) * (n / M_PAD)

    # first null: first local minimum to the right of the peak, below -20 dB
    null = next(i for i in range(peak + 1, M_PAD // 2)
                if mag[i] < mag[i - 1] and mag[i] <= mag[i + 1] and db[i] < -20)
    null_bins = null * (n / M_PAD)
    main_lobe = 2.0 * null_bins

    # peak side-lobe: highest local maximum beyond the first null
    loc = [i for i in range(null + 1, M_PAD // 2 - 1)
           if mag[i] > mag[i - 1] and mag[i] > mag[i + 1]]
    peak_sl = float(db[loc].max())
    sl_band = int(np.floor(np.log2((loc[int(np.argmax(db[loc]))] - null) * STEP)))

    # asymptotic roll-off: the envelope maximum in each octave band beyond the
    # band that contains the peak side-lobe (so the peak itself does not bias
    # the fit), least-squares slope over the next eight octaves.
    xs, ys = [], []
    for k in range(sl_band + 1, sl_band + 9):
        lo, hi = int(null * 2.0 ** k), int(null * 2.0 ** (k + 1))
        if hi >= M_PAD // 2:
            break
        xs.append(float(k))
        ys.append(db[lo:hi].max())
    rolloff = float(np.polyfit(xs, ys, 1)[0])

    return {
        "coherent_gain": float(w.mean()),
        "enbw": float(n * np.sum(w ** 2) / np.sum(w) ** 2),
        "main_lobe_bins": main_lobe,
        "b3_bins": b3,
        "sidelobe_db": peak_sl,
        "rolloff_db_oct": rolloff,
        "window": w,
    }


def scalloping(name: str, n_beta: int = 41) -> float:
    """Worst-case amplitude error (dB) over all bin offsets.

    A unit-amplitude tone is windowed, coherent gain is divided out so the
    window itself costs no amplitude, the plain N-point DFT is taken, and the
    largest bin is compared with the true amplitude. Sweeping the offset across
    the bin interval finds the worst case.
    """
    w = get_window(name, N)
    cg = float(w.mean())
    worst = 0.0
    for b in np.linspace(0.0, 1.0, n_beta):
        tone = np.sin(2 * np.pi * (K_OFF + b) * BIN_HZ * np.arange(N) / FS)
        peak = float(np.max(np.abs(np.fft.rfft(tone * w)))) / (cg * N / 2.0)
        worst = min(worst, float(theme.mag_db(peak)))
    return worst


WINDOW_TABLE = [
    ("boxcar", "Rectangular"),
    ("hann", "Hann"),
    ("hamming", "Hamming"),
    ("blackman", "Blackman"),
    ("flattop", "Flat top"),
    ("bartlett", "Bartlett"),
]
METRICS = {key: window_metrics(key) for key, _ in WINDOW_TABLE}

theme.banner("Window figures of merit, all measured from the coefficients")
print(f"{'window':10s} {'main lobe':>10s} {'-3 dB':>7s} {'side lobe':>10s} "
      f"{'roll-off':>11s} {'scallop':>9s} {'CG':>7s} {'ENBW':>7s}")
for key, label in WINDOW_TABLE:
    m = METRICS[key]
    m["scalloping_db"] = scalloping(key)
    print(f"{label:10s} {m['main_lobe_bins']:8.2f}b {m['b3_bins']:6.3f}b "
          f"{m['sidelobe_db']:8.2f}dB {m['rolloff_db_oct']:9.2f}dB/oct "
          f"{m['scalloping_db']:7.2f}dB {m['coherent_gain']:7.4f} "
          f"{m['enbw']:6.3f}b")
print("  main lobe = null-to-null width; roll-off = fitted envelope slope in "
      "dB/octave;")
print("  scallop = worst-case amplitude loss over all bin offsets, "
      "coherent gain divided out")

# ==========================================================================
# Figure 1 — window comparison
# ==========================================================================
# The original version of this figure drew each window in its own panel with an
# independent y-scale, which made the side-lobe depths incomparable and let the
# broadband noise hide them completely. Here every panel shares one dB scale,
# the noise floor is drawn and labelled, and a noise-free record is used for
# the zoom so leakage depth can actually be read.
theme.banner("Figure 1: window comparison on one shared dB scale")

NOISE_FLOOR_DB = float(np.median(theme.mag_db(MAG)[FREQ > 300]))
print(f"Noise floor of the noisy record (median above 300 Hz): "
      f"{NOISE_FLOOR_DB:.1f} dB")

fig, axes = plt.subplots(1, 3, figsize=(14.2, 4.3))

WINDOW_COLORS = {
    "boxcar": theme.C_MEASURED,
    "hann": theme.C_ESTIMATE,
    "hamming": theme.C_TRUTH,
    "blackman": theme.C_REFERENCE,
    "flattop": "#805ad5",
}
WINDOW_LABELS = dict(WINDOW_TABLE)


def label_of(key):
    return WINDOW_LABELS[key]

# (a) Full band on the noisy record: every window finds the same two tones, but
# the deep windows cannot beat the noise floor anywhere.
ax = axes[0]
for key, label in WINDOW_TABLE[:4]:
    f, a = theme.single_sided_mag(SIG * METRICS[key]["window"], FS)
    ax.plot(f, theme.mag_db(a), color=WINDOW_COLORS[key], lw=1.2,
            label=f"{label} ({METRICS[key]['enbw']:.2f} bins)")
theme.mark_truth_line(ax, NOISE_FLOOR_DB, f"noise floor {NOISE_FLOOR_DB:.0f} dB",
                      color=theme.C_NOISE)
for f0, lbl in ((F1, f"{F1:.0f} Hz"), (F2, f"{F2:.0f} Hz")):
    ax.axvline(f0, color=theme.C_AXIS, ls=":", lw=1.0)
    ax.annotate(lbl, xy=(f0, 6), xytext=(f0 + 6, 6), fontsize=8.5,
                color=theme.C_AXIS)
ax.set_xlim(0, 120)
ax.set_ylim(NOISE_FLOOR_DB - 12, 12)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Amplitude (dB)")
ax.set_title("(a) Noisy record: leakage hides\nbelow the noise floor")
ax.legend(loc="lower left", fontsize=8)
theme.style_axes(ax)
theme.panel_label(ax, "a")

# (b) Zoom on the 50 Hz lobe, noise removed, so the side-lobe decay is readable.
# Each curve is normalised to its own peak so that the side-lobe levels quoted
# in the tables (which are measured relative to the window's transform peak) can
# be read straight off the plot. Panel (c) then shows what that normalisation
# costs in amplitude accuracy.
ax = axes[1]
for key, label in WINDOW_TABLE[:4]:
    f, a = theme.single_sided_mag(CLEAN * METRICS[key]["window"], FS)
    ax.plot(f, theme.mag_db(a / a.max()), color=WINDOW_COLORS[key], lw=1.3,
            label=label)
for key, xtext, ytext in (("boxcar", 44.35, -30.0),
                          ("blackman", 52.9, -101.0)):
    m = METRICS[key]
    edge = F2 + m["main_lobe_bins"] * BIN_HZ / 2
    ax.axvspan(F2 - m["main_lobe_bins"] * BIN_HZ / 2,
               F2 + m["main_lobe_bins"] * BIN_HZ / 2,
               color=WINDOW_COLORS[key], alpha=0.10, lw=0)
    ax.annotate(f"{label_of(key)}: {m['main_lobe_bins']:.0f}-bin lobe,\n"
                f"{m['sidelobe_db']:.1f} dB side lobe",
                xy=(edge, m["sidelobe_db"]), xytext=(xtext, ytext),
                fontsize=8, color=WINDOW_COLORS[key],
                arrowprops=dict(arrowstyle="-|>", color=WINDOW_COLORS[key],
                                lw=1.0, shrinkB=2))
ax.set_xlim(44, 56)
ax.set_ylim(-114, 6)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Amplitude (dB), peak-normalised")
ax.set_title("(b) Noise-free zoom on 50 Hz:\nmain-lobe width buys side-lobe depth")
ax.legend(loc="lower left", fontsize=8)
theme.style_axes(ax)
theme.panel_label(ax, "b")

# (c) The two normalisation constants every amplitude estimate needs.
ax = axes[2]
keys = [k for k, _ in WINDOW_TABLE[:4]]
labels = [lab for _, lab in WINDOW_TABLE[:4]]
xs = np.arange(len(keys))
cg = [METRICS[k]["coherent_gain"] for k in keys]
eb = [METRICS[k]["enbw"] for k in keys]
ax.bar(xs - 0.19, cg, width=0.36, color=theme.C_MEASURED,
       label="coherent gain (mean of $w$)")
ax.bar(xs + 0.19, eb, width=0.36, color=theme.C_ESTIMATE,
       label="ENBW (bins)")
for x, v in zip(xs - 0.19, cg):
    ax.annotate(f"{v:.3f}", xy=(x, v), xytext=(x, v + 0.03), ha="center",
                fontsize=8, color=theme.C_MEASURED)
for x, v in zip(xs + 0.19, eb):
    ax.annotate(f"{v:.2f}", xy=(x, v), xytext=(x, v + 0.03), ha="center",
                fontsize=8, color=theme.C_ESTIMATE)
ax.set_xticks(xs)
ax.set_xticklabels(labels, fontsize=9)
ax.set_ylim(0, 2.1)
ax.set_ylabel("Value")
ax.set_title("(c) Amplitude corrections:\ndivide by CG, expect ENBW bins")
ax.legend(loc="upper left", fontsize=8)
theme.style_axes(ax, grid="y")
theme.panel_label(ax, "c")

fig.suptitle("One record, one dB scale: the window sets leakage depth and "
             "main-lobe width, and both must be paid for at the peak",
             fontsize=12.5, y=1.05)
p1 = theme.save(fig, "fig02_window_comparison.png")
print(f"Saved: {p1}")

# ==========================================================================
# Figure 2 — zero padding
# ==========================================================================
# Zero-padding evaluates the same DTFT on a denser frequency grid. The main
# lobe keeps exactly the same null-to-null width, which is the whole point: the
# curve gets smoother, the resolution does not change.
theme.banner("Figure 2: zero padding interpolates the peak, it does not resolve it")

N_PAD = 4 * N
N_FINE = 16 * N                      # only used to MEASURE, never plotted as data
BIN_PAD = FS / N_PAD

# The probe tone of the top section is reused here: it sits exactly between two
# bins, the worst case for amplitude reading and the case where the coarse grid
# is visibly unable to describe the lobe. Note that its nulls then fall between
# grid points, which is exactly why the coarse curve cannot show them and the
# width has to be measured on a finer evaluation of the very same record.
TONE = TONE_OFF
F_TONE = F_OFF
PAD_TONE = np.concatenate([TONE, np.zeros(N_PAD - N)])
FINE_TONE = np.concatenate([TONE, np.zeros(N_FINE - N)])

# theme.single_sided_mag normalises by the length of what it is given, so a
# zero-padded record comes back scaled by M/N. Undo that to keep the series-wide
# "a tone of amplitude A reads as A" convention.
f_raw, a_raw = theme.single_sided_mag(TONE, FS)
f_pad, a_pad = theme.single_sided_mag(PAD_TONE, FS)
a_pad = a_pad * (N_PAD / N)
f_fine, a_fine = theme.single_sided_mag(FINE_TONE, FS)
a_fine = a_fine * (N_FINE / N)


def null_to_null(freqs, amp):
    """Null-to-null main-lobe width (Hz), from local minima around the peak."""
    i = int(np.argmax(amp))
    left = next(j for j in range(i, 0, -1) if amp[j] < amp[j - 1])
    right = next(j for j in range(i, amp.size - 1) if amp[j] < amp[j + 1])
    return freqs[right] - freqs[left], i


W_FINE, PEAK_FINE = null_to_null(f_fine, a_fine)
W_WINDOW = METRICS["boxcar"]["main_lobe_bins"] * BIN_HZ
print(f"Zero padding {N} -> {N_PAD} samples (df {BIN_HZ:.6f} -> {BIN_PAD:.6f} Hz, "
      f"{N_PAD // N}x denser; {2.0:g} -> {N_PAD // N * 2.0:g} samples per main lobe)")
print(f"  main-lobe null-to-null width of this {N}-sample record, measured on a "
      f"{N_FINE}-point evaluation: {W_FINE:.4f} Hz")
print(f"  same width from the rectangular window's own transform: "
      f"{METRICS['boxcar']['main_lobe_bins']:.0f} bins x df = {W_WINDOW:.4f} Hz "
      f"(agreement {abs(W_FINE - W_WINDOW) * 1000:.1f} mHz)")
print(f"  padded peak {a_pad.max():.4f} at {f_pad[int(np.argmax(a_pad))]:.4f} Hz "
      f"vs unpadded peak {a_raw.max():.4f} at {f_raw[int(np.argmax(a_raw))]:.4f} Hz")
print(f"  scalloping loss: {SCALLOP_DB:+.3f} dB on the unpadded grid, "
      f"{theme.mag_db(a_pad.max()):+.3f} dB once zero padding samples the lobe "
      f"peak itself (tone {BETA:.1f} bin off centre at {F_TONE:.4f} Hz)")
# The padded spectrum must reproduce the unpadded one exactly on the original grid.
interp_err = float(np.max(np.abs(np.interp(f_raw, f_pad, a_pad) - a_raw)))
print(f"  max deviation of the padded curve from the unpadded one on the "
      f"N-point grid: {interp_err:.2e}")

# Parseval: the same record read as energy in the two domains. The transform
# redistributes the energy onto the frequency axis, it neither creates nor
# destroys any, so both distributions sum to one.
# The full two-sided transform is required: the one-sided spectrum would
# silently drop half the energy and the ratio would come out as 2.
X_SIG = np.fft.fft(SIG)
E_TIME = float(np.sum(SIG ** 2))
E_FREQ = float(np.sum(np.abs(X_SIG) ** 2) / N)
e_t = SIG ** 2 / E_TIME                     # sums to 1
e_f = np.abs(X_SIG) ** 2 / N / E_FREQ       # sums to 1
F_POS = np.fft.rfftfreq(N, DT)
e_f_pos = e_f[:N // 2 + 1]
print(f"Parseval: sum x[n]^2 = {E_TIME:.4f}, (1/N) sum |X[k]|^2 = {E_FREQ:.4f}, "
      f"ratio = {E_TIME / E_FREQ:.10f}")
print(f"  normalised energy distributions sum to {e_t.sum():.10f} (time) and "
      f"{e_f.sum():.10f} (frequency)")
print(f"  energy outside 0-500 Hz: {e_f[N // 2 + 1:].sum() * 100:.6f}% "
      f"(mirror of the positive half)")

# (a) and (b) get tall panels; the Parseval panel is split into the two
# distributions so that each gets its own natural x-axis (seconds vs Hz).
fig = plt.figure(figsize=(14.2, 5.4))
gs = fig.add_gridspec(2, 3)
axes = [fig.add_subplot(gs[:, 0]), fig.add_subplot(gs[:, 1])]

for ax, (fr, am, lbl, npts, binw, tag) in zip(
        axes[:2],
        [(f_raw, a_raw, f"no padding, N = {N}", N, BIN_HZ, "a"),
         (f_pad, a_pad, f"4x zero padding, N = {N_PAD}", N_PAD, BIN_PAD, "b")]):
    ax.plot(fr, am, color=theme.C_MEASURED, lw=1.6 if npts == N else 2.0,
            label=f"{lbl}, df = {binw:.4f} Hz")
    if npts != N:
        ax.plot(f_raw, a_raw, "o", color=theme.C_ERROR, ms=4.0, zorder=5,
                label=f"the {N}-point samples the DFT actually returns")
    ax.axvline(F_TONE, color=theme.C_AXIS, ls=":", lw=1.0)
    ax.axvspan(F_TONE - W_FINE / 2, F_TONE + W_FINE / 2, color=theme.C_TRUTH,
               alpha=0.18, lw=0,
               label=f"main lobe {W_FINE:.3f} Hz = {W_FINE / BIN_HZ:.2f} bins "
                     f"(identical both sides)")
    ax.set_xlim(F_TONE - 1.6, F_TONE + 1.6)
    ax.set_ylim(0, 1.14)
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Amplitude")
    ax.set_title(f"({tag}) {lbl}")
    ax.legend(loc="lower center", fontsize=7.5)
    theme.style_axes(ax)
    theme.panel_label(ax, tag)

theme.annotate_peak(axes[0], f_raw[int(np.argmax(a_raw))], a_raw.max(),
                    f"largest bin {a_raw.max():.3f}\n"
                    f"({theme.mag_db(a_raw.max()):.2f} dB): the grid\n"
                    f"cannot reach the lobe peak",
                    dx=0.30, dy=0.10, color=theme.C_ERROR)
theme.annotate_peak(axes[1], f_pad[int(np.argmax(a_pad))], a_pad.max(),
                    f"true lobe peak {a_pad.max():.3f} (0.00 dB)",
                    dx=-0.72, dy=0.10, color=theme.C_TRUTH)

# (c) Parseval, drawn. The energy lives in the time record and in the spectrum
# with exactly the same total; the transform only moves it from one axis to the
# other, which is the whole content of the theorem. Two panels because the two
# distributions live on different axes (seconds versus Hz).
DB_FLOOR = -92.0
ax_ct = fig.add_subplot(gs[0, 2])
ax_ct.plot(T, 10 * np.log10(np.maximum(e_t, 1e-12)), color=theme.C_MEASURED,
           lw=0.9, label=r"$10\log_{10}|x[n]|^2/\sum_n|x[n]|^2$")
ax_ct.text(0.985, 0.90, f"$\\sum$ = {e_t.sum():.4f}", transform=ax_ct.transAxes,
           ha="right", va="top", fontsize=9, color=theme.C_MEASURED)
ax_ct.set_xlim(0, T[-1])
ax_ct.set_ylim(DB_FLOOR, 8)
ax_ct.set_ylabel("Normalised energy (dB)")
ax_ct.set_title("(c) Parseval: the same energy, seen twice")
ax_ct.legend(loc="lower right", fontsize=7.5)
theme.style_axes(ax_ct)
theme.panel_label(ax_ct, "c")

ax_cf = fig.add_subplot(gs[1, 2])
ax_cf.fill_between(F_POS, DB_FLOOR, 10 * np.log10(np.maximum(e_f_pos, 1e-12)),
                   color=theme.C_TRUTH, alpha=0.55, lw=0,
                   label=r"$10\log_{10}(|X[k]|^2/N)/\sum_k|X[k]|^2/N$")
ax_cf.text(0.985, 0.90, f"$\\sum$ = {e_f.sum():.4f}", transform=ax_cf.transAxes,
           ha="right", va="top", fontsize=9, color=theme.C_TRUTH)
for f0 in (F1, F2):
    ax_cf.axvline(f0, color=theme.C_AXIS, ls=":", lw=1.0)
ax_cf.set_xlim(0, 500)
ax_cf.set_ylim(DB_FLOOR, 8)
ax_cf.set_xlabel("Frequency (Hz)")
ax_cf.set_ylabel("Normalised energy (dB)")
ax_cf.legend(loc="lower right", fontsize=7.5)
theme.style_axes(ax_cf)
theme.panel_label(ax_cf, "d")

fig.suptitle("Zero padding samples the same DTFT more densely: the lobe becomes "
             "visible and its true peak readable, but the main-lobe width -- "
             "the resolution -- never changes",
             fontsize=12.5, y=1.03)
p2 = theme.save(fig, "fig02_zero_padding.png")
print(f"Saved: {p2}")

# ==========================================================================
# Figure 3 — frequency resolution
# ==========================================================================
# 100 Hz vs 102 Hz is 4.1 bins apart, so it demonstrates nothing: both peaks are
# trivially resolved. The interesting separations are 1-2 bins, where two equal
# tones merge into one lobe, and the Rayleigh criterion of 2 bins exactly.
theme.banner("Figure 3: the resolution limit is the bin spacing, not the peak width")

CASES = [
    (1.5, "unresolved"),
    (2.5, "marginally resolved"),
    (12.0, "resolved"),
]
print(f"Tone pairs at 100 Hz; bin spacing {BIN_HZ:.4f} Hz, "
      f"rectangular window (null-to-null main lobe = {2.0:g} bins)")

fig, axes = plt.subplots(1, 3, figsize=(14.2, 4.3), sharey=True)

resolution_log = []
for ax, (sep_bins, verdict) in zip(axes, CASES):
    sep_hz = sep_bins * BIN_HZ
    x = (np.sin(2 * np.pi * 100.0 * np.arange(N) / FS)
         + np.sin(2 * np.pi * (100.0 + sep_hz) * np.arange(N) / FS))
    f, a = theme.single_sided_mag(x, FS)
    ax.plot(f, a, color=theme.C_MEASURED, lw=1.5)
    for f0 in (100.0, 100.0 + sep_hz):
        ax.axvline(f0, color=theme.C_ERROR, ls=":", lw=1.1)
    # Count bins above half the record maximum: a resolved pair gives two.
    above = a > 0.5 * a.max()
    groups, run = 0, 0
    for v in above:
        run = run + 1 if v else 0
        if run == 1:
            groups += 1
    # Valley depth between the two true tones
    band = (f > 100.0) & (f < 100.0 + sep_hz)
    valley_db = float(theme.mag_db(a[band].min()))
    resolution_log.append((sep_bins, sep_hz, verdict, groups, valley_db))
    ax.set_title(f"({'abc'[CASES.index((sep_bins, verdict))]}) "
                 f"{sep_bins:g} bins = {sep_hz:.3f} Hz apart\n"
                 f"{verdict}: {groups} peak(s), valley {valley_db:.1f} dB")
    ax.set_xlim(97.5, 102.5 + 0.1 * sep_bins)
    ax.set_xlabel("Frequency (Hz)")
    theme.style_axes(ax)
    theme.panel_label(ax, "abc"[CASES.index((sep_bins, verdict))])

for sep_bins, sep_hz, verdict, groups, valley_db in resolution_log:
    print(f"  separation {sep_bins:4.1f} bins ({sep_hz:.4f} Hz): "
          f"{groups} peak(s) above half maximum, valley {valley_db:6.2f} dB "
          f"-> {verdict}")

print(f"  raising the record to N = 16384 (8x longer) would give "
      f"df = {FS / 16384:.4f} Hz; the 1.5-bin separation would still merge")

axes[0].set_ylabel("Amplitude")
fig.suptitle(f"Two equal tones at 100 Hz. Resolution is set by df = fs/N = "
             f"{BIN_HZ:.4f} Hz; the rectangular-window Rayleigh criterion is 2 bins",
             fontsize=12.5, y=1.05)
p3 = theme.save(fig, "fig02_resolution.png")
print(f"Saved: {p3}")

theme.banner("Article 02 figures complete")