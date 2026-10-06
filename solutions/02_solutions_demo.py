#!/usr/bin/env python3
"""Article 02 — exercise solutions.

Generates
    assets/solutions/sol02_kaiser.png        one beta dial, two things it buys
    assets/solutions/sol02_zero_padding.png  padding is interpolation, not resolution
    assets/solutions/sol02_enbw.png          ENBW measured as per-bin noise power

Every number quoted in solutions/02_solutions.md is printed here.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import get_window

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

FS = 1000.0
N_REC = 2048                       # the series record, same as the article's
BIN_HZ = FS / N_REC


# ==========================================================================
# Exercise 1 — the Kaiser window as a continuous version of the same trade
# ==========================================================================
theme.exercise(1, "the Kaiser family: one dial, main-lobe width vs side-lobe depth")

# The article's window_metrics measures six figures of merit from the
# coefficients on a finely zero-padded grid, so the first null and the side-lobe
# envelope can be located without bin-quantisation error. It is reused here
# verbatim, with the window name replaced by a ('kaiser', beta) tuple, which is
# all "extending window_metrics to take a beta argument" requires.
#
# The mechanism behind the roll-off column is the endpoint value w[0]. A window's
# own transform is the DTFT of the *periodic extension* of w[n] over one period.
# If w[0] != w[L-1] the extension jumps, and a jump in a function has a spectrum
# that falls only 6 dB per doubling of frequency. If w[0] = w[L-1] the extension
# is continuous, and if additionally its slope vanishes there the transform falls
# 18 dB per doubling. So the roll-off is read straight off the two end taps.

M_PAD = 32768                       # zero padding for the window transform
STEP_BINS = N_REC / M_PAD            # padded sample -> bins


def window_metrics(name, n: int = N_REC) -> dict:
    """The article's measurement, extended to any get_window() spec.

    ``name`` is passed straight through, so ``('kaiser', beta)`` works exactly
    like ``'hann'`` and no code below has to know which family it is looking at.
    """
    w = get_window(name, n)
    mag = np.abs(np.fft.rfft(w, M_PAD))
    mag /= mag.max()
    db = theme.mag_db(mag)
    peak = int(np.argmax(mag))

    # First null: first local minimum to the right of the peak that actually
    # reaches down 20 dB. A Kaiser window with large beta has very deep nulls,
    # so this finds a genuine zero rather than a ripple trough.
    null = next(i for i in range(peak + 1, M_PAD // 2)
                if mag[i] < mag[i - 1] and mag[i] <= mag[i + 1] and db[i] < -20)
    null_bins = null * (n / M_PAD)
    main_lobe = 2.0 * null_bins

    # Peak side lobe: the highest local maximum beyond that null.
    loc = [i for i in range(null + 1, M_PAD // 2 - 1)
           if mag[i] > mag[i - 1] and mag[i] > mag[i + 1]]
    peak_sl = float(db[loc].max())
    sl_band = int(np.floor(np.log2(
        (loc[int(np.argmax(db[loc]))] - null) * STEP_BINS)))

    # Asymptotic roll-off: the envelope maximum in each octave band starting one
    # band past the peak side lobe, least-squares slope over the next eight.
    xs, ys = [], []
    for k in range(sl_band + 1, sl_band + 9):
        lo, hi = int(null * 2.0 ** k), int(null * 2.0 ** (k + 1))
        if hi >= M_PAD // 2:
            break
        xs.append(float(k))
        ys.append(db[lo:hi].max())
    rolloff = float(np.polyfit(xs, ys, 1)[0])

    half = -3.01029995664
    j = int(np.argmax(db[peak:] < half))
    frac = (half - db[peak + j - 1]) / (db[peak + j] - db[peak + j - 1])
    b3 = 2.0 * (peak + j - 1 + frac) * (n / M_PAD)

    return {
        "w0": float(w[0]),
        "coherent_gain": float(w.mean()),
        "enbw": float(n * np.sum(w ** 2) / np.sum(w) ** 2),
        "main_lobe_bins": main_lobe,
        "b3_bins": b3,
        "sidelobe_db": peak_sl,
        "rolloff_db_oct": rolloff,
        "window": w,
    }


BETAS = [0.0, 2.0, 6.0, 12.0]
KAISER = [window_metrics(("kaiser", b)) for b in BETAS]

print(f"\n  window transform evaluated on {M_PAD} points "
      f"({M_PAD // N_REC}x zero padding of the {N_REC}-tap window)")
print(f"  main lobe = null-to-null width in bins; roll-off = fitted envelope "
      f"slope in dB/octave")
theme.table(
    [[f"beta = {b:g}", f"{m['w0']:.6f}", f"{m['main_lobe_bins']:.3f}",
      f"{m['b3_bins']:.3f}", f"{m['sidelobe_db']:8.2f}",
      f"{m['rolloff_db_oct']:7.2f}", f"{m['enbw']:6.3f}"]
     for b, m in zip(BETAS, KAISER)],
    ["window", "w[0]", "main lobe", "-3 dB", "peak s.lobe",
     "roll-off", "ENBW"])
print(f"  the exercise predicts roll-off -5.8 -> -18 dB/octave and "
      f"main lobe 2.00 -> ~7.9 bins")
print(f"  measured            {KAISER[0]['rolloff_db_oct']:.2f} -> "
      f"{KAISER[-1]['rolloff_db_oct']:.2f} dB/octave and "
      f"{KAISER[0]['main_lobe_bins']:.2f} -> {KAISER[-1]['main_lobe_bins']:.2f} bins")

# beta = 0 must be the rectangular window. Verified, not asserted.
rect = window_metrics("boxcar")
print(f"  beta = 0 is the rectangular window: w[0] {KAISER[0]['w0']:.6f} vs "
      f"{rect['w0']:.6f}, roll-off {KAISER[0]['rolloff_db_oct']:.2f} vs "
      f"{rect['rolloff_db_oct']:.2f} dB/octave, "
      f"side lobe {KAISER[0]['sidelobe_db']:.2f} vs {rect['sidelobe_db']:.2f} dB")

# The endpoint mechanism, tested against windows whose endpoints are known to
# differ. Hamming's two end taps are 0.08, so its periodic extension jumps and
# it must roll off at 6 dB/octave even though its side lobes are 43 dB down.
CONTRAST = [("boxcar", "boxcar"), ("hamming", "hamming"),
            ("hann", "hann"), ("blackman", "blackman"),
            ("kaiser, 2", ("kaiser", 2.0)), ("kaiser, 6", ("kaiser", 6.0)),
            ("kaiser, 12", ("kaiser", 12.0))]
CONTRAST_M = [(lbl, window_metrics(spec)) for lbl, spec in CONTRAST]
theme.table(
    [[f"{lbl:10s}", f"{m['w0']:.6f}", f"{abs(m['w0']):.1e}",
      f"{m['sidelobe_db']:8.2f}", f"{m['rolloff_db_oct']:7.2f}"]
     for lbl, m in CONTRAST_M],
    ["window", "w[0]", "|w[0]|", "peak s.lobe", "roll-off"])
jumps = [(lbl, m) for lbl, m in CONTRAST_M if abs(m["w0"]) > 1e-4]
smooth = [(lbl, m) for lbl, m in CONTRAST_M if abs(m["w0"]) <= 1e-4]
jump_txt = ", ".join(f"{l} {m['rolloff_db_oct']:.2f}" for l, m in jumps)
smooth_txt = ", ".join(f"{l} {m['rolloff_db_oct']:.2f}" for l, m in smooth)
print(f"\n  the exercise's mechanism: the smaller |w[0]|, the closer the periodic "
      f"extension is to\n  being continuous with vanishing slope, and the closer "
      f"the roll-off is to -18 dB/octave")
print(f"  windows whose end taps jump (|w[0]| > 1e-4): "
      f"{', '.join(l for l, _ in jumps)}")
print(f"    their roll-off (dB/octave): {jump_txt} -- all near -6, whatever "
      f"their side lobes are")
print(f"  windows continuous and flat at the join (|w[0]| <= 1e-4): "
      f"{', '.join(l for l, _ in smooth)}")
print(f"    their roll-off (dB/octave): {smooth_txt} -- all near -18")

# Quantitative form of the same statement: roll-off against the endpoint value,
# over every window whose two end taps differ by a measurable amount.
_fit_w = np.array([abs(m["w0"]) for _, m in CONTRAST_M if abs(m["w0"]) > 1e-12])
_fit_r = np.array([m["rolloff_db_oct"] for _, m in CONTRAST_M
                   if abs(m["w0"]) > 1e-12])
coef = np.polyfit(np.log10(_fit_w), _fit_r, 1)
print(f"\n  fitted over those {len(_fit_w)} windows: roll-off = "
      f"{coef[1]:.2f} {coef[0]:+.2f} log10|w[0]| dB/octave "
      f"(R^2 = {np.corrcoef(np.log10(_fit_w), _fit_r)[0, 1] ** 2:.3f})")
print(f"  so every decade of endpoint value is worth about "
      f"{coef[0]:.2f} dB/octave, and the intercept "
      f"{coef[1]:.2f} dB/octave is the -18 dB/octave limit as |w[0]| -> 0")
print(f"  Hamming is the clean counter-example: peak side lobe "
      f"{CONTRAST_M[1][1]['sidelobe_db']:.1f} dB, yet roll-off only "
      f"{CONTRAST_M[1][1]['rolloff_db_oct']:.2f} dB/octave, because w[0] = "
      f"{CONTRAST_M[1][1]['w0']:.2f} is not zero.")

# The main lobe widens almost exactly linearly in beta over this range.
bb = np.array(BETAS)
ml = np.array([m["main_lobe_bins"] for m in KAISER])
fit_ml = np.polyfit(bb, ml, 1)
print(f"\n  main lobe fitted over beta in [0, 12]: "
      f"{ml[0]:.2f} + {fit_ml[0]:.4f} beta bins  (R^2 = "
      f"{np.corrcoef(bb, ml)[0, 1] ** 2:.4f})")
print(f"  going from beta = 6 to beta = 12 costs "
      f"{ml[3] - ml[2]:.2f} bins of resolution and improves the roll-off by "
      f"{abs(KAISER[3]['rolloff_db_oct'] - KAISER[2]['rolloff_db_oct']):.2f} "
      f"dB/octave; at beta = 12 the side lobe sits "
      f"{KAISER[-1]['sidelobe_db']:.1f} dB down.")

fig, axes = plt.subplots(1, 2, figsize=(13.0, 4.7))

# (a) The four transforms on one shared dB axis, so the trade is directly
# readable: the lobe at the origin gets wider and the floor underneath drops.
ax = axes[0]
kb = np.arange(M_PAD // 2 + 1) * STEP_BINS
for m, b, col, ls in zip(KAISER, BETAS,
                         [theme.C_ERROR, theme.C_ESTIMATE,
                          theme.C_TRUTH, theme.C_MEASURED],
                         ["-", "--", "-.", ":"]):
    mag = np.abs(np.fft.rfft(m["window"], M_PAD))
    mag /= mag.max()
    ax.semilogx(np.maximum(kb, 1e-3), theme.mag_db(mag), color=col, lw=1.5, ls=ls,
                label=rf"$\beta$={b:g}: {m['main_lobe_bins']:.1f}-bin lobe, "
                      rf"{m['sidelobe_db']:.0f} dB")
ax.axhline(-13.26, color=theme.C_AXIS, ls=":", lw=1.1)
ax.annotate("rectangular-window floor\n(1st side lobe, -13.3 dB)",
            xy=(6.0, -13.26), xytext=(9.0, -26), fontsize=8.5,
            color=theme.C_AXIS,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_AXIS, lw=1.0))
ax.set_xlim(0.5, 40)
ax.set_ylim(-118, 8)
ax.set_xlabel("frequency in bins from the peak  ($\\tilde{w}(k)$)")
ax.set_ylabel("magnitude (dB), peak-normalised")
ax.set_title("(a) One dial: the lobe widens, the floor drops")
ax.legend(fontsize=8, loc="lower left")
theme.style_axes(ax)
theme.panel_label(ax, "a")

# (b) The two quantities the exercise asks for, against beta, with the endpoint
# value printed next to each point so the mechanism is checkable.
ax = axes[1]
ax.plot(bb, ml, "o-", color=theme.C_MEASURED, lw=1.8, ms=7,
        label="main lobe (bins, null-to-null)")
ax.plot(bb, ml * 0 + fit_ml[0] * bb + fit_ml[1], ls=":", color=theme.C_ESTIMATE,
        lw=1.3, label=f"linear fit {fit_ml[1]:.2f} {fit_ml[0]:+.4f}$\\beta$")
ax.set_xlabel(r"Kaiser $\beta$")
ax.set_ylabel("main lobe (bins)")
ax.set_ylim(1.6, 8.6)
ax.set_xlim(-0.6, 12.8)
ax.tick_params(labelcolor=theme.C_MEASURED)
for x, m in zip(bb, KAISER):
    ax.annotate(f"{m['main_lobe_bins']:.2f}", xy=(x, m["main_lobe_bins"]),
                xytext=(0, 9), textcoords="offset points", ha="center",
                fontsize=8.5, color=theme.C_MEASURED)
ax2 = ax.twinx()
ax2.plot(bb, [m["rolloff_db_oct"] for m in KAISER], "s--", color=theme.C_ERROR,
         lw=1.8, ms=6, label="roll-off (dB/octave)")
ax2.set_ylabel("roll-off (dB/octave)", color=theme.C_ERROR)
ax2.tick_params(axis="y", labelcolor=theme.C_ERROR)
ax2.set_ylim(-24, 0)
for x, m in zip(bb, KAISER):
    ax2.annotate(f"{m['rolloff_db_oct']:.2f}\n$w[0]$={m['w0']:.0e}",
                 xy=(x, m["rolloff_db_oct"]), xytext=(0, 12),
                 textcoords="offset points", ha="center", fontsize=8,
                 color=theme.C_ERROR)
ax2.axhline(-18.0, color=theme.C_ERROR, ls=":", lw=1.2)
ax2.axhline(-6.02, color=theme.C_ERROR, ls=":", lw=1.2)
ax2.annotate("-6 dB/oct: continuous, slope jumps\nHamming lives here, at $w[0]$=0.08",
             xy=(12.0, -6.02), xytext=(3.4, -8.4), fontsize=8,
             color=theme.C_ERROR)
ax2.annotate("-18 dB/oct: continuous and flat\nat the join ($w[0]\\to 0$)",
             xy=(12.0, -18.0), xytext=(3.4, -22.5), fontsize=8,
             color=theme.C_ERROR)
ax.set_title("(b) $\\beta$ buys floor depth, pays in resolution")
fig.suptitle("Exercise 1 — Kaiser: the article's four windows are four settings "
             "of one knob", fontsize=12.5, y=1.03)
theme.save(fig, "sol02_kaiser.png", subdir="solutions")
print("\nSaved: assets/solutions/sol02_kaiser.png")


# ==========================================================================
# Exercise 2 — zero padding cannot resolve, only a longer record can
# ==========================================================================
theme.exercise(2, "zero padding versus a longer record")

# Two tones 0.3 Hz apart. At N = 2048 the DFT grid spacing is 0.488 Hz, so the
# pair sits 0.61 bins apart and no grid anywhere in the series can put a null
# between them.
#
# Zero padding evaluates the *same* DTFT of the *same* record on a denser grid.
# The main lobe keeps its null-to-null width of exactly 2*fs/N_rec, no matter
# how many zeros are appended, so the deeper null never appears.
#
# Lengthening the record is a different operation: it changes fs/N, which is the
# resolution itself.

SEP = 0.3
FA = 100.0
FB = FA + SEP


def doublet(n_rec: int, pad_to: int | None = None, centre_on_bin: bool = True):
    """Spectrum of two equal cosines, with an optional longer record and padding.

    ``centre_on_bin`` places the pair symmetrically about a bin centre, which is
    the textbook arrangement: the deepest possible null then lands exactly on a
    bin and the measurement is limited by resolution alone. With it off the
    pair sits wherever the grid happens to put it and a leakage floor appears.
    """
    df = FS / n_rec
    if centre_on_bin:
        k = int(round(FA / df))
        fc = k * df
    else:
        fc = 60.0 + SEP / 2.0
    fa, fb = fc - SEP / 2.0, fc + SEP / 2.0
    n = np.arange(n_rec)
    x = np.cos(2 * np.pi * fa * n / FS) + np.cos(2 * np.pi * fb * n / FS)
    m = pad_to or n_rec
    xp = np.concatenate([x, np.zeros(m - n_rec)])
    f = np.fft.rfftfreq(m, 1.0 / FS)
    amp = 2.0 * np.abs(np.fft.rfft(xp)) * (m / n_rec) / m
    band = (f > fa) & (f < fb)
    valley_db = float(theme.mag_db(amp[band].min())) if band.any() else 0.0
    above = amp > 0.5 * amp.max()
    groups, run = 0, 0
    for v in above:
        run = run + 1 if v else 0
        if run == 1:
            groups += 1
    return {
        "n_rec": n_rec, "pad_to": m, "df": FS / m,
        "rec_df": df, "sep_bins": SEP / df,
        "main_lobe_hz": 2.0 * df, "valley_db": valley_db,
        "peaks": groups, "T": n_rec / FS, "f": f, "amp": amp, "fa": fa, "fb": fb,
    }


print(f"\n  two equal cosines at {FA:.1f} and {FB:.1f} Hz ({SEP} Hz apart), "
      f"fs = {FS:.0f} Hz")
print(f"  at N = {N_REC} the grid spacing is {BIN_HZ:.6f} Hz, so the pair is "
      f"{SEP / BIN_HZ:.2f} bins apart and the main lobe is "
      f"{2 * BIN_HZ:.4f} Hz wide")

pad_rows = [doublet(N_REC, pad_to=m) for m in (N_REC, 4 * N_REC, 32 * N_REC)]
print(f"\n  (a) zero padding: the record stays {N_REC} samples "
      f"({N_REC / FS:.3f} s)")
theme.table(
    [[f"{r['pad_to']:7d}", f"{r['df']:.6f}", f"{r['pad_to'] // N_REC:6d}x",
      f"{r['main_lobe_hz']:.4f}", f"{r['valley_db']:9.3f}", f"{r['peaks']:5d}"]
     for r in pad_rows],
    ["padded to", "grid df", "pad", "main lobe (Hz)", "valley (dB)", "peaks"])
print(f"  the grid gets {32}x denser and the main lobe stays at exactly "
      f"{pad_rows[-1]['main_lobe_hz']:.4f} Hz = 2*fs/N")
print(f"  the valley never goes below {max(r['valley_db'] for r in pad_rows):.2f} dB "
      f"and there is still only {pad_rows[-1]['peaks']} peak")

lengths = [2048, 8192, 16384, 32768, 65536]
len_rows = [doublet(n) for n in lengths]
print(f"\n  (b) genuinely longer records (a fresh record of N samples, not padding)")
theme.table(
    [[f"{r['n_rec']:7d}", f"{r['rec_df']:.6f}", f"{r['sep_bins']:6.2f}",
      f"{r['main_lobe_hz']:.4f}", f"{r['valley_db']:9.2f}", f"{r['peaks']:5d}",
      f"{r['T']:8.3f}"] for r in len_rows],
    ["N", "df (Hz)", "sep (bins)", "main lobe", "valley (dB)", "peaks", "T (s)"])
print(f"  the exercise asks for N = 65536, i.e. {65536 / FS:.3f} s of observation; "
      f"the pair separates there ({len_rows[-1]['peaks']} peaks, valley "
      f"{len_rows[-1]['valley_db']:.1f} dB) but it already separated at "
      f"N = 16384 ({len_rows[2]['T']:.1f} s, valley {len_rows[2]['valley_db']:.1f} dB)")

# Where is the threshold? A -20 dB null needs the separation to exceed about
# three bins, and the search below is over *bin separations*, not over lengths,
# because that is the quantity that decides the answer.
NBINS = [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 8.0]
NOFF = 21
L_PROBE = 8192


def worst_valley_bins(sep_bins: float) -> tuple[float, float]:
    """Deepest and shallowest inter-tone null over the sub-bin grid position.

    Best case: the pair sits symmetrically about a bin, so the deepest possible
    dip lands exactly on that bin. Worst case: the pair sits half a bin off, so
    the midpoint falls between two bins and both lobes have leaked into it.
    """
    df = FS / L_PROBE
    k = int(round(60.0 / df))
    n = np.arange(L_PROBE)
    f = np.fft.rfftfreq(L_PROBE, 1.0 / FS)
    vals = []
    for off in np.linspace(0.0, 0.95, NOFF):
        fc = (k + off) * df
        fa, fb = fc - sep_bins * df / 2.0, fc + sep_bins * df / 2.0
        x = (np.cos(2 * np.pi * fa * n / FS)
             + np.cos(2 * np.pi * fb * n / FS))
        amp = 2.0 * np.abs(np.fft.rfft(x)) / L_PROBE
        band = (f > fa) & (f < fb)
        if not band.any():
            vals.append(0.0)
            continue
        v = float(amp[band].min())
        vals.append(-300.0 if v < 1e-13 else float(theme.mag_db(v)))
    return max(vals), min(vals)


bin_rows = [(b,) + worst_valley_bins(b) for b in NBINS]
theme.table(
    [[f"{b:4.1f}", f"{worst:8.2f}", f"{best:9.2f}", f"{b / SEP:8.3f}"]
     for b, worst, best in bin_rows],
    ["sep (bins)", "worst case", "best case", "T for 0.3 Hz (s)"])
print(f"\n  how deep the null can be, as a function of separation in bins "
      f"(N = {L_PROBE} probes, {NOFF} sub-bin positions each)")
print(f"  best case: an even number of bins puts the deepest dip exactly on a "
      f"bin, so the two\n  lobes cancel there and the valley is numerical zero; "
      f"a half-integer separation is the\n  worst alignment because the "
      f"midpoint always falls between two bins")
print(f"  the worst case is still only {bin_rows[2][1]:.2f} dB at {NBINS[2]} bins "
      f"and {bin_rows[3][1]:.2f} dB at {NBINS[3]}, but it reaches "
      f"{bin_rows[6][1]:.2f} dB\n  at {NBINS[6]} bins and stays below -20 dB from "
      f"there on: the design rule is 4 bins, i.e. T >= 4/sep = "
      f"{4 / SEP:.1f} s\n  for a 0.3 Hz pair")

# Rayleigh: the textbook 2-bin criterion predicts the smallest N that could
# possibly resolve the pair, and the measurement above shows how much more is
# needed for a null you could actually use.
rayleigh_n = int(np.ceil(2.0 * FS / SEP))
print(f"\n  Rayleigh (2 bins) predicts N >= {rayleigh_n} "
      f"({rayleigh_n / FS:.3f} s); a -20 dB null needs about 4x that, "
      f"N ~ {4 * rayleigh_n} ({4 * rayleigh_n / FS:.1f} s)")

fig, axes = plt.subplots(1, 2, figsize=(13.0, 4.7))

# (a) The padded curves. Zoomed on the pair so that the main lobe fills the
# panel: the dense curve resolves the lobe *shape*, and its null-to-null width is
# the same 2*fs/N the record always had. That is the whole, and only, benefit.
ax = axes[0]
LO, HI = 99.35, 101.05
ref = pad_rows[0]
for r, col, lw in zip(pad_rows, [theme.C_ERROR, theme.C_ESTIMATE, theme.C_TRUTH],
                      [2.4, 1.4, 1.0]):
    keep = (r["f"] >= LO) & (r["f"] <= HI)
    ax.plot(r["f"][keep], theme.mag_db(r["amp"][keep]), color=col, lw=lw,
            label=rf"padded to {r['pad_to']} (grid {r['df']:.4f} Hz)")
for f_true, lbl in ((ref["fa"], f"{ref['fa']:.3f} Hz"),
                    (ref["fb"], f"{ref['fb']:.3f} Hz")):
    ax.plot([f_true, f_true], [-17, 3], color=theme.C_REFERENCE, ls="--", lw=1.3)
    ax.annotate(lbl, xy=(f_true, 4), ha="center", fontsize=9,
                color=theme.C_REFERENCE)
ax.axvspan(ref["fa"], ref["fb"], color=theme.C_AXIS, alpha=0.12, lw=0)
ax.annotate("the two true frequencies sit\ninside one lobe: no null, ever",
            xy=(ref["fb"], -8), xytext=(100.50, -12.5), fontsize=8.5,
            color=theme.C_AXIS)
ax.annotate(f"main lobe {pad_rows[-1]['main_lobe_hz']:.4f} Hz\n"
            f"= 2$\\Delta f$ of the *record*,\nunchanged by padding",
            xy=(99.63, -8.2), xytext=(99.34, -3.4), fontsize=8.5,
            color=theme.C_TRUTH,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_TRUTH, lw=1.1))
ax.set_xlim(LO, HI)
ax.set_ylim(-24, 8)
ax.set_xlabel("frequency (Hz)")
ax.set_ylabel("magnitude (dB)")
ax.set_title("(a) 32x padding: same lobe, denser samples")
ax.legend(fontsize=8, loc="lower left")
theme.style_axes(ax)
theme.panel_label(ax, "a")

# (b) Padding versus lengthening, on the one axis that matters: the depth of the
# null between the two tones. The padding bars run to the right of the record
# length so the reader sees that reaching further right along "padding" changes
# nothing, while lengthening the record does.
ax = axes[1]
ax.plot([r["n_rec"] for r in len_rows], [r["valley_db"] for r in len_rows],
        "o-", color=theme.C_TRUTH, lw=1.9, ms=7,
        label="genuinely longer record ($T = N/f_s$)")
for r, col, dy in zip(pad_rows, [theme.C_ERROR, theme.C_ESTIMATE, theme.C_TRUTH],
                      [-18, -31, -44]):
    ax.hlines(r["valley_db"], N_REC, r["pad_to"], color=col, lw=2.4)
    ax.annotate(f"{r['pad_to'] // N_REC}x pad: {r['valley_db']:.2f} dB",
                xy=(r["pad_to"], r["valley_db"]),
                xytext=(6, dy), textcoords="offset points", ha="left",
                fontsize=8, color=col)
ax.axhline(-20.0, color=theme.C_AXIS, ls="--", lw=1.2)
ax.annotate("-20 dB: a null you could use", xy=(4096, -20), xytext=(2900, -24),
            fontsize=8.5, color=theme.C_AXIS,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_AXIS, lw=1.0))
ax.annotate(f"{len_rows[-1]['valley_db']:.1f} dB at N = 65536\n"
            f"({len_rows[-1]['T']:.1f} s)",
            xy=(65536, len_rows[-1]["valley_db"]), xytext=(-10, -30),
            textcoords="offset points", ha="right", fontsize=8.5,
            color=theme.C_TRUTH)
ax.set_xscale("log", base=2)
ax.set_xticks([2048, 8192, 65536])
ax.set_xticklabels(["2048\n2.0 s", "8192\n8.2 s", "65536\n65.5 s"])
ax.set_xlim(1700, 90000)
ax.set_ylim(-40, 6)
ax.set_xlabel("record length in samples (second line: observation time)")
ax.set_ylabel("depth of the inter-tone null (dB)")
ax.set_title("(b) Only a longer record opens the null")
ax.legend(fontsize=8.5, loc="lower left")
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 2 — zero padding interpolates the peak; resolution is "
             "$2f_s/N$ and only $N$ changes that", fontsize=12.5, y=1.03)
theme.save(fig, "sol02_zero_padding.png", subdir="solutions")
print("\nSaved: assets/solutions/sol02_zero_padding.png")


# ==========================================================================
# Exercise 3 — ENBW measured, not quoted
# ==========================================================================
theme.exercise(3, "ENBW is the equivalent rectangular filter bandwidth")

# The claim to test: pass unit-PSD white noise through each window, read the
# average power in each DFT bin, and the ratios should be the ENBW ratios --
# Hann 1.5, Blackman 1.727.
#
# The subtlety that decides whether the measurement works is *what is divided
# out*. Let x[n] be white with variance sigma^2 and let w be the window. Then
#
#     E|X[k]|^2 = sigma^2 * sum_n w[n]^2          (X[k] = sum_n w[n]x[n]e^{-j...})
#
# So the raw bin power scales as sum(w^2) and its ratio to the rectangular
# window is 0.375 for Hann -- not 1.5. The windowed DFT that a spectrum
# estimator actually uses divides by the *coherent gain* first, so that a
# unit-amplitude on-bin sinusoid reads 1.0. That division is what makes the
# number come out as ENBW:
#
#     E[ (2|X[k]|/sum w)^2 ] = (4 sigma^2/N) * N sum(w^2)/(sum w)^2
#                           = (4 sigma^2/N) * ENBW
#
# and the ratio to the rectangular window is ENBW exactly.

SIGMA = 1.0
N_NOISE = 65536
WHITE = np.random.default_rng(7).standard_normal(N_NOISE) * SIGMA
BIN_NAMES = ["boxcar", "hann", "hamming", "blackman"]

print(f"\n  white noise, unit power spectral density, "
      f"{N_NOISE} samples ({WHITE.size // 2} bins)")
print(f"  bin power is read from the coherent-gain-normalised spectrum, so a "
      f"unit-amplitude\n  on-bin sinusoid reads 1.0 in every window")

enbw_rows = []
for name in BIN_NAMES:
    w = get_window(name, N_NOISE)
    X = np.fft.rfft(WHITE * w)
    cal = (2.0 * np.abs(X) / w.sum()) ** 2      # amplitude-calibrated power
    raw = np.abs(X) ** 2                         # no calibration at all
    p_cal = float(np.mean(cal[1:-1]))
    p_raw = float(np.mean(raw[1:-1]))
    enbw = float(N_NOISE * np.sum(w ** 2) / np.sum(w) ** 2)
    enbw_rows.append((name, enbw, p_cal, p_raw))

base_cal = enbw_rows[0][2]
base_raw = enbw_rows[0][3]
theme.table(
    [[f"{n:9s}", f"{e:7.4f}", f"{p:12.6f}", f"{p / base_cal:8.4f}",
      f"{pr:14.1f}", f"{pr / base_raw:8.4f}"]
     for n, e, p, pr in enbw_rows],
    ["window", "ENBW", "per-bin power", "ratio to boxcar", "raw bin power",
     "raw ratio"])
hann_row = enbw_rows[1]
blk_row = enbw_rows[3]
print(f"\n  the exercise predicts Hann/boxcar = 1.5 and Blackman/boxcar = 1.727")
print(f"  measured                   {hann_row[2] / base_cal:.4f} and "
      f"{blk_row[2] / base_cal:.4f}  (ENBW {hann_row[1]:.4f} and {blk_row[1]:.4f})")
print(f"  without the coherent-gain division the same data give "
      f"{hann_row[3] / base_raw:.4f} and {blk_row[3] / base_raw:.4f},")
print(f"  which is the ratio of the window energies (3/8 and 0.3046) and has "
      f"nothing to do with ENBW")

# Is the small residual gap estimator noise or bias? Sweep the record length: a
# mean of K independent bins has relative spread 1/sqrt(K), so if the deviation
# shrinks like that it was noise to begin with.
conv = []
for n in (4096, 16384, 65536, 262144):
    rng = np.random.default_rng(7)
    xw = rng.standard_normal(n)
    vals = []
    for name in BIN_NAMES:
        w = get_window(name, n)
        X = np.fft.rfft(xw * w)
        p = float(np.mean(((2.0 * np.abs(X) / w.sum()) ** 2)[1:-1]))
        vals.append(p)
    enb = [n * np.sum(get_window(nm, n) ** 2)
           / np.sum(get_window(nm, n)) ** 2 for nm in BIN_NAMES]
    conv.append((n, vals[1] / vals[0], enb[1], vals[3] / vals[0], enb[3]))

theme.table(
    [[f"{n:7d}", f"{n // 2:8d}", f"{h:8.4f}", f"{eh:8.4f}",
      f"{b:8.4f}", f"{eb:8.4f}"]
     for n, h, eh, b, eb in conv],
    ["N", "bins", "Hann ratio", "Hann ENBW", "Blackman ratio", "Blackman ENBW"])
print(f"\n  the gap closes as the record grows, so it was estimator noise: the "
      f"expected relative\n  spread of a mean of K exponential bins is "
      f"1/sqrt(K) = {1 / np.sqrt(4096 / 2):.4f} at N = 4096 and "
      f"{1 / np.sqrt(262144 / 2):.4f} at N = 262144")

fig, axes = plt.subplots(1, 2, figsize=(13.0, 4.6))

# (a) Per-bin noise power against the ENBW reference. The measured bars land on
# the references, and the ENBW number stops being a table entry.
ax = axes[0]
xs = np.arange(len(BIN_NAMES))
vals = [p / base_cal for _, _, p, _ in enbw_rows]
refs = [e / enbw_rows[0][1] for _, e, _, _ in enbw_rows]
ax.bar(xs - 0.19, vals, width=0.36, color=theme.C_MEASURED,
       label="measured per-bin power ratio")
ax.bar(xs + 0.19, refs, width=0.36, color=theme.C_TRUTH,
       label="ENBW (from the coefficients)")
for x, v in zip(xs - 0.19, vals):
    ax.annotate(f"{v:.3f}", xy=(x, v), xytext=(x, v + 0.03), ha="center",
                fontsize=8.5, color=theme.C_MEASURED)
for x, v in zip(xs + 0.19, refs):
    ax.annotate(f"{v:.3f}", xy=(x, v), xytext=(x, v + 0.03), ha="center",
                fontsize=8.5, color=theme.C_TRUTH)
ax.axhline(1.0, color=theme.C_AXIS, ls=":", lw=1.1)
ax.set_xticks(xs)
ax.set_xticklabels(BIN_NAMES, fontsize=9.5)
ax.set_ylim(0, 2.1)
ax.set_ylabel("power per bin, relative to the rectangular window")
ax.set_title(f"(a) Measured power ratio = ENBW ratio "
             f"({N_NOISE // 2} bins)")
ax.legend(fontsize=8.5, loc="upper left")
theme.style_axes(ax)
theme.panel_label(ax, "a")

# (b) The same ratio at four record lengths against the fixed ENBW reference:
# the estimate converges, which is what distinguishes "measured" from "fitted".
ax = axes[1]
ns = [c[0] for c in conv]
ax.semilogx(ns, [c[1] for c in conv], "o-", color=theme.C_MEASURED, lw=1.7,
            ms=7, label="Hann, measured")
ax.semilogx(ns, [c[3] for c in conv], "s-", color=theme.C_ESTIMATE, lw=1.7,
            ms=7, label="Blackman, measured")
ax.axhline(conv[0][2], color=theme.C_MEASURED, ls="--", lw=1.3,
           label=f"Hann ENBW = {conv[0][2]:.4f}")
ax.axhline(conv[0][4], color=theme.C_ESTIMATE, ls="--", lw=1.3,
           label=f"Blackman ENBW = {conv[0][4]:.4f}")
ax.annotate(f"{conv[0][1]:.3f} measured\nvs {conv[0][2]:.3f} exact",
            xy=(ns[0], conv[0][1]), xytext=(ns[0] * 1.15, 1.30), fontsize=8.5,
            color=theme.C_MEASURED,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_MEASURED, lw=1.0))
ax.annotate(f"{conv[-1][1]:.3f} measured\nvs {conv[-1][2]:.3f} exact",
            xy=(ns[-1], conv[-1][1]), xytext=(ns[-1] / 3.2, 1.32), fontsize=8.5,
            color=theme.C_MEASURED,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_MEASURED, lw=1.0))
ax.set_xticks(ns)
ax.set_xticklabels([f"{n}\n{n // 2} bins" for n in ns], fontsize=9)
ax.set_ylim(1.3, 1.9)
ax.set_xlabel("noise record length $N$")
ax.set_ylabel("power per bin, relative to the rectangular window")
ax.set_title("(b) The residual gap is estimator noise, not bias")
ax.legend(fontsize=8, loc="center right")
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 3 — ENBW is the width of a brick-wall filter passing the "
             "same white noise, and it is directly measurable",
             fontsize=12.5, y=1.03)
theme.save(fig, "sol02_enbw.png", subdir="solutions")
print("\nSaved: assets/solutions/sol02_enbw.png")

theme.banner("Article 02 exercise solutions complete")
