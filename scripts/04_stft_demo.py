#!/usr/bin/env python3
"""Article 04 — Time-frequency analysis and the STFT.

Generates
    assets/fig04_spectrogram.png     window length vs. resolution, one shared dB scale
    assets/fig04_window_compare.png  Hann vs. boxcar: main-lobe width vs. leakage

Two things this script is careful about, because both are easy to get wrong
and both make a spectrogram lie:

1. **The image must show the grid the STFT actually produced.** The record
   here is 2.048 s long, so a 512-sample window at 75 % overlap yields only
   17 time columns. Rendering that with ``shading='gouraud'`` makes matplotlib
   bilinearly interpolate the grid into a smooth, confident-looking gradient
   that implies far more time resolution than exists. We use
   ``shading='nearest'`` — one flat cell per measured coefficient — and print
   the grid dimensions inside every panel so the claimed resolution is
   checkable rather than decorative.

2. **Every panel must share one colour scale.** Three independent colorbars
   with three independent norms make panel-to-panel colour meaningless, since
   each panel is then autoscaled to its own extremes. Both figures therefore
   share a single ``Normalize`` and one colorbar, and both use ``theme.CMAP``
   so the reader carries colour intuition forward from the rest of the series.

The magnitude is plotted in dB against a common reference: ``|Z| * 2``, so
0 dB is a unit-amplitude sinusoid falling exactly on a bin centre. Linear
magnitude compresses exactly the region that matters — the leakage floor sits
40-50 dB under the ridge and is invisible on a linear scale.

Signal: a smooth frequency hop. The instantaneous frequency is a piecewise
function of time (constant -> linear chirp ramp -> constant) and the phase is
its numerical integral, so neither amplitude nor phase is discontinuous
anywhere in the record. The naive alternative — concatenating two sinusoids —
puts a phase step at the join, and a phase step is a broadband impulse: it
smears energy across the whole analysis window and would be attributed to the
window rather than to the signal. A constant +20 Hz offset tone rides along
with the carrier so frequency resolution is measurable too: at the shortest
window the doublet merges into one blob, at longer windows a deep null opens
between the two ridges.

Run from the repository root:
    python3.10 scripts/04_stft_demo.py
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import Normalize
from scipy.signal import get_window, stft

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

# ==========================================================================
# Parameters
# ==========================================================================
FS = 1000.0                      # sampling frequency (Hz)
N = 2048                         # record length (samples)
t = np.arange(N) / FS

F_LOW, F_HIGH = 40.0, 150.0      # carrier frequency before / after the hop
T_HOP0, T_HOP1 = 1.50, 1.62      # chirp ramp window (s) — 120 ms
A_OFF, SEP_HZ = 0.35, 20.0       # offset-tone amplitude and separation (Hz)
MID_F = 0.5 * (F_LOW + F_HIGH)   # 95 Hz, the frequency the ridge crosses mid-hop
MID_T = 0.5 * (T_HOP0 + T_HOP1)   # 1.56 s, where the true ridge crosses it

WINDOW = "hann"
WINDOW_LENGTHS = (128, 256, 512)
OVERLAP_FRAC = 0.75              # 75 % overlap => hop = nperseg/4
FREQ_LIMIT = 220.0               # Hz, display range
DB_FLOOR = -60.0                 # dB, shared colour floor for both figures

T_PROBE_A, F_PROBE_A = 0.60, (F_LOW, F_LOW + SEP_HZ)        # low stationary segment
T_PROBE_B, F_PROBE_B = 1.90, (F_HIGH, F_HIGH + SEP_HZ)      # high stationary segment


def hop_frequency(tt: np.ndarray) -> np.ndarray:
    """Instantaneous carrier frequency: 40 Hz -> 150 Hz across the hop.

    The ramp is linear, i.e. a constant-sweep-rate chirp segment, the standard
    waveform in radar, sonar and chirped-ultrasound systems. A linear sweep
    keeps ``df/dt`` constant inside the hop, which is what makes the measured
    ridge error of the STFT interpretable as ``(df/dt) * T``.
    """
    f = np.full(tt.shape, F_LOW, dtype=float)
    ramp = (tt >= T_HOP0) & (tt < T_HOP1)
    u = (tt[ramp] - T_HOP0) / (T_HOP1 - T_HOP0)
    f[ramp] = F_LOW + (F_HIGH - F_LOW) * u
    f[tt >= T_HOP1] = F_HIGH
    return f


F_INST = hop_frequency(t)
SWEEP = (F_HIGH - F_LOW) / (T_HOP1 - T_HOP0)

# Phase is the running integral of the instantaneous frequency, which
# guarantees phase continuity across the hop by construction. The offset tone
# gets its own integral of (f_inst + SEP_HZ), so both tones are continuous.
PHASE_MAIN = 2.0 * np.pi * np.cumsum(F_INST) / FS
PHASE_OFF = 2.0 * np.pi * np.cumsum(F_INST + SEP_HZ) / FS
SIG = 1.0 * np.cos(PHASE_MAIN) + A_OFF * np.cos(PHASE_OFF)

theme.banner("Signal: smooth frequency hop with continuous phase")
print(f"fs = {FS:.0f} Hz, record = {N} samples = {N / FS:.3f} s")
print(f"carrier : {F_LOW:.0f} Hz for t < {T_HOP0:.2f} s, linear chirp to "
      f"{F_HIGH:.0f} Hz over [{T_HOP0:.2f}, {T_HOP1:.2f}] s "
      f"({(T_HOP1 - T_HOP0) * 1e3:.0f} ms, {SWEEP:.0f} Hz/s), then {F_HIGH:.0f} Hz")
print(f"offset  : +{SEP_HZ:.0f} Hz at amplitude {A_OFF:.2f} "
      f"({20 * np.log10(A_OFF):+.1f} dB relative to the carrier)")
print(f"phase   : 2*pi*cumsum(f)/fs, so dphi/dt is continuous at the join; "
      f"peak |dsig| per sample = {np.max(np.abs(np.diff(SIG))):.3f} vs. RMS "
      f"{np.std(np.diff(SIG)):.3f} (a phase step would show up as a single "
      f"outlier well above this RMS)")


# ==========================================================================
# STFT helpers
# ==========================================================================
def analyse(x, nperseg, window_name=WINDOW):
    """STFT at a fixed overlap fraction.

    Returns ``(f, t_centres, magnitude, noverlap)`` where ``magnitude`` is
    ``2|Z|``. SciPy's ``scaling='spectrum'`` divides by ``win.sum()``, so a
    unit-amplitude on-bin sinusoid reads ``|Z| = 0.5``; the factor of 2 puts
    0 dB at "unit amplitude", which is what makes a single shared colour scale
    honest across panels with different window lengths.
    """
    noverlap = int(round(OVERLAP_FRAC * nperseg))
    f, t_s, z = stft(x, fs=FS,
                     window=get_window(window_name, nperseg),
                     nperseg=nperseg,
                     noverlap=noverlap,
                     # boundary=None keeps the first and last frames entirely
                     # inside the record. Zero-padding them would multiply a
                     # hard 0 -> signal jump at the window's peak by the window
                     # itself, and a step is broadband: the result is a bright
                     # vertical stripe across every frequency that is an
                     # artefact of the padding, not of the signal.
                     boundary=None,
                     padded=False)
    return f, t_s, 2.0 * np.abs(z), noverlap


def doublet_null_db(f, mag, t_s, t_query, f_lo, f_hi):
    """Depth (dB) of the deepest null strictly between two nearby tones.

    This is the number that says whether two ridges are *resolvable*. If the
    inter-tone null never drops far below the ridge level, the window is too
    short to tell them apart and they are one feature, not two.
    """
    col = mag[:, int(np.argmin(np.abs(t_s - t_query)))]
    mid = (f > f_lo) & (f < f_hi)
    if not mid.any():
        return float("nan")
    return float(20.0 * np.log10(max(np.min(col[mid]), 1e-12)))


def ridge_track(f, mag, t_s, band):
    """Per-frame peak frequency within ``band`` — the STFT's own ridge trace."""
    m = (f >= band[0]) & (f <= band[1])
    return np.array([f[m][np.argmax(mag[m, k])] for k in range(t_s.size)])


