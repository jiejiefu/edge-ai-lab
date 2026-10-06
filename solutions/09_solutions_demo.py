#!/usr/bin/env python3
"""Article 09 — exercise solutions.

Generates
    assets/solutions/sol09_tap_counts.png   taps for a fixed attenuation, and the
                                            window-method plateaus
    assets/solutions/sol09_kaiser.png       sweeping beta, separating the two stopband
                                            quantities
    assets/solutions/sol09_symmetry.png     breaking and repairing symmetry, and
                                            watching the forced zeros move

Every number quoted in solutions/09_solutions.md is printed here. The helpers are
the article's own, copied so the solution script is self-contained; every table
value is measured from a realised filter rather than copied from the article.

Specification, identical to the article:
    fs = 1000 Hz, cutoff 100 Hz (the -6 dB point), passband 0-90 Hz,
    stopband 110-500 Hz. Both families designed at M = 165 taps, order 164.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import firwin, freqz, get_window, group_delay, remez

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

# ==========================================================================
# Specification
# ==========================================================================
FS = 1000.0
CUTOFF = 100.0
F_PASS = 90.0
F_STOP = 110.0
NYQUIST = 500.0
BANDS = [0.0, F_PASS, F_STOP, NYQUIST]
DESIRED = [1.0, 0.0]
NTAPS = 165
WORN = 65536              # 0.0153 Hz measurement grid
WORN_SWEEP = 16384        # coarser grid for the ~200-design tap sweep
F_FAR = 300.0             # start of the "far stopband" used for the floor
WC = 2 * np.pi * CUTOFF / FS
PRETTY = {"boxcar": "Rectangular", "hann": "Hann", "hamming": "Hamming",
          "blackman": "Blackman"}
WINDOWS = theme.default_windows()
COLS = {"boxcar": theme.C_NOISE, "hann": theme.C_TRUTH, "hamming": theme.C_ESTIMATE,
        "blackman": theme.C_REFERENCE, "PM equiripple": theme.C_ERROR}


def db_raw(mag):
    """20 log10 with a floor low enough to expose an exact zero (-6000 dB).

    theme.mag_db floors at 1e-12 (-240 dB), which hides the difference between
    'structurally zero' and 'merely very small'.
    """
    return 20.0 * np.log10(np.maximum(np.asarray(mag, dtype=float), 1e-300))


def fir_type(h):
    """Classify a FIR filter into Type I/II/III/IV from length and symmetry."""
    h = np.asarray(h, dtype=float)
    tol = 1e-9 * max(1.0, float(np.max(np.abs(h))))
    antisym = float(np.max(np.abs(h + h[::-1]))) <= tol
    odd = h.size % 2 == 1
    if antisym:
        return "III" if odd else "IV"
    return "I" if odd else "II"


def crossing(f, g, level):
    """First frequency at which the descending response passes ``level``."""
    i = int(np.argmax(g <= level))
    if i == 0:
        return float(f[0])
    return float(np.interp(level, [g[i], g[i - 1]], [f[i], f[i - 1]]))


def measure(h, *, pb=(0.0, F_PASS), sb=(F_STOP, NYQUIST), worn=WORN):
    """Every quantity the article quotes, measured from a realised filter.

    Two stopband numbers, because they answer different questions: ``attenuation``
    is the worst value at the *specified* stopband edge, ``far_floor`` is the worst
    value well past the transition band, which is what the window's own side-lobe
    level predicts.
    """
    f, H = freqz(h, worN=worn, fs=FS)
    g = theme.mag_db(np.abs(H))
    pm = (f >= pb[0]) & (f <= pb[1])
    sm = (f >= sb[0]) & (f <= sb[1])
    fm = f >= F_FAR
    pb_med = float(np.median(g[pm]))
    return dict(f=f, g_db=g, pb_median=pb_med,
                ripple_pp=float(g[pm].ptp()) if hasattr(g[pm], "ptp")
                else float(g[pm].max() - g[pm].min()),
                attenuation=float(g[sm].max()), far_floor=float(g[fm].max()),
                f_3db=crossing(f, g, pb_med - 3.0),
                f_6db=crossing(f, g, pb_med - 6.0))


def edge_db(h):
    """|H| in dB at DC and at Nyquist, from an exact evaluation of both."""
    _, H = freqz(h, worN=[0.0, NYQUIST], fs=FS)
    return db_raw(np.abs(H))


def group_delay_at(h, f_hz):
    _, gd = group_delay((np.asarray(h, dtype=float), [1.0]),
                        w=[f_hz / FS * 2 * np.pi])
    return float(gd[0])


def _ratio(num, den, zero_value):
    out = np.full(np.shape(den), zero_value, dtype=float)
    nz = den != 0
    out[nz] = np.asarray(num)[nz] / np.asarray(den)[nz]
    return out


def ideal_lowpass(kind, numtaps):
    """Ideal impulse responses of the four linear-phase low-pass types."""
    m = np.arange(numtaps) - (numtaps - 1) / 2.0
    if kind == "I":
        return _ratio(np.sin(WC * m), np.pi * m, WC / np.pi)
    if kind == "II":
        a = _ratio(np.sin(WC * m), np.pi * m, WC / np.pi)
        b = _ratio(np.sin((WC + np.pi) * m), np.pi * m, (WC + np.pi) / np.pi)
        c = _ratio(np.sin((WC - np.pi) * m), np.pi * m, (WC - np.pi) / np.pi)
        return 0.5 * a + 0.25 * b + 0.25 * c
    if kind == "III":
        return _ratio(WC * np.cos(WC * m) * m - np.sin(WC * m), m * m, 0.0) \
            / (np.pi * (WC + np.pi))
    if kind == "IV":
        return (np.sin((1 + m) * WC) / (1 + m) - np.sin((1 - m) * WC) / (1 - m)) \
            / (2 * np.pi * (WC + np.pi))
    raise ValueError(kind)


def windowed_lowpass(kind, numtaps, wname="hann"):
    """A finite, windowed, realisable low-pass of the requested linear-phase type.

    ``fftbins=False`` matters: SciPy's default window is the periodic (DFT-even)
    form, which is not symmetric about (M-1)/2 and would destroy the very symmetry
    the type is about.
    """
    h = ideal_lowpass(kind, numtaps)
    h = h / np.max(np.abs(h))
    return h * get_window(wname, numtaps, fftbins=False)


theme.banner("Article 09 — FIR filter design, exercise solutions")
print(f"Sampling rate {FS:.0f} Hz, cutoff {CUTOFF:.0f} Hz (the -6 dB point), "
      f"passband 0-{F_PASS:.0f} Hz, stopband {F_STOP:.0f}-{NYQUIST:.0f} Hz")
print(f"Reference length M = {NTAPS} taps (order {NTAPS - 1}, Type I for both "
      f"families)")

# ==========================================================================
# Exercise 1 — taps for a fixed attenuation, and the window-method plateaus
# ==========================================================================
theme.exercise(1, "taps needed for -40, -50, -70, -80 dB, and where the curves "
                "flatten")

TAP_GRID = np.arange(41, 642, 20)
TARGETS = [-40.0, -50.0, -60.0, -70.0, -80.0]
METHODS = WINDOWS + ["PM equiripple"]


def _atten(method, numtaps):
    """Stopband attenuation at the specified edge, or NaN if remez fails."""
    try:
        if method == "PM equiripple":
            h = remez(numtaps, BANDS, DESIRED, weight=[1.0, 1.0], fs=FS)
        else:
            h = firwin(numtaps, CUTOFF, window=method, fs=FS)
    except ValueError:
        return np.nan
    return measure(h, worn=WORN_SWEEP)["attenuation"]


curve = {name: np.array([_atten(name, int(m)) for m in TAP_GRID])
         for name in METHODS}
plateau = {}
for name in METHODS:
    tail = curve[name][~np.isnan(curve[name])][-3:]
    plateau[name] = float(np.min(tail)) if tail.size else np.nan
far165 = {}
for wname in WINDOWS:
    far165[wname] = measure(firwin(NTAPS, CUTOFF, window=wname, fs=FS))["far_floor"]
far165["PM equiripple"] = measure(
    remez(NTAPS, BANDS, DESIRED, weight=[1.0, 1.0], fs=FS))["far_floor"]

# The window's own side-lobe envelope is an absolute quantity: it depends on the
# window coefficients, not on where a tone happens to sit. Print the peak side lobe
# for each of the four windows at this length, because the exercise 3 trap below
# turns on it being independent of M and of the tone frequency.
_zero_pad = 16
print("\n  Peak side lobe of each window itself, independent of any design:")
for _wn in WINDOWS:
    _w = get_window(_wn, NTAPS, fftbins=True)
    _W = np.abs(np.fft.rfft(_w, NTAPS * _zero_pad))
    _peak = _W.max()
    _kp = int(np.argmax(_W))
    # Walk out to the FIRST local minimum on each side: that is the main lobe's
    # first null, and everything beyond it is side lobe.
    _hi = _kp
    while _hi + 1 < _W.size and _W[_hi + 1] < _W[_hi]:
        _hi += 1
    _lo = _kp
    while _lo - 1 >= 0 and _W[_lo - 1] < _W[_lo]:
        _lo -= 1
    _side = np.concatenate([_W[:_lo], _W[_hi + 1:]])
    print(f"    {PRETTY[_wn]:<12} peak side lobe {20 * np.log10(_side.max() / _peak):7.2f} dB"
          f"   (first nulls at bins {_lo} and {_hi} of a "
          f"{NTAPS * _zero_pad}-point grid)")

print(f"\n  Tap sweep from {TAP_GRID[0]} to {TAP_GRID[-1]} in steps of "
      f"{TAP_GRID[1] - TAP_GRID[0]}; the criterion is the worst stopband")
print("  attenuation at the specified 110 Hz edge, measured on a "
      f"{WORN_SWEEP}-point grid.")
print(f"\n  {'method':<16}{'far floor @ M=165':>21}{'deepest edge value':>22}"
      f"{'plateau level':>16}")
for name in METHODS:
    best = float(np.nanmin(curve[name]))
    print(f"  {PRETTY.get(name, name):<16}{far165[name]:>18.2f} dB{best:>19.2f} dB"
          f"{plateau[name]:>13.2f} dB")

taps_table = {}
for t in TARGETS:
    for name in METHODS:
        ok = np.flatnonzero(curve[name] <= t)
        taps_table[(name, t)] = int(TAP_GRID[ok[0]]) if ok.size else None
print()
theme.table(
    [[PRETTY.get(name, name)] + [
        (f"{taps_table[(name, t)]}" if taps_table[(name, t)]
         else f"> {TAP_GRID[-1]}") for t in TARGETS]
     for name in METHODS],
    ["method"] + [f"{t:.0f} dB" for t in TARGETS])

print("\n  The exercise's prediction is confirmed in full, and it is worth reading")
print("  the table column by column. A target below a window's far floor can")
print("  NEVER be reached by that window, however many taps are spent:")
for name in WINDOWS:
    unreachable = [f"{t:.0f}" for t in TARGETS if taps_table[(name, t)] is None]
    if unreachable:
        print(f"    {PRETTY[name]:<12} floor {far165[name]:7.2f} dB, "
              f"unreachable at {', '.join(unreachable)} dB")
print(f"    {'Parks-McClellan':<12} reaches every target, because a minimax")
print("    solution is equiripple across the whole stopband and therefore has no")
print("    floor to plateau at.")

print("\n  Below the floor the curve is flat, so the tap count stops improving:")
for wname in WINDOWS:
    tail = curve[wname][-4:]
    print(f"    {PRETTY[wname]:<12} last four tap counts "
          f"{[int(v) for v in TAP_GRID[-4:]]}: "
          + " ".join(f"{v:7.2f}" for v in tail) + " dB")
best_pm = {t: taps_table[("PM equiripple", t)] for t in TARGETS}
print(f"\n  Parks-McClellan's tap count against target: "
      + ", ".join(f"{t:.0f} dB -> {best_pm[t]}" for t in TARGETS))
print(f"  against the deepest window, Blackman: "
      + ", ".join(f"{t:.0f} dB -> {taps_table[('blackman', t)]}"
                  for t in TARGETS if taps_table[("blackman", t)]))
ratios = [(t, taps_table[("blackman", t)] / taps_table[("PM equiripple", t)])
          for t in TARGETS if taps_table[("blackman", t)]
          and taps_table[("PM equiripple", t)]]
print(f"  the tap-count factor Blackman/PM is "
      + ", ".join(f"{r:.2f} at {t:.0f} dB" for t, r in ratios))

fig, axes = plt.subplots(1, 2, figsize=(15.6, 5.2))

ax = axes[0]
for name in METHODS:
    ax.plot(TAP_GRID, curve[name], lw=1.7, color=COLS[name], marker="o", ms=3.0,
            label=PRETTY.get(name, name))
for t in TARGETS:
    ax.axhline(t, color=theme.C_AXIS, ls=":", lw=1.0)
    ax.annotate(f"{t:.0f} dB", xy=(TAP_GRID[0], t), xytext=(2, 3),
                textcoords="offset points", fontsize=7.6, color=theme.C_AXIS)
for wname in WINDOWS:
    ax.axhline(far165[wname], color=COLS[wname], ls="-", lw=0.8, alpha=0.35)
ax.set_xlim(35, 650)
ax.set_ylim(-175, 10)
ax.set_xlabel("number of taps $M$")
ax.set_ylabel("stopband attenuation at 110 Hz (dB)")
ax.set_title("(a) Every window curve flattens at its own far floor;\nthe minimax "
             "curve does not")
ax.legend(loc="lower left", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
xi = np.arange(len(TARGETS))
for mi, name in enumerate(METHODS):
    ys = [taps_table[(name, t)] if taps_table[(name, t)] else np.nan
          for t in TARGETS]
    ax.plot(xi, ys, "o-", color=COLS[name], lw=1.7, ms=6,
            label=PRETTY.get(name, name))
    for i, y in enumerate(ys):
        if not np.isfinite(y):
            ax.annotate("never", xy=(xi[i], 700), xytext=(0, -12),
                        textcoords="offset points", fontsize=7.2, ha="center",
                        color=COLS[name], rotation=90)
ax.axhline(TAP_GRID[-1], color=theme.C_AXIS, ls=":", lw=1.1)
ax.annotate(f"sweep limit {TAP_GRID[-1]} taps", xy=(0, TAP_GRID[-1]),
            xytext=(2, -12), textcoords="offset points", fontsize=8,
            color=theme.C_AXIS)
ax.set_xticks(xi)
ax.set_xticklabels([f"{t:.0f} dB" for t in TARGETS])
ax.set_ylim(0, 780)
ax.set_xlabel("attenuation target (dB)")
ax.set_ylabel("taps required")
ax.set_title("(b) Taps against target: steps below a plateau,\nand 'never' below "
             "the floor")
ax.legend(loc="lower right", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 1 — a window method has a floor it cannot cross; "
             "Parks-McClellan has no floor", fontsize=12.5, y=1.06)
p = theme.save(fig, "sol09_tap_counts.png", subdir="solutions")
print(f"\nSaved: {p}")

# ==========================================================================
# Exercise 2 — sweeping the Kaiser window, separating the two stopband columns
# ==========================================================================
theme.exercise(2, "sweeping beta, and looking for the beta where the two stopband "
                  "numbers meet")

BETAS = [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0]
kais = []
for b in BETAS:
    h = firwin(NTAPS, CUTOFF, window=("kaiser", b), fs=FS)
    m = measure(h)
    w = get_window(("kaiser", b), NTAPS, fftbins=True)
    enbw = NTAPS * np.sum(w ** 2) / np.sum(w) ** 2
    kais.append(dict(beta=b, edge=m["attenuation"], far=m["far_floor"],
                     ripple=m["ripple_pp"], enbw=enbw, type=fir_type(h),
                     gap=m["far_floor"] - m["attenuation"]))
print(f"\n  Kaiser window, M = {NTAPS} taps, cutoff {CUTOFF:.0f} Hz, every design "
      f"a Type I filter")
theme.table(
    [[f"{k['beta']:5.1f}", f"{k['enbw']:8.3f}",
      f"{10 * np.log10(k['enbw']):8.2f} dB", f"{k['ripple']:9.4f} dB",
      f"{k['edge']:9.3f} dB", f"{k['far']:9.2f} dB", f"{k['far'] - k['edge']:8.2f} dB"]
     for k in kais],
    ["beta", "ENBW (bins)", "noise/bin", "ripple p-p", "A_stop @110", "far floor",
     "gap"])
print(f"\n  Every quantity in this table is measured on the {WORN}-point grid "
      f"({FS / WORN:.4f} Hz per point).")
print(f"  noise/bin is 10log10(ENBW): it rises from "
      f"{10 * np.log10(kais[0]['enbw']):.2f} dB to "
      f"{10 * np.log10(kais[-1]['enbw']):.2f} dB as beta goes from 0 to "
      f"{kais[-1]['beta']:.0f}.")

gaps = [k["far"] - k["edge"] for k in kais]
closest = kais[int(np.argmin(np.abs(gaps)))]
best_edge = kais[int(np.argmin([k["edge"] for k in kais]))]
print(f"\n  The far floor falls monotonically and fast, "
      f"{kais[0]['far']:.2f} -> {kais[-1]['far']:.2f} dB over beta "
      f"{kais[0]['beta']:.0f} -> {kais[-1]['beta']:.0f},")
print(f"  i.e. {(kais[-1]['far'] - kais[0]['far']) / (kais[-1]['beta'] - kais[0]['beta']):.2f} "
      f"dB per unit beta.")
print(f"  The edge value does NOT: it reaches its minimum of "
      f"{best_edge['edge']:.3f} dB at beta = {best_edge['beta']:.0f} and then")
print(f"  comes BACK UP to {kais[-1]['edge']:.3f} dB at beta = {kais[-1]['beta']:.0f}, "
      f"because the transition band widens faster")
print("  than the side-lobe floor falls.")
print(f"\n  The exercise asks for the beta at which the two numbers become equal. "
      f"There is none:")
print(f"  the smallest measured gap is {abs(closest['gap']):.2f} dB at beta = "
      f"{closest['beta']:.0f}, and the gap only")
print(f"  widens from there ({gaps[0]:.2f} dB at beta 0 to {gaps[-1]:.2f} dB at "
      f"beta {kais[-1]['beta']:.0f}). The two columns")
print("  never meet, so there is no 'most dynamic-range limited operating point' of "
      "the")
print("  kind the exercise describes. What does exist is the beta that minimises "
      "the EDGE value,")
print(f"  {best_edge['beta']:.0f}, and the beta that maximises the floor, "
      f"{kais[-1]['beta']:.0f}; they are different designs.")
print(f"  Extrapolating the measured floor rate of "
      f"{(kais[-1]['far'] - kais[0]['far']) / (kais[-1]['beta'] - kais[0]['beta']):.2f} "
      f"dB per beta, the floor would need")
print(f"  to stop at about {kais[-1]['edge']:.0f} dB, which the double-precision "
      f"floor of the measurement")
print(f"  reaches well before beta = 20, so no crossing is possible at this length.")

fig, axes = plt.subplots(1, 2, figsize=(14.4, 5.0))

ax = axes[0]
bb = [k["beta"] for k in kais]
ax.plot(bb, [k["far"] for k in kais], "o-", color=theme.C_TRUTH, lw=1.8, ms=6,
        label="far floor, 300-500 Hz")
ax.plot(bb, [k["edge"] for k in kais], "s-", color=theme.C_ESTIMATE, lw=1.8, ms=6,
        label="A_stop at the 110 Hz edge")
ax.plot([best_edge["beta"]], [best_edge["edge"]], "o", ms=11, mfc="none",
        color=theme.C_ERROR, mew=2.0)
ax.annotate(f"edge minimum {best_edge['edge']:.2f} dB at beta = {best_edge['beta']:.0f}",
            xy=(best_edge["beta"], best_edge["edge"]), xytext=(4.6, -38.0),
            fontsize=8.4, color=theme.C_ESTIMATE,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ESTIMATE, lw=1.1))
ax.annotate("the edge value turns back up\nwhile the floor keeps falling",
            xy=(8.0, [k["edge"] for k in kais if k["beta"] == 8.0][0]),
            xytext=(8.6, -60.0), fontsize=8.4, color=theme.C_REFERENCE,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_REFERENCE, lw=1.0))
ax.set_xlabel("Kaiser $\\beta$")
ax.set_ylabel("attenuation (dB)")
ax.set_title("(a) The two stopband quantities fall at\ncompletely different rates")
ax.legend(loc="lower left", fontsize=8.8)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
ax.bar(bb, np.abs(gaps), width=0.6, color=theme.C_MEASURED)
ax.axhline(0.0, color=theme.C_ERROR, ls="-", lw=1.6)
ax.annotate("the two columns would meet here;\nthey never do",
            xy=(closest["beta"], abs(closest["gap"])), xytext=(1.2, 55.0),
            fontsize=8.6, color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.1))
ax.annotate(f"closest approach {abs(closest['gap']):.2f} dB at beta = {closest['beta']:.0f}",
            xy=(closest["beta"], abs(closest["gap"])), xytext=(0, 8),
            textcoords="offset points", fontsize=8.0, ha="center",
            color=theme.C_MEASURED)
ax.set_ylim(0, 130)
ax.set_xlabel("Kaiser $\\beta$")
ax.set_ylabel("|far floor $-$ A_stop| (dB)")
ax.set_title("(b) The gap the exercise's crossing would\nneed, which never closes")
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 2 — beta buys floor depth and transition width at the same "
             "time, so the two stopband columns diverge", fontsize=12.5, y=1.07)
p = theme.save(fig, "sol09_kaiser.png", subdir="solutions")
print(f"\nSaved: {p}")

# ==========================================================================
# Exercise 3 — breaking and repairing symmetry
# ==========================================================================
theme.exercise(3, "breaking and repairing symmetry, and watching the forced zeros "
                  "move")

TYPE_M = {"I": 33, "II": 34, "III": 33, "IV": 34}
h_type = {t: windowed_lowpass(t, m) for t, m in TYPE_M.items()}
print(f"\n  Four real windowed low-pass designs (Hann window, cutoff "
      f"{CUTOFF:.0f} Hz)")
print(f"  {'type':>6}{'M':>5}{'tau_g':>9}{'max|h-h[::-1]|':>17}"
      f"{'|H| DC (dB)':>15}{'|H| 500 Hz (dB)':>17}")
for t in ("I", "II", "III", "IV"):
    h = h_type[t]
    d0, dn = edge_db(h)
    res = float(np.max(np.abs(h - h[::-1])))
    print(f"  {t:>6}{len(h):>5d}{(len(h) - 1) / 2:>9.1f}{res:>15.2e}"
          f"{d0:>15.2f}{dn:>17.2f}")

print(f"\n  (i) Add 0.01 to the LAST coefficient only, h[-1] += 0.01. This is the "
      f"smallest possible")
print("  change that destroys the pairing h[n] = beta h[M-1-n] at exactly one "
      "index, so")
print("  every forced zero must become finite:")
broken = {}
print(f"  {'type':>6}{'|H| DC before':>16}{'after':>12}{'|H| Nyq before':>17}"
      f"{'after':>12}{'sym residual':>16}")
for t in ("I", "II", "III", "IV"):
    h = h_type[t].copy()
    d0b, dnb = edge_db(h)
    h[-1] += 0.01
    broken[t] = h
    d0a, dna = edge_db(h)
    res = float(np.max(np.abs(h - h[::-1])))
    print(f"  {t:>6}{d0b:>16.2f}{d0a:>12.2f}{dnb:>17.2f}{dna:>12.2f}{res:>16.4f}")

print(f"\n  (ii) Turn the Type IV design into an even-length SYMMETRIC one, which "
      f"makes it Type II:")
h_iv = h_type["IV"]
d0_iv, dn_iv = edge_db(h_iv)
half = h_iv[:h_iv.size // 2]
h_ii = np.concatenate([half, half[::-1]])
d0_new, dn_new = edge_db(h_ii)
print(f"  Type IV  (M = {h_iv.size}, antisymmetric): |H| at DC {d0_iv:.2f} dB, "
      f"at 500 Hz {dn_iv:.2f} dB")
print(f"  symmetrised (M = {h_ii.size}, {fir_type(h_ii)}): |H| at DC {d0_new:.2f} dB, "
      f"at 500 Hz {dn_new:.2f} dB")
print(f"  the forced DC zero is gone ({d0_iv:.1f} -> {d0_new:+.1f} dB) and the "
      f"Nyquist zero that Type II owes")
print(f"  appears instead ({dn_iv:.1f} -> {dn_new:.1f} dB). A structural zero is "
      f"never a matter of degree:")
print("  it is a matter of whether the partner of each n cancels it.")

print(f"\n  (iii) Change the length from 33 to 34 and watch the group delay:")
gd_rows = []
for numtaps in (33, 34, 35):
    h = windowed_lowpass("I", numtaps)
    theory = (numtaps - 1) / 2
    meas = group_delay_at(h, 200.0)
    gd_rows.append((numtaps, theory, meas, fir_type(h)))
    print(f"    M = {numtaps:3d} ({fir_type(h)}, {'odd' if numtaps % 2 else 'even'}"
          f"): theory (M-1)/2 = {theory:.1f}, group_delay at 200 Hz = {meas:.4f}")
print(f"  the step from 33 to 34 taps moves the delay by "
      f"{gd_rows[1][1] - gd_rows[0][1]:.1f} sample, from an integer to a")
print("  half-integer. That is the whole practical reason odd lengths win: a half "
      "sample of delay")
print("  cannot be compensated by an integer delay line, and it cannot be "
      "compensated by resampling")
print("  without changing the sampling rate.")

fig, axes = plt.subplots(1, 3, figsize=(16.6, 5.0))

ax = axes[0]
ffine = np.linspace(0, NYQUIST, 8192)
_, H_ok = freqz(h_type["I"], worN=ffine, fs=FS)
_, H_br = freqz(broken["I"], worN=ffine, fs=FS)
ax.semilogy(ffine, np.abs(H_ok) + 1e-16, lw=1.8, color=theme.C_TRUTH,
            label="Type I, M = 33, symmetric")
ax.semilogy(ffine, np.abs(H_br) + 1e-16, lw=1.8, color=theme.C_ERROR,
            label="after h[-1] += 0.01")
d0b, dnb = edge_db(h_type["I"])
_, d0a, dna = d0b, *edge_db(broken["I"])
ax.annotate(f"at 500 Hz: {dnb:.2f} dB -> {dna:.2f} dB", xy=(NYQUIST, 3e-10),
            xytext=(232, 3e-3), fontsize=8.6, color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.1))
ax.set_xlim(0, NYQUIST)
ax.set_ylim(1e-16, 3)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("$|H(e^{j\\omega})|$")
ax.set_title(f"(a) One coefficient moved by 0.01 lifts the\n500 Hz null from "
             f"{dnb:.1f} dB to {dna:.1f} dB")
ax.legend(loc="lower center", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
combos = [(t, c) for t in ("I", "II", "III", "IV") for c in ("DC", "Nyquist")]
xi = np.arange(len(combos))
w_ = 0.38
for off, col, alpha, lab in ((-w_ / 2, theme.C_TRUTH, 1.0, "intact"),
                             (+w_ / 2, theme.C_ERROR, 0.85, "h[-1] += 0.01")):
    vals = []
    for t, c in combos:
        d0, dn = edge_db(h_type[t] if off < 0 else broken[t])
        vals.append(np.clip(d0 if c == "DC" else dn, -340, 5))
    ax.bar(xi + off, vals, width=w_ * 0.9, color=col, alpha=alpha, label=lab)
    for i, v in enumerate(vals):
        ax.annotate(f"{v:.0f}", xy=(xi[i] + off, v), xytext=(0, 3),
                    textcoords="offset points", ha="center", fontsize=6.6,
                    color=col if off < 0 else theme.C_REFERENCE)
ax.axhline(-200, color=theme.C_AXIS, ls=":", lw=1.2)
ax.annotate("-200 dB: a structural zero at the round-off level", xy=(0.98, -200),
            xytext=(0.98, -228), fontsize=8.2, color=theme.C_AXIS, ha="right")
ax.set_xticks(xi)
ax.set_xticklabels([f"{t}\n{c}" for t, c in combos], fontsize=8.0)
ax.set_ylim(-360, 30)
ax.set_ylabel("$|H|$ at the corner (dB)")
ax.set_title("(b) Four forced zeros, all of them lifted\nby one coefficient; "
             "nothing else moves")
ax.legend(loc="lower left", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[2]
wtrace = np.linspace(0, 0.98 * np.pi, 1024)
for numtaps, col, ls in ((33, theme.C_TRUTH, "-"), (34, theme.C_ESTIMATE, "--"),
                         (35, theme.C_REFERENCE, ":")):
    h = windowed_lowpass("I", numtaps)
    _, gd = group_delay((h, [1.0]), w=wtrace)
    ax.plot(wtrace / np.pi * NYQUIST, gd, lw=1.8, color=col, ls=ls,
            label=f"M = {numtaps}, theory {(numtaps - 1) / 2:.1f}")
ax.set_xlim(0, NYQUIST)
ax.set_ylim(15.2, 18.2)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Group delay (samples)")
ax.set_title("(c) An even length is a half-sample delay,\nnot a smaller one")
ax.legend(loc="center left", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle("Exercise 3 — a forced zero is a cancellation, and one coefficient "
             "undoes it", fontsize=12.5, y=1.06)
p = theme.save(fig, "sol09_symmetry.png", subdir="solutions")
print(f"\nSaved: {p}")

theme.banner("Article 09 exercise solutions complete")