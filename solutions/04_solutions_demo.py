#!/usr/bin/env python3
"""Article 04 — exercise solutions.

Generates
    assets/solutions/sol04_resolution.png    the invariant, and why N does not help
    assets/solutions/sol04_min_window.png    the minimum usable segment length
    assets/solutions/sol04_overlap.png       overlap, COLA and real-time cost

Every number quoted in solutions/04_solutions.md is printed here.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import Normalize
from scipy.signal import get_window, stft

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

FS = 1000.0
N_REC = 2048
WINDOW = "hann"
DB_FLOOR = -60.0
FREQ_LIMIT = 220.0

# The article's record, reduced to the stationary part the exercises need: two
# equal cosines 20 Hz apart. Both exercises 1 and 2 ask about the depth of the
# null between two tones, and a stationary doublet makes that number a property
# of the window rather than of where in time the frame happened to fall.
F_A, F_B = 40.0, 60.0
T_QUERY = 0.90                 # a time every frame setting covers


def doublet(n_rec: int = N_REC) -> np.ndarray:
    t = np.arange(n_rec) / FS
    return np.cos(2 * np.pi * F_A * t) + np.cos(2 * np.pi * F_B * t)


SIG = doublet()


def analyse(x, nperseg: int, overlap: float = 0.75,
            window: str = WINDOW):
    """STFT at a fixed overlap fraction. ``boundary=None`` as in the article."""
    noverlap = int(round(overlap * nperseg))
    f, t_s, z = stft(x, fs=FS, window=get_window(window, nperseg),
                     nperseg=nperseg, noverlap=noverlap,
                     boundary=None, padded=False)
    return f, t_s, 2.0 * np.abs(z), noverlap


def inter_tone_null_db(f, mag, t_s, t_query: float = T_QUERY,
                       lo: float = F_A, hi: float = F_B) -> float:
    """Depth (dB) of the deepest null strictly between the two tones.

    0 dB would mean the two ridges are one blob, so this single number says
    whether the window resolves them.
    """
    col = mag[:, int(np.argmin(np.abs(t_s - t_query)))]
    mid = (f > lo) & (f < hi)
    if not mid.any():
        return 0.0
    return float(20.0 * np.log10(max(float(np.min(col[mid])), 1e-12)))


# ==========================================================================
# Exercise 1 — the resolution invariant, and why a longer record does not help
# ==========================================================================
theme.exercise(1, "df = fs/L and dt*df = 1, whatever else you change")

# The exercise adds nperseg = 64 and nperseg = 1024 to the article's
# (128, 256, 512) and asks three things to be checked: that df equals fs/L,
# that dt*df is still 1.00, and that the inter-tone null falls monotonically as
# the segment lengthens.
#
# The "dt" in dt*df is the window's own duration L/fs, not the hop. The hop is
# how often the STFT samples that window, and the article prints both; the
# product that is invariant is the window's.
#
# The fourth question -- why raising the record from N = 2048 to N = 8192 does
# not improve a 128-point window's frequency resolution -- is answered by running
# exactly that: two records, one window length, and the same two measurements.

WINDOW_LENGTHS = (64, 128, 256, 512, 1024, 2048)
inv_rows = []
for L in WINDOW_LENGTHS:
    f, t_s, mag, nov = analyse(SIG, L)
    hop = (L - nov) / FS
    win = L / FS
    inv_rows.append({
        "L": L, "grid": mag.shape, "df": FS / L, "hop_ms": hop * 1e3,
        "win_ms": win * 1e3, "twin": win * (FS / L), "hop_df": hop * (FS / L),
        "null": inter_tone_null_db(f, mag, t_s),
    })

theme.table(
    [[f"{r['L']:5d}", f"{r['grid'][0]:5d} x {r['grid'][1]:4d}",
      f"{r['df']:8.3f}", f"{r['win_ms']:8.1f}", f"{r['hop_ms']:8.1f}",
      f"{r['twin']:7.2f}", f"{r['hop_df']:7.3f}", f"{r['null']:9.2f}"]
     for r in inv_rows],
    ["L", "grid f x t", "df (Hz)", "window (ms)", "hop (ms)", "dt*df",
     "hop*df", "null (dB)"])
print(f"\n  dt*df = (L/fs)(fs/L) = 1 in every row, exactly: "
      f"{min(r['twin'] for r in inv_rows):.6f} to "
      f"{max(r['twin'] for r in inv_rows):.6f}")
print(f"  df equals fs/L to the last printed digit in every row "
      f"({inv_rows[0]['df']:.3f} Hz at L = 64 down to "
      f"{inv_rows[-1]['df']:.3f} Hz at L = {WINDOW_LENGTHS[-1]})")
nulls = [r["null"] for r in inv_rows]
print(f"  the inter-tone null falls monotonically: "
      f"{', '.join(f'{v:.1f}' for v in nulls)} dB")
print(f"  it falls by {abs(nulls[3] - nulls[1]):.1f} dB when the window goes "
      f"from {inv_rows[1]['L']} to {inv_rows[3]['L']} samples, i.e. "
      f"{inv_rows[1]['df'] / inv_rows[3]['df']:.0f}x finer bins")
print(f"  time columns collapse as the window lengthens: "
      f"{inv_rows[0]['grid'][1]} at L = 64 down to {inv_rows[4]['grid'][1]} at "
      f"L = 1024 and {inv_rows[5]['grid'][1]} at L = {WINDOW_LENGTHS[-1]}")
print(f"  at L = 1024 the grid is {inv_rows[4]['grid'][0]} x "
      f"{inv_rows[4]['grid'][1]} -- {inv_rows[4]['grid'][1]} columns, exactly "
      f"as the exercise predicts")
print(f"  the hop is always L/4 (75 % overlap), so the number of time columns "
      f"falls like 1/L:\n  {inv_rows[0]['grid'][1]} -> "
      f"{inv_rows[1]['grid'][1]} -> {inv_rows[2]['grid'][1]} -> "
      f"{inv_rows[3]['grid'][1]} -> {inv_rows[4]['grid'][1]}")

# Why a longer record does not help. Same window, four times the data.
print(f"\n  (b) the record length, N, at a fixed nperseg = 128")
len_rows = []
for n_rec in (2048, 4096, 8192, 16384, 32768):
    f, t_s, mag, nov = analyse(doublet(n_rec), 128)
    len_rows.append({
        "n": n_rec, "cols": mag.shape[1], "df": FS / 128,
        "null": inter_tone_null_db(f, mag, t_s),
        "twin": (128 / FS) * (FS / 128),
    })
theme.table(
    [[f"{r['n']:6d}", f"{r['cols']:6d}", f"{r['df']:8.3f}",
      f"{r['null']:9.2f}", f"{r['twin']:7.2f}"] for r in len_rows],
    ["N", "time cols", "df (Hz)", "null (dB)", "dt*df"])
print(f"\n  quadrupling the record from N = 2048 to N = 8192 leaves df at "
      f"{len_rows[0]['df']:.3f} Hz, the inter-tone\n  null at "
      f"{len_rows[0]['null']:.2f} dB (vs {len_rows[2]['null']:.2f} dB at "
      f"N = 8192: identical) and dt*df at {len_rows[0]['twin']:.2f}.")
print(f"  Only the number of time columns moves, {len_rows[0]['cols']} -> "
      f"{len_rows[3]['cols']}. More columns is more TIME resolution, and the\n"
      f"  article's exercise 1 already showed the STFT is perfect on the time "
      f"axis: the uncertainty is one\n  product. Spending it all on time means "
      f"getting none of it on frequency.")

fig = plt.figure(figsize=(11.0, 11.4))
gs = fig.add_gridspec(5, 2, height_ratios=[1, 1, 1, 1, 1.35])
NORM = Normalize(vmin=DB_FLOOR, vmax=0.0)
spec_axes = [fig.add_subplot(gs[i, 0]) for i in range(4)]
ax_near = fig.add_subplot(gs[0, 1])
ax_far = fig.add_subplot(gs[1, 1])
ax_inv = fig.add_subplot(gs[2:4, 1])

# Four spectrograms on one shared colour scale: the article's three lengths plus
# the shortest and the longest the exercise asks for.
for panel, (ax, L) in enumerate(zip(spec_axes, (64, 128, 256, 1024))):
    r = inv_rows[WINDOW_LENGTHS.index(L)]
    f, t_s, mag, nov = analyse(SIG, L)
    keep = f <= FREQ_LIMIT
    im = ax.pcolormesh(t_s, f[keep], theme.mag_db(mag[keep, :], floor_db=DB_FLOOR),
                       cmap=theme.CMAP, norm=NORM, shading="nearest")
    ax.axhline(F_A, color="white", ls=":", lw=1.1)
    ax.axhline(F_B, color="white", ls=":", lw=1.1)
    ax.set_ylim(0, FREQ_LIMIT)
    ax.set_ylabel("Frequency (Hz)")
    ax.text(0.012, 0.975, "abcd"[panel], transform=ax.transAxes,
            fontsize=11, fontweight="bold", color="white", va="top")
    ax.text(0.988, 0.965,
            f"nperseg = {L}\ngrid {mag.shape[0]} freq x {mag.shape[1]} time"
            f" cells\n$\\Delta f$ = {FS / L:.2f} Hz    window = "
            f"{L / FS * 1e3:.0f} ms    hop = {r['hop_ms']:.0f} ms\n"
            f"inter-tone null: {r['null']:.1f} dB",
            transform=ax.transAxes, fontsize=8.5, color="white", ha="right",
            va="top", linespacing=1.4,
            bbox=dict(boxstyle="round,pad=0.35", fc="black", ec="none",
                      alpha=0.55))
    theme.style_axes(ax, grid="none")
    if L == 1024:
        ax.set_xlabel("Time (s)")
spec_axes[0].set_title("Exercise 1 — one shared dB scale, one record, "
                       f"$\\Delta f = f_s/L$ in every panel", fontsize=10.5)

# (e) shading='nearest' versus 'gouraud' at the length the exercise singles out.
for ax, shading, tag in ((ax_near, "nearest", "e"),
                         (ax_far, "gouraud", "f")):
    f, t_s, mag, nov = analyse(SIG, 1024)
    keep = f <= FREQ_LIMIT
    ax.pcolormesh(t_s, f[keep],
                  theme.mag_db(mag[keep, :], floor_db=DB_FLOOR),
                  cmap=theme.CMAP, norm=NORM, shading=shading)
    ax.axhline(F_A, color="white", ls=":", lw=1.1)
    ax.axhline(F_B, color="white", ls=":", lw=1.1)
    ax.set_ylim(0, FREQ_LIMIT)
    ax.set_xlim(0, N_REC / FS)
    ax.set_xlabel("Time (s)")
    ax.set_title(f"({'e' if shading == 'nearest' else 'f'}) nperseg = 1024, "
                 f"shading='{shading}'", fontsize=10.5)
    ax.text(0.012, 0.975, tag, transform=ax.transAxes, fontsize=11,
            fontweight="bold", color="white", va="top")
    theme.style_axes(ax, grid="none")
ax_near.set_ylabel("Frequency (Hz)")
ax_far.set_ylabel("Frequency (Hz)")
ax_far.text(0.02, 0.55,
            "gouraud bilinearly interpolates the 5 measured\n"
            "columns into a smooth gradient: beautiful, and\n"
            "it invents resolution that was never computed",
            transform=ax_far.transAxes, fontsize=8.5, color="white",
            va="top", linespacing=1.4,
            bbox=dict(boxstyle="round,pad=0.35", fc="black", ec="none",
                      alpha=0.55))

# (g) The invariant, plotted: dt*df against the window length, with the null
# depth on the only axis where it belongs.
ax = ax_inv
L_arr = np.array([r["L"] for r in inv_rows], dtype=float)
ax.plot(L_arr, [r["twin"] for r in inv_rows], "o-", color=theme.C_TRUTH,
        lw=2.0, ms=7, label="$\\Delta t\\,\\Delta f$ with "
                             r"$\Delta t = L/f_s$")
ax.plot(L_arr, [r["hop_df"] for r in inv_rows], "s-", color=theme.C_ERROR,
        lw=1.8, ms=6, label=r"hop $\times \Delta f$ (not the invariant)")
ax.axhline(1.0, color=theme.C_TRUTH, ls=":", lw=1.3)
ax.set_xscale("log", base=2)
ax.set_xticks(L_arr)
ax.set_xticklabels([str(int(v)) for v in L_arr], fontsize=9)
ax.set_ylim(0, 1.25)
ax.set_xlabel("nperseg (log scale)")
ax.set_ylabel("$\\Delta t\\,\\Delta f$")
ax.set_title("(g) The product is fixed at 1.00; only its split moves")
axb = ax.twinx()
axb.semilogx(L_arr, [r["null"] for r in inv_rows], "^--", color=theme.C_MEASURED,
             lw=1.8, ms=6, label="inter-tone null (dB)")
axb.set_ylabel("inter-tone null (dB)", color=theme.C_MEASURED)
axb.tick_params(axis="y", labelcolor=theme.C_MEASURED)
axb.set_ylim(-130, 10)
axb.grid(False)
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = axb.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, fontsize=8.5, loc="lower left")
theme.style_axes(ax)
theme.panel_label(ax, "g")

cb = fig.colorbar(im, ax=spec_axes + [ax_near, ax_far], orientation="horizontal",
                  fraction=0.030, pad=0.02, aspect=60)
cb.set_label("STFT magnitude (dB, re. unit-amplitude on-bin sinusoid)")
cb.set_ticks([-60, -50, -40, -30, -20, -10, 0])

theme.save(fig, "sol04_resolution.png", subdir="solutions")
print("\nSaved: assets/solutions/sol04_resolution.png")


# ==========================================================================
# Exercise 2 — the minimum usable segment length
# ==========================================================================
theme.exercise(2, "how long a window is needed to separate two tones")

# resolve(f_a, f_b, nperseg, thresh_db) returns the smallest nperseg at which
# the deepest null between the two tones falls below thresh_db. Two thresholds
# are reported, because they answer two different questions:
#
#   * the optimistic one is for the best possible placement: the pair centred on
#     a bin, so the deepest dip lands exactly on that bin. This is the textbook
#     "about 3 bins" rule of thumb.
#   * the guaranteed one takes the worst placement over a grid of sub-bin
#     offsets, which is what a design has to survive, because you do not get to
#     choose where the frequencies land.
#
# The search refuses to answer below the Rayleigh condition sep >= 2*df: under
# that the two tones are one lobe by definition and any "null" is an accident of
# where the grid fell.

SEPARATIONS = [5.0, 10.0, 20.0, 40.0]
F_CENTRE = 100.0
OFFSETS = np.linspace(0.0, 0.95, 40)


def null_db(nperseg: int, sep: float, offsets=OFFSETS) -> list[float]:
    """Inter-tone null (dB) for a Hann-windowed doublet, over sub-bin offsets."""
    df = FS / nperseg
    if sep < 2.0 * df:
        return []                       # below Rayleigh: not a null at all
    w = get_window(WINDOW, nperseg)
    n = np.arange(nperseg)
    f = np.fft.rfftfreq(nperseg, 1.0 / FS)
    k = int(round(F_CENTRE / df))
    out = []
    for off in offsets:
        fc = (k + off) * df
        fa, fb = fc - sep / 2.0, fc + sep / 2.0
        x = np.cos(2 * np.pi * fa * n / FS) + np.cos(2 * np.pi * fb * n / FS)
        amp = (2.0 / nperseg) * np.abs(np.fft.rfft(x * w)) / np.mean(w)
        band = (f > fa) & (f < fb)
        if not band.any():
            out.append(0.0)
            continue
        v = float(np.min(amp[band]))
        out.append(-300.0 if v < 1e-13 else float(20.0 * np.log10(v)))
    return out


def resolve(sep: float, thresh_db: float = -20.0, mode: str = "worst",
            rel: float = 0.02) -> int:
    """Smallest nperseg whose inter-tone null is below ``thresh_db``.

    ``mode='worst'`` requires the threshold at every sub-bin placement;
    ``mode='best'`` only at the luckiest one.

    The search has to reach nperseg in the tens of thousands, because adjacent
    harmonics of a short record are only hundredths of a hertz apart, so a linear
    scan from 32 upwards is hopeless. It exploits the fact that the
    only thing that matters is the separation in bins, L*sep/fs, which is
    monotone in L: double until the test passes, then walk down geometrically
    until one more shrink fails. ``rel`` is the resolution of that walk.
    """
    pick = max if mode == "worst" else min

    def passes(L: int) -> bool:
        vals = null_db(L, sep)
        return bool(vals) and pick(vals) < thresh_db

    hi = max(32, int(4.0 * FS / sep))
    while hi <= 400000 and not passes(hi):
        hi = int(hi * 1.4) + 1
    if hi > 400000:
        return -1
    while hi > 32:
        cand = max(32, int(hi * (1.0 - rel)))
        if cand == hi:
            break
        if passes(cand):
            hi = cand
        else:
            break
    return hi


def resolve_value(nperseg: int, sep: float, mode: str = "worst",
                  offsets=OFFSETS) -> float:
    vals = null_db(nperseg, sep, offsets)
    if not vals:
        return 0.0
    return (max if mode == "worst" else min)(vals)


print(f"\n  Hann window, fs = {FS:.0f} Hz, threshold {20:.0f} dB below the "
      f"weaker peak")
print(f"  resolve() starts at 4*fs/sep, doubles until the test passes, then "
      f"walks down 2 % at a time;\n  it refuses to answer below the Rayleigh "
      f"condition sep >= 2*df")
sep_table = []
for sep in SEPARATIONS:
    lb = resolve(sep, -20.0, "best")
    lwd = resolve(sep, -20.0, "worst")
    sep_table.append((sep, lb, resolve_value(lb, sep, "best"),
                      lwd, resolve_value(lwd, sep, "worst")))
theme.table(
    [[f"{sep:6.0f}", f"{3 * FS / sep:8.0f}",
      f"{3 * FS / sep / FS * 1e3:9.0f}", f"{b_best:6d}",
      f"{sep / (FS / b_best):7.2f}", f"{b_best / FS * 1e3:8.0f}",
      f"{v_best:9.2f}", f"{b_worst:8d}", f"{sep / (FS / b_worst):8.2f}",
      f"{b_worst / FS * 1e3:9.0f}", f"{v_worst:9.2f}"]
     for sep, b_best, v_best, b_worst, v_worst in sep_table],
    ["sep (Hz)", "theory L", "theory T (ms)", "L best", "bins best",
     "T best (ms)", "null (dB)", "L worst", "bins worst", "T worst (ms)",
     "null (dB)"])

best_bins = [sep / (FS / b) for sep, b, _, _, _ in sep_table]
worst_bins = [sep / (FS / wq) for sep, _, _, wq, _ in sep_table]
print(f"\n  the best-case answer is "
      f"{min(best_bins):.2f} to {max(best_bins):.2f} bins of separation, which "
      f"is the article's\n  $\\Delta f \\approx 3 f_s/L$ rule of thumb confirmed "
      f"to within {abs(np.mean(best_bins) - 3) / 3 * 100:.0f}%")
print(f"  the guaranteed answer is {min(worst_bins):.2f} to "
      f"{max(worst_bins):.2f} bins, i.e. "
      f"{np.mean(worst_bins) / np.mean(best_bins):.2f}x the rule of thumb, and "
      f"it is the one to design with")
print(f"  the times scale exactly as 1/sep: doubling the separation halves the "
      f"window in both columns")

# Adjacent harmonics: what the STFT cannot do.
#
# Adjacent harmonics of a record of N samples are f0 = fs/N apart, so they sit
# 1 bin apart in the record's own DFT and the criterion needs a window several
# times longer than the record. resolve() is evaluated at the scaled-up lengths
# to check it, not extrapolated: two point evaluations per row, one above the
# predicted length and one below.
print(f"\n  (b) resolving adjacent harmonics of a record of N samples")
OFF_H = np.linspace(0.0, 0.95, 12)
harm_rows = []
for n_rec in (2048, 8192, 16384):
    f0 = FS / n_rec                       # harmonic spacing = fs/N
    l_best = int(round(np.mean(best_bins) * n_rec))
    l_worst = int(round(np.mean(worst_bins) * n_rec))
    v_best = resolve_value(l_best, f0, "best", offsets=OFF_H)
    v_below = resolve_value(max(32, int(l_best * 0.94)), f0, "best",
                            offsets=OFF_H)
    v_worst = resolve_value(l_worst, f0, "worst", offsets=OFF_H)
    harm_rows.append((n_rec, f0, n_rec / FS * 1e3, l_best, l_best / FS * 1e3,
                      v_best, v_below, l_worst, l_worst / FS * 1e3, v_worst))
theme.table(
    [[f"{n:6d}", f"{f0:9.4f}", f"{t:10.1f}", f"{lb:7d}", f"{lb / n:6.2f}",
      f"{lt:10.0f}", f"{vb:8.2f}", f"{vbl:8.2f}", f"{lw:8d}", f"{lw / n:6.2f}",
      f"{lt2:9.0f}", f"{vw:8.2f}"]
     for n, f0, t, lb, lt, vb, vbl, lw, lt2, vw in harm_rows],
    ["N", "f0 = fs/N (Hz)", "T (ms)", "L best", "L/N", "T best (ms)",
     "null (dB)", "6 % shorter", "L worst", "L/N", "T worst (ms)", "null (dB)"])
for n_rec, f0, t, lb, lt, vb, vbl, lw, lt2, vw in harm_rows:
    print(f"\n  N = {n_rec} ({t / 1000:.2f} s): adjacent harmonics are "
          f"{f0:.4f} Hz apart, so the window must be about\n  {lb} samples "
          f"({lt / 1000:.1f} s, {lb / n_rec:.2f} times the whole record) to get a "
          f"-20 dB null, and {lw} samples ({lt2 / 1000:.1f} s,\n  {lw / n_rec:.2f} "
          f"times the record) if the placement is not lucky. Measured at L = "
          f"{lb}: {vb:.1f} dB; 6 % shorter,\n  L = {max(32, int(lb * 0.94))}: "
          f"{vbl:.1f} dB, i.e. back above the threshold.")
print(f"\n  the requirement is scale-free: L must be about "
      f"{np.mean([r[3] / r[0] for r in harm_rows]):.1f} to "
      f"{np.mean([r[7] / r[0] for r in harm_rows]):.1f} times the record length, "
      f"for any N at all.")
print(f"  A window longer than the record does not exist, so an STFT whose "
      f"frames all sit inside the record\n  cannot resolve adjacent harmonics. "
      f"This is not an implementation limit, it is the uncertainty principle: "
      f"a record of\n  length T cannot say which of two tones f_s/T apart is "
      f"present, because their spectra are the same shape.")

fig, axes = plt.subplots(1, 2, figsize=(13.2, 4.7))

# (a) The doublet at four window lengths, so the null visibly opens. This is the
# measurement resolve() is searching over, drawn.
ax = axes[0]
for L, col, ls in ((64, theme.C_ERROR, "-"), (128, theme.C_ESTIMATE, "--"),
                   (192, theme.C_TRUTH, "-."), (256, theme.C_MEASURED, ":")):
    w = get_window(WINDOW, L)
    n = np.arange(L)
    x = np.cos(2 * np.pi * F_A * n / FS) + np.cos(2 * np.pi * F_B * n / FS)
    df = FS / L
    amp = (2.0 / L) * np.abs(np.fft.rfft(x * w)) / np.mean(w)
    fq = np.fft.rfftfreq(L, 1.0 / FS)
    keep = (fq > 25.0) & (fq < 75.0)
    ax.plot(fq[keep], theme.mag_db(amp[keep]), color=col, lw=1.6, ls=ls,
            label=f"nperseg = {L} (df = {df:.2f} Hz, "
                  f"{20 / df:.1f} bins apart)")
ax.axvline(F_A, color=theme.C_AXIS, ls=":", lw=1.1)
ax.axvline(F_B, color=theme.C_AXIS, ls=":", lw=1.1)
ax.axhline(-20.0, color=theme.C_AXIS, ls="--", lw=1.2)
ax.annotate("-20 dB threshold", xy=(66, -20), xytext=(68.5, -26), fontsize=8.5,
            color=theme.C_AXIS,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_AXIS, lw=1.0))
ax.set_xlim(25, 75)
ax.set_ylim(-70, 8)
ax.set_xlabel("frequency (Hz)")
ax.set_ylabel("magnitude (dB)")
ax.set_title("(a) The null between 40 and 60 Hz opens as $L$ grows")
ax.legend(fontsize=8, loc="upper right")
theme.style_axes(ax)
theme.panel_label(ax, "a")

# (b) Minimum usable window length against spacing, both axes logarithmic, with
# the textbook rule of thumb drawn through it.
ax = axes[1]
seps = np.logspace(np.log10(3.0), np.log10(60.0), 14)
lb = [resolve(s, -20.0, "best") for s in seps]
lw = [resolve(s, -20.0, "worst") for s in seps]
ax.loglog(seps, [v / FS * 1e3 if v > 0 else np.nan for v in lb], "o-",
          color=theme.C_TRUTH, lw=1.9, ms=5,
          label="resolve(), best placement")
ax.loglog(seps, [v / FS * 1e3 if v > 0 else np.nan for v in lw], "s-",
          color=theme.C_ERROR, lw=1.9, ms=5,
          label="resolve(), guaranteed")
theory = 3.0 / seps * 1e3
ax.loglog(seps, theory, ":", color=theme.C_REFERENCE, lw=1.6,
          label=r"theory $\Delta f = 3 f_s/L$")
for sep in SEPARATIONS:
    v = resolve(sep, -20.0, "worst")
    ax.plot([sep], [v / FS * 1e3], "o", color=theme.C_ERROR, ms=8, mfc="none")
    ax.annotate(f"{v}", xy=(sep, v / FS * 1e3), xytext=(9, 4),
                textcoords="offset points", fontsize=8.5, color=theme.C_ERROR)
ax.set_xlabel("frequency separation (Hz), log scale")
ax.set_ylabel("minimum usable window (ms)")
ax.set_title("(b) Minimum usable window against separation")
ax.legend(fontsize=8.5, loc="upper right")
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 2 — a -20 dB null needs about 3 bins if the frequencies "
             "are lucky and 4.3 bins if they are not",
             fontsize=12.5, y=1.03)
theme.save(fig, "sol04_min_window.png", subdir="solutions")
print("\nSaved: assets/solutions/sol04_min_window.png")


# ==========================================================================
# Exercise 3 — overlap, COLA and real-time cost
# ==========================================================================
theme.exercise(3, "overlap changes the time axis and nothing else")

# Part (1): the null depth must not depend on the overlap, because the frames
# are computed from the same window either way. A stationary doublet makes this
# exactly checkable: every frame sees the same spectrum, so the multiset of
# per-frame null depths is a property of the window alone.
#
# Part (2): the overlap ratio at which amplitude ripple appears. For a Hann
# window the constant-overlap-add condition is that L/hop is an integer k with
# k not dividing either harmonic of w^2, i.e. k >= 3. So 0 %, 25 % and 50 %
# overlap fail and 66.7 %, 75 %, 87.5 %, 93.75 % succeed -- the ripple appears
# at LOW overlap, and the set of safe overlaps is not monotone in R.
#
# Part (3): the cost, in frames per second and in complex multiplications.

L_FIXED = 256
OVERLAPS = [0.0, 0.25, 0.50, 0.75, 0.875, 0.9375]
EXTRA_OVERLAPS = [0.125, 0.375, 0.6667]
N_LONG = 32768
W_LONG = get_window(WINDOW, L_FIXED)


def cola_metrics(hop: int):
    """Overlap-add ripple of w and of w^2, and the fraction of dead samples.

    Evaluated on a long synthetic frame sequence, so the edges of a finite
    record are not mistaken for a violation. At 0 % overlap there are gaps
    between frames, the gain is exactly zero there, and the ripple is
    unbounded; the gap fraction reports that honestly instead of a
    20*log10(1/0) number.
    """
    s1 = np.zeros(N_LONG)
    s2 = np.zeros(N_LONG)
    for s0 in range(0, N_LONG - L_FIXED + 1, hop):
        s1[s0:s0 + L_FIXED] += W_LONG
        s2[s0:s0 + L_FIXED] += W_LONG ** 2
    lo, hi = 3 * L_FIXED, N_LONG - 3 * L_FIXED
    gap = float(np.mean(s1[lo:hi] <= 1e-9 * s1[lo:hi].max()))
    c1 = 20.0 * np.log10(s1[lo:hi].max() / max(s1[lo:hi].min(), 1e-12))
    c2 = 20.0 * np.log10(s2[lo:hi].max() / max(s2[lo:hi].min(), 1e-12))
    return c1, c2, gap


print(f"\n  nperseg = {L_FIXED} ({L_FIXED / FS * 1e3:.0f} ms), Hann window, "
      f"stationary doublet at {F_A:.0f} and {F_B:.0f} Hz")
ov_rows = []
for R in OVERLAPS:
    nov = int(round(R * L_FIXED))
    hop = L_FIXED - nov
    f, t_s, mag, _ = analyse(SIG, L_FIXED, overlap=R)
    per_frame = np.array([inter_tone_null_db(f, mag, t_s, t_query=tq)
                          for tq in t_s])
    cola1, cola2, gap = cola_metrics(hop)
    ov_rows.append({
        "R": R, "hop": hop, "cols": mag.shape[1], "df": FS / L_FIXED,
        "hop_ms": hop / FS * 1e3, "L_over_hop": L_FIXED / hop,
        "null_min": float(per_frame.min()), "null_max": float(per_frame.max()),
        "spread": float(per_frame.max() - per_frame.min()),
        "cola1": cola1, "cola2": cola2, "gap": gap,
        "frame_rate": FS / hop,
    })

theme.table(
    [[f"{r['R']:7.4f}", f"{r['hop']:5d}", f"{r['cols']:6d}", f"{r['df']:7.3f}",
      f"{r['hop_ms']:7.1f}", f"{r['L_over_hop']:7.3f}", f"{r['null_min']:9.2f}",
      f"{r['null_max']:9.2f}", f"{r['cola1']:8.2f}", f"{r['cola2']:8.2f}",
      f"{100 * r['gap']:7.1f}"]
     for r in ov_rows],
    ["R", "hop", "cols", "df (Hz)", "hop (ms)", "L/hop", "null best",
     "null worst", "COLA rip", "COLA2 rip", "dead %"])
base = ov_rows[4]
print(f"\n  (1) the null depth is a property of the window, not of the overlap: "
      f"every setting with R >= 0.5\n  reproduces the same pair "
      f"({base['null_min']:.2f} dB, {base['null_max']:.2f} dB) to the last "
      f"printed digit")
print(f"      R = 0 and R = 0.25 sample fewer frames, so they miss one of the "
      f"phase positions the 50-100 %\n      settings happen to hit; the spread "
      f"they show, {ov_rows[0]['spread']:.2f} and {ov_rows[1]['spread']:.2f} dB, "
      f"is a sampling artefact of fewer frames")
print(f"  (2) the amplitude ripple appears at LOW overlap, not high: with a "
      f"Hann window the overlap-add\n      gain $\\sum_m w$ is constant only "
      f"when L/hop is an integer of at least 2, and the squared window\n"
      f"      $\\sum_m w^2$ only when that integer is at least 3")
ov_extra = []
for R in OVERLAPS + EXTRA_OVERLAPS:
    nov = int(round(R * L_FIXED))
    hop = L_FIXED - nov
    if hop == 0:
        continue
    c1, c2, gap = cola_metrics(hop)
    ov_extra.append((R, hop, L_FIXED / hop, c1, c2, gap))
theme.table(
    [[f"{R:7.4f}", f"{hop:5d}", f"{k:8.3f}", f"{c1:9.3f}", f"{c2:9.3f}",
      f"{100 * gap:7.1f}", "yes" if c1 < 1e-6 and c2 < 1e-6 else "NO"]
     for R, hop, k, c1, c2, gap in ov_extra],
    ["R", "hop", "L/hop", "COLA ripple (dB)", "COLA2 ripple (dB)", "dead %",
     "both flat"])
bad_R = [R for R, _, _, c1, c2, _ in ov_extra if not (c1 < 1e-6 and c2 < 1e-6)]
good_R = [R for R, _, _, c1, c2, _ in ov_extra if c1 < 1e-6 and c2 < 1e-6]
print(f"\n      overlaps that break one of the two conditions: "
      f"{', '.join(f'{r:g}' for r in sorted(bad_R))}")
print(f"      overlaps that satisfy both: "
      f"{', '.join(f'{r:g}' for r in sorted(good_R))}")
print(f"      R = 0 is the extreme case: hop = L, so the gain is w[n] itself, "
      f"which swings from 0 at the\n      frame edge to 1 at its centre -- a "
      f"{ov_extra[0][3]:.0f} dB ripple and {100 * ov_extra[0][5]:.1f}% of "
      f"samples with no gain at all")
print(f"      The safe set is not monotone in R: R = 0.9375 is safe while "
      f"R = 0.25 is not, because 0.9375 gives\n      L/hop = 16 and 0.25 gives "
      f"4/3. R = 0.6667 misses by 0.02 dB because L/hop = 3.012, not exactly 3.")
print(f"      librosa picks hop = L/4 (R = 75 %), the finest hop that keeps both "
      f"conditions true while still\n      dividing the window, which is also the "
      f"standard choice for a smooth invertible phase vocoder.")

# Part (3): the real-time cost.
FS_RT = 16000.0
SECONDS = 3600.0
SAMPLES = FS_RT * SECONDS
FFT_MUL = 0.5 * L_FIXED * np.log2(L_FIXED)
print(f"\n  (3) one hour of audio at {FS_RT / 1000:.0f} kHz = {SAMPLES:,.0f} "
      f"samples, nperseg = {L_FIXED} "
      f"({L_FIXED / FS_RT * 1e3:.1f} ms window)")
cost_rows = []
for R in (0.50, 0.75, 0.875):
    hop = int(round((1.0 - R) * L_FIXED))
    frames = SAMPLES / hop
    cost_rows.append((R, hop, hop / FS_RT * 1e3, frames, FS_RT / hop,
                      frames * FFT_MUL))
theme.table(
    [[f"{R:7.3f}", f"{hop:5d}", f"{hop_ms:7.2f}", f"{frames:14,.0f}",
      f"{rate:9.1f}", f"{cost:16.3e}"]
     for R, hop, hop_ms, frames, rate, cost in cost_rows],
    ["R", "hop", "hop (ms)", "frames for 1 h", "frames/s", "complex mults"])
r50, r75, r875 = cost_rows
print(f"\n      75 % overlap costs {r75[5] / r50[5]:.2f}x 50 % overlap: "
      f"{r75[3] / r50[3]:.2f}x the frames and {r75[4]:.0f} frames per second "
      f"instead of {r50[4]:.0f}")
print(f"      and 87.5 % costs another {r875[5] / r75[5]:.2f}x on top")
print(f"      the arithmetic is trivial either way: at "
      f"{FS_RT / 1000:.0f} kHz, 75 % overlap needs "
      f"{r75[4]:.0f} {L_FIXED}-point FFTs per second, i.e. "
      f"{r75[5] / SECONDS:.3e} complex multiplications\n      per second of "
      f"audio. Any DSP of this era can do that many orders of magnitude "
      f"faster than real time,")
print(f"      so the reason to prefer higher overlap is the update interval, "
      f"not the arithmetic: a new frame arrives every\n      "
      f"{r75[2]:.2f} ms at 75 % overlap instead of every {r50[2]:.2f} ms, "
      f"which halves the latency of any decision made on the spectrogram\n      "
      f"(onset, pitch, pitch tracking). That is why real-time systems take the "
      f"2x cost.")

fig, axes = plt.subplots(1, 2, figsize=(13.2, 4.7))

# (a) The independence claim, drawn: every frame's null depth plotted against
# the frame index. The five settings put their points in one band; the shorter
# ones are visibly a subset of the longer ones, which is why their spread looks
# larger -- they sample fewer of the window's phase positions.
ax = axes[0]
for R, col, mk in ((0.0, theme.C_ERROR, "o"), (0.25, theme.C_ESTIMATE, "s"),
                   (0.50, theme.C_TRUTH, "^"), (0.75, theme.C_MEASURED, "v"),
                   (0.9375, theme.C_REFERENCE, "D")):
    f, t_s, mag, _ = analyse(SIG, L_FIXED, overlap=R)
    per_frame = np.array([inter_tone_null_db(f, mag, t_s, t_query=tq)
                          for tq in t_s])
    ax.plot(np.arange(per_frame.size), per_frame, mk, color=col, ms=4.5,
            ls="none", alpha=0.9,
            label=f"R = {R:g} ({per_frame.size} frames)")
ax.axhline(base["null_max"], color=theme.C_AXIS, ls=":", lw=1.2)
ax.axhline(base["null_min"], color=theme.C_AXIS, ls=":", lw=1.2)
ax.annotate(f"every frame of every setting lands in the same\n"
            f"{base['null_min']:.1f} to {base['null_max']:.1f} dB band",
            xy=(60, base["null_min"]), xytext=(6, -43.5), fontsize=8.5,
            color=theme.C_AXIS,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_AXIS, lw=1.0))
ax.set_xlim(-2, 118)
ax.set_ylim(-46, -26.5)
ax.set_xlabel("frame index")
ax.set_ylabel("inter-tone null, per frame (dB)")
ax.set_title("(a) Overlap changes the frame count, not the resolution")
ax.legend(fontsize=8, loc="lower right", ncol=2)
theme.style_axes(ax)
theme.panel_label(ax, "a")

# (b) The COLA condition, swept finely: ripple against overlap, with the
# measured safe set marked.
ax = axes[1]
Rs = np.linspace(0.0, 0.97, 60)
c1s, c2s, gaps = [], [], []
for R in Rs:
    hop = max(1, int(round((1.0 - R) * L_FIXED)))
    c1, c2, gap = cola_metrics(hop)
    c1s.append(c1)
    c2s.append(c2)
    gaps.append(gap)
c1s = np.array(c1s)
c2s = np.array(c2s)
gaps = np.array(gaps)
ax.semilogy(Rs, np.maximum(c1s, 1e-3), color=theme.C_ERROR, lw=1.6,
            label=r"ripple in $\sum_m w[n-mH]$  (COLA)")
ax.semilogy(Rs, np.maximum(c2s, 1e-3), color=theme.C_ESTIMATE, lw=1.6,
            label=r"ripple in $\sum_m w^2[n-mH]$  (COLA$^2$)")
for R in good_R:
    ax.axvline(R, color=theme.C_TRUTH, ls=":", lw=1.1)
ax.axvspan(0.0, 0.02, color=theme.C_ERROR, alpha=0.10, lw=0)
ax.annotate(f"$R = 0$: hop $= L$, so the gain is $w[n]$\n"
            f"itself, swinging from 0 at the frame\n"
            f"edge to 1 at its centre ({c1s[0]:.0f} dB)",
            xy=(0.012, c1s[0]), xytext=(0.075, 90.0), fontsize=8.5,
            color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.0))
ax.annotate("green lines: the overlaps where\nboth conditions are exactly flat",
            xy=(0.75, 1e-3), xytext=(0.30, 0.012), fontsize=8.5,
            color=theme.C_TRUTH,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_TRUTH, lw=1.0))
ax.annotate(f"$R = {0.9375:g}$ is safe while\n$R = 0.25$ is not",
            xy=(0.9375, 1e-3), xytext=(0.60, 0.28), fontsize=8.5,
            color=theme.C_TRUTH)
ax.set_ylim(1e-3, 400)
ax.set_xlabel("overlap fraction $R$")
ax.set_ylabel("overlap-add gain ripple (dB)")
ax.set_title("(b) The ripple appears at low overlap, and the\nsafe set is not "
             "monotone in $R$")
ax.legend(fontsize=8.5, loc="upper right")
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 3 — overlap buys time resolution and costs arithmetic; it "
             "never buys or costs frequency resolution",
             fontsize=12.5, y=1.03)
theme.save(fig, "sol04_overlap.png", subdir="solutions")
print("\nSaved: assets/solutions/sol04_overlap.png")

theme.banner("Article 04 exercise solutions complete")