def time_resolution_metrics(f, mag, t_s, hop_s, nperseg):
    """Two measured numbers that quantify the *time* axis, not just the theory.

    ``ridge_rms_hz``  RMS error of the STFT ridge against the true
                       instantaneous frequency, over the frames that overlap the
                       chirp. A window of length T averages the sweep, so the
                       error grows roughly as ``(df/dt) * T / 2``.

    ``midband_pct``    fraction of the chirp's STFT energy that lands in the
                       intermediate 60-130 Hz band. As T grows the sweep is
                       averaged away and that fraction drops.
    """
    ridge = ridge_track(f, mag, t_s, (25.0, 185.0))
    truth = np.array([F_INST[int(np.argmin(np.abs(t - x)))] for x in t_s])
    touching = (t_s + hop_s / 2.0 >= T_HOP0) & (t_s - hop_s / 2.0 <= T_HOP1)
    err = ridge[touching] - truth[touching]
    ridge_rms = float(np.sqrt(np.mean(err ** 2)))

    midband = (f > 60.0) & (f < 130.0)
    total = float(np.sum(mag[:, touching] ** 2))
    midband_pct = 100.0 * float(np.sum(mag[midband][:, touching] ** 2)) / total

    # Where does the measured ridge cross the mid-hop frequency, versus where
    # the true signal crosses it? The displacement is the temporal blur.
    above = np.where(ridge > MID_F)[0]
    cross = float("nan")
    if above.size and above[0] > 0:
        k0, k1 = above[0] - 1, above[0]
        frac = (MID_F - ridge[k0]) / (ridge[k1] - ridge[k0])
        cross = float(t_s[k0] + frac * (t_s[k1] - t_s[k0]))
    return ridge_rms, midband_pct, cross, int(touching.sum())


def window_metrics(nperseg, window_name):
    """Measured main-lobe and side-lobe behaviour of a window.

    Measured the way the series does it everywhere else: drive a cosine placed
    exactly halfway between two DFT bins — the worst case for leakage — then
    normalise by the coherent gain and read the highest side lobe outside the
    null-to-null main lobe. ``enbw_bins`` is the equivalent noise bandwidth in
    DFT bins, i.e. the width of the brick-wall filter passing the same white
    noise power as this window.
    """
    bin_hz = FS / nperseg
    k = 60
    f_tone = (k + 0.5) * bin_hz
    n = np.arange(nperseg)
    x = np.cos(2.0 * np.pi * f_tone * n / FS)
    w = get_window(window_name, nperseg)
    spec = (2.0 / nperseg) * np.abs(np.fft.rfft(x * w)) / np.mean(w)
    db = 20.0 * np.log10(np.maximum(spec, 1e-12))
    fw = np.fft.rfftfreq(nperseg, 1.0 / FS)

    null_half = {"boxcar": 1.0, "hann": 2.0, "hamming": 2.0,
                 "blackman": 3.0}[window_name]     # bins either side of the peak
    dist_bins = np.abs(fw - f_tone) / bin_hz
    outside = (dist_bins > null_half) & (dist_bins < 30.0)
    peak = db[int(np.argmin(np.abs(fw - f_tone)))]
    return {
        "enbw_bins": float(nperseg * np.sum(w ** 2) / np.sum(w) ** 2),
        "sidelobe_db": float(db[outside].max()),
        "scalloping_db": float(abs(peak)),
    }


theme.banner("Window metrics, measured rather than quoted from a table")
for _w in ("boxcar", WINDOW, "hamming", "blackman"):
    _m = window_metrics(2048, _w)
    print(f"  {_w:9s} ENBW = {_m['enbw_bins']:.2f} bins   "
          f"scalloping loss = {_m['scalloping_db']:.2f} dB   "
          f"peak side lobe = {_m['sidelobe_db']:6.2f} dB")

# ==========================================================================
# Figure 1 — window length sets the resolution on BOTH axes
# ==========================================================================
theme.banner("Figure 1: window length vs. time-frequency resolution "
             "(one shared dB scale)")

NORM = Normalize(vmin=DB_FLOOR, vmax=0.0)
fig, axes = plt.subplots(3, 1, figsize=(11.4, 10.6), sharex=True)
results = {}
im = None

for panel, (ax, nperseg) in enumerate(zip(axes, WINDOW_LENGTHS)):
    f, t_s, mag, nov = analyse(SIG, nperseg)
    keep = f <= FREQ_LIMIT
    hop_s = (nperseg - nov) / FS

    im = ax.pcolormesh(t_s, f[keep],
                       theme.mag_db(mag[keep, :], floor_db=DB_FLOOR),
                       cmap=theme.CMAP, norm=NORM, shading="nearest")
    ax.set_ylim(0, FREQ_LIMIT)
    ax.set_ylabel("Frequency (Hz)")
    theme.style_axes(ax, grid="none")

    # Ground truth drawn on top, so the reader can see where the ridge is
    # actually placed rather than assuming the STFT is self-validating. It is
    # clipped to the span the STFT actually covers, so it never implies
    # analysis outside the frames that exist.
    covered = (t >= t_s[0] - hop_s / 2.0) & (t <= t_s[-1] + hop_s / 2.0)
    ax.plot(t[covered], F_INST[covered], color=theme.C_TRUTH, lw=1.1,
            ls="--", alpha=0.95, label="true instantaneous frequency")

    nA = doublet_null_db(f, mag, t_s, T_PROBE_A, *F_PROBE_A)
    nB = doublet_null_db(f, mag, t_s, T_PROBE_B, *F_PROBE_B)
    rms_hz, mid_pct, cross_s, n_touch = time_resolution_metrics(
        f, mag, t_s, hop_s, nperseg)

    results[nperseg] = {
        "grid": mag.shape, "df_hz": FS / nperseg,
        "hop_ms": hop_s * 1e3, "win_ms": nperseg / FS * 1e3,
        "null_a": nA, "null_b": nB, "rms_hz": rms_hz,
        "mid_pct": mid_pct, "cross_s": cross_s,
        "twin_df": (nperseg / FS) * (FS / nperseg),
    }

    # The grid dimensions ARE the resolution claim. Print them.
    ax.text(0.988, 0.965,
            f"nperseg = {nperseg}"
            f"\ngrid {mag.shape[0]} freq x {mag.shape[1]} time cells"
            f"\n$\\Delta f$ = {FS / nperseg:.2f} Hz    "
            f"hop = {hop_s * 1e3:.0f} ms    window = {nperseg / FS * 1e3:.0f} ms"
            f"\n$\\Delta t\\,\\Delta f$ = "
            f"{(nperseg / FS) * (FS / nperseg):.2f}",
            transform=ax.transAxes, fontsize=8.8, color=theme.C_REFERENCE,
            ha="right", va="top", linespacing=1.45,
            bbox=dict(boxstyle="round,pad=0.4", fc="white", ec=theme.C_GRID,
                      alpha=0.93))

    ax.text(0.012, 0.44,
            f"inter-tone null: {nA:.0f} dB at {F_LOW:.0f} Hz, {nB:.0f} dB at "
            f"{F_HIGH:.0f} Hz\nridge RMS error over the hop: {rms_hz:.1f} Hz"
            f"\nhop energy landing in 60-130 Hz: {mid_pct:.0f}%",
            transform=ax.transAxes, fontsize=8.8, color=theme.C_REFERENCE,
            ha="left", va="top", linespacing=1.4,
            bbox=dict(boxstyle="round,pad=0.4", fc="white", ec=theme.C_GRID,
                      alpha=0.93))

    # White, not theme.panel_label's near-black: these panels are dark.
    ax.text(0.012, 0.975, "abc"[panel], transform=ax.transAxes,
            fontsize=11, fontweight="bold", color="white",
            va="top", ha="left")

axes[0].legend(loc="upper left", fontsize=8.5, bbox_to_anchor=(0.015, 0.90))
axes[-1].set_xlabel("Time (s)")

# ONE shared colorbar for the whole figure, driven by the shared Normalize.
cb = fig.colorbar(im, ax=axes, orientation="horizontal",
                  fraction=0.032, pad=0.018, aspect=60)
cb.set_label("STFT magnitude (dB, re. unit-amplitude on-bin sinusoid)")
cb.set_ticks([-60, -50, -40, -30, -20, -10, 0])

fig.suptitle("STFT of a smooth frequency hop: the segment length sets the "
             "resolution on the frequency axis and on the time axis independently",
             fontsize=12.5, y=1.015)
p1 = theme.save(fig, "fig04_spectrogram.png")
print(f"Saved: {p1}")

theme.banner("Measured resolution per panel (these are the article's numbers)")
print(f"{'nperseg':>8} {'grid f x t':>12} {'df (Hz)':>8} {'hop (ms)':>9} "
      f"{'win (ms)':>9} {'null@40':>8} {'null@150':>9} {'ridge RMS':>10} "
      f"{'60-130Hz':>9} {'Dt*Df':>7}")
for nperseg in WINDOW_LENGTHS:
    r = results[nperseg]
    grid_txt = "{} x {}".format(*r["grid"])
    print(f"{nperseg:>8} {grid_txt:>12} {r['df_hz']:>8.2f} {r['hop_ms']:>9.0f} "
          f"{r['win_ms']:>9.0f} {r['null_a']:>8.1f} {r['null_b']:>9.1f} "
          f"{r['rms_hz']:>10.2f} {r['mid_pct']:>9.1f} {r['twin_df']:>7.2f}")
print(f"true chirp sweep rate is {SWEEP:.0f} Hz/s, so a length-T window sweeps "
      f"{SWEEP * 0.128:.0f}-{SWEEP * 0.512:.0f} Hz across the transition.")
print("A deep inter-tone null means the doublet is two resolved features; a "
      "null only a few dB down means it is one merged blob.")
print(f"Delta t x Delta f is {results[128]['twin_df']:.2f} in every row: the "
      f"segment length only moves you ALONG the trade-off curve, never off it.")

# ==========================================================================
# Figure 2 — Hann vs. boxcar at the same length
# ==========================================================================
theme.banner("Figure 2: Hann vs. boxcar at nperseg = 256 "
             "(main-lobe width vs. leakage, one shared dB scale)")

NPERSEG2 = 256
CASES = [("boxcar", "Rectangular (boxcar)"), (WINDOW, "Hanning (hann)")]

fig2, axes2 = plt.subplots(1, 2, figsize=(12.6, 5.2), sharey=True)
im2 = None
win_report = {}
for panel, (ax, (wkey, wlabel)) in enumerate(zip(axes2, CASES)):
    f2, t2, mag2, nov2 = analyse(SIG, NPERSEG2, window_name=wkey)
    keep = f2 <= FREQ_LIMIT
    im2 = ax.pcolormesh(t2, f2[keep],
                        theme.mag_db(mag2[keep, :], floor_db=DB_FLOOR),
                        cmap=theme.CMAP, norm=NORM, shading="nearest")
    ax.set_ylim(0, FREQ_LIMIT)
    ax.set_xlabel("Time (s)")
    ax2_hop = (NPERSEG2 - nov2) / FS
    cov2 = (t >= t2[0] - ax2_hop / 2.0) & (t <= t2[-1] + ax2_hop / 2.0)
    ax.plot(t[cov2], F_INST[cov2], color=theme.C_TRUTH, lw=1.1, ls="--",
            alpha=0.95)
    theme.style_axes(ax, grid="none")
    ax.text(0.012, 0.975, "ab"[panel], transform=ax.transAxes,
            fontsize=11, fontweight="bold", color="white",
            va="top", ha="left")

    m = window_metrics(NPERSEG2, wkey)
    win_report[wkey] = m
    ax.set_title(f"{wlabel}\nENBW {m['enbw_bins']:.2f} bins   |   peak side "
                 f"lobe {m['sidelobe_db']:.0f} dB   |   scalloping "
                 f"{m['scalloping_db']:.1f} dB")
    ax.text(0.012, 0.905,
            f"grid {mag2.shape[0]} x {mag2.shape[1]} cells, one cell = "
            f"{FS / NPERSEG2:.2f} Hz x {(NPERSEG2 - nov2) / FS * 1e3:.0f} ms",
            transform=ax.transAxes, fontsize=8.8, color=theme.C_REFERENCE,
            ha="left", va="top",
            bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=theme.C_GRID,
                      alpha=0.93))

axes2[0].set_ylabel("Frequency (Hz)")
cb2 = fig2.colorbar(im2, ax=axes2, fraction=0.033, pad=0.018, aspect=26)
cb2.set_label("STFT magnitude (dB, re. unit-amplitude on-bin sinusoid)")
cb2.set_ticks([-60, -50, -40, -30, -20, -10, 0])

fig2.suptitle(f"Same record, same segment length ({NPERSEG2} samples = "
              f"{NPERSEG2 / FS * 1e3:.0f} ms), same dB scale, different window",
              fontsize=12.5, y=1.03)
p2 = theme.save(fig2, "fig04_window_compare.png")
print(f"Saved: {p2}")

theme.banner(f"Window comparison, measured at nperseg = {NPERSEG2}")
for wkey, wlabel in CASES:
    m = win_report[wkey]
    print(f"  {wlabel:24s} ENBW {m['enbw_bins']:.2f} bins "
          f"({m['enbw_bins'] * FS / NPERSEG2:5.2f} Hz)   "
          f"scalloping {m['scalloping_db']:4.2f} dB   "
          f"peak side lobe {m['sidelobe_db']:6.1f} dB")
_bm = window_metrics(2048, "blackman")
print(f"  blackman (scipy.signal.blackman, the 3-term form) peak side lobe = "
      f"{_bm['sidelobe_db']:.1f} dB — this is the value Article 02 tabulates; "
      f"the -74 dB figure belongs to the 4-term Blackman-Harris window or to a "
      f"filter-design stopband, not to this window.")

theme.banner("Article 04 figures complete")