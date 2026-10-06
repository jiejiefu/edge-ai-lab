#!/usr/bin/env python3
"""Article 11 — exercise solutions.

Generates
    assets/solutions/sol11_snr_threshold.png  the SNR threshold for AR resolution
    assets/solutions/sol11_penalty.png        AIC vs BIC under two assumed N
    assets/solutions/sol11_breakdown.png      forcing a Levinson/Burg breakdown

Everything here reuses the article's own constants (FS, N_SHORT, F1, F2, F_MID,
NOISE_SHORT) and its own estimators, copied verbatim from
scripts/11_parametric_spectral_demo.py, so every number is directly comparable
with the article's own tables.

Every number quoted in solutions/11_solutions.md is printed here.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import lfilter

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

# ==========================================================================
# The article's constants and estimators, copied unchanged
# ==========================================================================
FS = 1000.0
NYQUIST = FS / 2
NFFT = 4096
EPS = 1e-12

N_SHORT = 64
F1, F2 = 100.0, 110.0
F_MID = 0.5 * (F1 + F2)            # 105 Hz, where the valley between the tones sits
NOISE_SHORT = 0.15
P_ORDER = 20                       # the order the article's resolution table quotes
RAYLEIGH = 2.0 * FS / N_SHORT      # 2 fs/N, the criterion article 02 measured
BIN = FS / N_SHORT


def biased_acf(x):
    """Biased autocorrelation r[0..N-1], divided by N rather than by N-k."""
    return np.correlate(x, x, mode="full")[x.size - 1:] / x.size


def unbiased_acf(x):
    """Unbiased autocorrelation r[0..N-1], divided by N-k.

    Included only because the exercise's constant-record argument is stated in
    terms of this one; the article's yule_walker uses the biased form.
    """
    return np.correlate(x, x, mode="full")[x.size - 1:] / np.arange(x.size, 0, -1)


def _refl_to_ar(refl):
    """Reflection coefficients -> AR coefficients of A(z) = 1 + sum a_k z^-k."""
    a = np.zeros(0)
    for m in range(1, len(refl) + 1):
        a_new = np.zeros(m)
        a_new[m - 1] = refl[m - 1]
        for j in range(m - 1):
            a_new[j] = a[j] + refl[m - 1] * a[m - 2 - j]
        a = a_new
    return a


def yule_walker(x, p, guard=1.0, acf=biased_acf, trace=None):
    """Yule-Walker via the Levinson-Durbin recursion, O(p^2).

    ``guard`` is the breakdown threshold on |k_m|; the exercise asks for it to be
    relaxed from 1.0 to 1.0000001. ``trace`` collects (m, k_m, E_{m-1}) per stage
    so the reflection coefficients can be plotted instead of guessed at.
    """
    r = acf(x)
    if p >= r.size:
        return None
    e = float(r[0])
    if not np.isfinite(e) or e <= 0:
        return None
    a = np.zeros(0)
    refl = []
    for m in range(1, p + 1):
        acc = r[m] + (float(np.dot(a, r[m - 1:0:-1])) if m > 1 else 0.0)
        # A relaxed guard can drive E_{m-1} to exactly 0, so the division below can
        # be 0/0. That is the point of the experiment rather than a mistake, so the
        # invalid-value warning is silenced here and the isfinite guard catches it.
        with np.errstate(invalid="ignore", divide="ignore"):
            k = -acc / e
        if trace is not None:
            trace.append((m, k, e))
        if not np.isfinite(k) or abs(k) >= guard:
            return None
        a_new = np.zeros(m)
        a_new[m - 1] = k
        for j in range(m - 1):
            a_new[j] = a[j] + k * a[m - 2 - j]
        a = a_new
        e *= (1.0 - k * k)
        refl.append(k)
    return a, e, np.array(refl)


def burg(x, p, guard=1.0, trace=None):
    """Burg: minimise the summed forward and backward prediction error.

    The AM-GM bound |2 f b / (f^2 + b^2)| <= 1 is exact in real arithmetic and is
    what makes stability "guaranteed by construction"; the exercise asks whether
    that survives in floating point, so ``trace`` is kept.
    """
    N = x.size
    if p >= N:
        return None
    f = np.asarray(x, dtype=float).copy()
    b = f.copy()
    refl = []
    for m in range(1, p + 1):
        ff = f[m:].copy()
        bb = b[:N - m].copy()
        den = float(ff @ ff) + float(bb @ bb)
        if den <= 0:
            return None
        k = 2.0 * float(ff @ bb) / den
        if trace is not None:
            trace.append((m, k, den))
        if not np.isfinite(k) or abs(k) >= guard:
            return None
        f[m:] = ff - k * bb
        b[:N - m] = bb - k * ff
        refl.append(k)
    refl = -np.array(refl)
    return _refl_to_ar(refl), refl


def predict_error_power(x, a):
    """In-sample AR prediction error power: e = A(z) x, a FIR multiply."""
    A = np.concatenate([[1.0], a])
    return float(np.mean(lfilter(A, [1.0], x)[a.size:] ** 2))


def model_psd(a, b, sigma2, n=NFFT):
    """One-sided PSD in units per Hz: 2 S_omega / fs, the normalisation the
    article derived rather than assumed."""
    f = np.linspace(0.0, NYQUIST, n)
    w = 2 * np.pi * f / FS
    A = np.ones_like(w, dtype=complex)
    for k, ak in enumerate(a, start=1):
        A += ak * np.exp(-1j * k * w)
    B = np.ones_like(w, dtype=complex)
    for k, bk in enumerate(b, start=1):
        B += bk * np.exp(-1j * k * w)
    S = sigma2 * (np.abs(B) ** 2) / (np.abs(A) ** 2 + EPS)
    return f, 2.0 * S / FS


def pole_radii(a):
    A = np.concatenate([[1.0], a])
    return np.sort(np.abs(np.roots(A)))[::-1]


# --- the article's resolution metric, verbatim in spirit ---------------------
def resolve_midpoint(x, a):
    """Peak positions either side of F_MID and the valley depth at F_MID.

    This is the metric behind the article's own resolution table, so it is what
    the SNR sweep has to use in order to reproduce -14.89 dB at NOISE_SHORT=0.15.
    """
    f, P = model_psd(a, np.zeros(0), predict_error_power(x, a))
    band1 = (f > F_MID - 10.5) & (f < F_MID - 0.5)
    band2 = (f > F_MID + 0.5) & (f < F_MID + 10.5)
    pk1 = float(f[band1][np.argmax(P[band1])])
    pk2 = float(f[band2][np.argmax(P[band2])])
    v1, v2 = float(P[band1].max()), float(P[band2].max())
    valley = float(P[np.argmin(np.abs(f - F_MID))])
    return dict(pk1=pk1, pk2=pk2, depth=theme.mag_db(valley / min(v1, v2)), f=f, P=P)


def resolve_two_peak(x, a, f_lo, f_hi):
    """Two-peak resolution metric that stays defined when the pair has merged.

    The midpoint metric needs the search bands to straddle two distinct peaks;
    once the separation is swept, they need to straddle the *requested* peaks, so
    the left and right half of a window around F_MID are searched independently and
    the valley is the minimum between the two maxima. A merged pair gives 0.00 dB,
    which is exactly the verdict wanted.
    """
    f, P = model_psd(a, np.zeros(0), predict_error_power(x, a))
    half = 0.5 * (f_hi - f_lo)
    W = max(12.0, half + 6.0)
    lo = (f >= F_MID - W) & (f <= F_MID)
    hi = (f >= F_MID) & (f <= F_MID + W)
    i1 = int(np.flatnonzero(lo)[np.argmax(P[lo])])
    i2 = int(np.flatnonzero(hi)[np.argmax(P[hi])])
    between = (f >= f[i1]) & (f <= f[i2])
    valley = float(P[between].min())
    ref = float(min(P[i1], P[i2]))
    return dict(pk1=float(f[i1]), pk2=float(f[i2]), sep=float(f[i2] - f[i1]),
                depth=theme.mag_db(valley / ref), f=f, P=P)


# --- the records -----------------------------------------------------------
np.random.seed(42)
T = np.arange(N_SHORT) / FS
NOISE = np.random.randn(N_SHORT)          # ONE realisation, scaled per level
SIG_SHORT = np.sin(2 * np.pi * F1 * T) + np.sin(2 * np.pi * F2 * T) \
    + NOISE_SHORT * NOISE
SIG_TEST = np.sin(2 * np.pi * F1 * T) + np.sin(2 * np.pi * F2 * T) \
    + NOISE_SHORT * np.random.randn(N_SHORT)


def record_at(sigma):
    """The article's two-tone record at an arbitrary noise level.

    The same noise vector is rescaled for every sigma, so the sweep isolates the
    SNR and does not confound it with a fresh noise draw.
    """
    return np.sin(2 * np.pi * F1 * T) + np.sin(2 * np.pi * F2 * T) + sigma * NOISE


print("=" * 74)
print("Article 11 — exercise solutions")
print("=" * 74)
print(f"fs = {FS:.0f} Hz, N = {N_SHORT}, tones at {F1:.0f}/{F2:.0f} Hz "
      f"({F2 - F1:.0f} Hz apart), article default NOISE_SHORT = {NOISE_SHORT}")
print(f"bin spacing fs/N = {BIN:.4f} Hz;  Rayleigh 2*fs/N = {RAYLEIGH:.4f} Hz")


# ==========================================================================
# Exercise 1 — sweep the SNR and find the resolution threshold
# ==========================================================================
theme.exercise(1, "the SNR threshold for AR resolution")

SWEEP_SIGMAS = [0.5, 0.3, 0.2, 0.15, 0.1, 0.05]
print("\n  the six noise levels the exercise asks for, Burg AR(%d):"
      % P_ORDER)
rows = []
for sigma in SWEEP_SIGMAS:
    x = record_at(sigma)
    a = burg(x, P_ORDER)[0]
    r = resolve_midpoint(x, a)
    rows.append((sigma, r))
    print(f"    sigma = {sigma:5.2f}  SNR = {20 * np.log10(1.0 / sigma):6.2f} dB  "
          f"peaks {r['pk1']:8.3f} / {r['pk2']:8.3f} Hz  "
          f"separation {r['pk2'] - r['pk1']:6.3f} Hz  "
          f"valley {r['depth']:+7.2f} dB")
theme.table([[f"{r[0]:.2f}", f"{20 * np.log10(1.0 / r[0]):.2f}", f"{r[1]['pk1']:.3f}",
              f"{r[1]['pk2']:.3f}", f"{r[1]['pk2'] - r[1]['pk1']:.3f}",
              f"{r[1]['depth']:+.2f}"] for r in rows],
            ["sigma", "SNR dB", "peak 1 Hz", "peak 2 Hz", "separ. Hz", "valley dB"])
print(f"  the article's own table quotes -14.89 dB at p = {P_ORDER}; "
      f"reproduced to {rows[3][1]['depth']:+.2f} dB.")

# Fine sweep to locate the threshold: the valley crossing 0 dB.
grid = np.arange(0.150, 0.301, 0.002)
fine = []
for s in grid:
    y = record_at(s)
    r = resolve_midpoint(y, burg(y, P_ORDER)[0])
    fine.append((float(s), r["depth"], r["pk2"] - r["pk1"]))
sigma_star = float("nan")
for (s0, d0, _), (s1, d1, _) in zip(fine, fine[1:]):
    if d0 <= 0.0 < d1:
        sigma_star = s0 + (s1 - s0) * (-d0) / (d1 - d0)
        break
print(f"\n  fine sweep in 0.002 steps of sigma: the valley crosses 0 dB at "
      f"sigma = {sigma_star:.4f},")
print(f"    i.e. SNR = {20 * np.log10(1.0 / sigma_star):.2f} dB. Above it the pair "
      f"is one blob;")
print(f"    below it the peaks jump apart within one step of the grid.")

# The peak split is a step, not a ramp. Locate it separately.
sigma_split = float("nan")
split_bracket = ("?", "?")
for (s0, _, g0), (s1, _, g1) in zip(fine, fine[1:]):
    if g0 > 8.0 >= g1:
        sigma_split = 0.5 * (s0 + s1)
        split_bracket = (g0, g1)
        break
print(f"  the measured peak separation is a STEP, not a ramp: it falls from "
      f"{split_bracket[0]:.3f} Hz to")
print(f"  {split_bracket[1]:.3f} Hz as sigma crosses {sigma_split:.4f}, so the two "
      f"thresholds agree to "
      f"{abs(20 * np.log10(1.0 / sigma_star) - 20 * np.log10(1.0 / sigma_split)):.2f} dB.")

# --- the 2 fs / N claim -----------------------------------------------------
# The exercise asserts the threshold "agrees exactly with the 2 fs / N Rayleigh
# criterion from article 02". That is a claim about frequency, so it needs a
# frequency measurement: sweep the tone separation at the article's own SNR and
# find the smallest separation AR(%d) can resolve.
SEPS = np.arange(1.0, 20.0 + 1e-9, 0.25)


def critical_separation(p=P_ORDER, sigma=NOISE_SHORT):
    """Smallest tone separation whose valley depth goes below 0 dB."""
    depths = []
    for s in SEPS:
        f_lo, f_hi = F_MID - 0.5 * s, F_MID + 0.5 * s
        y = (np.sin(2 * np.pi * f_lo * T) + np.sin(2 * np.pi * f_hi * T)
             + sigma * NOISE)
        m = resolve_two_peak(y, burg(y, p)[0], f_lo, f_hi)
        depths.append(m["depth"])
    depths = np.array(depths)
    below = np.flatnonzero(depths < 0.0)
    if below.size == 0:
        return float("nan"), depths
    i = int(below[0])
    if i == 0:
        return float(SEPS[0]), depths
    d0, d1 = depths[i - 1], depths[i]
    return float(SEPS[i - 1] + (SEPS[i] - SEPS[i - 1]) * d0 / (d0 - d1)), depths


crit20, _ = critical_separation(P_ORDER)
print(f"\n  Smallest separation AR({P_ORDER}) resolves at NOISE_SHORT = "
      f"{NOISE_SHORT}, N = {N_SHORT}:")
print(f"    critical separation   = {crit20:.2f} Hz  (valley depth crosses 0 dB)")
print(f"    as a fraction of fs/N = {crit20 / BIN:.3f} bin   (fs/N = {BIN:.4f} Hz)")
print(f"    as a fraction of 2fs/N = {crit20 / RAYLEIGH:.3f}    "
      f"(Rayleigh = {RAYLEIGH:.4f} Hz)")
print(f"    => the exercise's claim that this agrees with 2 fs / N is WRONG by a "
      f"factor {RAYLEIGH / crit20:.2f}:")
print(f"       AR({P_ORDER}) separates a pair {RAYLEIGH / crit20:.2f}x closer than the "
      f"Rayleigh criterion for the same record.")
print(f"    What agrees is the SCALING with record length, not the constant; and "
      f"what limits AR")
print(f"    is the pole-variance budget p vs N, which is why the critical "
      f"separation keeps")
print(f"    falling as p rises:")

ORDERS_SCAN = [12, 16, 20, 24, 28, 32]
sep_rows = []
for p in ORDERS_SCAN:
    c, _ = critical_separation(p)
    sep_rows.append((p, c))
    print(f"      p = {p:2d}  critical separation {c:6.2f} Hz = {c / BIN:5.3f} bin"
          f" = {c / RAYLEIGH:5.3f} Rayleigh   ({N_SHORT} / p = {N_SHORT / p:.1f} "
          f"samples per parameter)")
theme.table([[f"{r[0]:2d}", f"{r[1]:.2f}", f"{r[1] / BIN:.3f}", f"{r[1] / RAYLEIGH:.3f}",
              f"{N_SHORT / r[0]:.1f}"] for r in sep_rows],
            ["p", "crit. sep Hz", "in bins", "in Rayleigh", "N/p"])

fig, axes = plt.subplots(1, 3, figsize=(16.4, 5.0))

ax = axes[0]
# One point per sigma, sorted ascending, so the line is monotone on the log axis.
by_sigma = {round(r[0], 6): r[1]["depth"] for r in rows}
by_sigma.update({round(f[0], 6): f[1] for f in fine})
sig_plot = np.array(sorted(by_sigma))
dep_plot = np.array([by_sigma[k] for k in sig_plot])
ax.semilogx(sig_plot, dep_plot, lw=1.8, color=theme.C_MEASURED, zorder=3)
ax.axhline(0.0, color=theme.C_REFERENCE, lw=1.2, ls="-")
ax.axvspan(sigma_star, 0.62, color=theme.C_ERROR, alpha=0.06, zorder=0)
theme.mark_truth_line(ax, 0.0, "valley = 0 dB (merged)", color=theme.C_REFERENCE)
ax.axvline(sigma_star, color=theme.C_ERROR, ls="--", lw=1.5)
ax.annotate(f"threshold $\\sigma$ = {sigma_star:.4f}\n"
            f"SNR = {20 * np.log10(1.0 / sigma_star):.2f} dB",
            xy=(sigma_star, 0.0), xytext=(0.052, -6.0), fontsize=9,
            color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.1))
for sigma, r in rows:
    ax.plot([sigma], [r["depth"]], "o", ms=6.5, mfc="none", mew=1.7,
            color=theme.C_TRUTH, zorder=4)
    ax.annotate(f"{sigma:.2f}", xy=(sigma, r["depth"]),
                xytext=(0, -16), textcoords="offset points", fontsize=8.2,
                ha="center", color=theme.C_TRUTH, zorder=4)
ax.set_xlim(0.045, 0.62)
ax.set_ylim(-52, 4)
ax.set_xlabel("noise level $\\sigma_{short}$  (the sweep runs right to left)")
ax.set_ylabel("valley depth at 105 Hz (dB)")
ax.set_title("(a) AR(%d) resolution switches on at one SNR,\n"
             "it does not fade" % P_ORDER)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
for sigma, col, tag in ((0.5, theme.C_ERROR, "merged"),
                        (NOISE_SHORT, theme.C_TRUTH, "article default"),
                        (0.05, theme.C_MEASURED, "clean")):
    y = record_at(sigma)
    m = resolve_midpoint(y, burg(y, P_ORDER)[0])
    f, P = m["f"], m["P"]
    win = (f >= 84.0) & (f <= 126.0)
    ax.semilogy(f[win], P[win] / P[win].max(), lw=1.7, color=col,
                label=f"$\\sigma$ = {sigma:.2f}  (SNR {20 * np.log10(1.0 / sigma):.1f} dB), "
                      f"valley {m['depth']:+.1f} dB")
ax.axvline(F_MID, color=theme.C_AXIS, ls=":", lw=1.3)
for f0 in (F1, F2):
    ax.axvline(f0, color=theme.C_AXIS, ls="-.", lw=1.0)
ax.annotate(f"{F_MID:.0f} Hz, where the\nvalley is measured", xy=(F_MID, 0.02),
            xytext=(88.0, 1.5e-3), fontsize=8.5, color=theme.C_AXIS,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_AXIS, lw=1.0))
ax.set_xlim(84.0, 126.0)
ax.set_ylim(1e-3, 6)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("PSD / its own maximum")
ax.set_title("(b) The same model order at three SNRs")
ax.legend(loc="upper left", fontsize=8.0)
theme.style_axes(ax, grid="both")
theme.panel_label(ax, "b")

ax = axes[2]
ps = [r[0] for r in sep_rows]
cs = [r[1] for r in sep_rows]
ax.plot(ps, cs, marker="o", ms=7, lw=1.9, color=theme.C_ESTIMATE,
        label="measured critical separation")
theme.mark_truth_line(ax, BIN, f"$f_s/N$ = {BIN:.2f} Hz (grid spacing)",
                      color=theme.C_TRUTH)
theme.mark_truth_line(ax, RAYLEIGH, f"$2f_s/N$ = {RAYLEIGH:.2f} Hz (Rayleigh)",
                      color=theme.C_ERROR)
for p, c in zip(ps, cs):
    ax.annotate(f"{c:.2f}", xy=(p, c), xytext=(0, -14),
                textcoords="offset points", fontsize=8.2, ha="center",
                color=theme.C_ESTIMATE)
ax.set_ylim(0, 36)
ax.set_xticks(ORDERS_SCAN)
ax.set_xlabel("model order p")
ax.set_ylabel("critical separation (Hz)")
ax.set_title("(c) AR beats the Rayleigh criterion;\nit is the variance budget that stops it")
ax.legend(loc="upper right", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle(f"Exercise 1 — sweeping the SNR turns 'how close can AR resolve?' into a "
             f"measured threshold: {20 * np.log10(1.0 / sigma_star):.2f} dB",
             fontsize=12.5, y=1.04)
theme.save(fig, "sol11_snr_threshold.png", subdir="solutions")
print("\nSaved: assets/solutions/sol11_snr_threshold.png")


# ==========================================================================
# Exercise 2 — two penalties on the same problem
# ==========================================================================
theme.exercise(2, "AIC versus BIC under two assumed record lengths")

P_ORDERS = np.arange(1, 33)
NOISE_VAR = NOISE_SHORT ** 2
N_FICTION = 1000

sweep = []
for p in P_ORDERS:
    a = burg(SIG_SHORT, int(p))[0]
    s2_in = predict_error_power(SIG_SHORT, a)
    s2_out = predict_error_power(SIG_TEST, a)
    sweep.append(dict(p=int(p), s2_in=s2_in, s2_out=s2_out))

for r in sweep:
    n = float(N_SHORT)
    r["aic64"] = n * np.log(r["s2_in"]) + 2 * r["p"]
    r["bic64"] = n * np.log(r["s2_in"]) + r["p"] * np.log(n)
    r["aic1k"] = float(N_FICTION) * np.log(r["s2_in"]) + 2 * r["p"]
    r["bic1k"] = float(N_FICTION) * np.log(r["s2_in"]) + r["p"] * np.log(N_FICTION)


def argmin(key):
    return min(sweep, key=lambda r: r[key])["p"]


p_aic64, p_bic64 = argmin("aic64"), argmin("bic64")
p_aic1k, p_bic1k = argmin("aic1k"), argmin("bic1k")
p_out = min(sweep, key=lambda r: r["s2_out"])["p"]
best_out = min(r["s2_out"] for r in sweep)


def s2_at(rows_, p_):
    """Held-out error at a given order."""
    return next(r["s2_out"] for r in rows_ if r["p"] == p_)

print(f"\n  AIC(p) = N ln sigma_p^2 + 2p, BIC(p) = N ln sigma_p^2 + p ln N, "
      f"p = 1..32")
print(f"  the real record has N = {N_SHORT}; the fiction assumes N = {N_FICTION} "
      f"with the SAME sigma_p^2")
print(f"\n{'p':>3}{'sigma2 in':>12}{'sigma2 out':>12}{'AIC 64':>10}{'BIC 64':>10}"
      f"{'AIC 1000':>11}{'BIC 1000':>11}{'gain g_p':>11}")
gain = np.array([-np.log(r["s2_in"] / sweep[i - 1]["s2_in"])
                 if i else 0.0 for i, r in enumerate(sweep)])
for i, r in enumerate(sweep):
    g = f"{gain[i]:11.5f}" if i else " " * 11
    print(f"{r['p']:>3}{r['s2_in']:>12.6f}{r['s2_out']:>12.6f}"
          f"{r['aic64']:>10.2f}{r['bic64']:>10.2f}{r['aic1k']:>11.2f}"
          f"{r['bic1k']:>11.2f}{g}")
print(f"\n  argmin AIC  N = {N_SHORT:4d} -> p = {p_aic64};   "
      f"N = {N_FICTION} -> p = {p_aic1k}")
print(f"  argmin BIC  N = {N_SHORT:4d} -> p = {p_bic64};   "
      f"N = {N_FICTION} -> p = {p_bic1k}")
print(f"  held-out minimum                        -> p = {p_out} "
      f"({best_out:.6f})")
print(f"  The exercise's prediction is confirmed: AIC's minimiser does not move "
      f"at all")
print(f"  ({p_aic64} -> {p_aic1k}) while BIC's moves from {p_bic64} to {p_bic1k}.")

# Why AIC does not move: the per-step criterion increment is 2 - N g_p, so AIC
# keeps descending while g_p > 2/N. The gain profile jumps from large positive to
# clearly negative across p = 30, and both thresholds sit inside that jump.
g30 = gain[29]
g31 = gain[30]
print(f"\n  mechanism. The criterion increment when p-1 -> p is")
print(f"      d(AIC) = 2 - N g_p ,   d(BIC) = ln N - N g_p ,   "
      f"g_p = ln(sigma_{{p-1}}^2 / sigma_p^2)")
print(f"    so a criterion keeps descending while g_p > 2/N (AIC) or > ln N / N "
      f"(BIC).")
print(f"    the two thresholds are 2/{N_SHORT} = {2.0 / N_SHORT:.5f} and "
      f"2/{N_FICTION} = {2.0 / N_FICTION:.5f} for AIC,")
print(f"    and ln({N_SHORT})/{N_SHORT} = {np.log(N_SHORT) / N_SHORT:.5f} and "
      f"ln({N_FICTION})/{N_FICTION} = {np.log(N_FICTION) / N_FICTION:.5f} for BIC.")
print(f"    measured gains: g_30 = {g30:+.5f}, g_31 = {g31:+.5f}.")
print(f"    Both AIC thresholds fall between those two values, so both AIC curves "
      f"turn at the")
print(f"    same p = {p_aic64} -- not because AIC ignores N, but because the gain "
      f"profile leaps")
print(f"    over both thresholds in one step. Each BIC threshold is "
      f"{np.log(N_SHORT) / N_SHORT / (2.0 / N_SHORT):.2f}x (N = {N_SHORT}) and "
      f"{np.log(N_FICTION) / N_FICTION / (2.0 / N_FICTION):.2f}x (N = {N_FICTION})")
print(f"    the matching AIC one, so the fictitious N = {N_FICTION} threshold is "
      f"small enough for even")
print(f"    the weak steps to keep paying, and BIC runs all the way to "
      f"p = {p_bic1k}.")

theme.table(
    [[f"{N_SHORT}", f"{p_aic64}", f"{p_bic64}",
      f"{s2_at(sweep, p_bic64):.6f}", f"{20 * np.log10(s2_at(sweep, p_bic64) / best_out):+.2f}"],
     [f"{N_FICTION} (fiction)", f"{p_aic1k}", f"{p_bic1k}",
      f"{s2_at(sweep, p_aic1k):.6f}", f"{20 * np.log10(s2_at(sweep, p_aic1k) / best_out):+.2f}"],
     [f"held-out optimum", f"{p_out}", "-", f"{best_out:.6f}", "+0.00"]],
    ["assumed N", "AIC picks", "BIC picks", "held-out error there", "penalty dB"])


print(f"\n  what the criteria actually cost on unseen data:")
print(f"    p = {p_out:2d}  held-out optimum    {best_out:.6f}   1.00x   "
      f"+0.00 dB   <- the only measurement")
print(f"    p = {p_aic1k:2d}  AIC, either N        {s2_at(sweep, p_aic1k):.6f}   "
      f"{s2_at(sweep, p_aic1k) / best_out:.2f}x   "
      f"{20 * np.log10(s2_at(sweep, p_aic1k) / best_out):+.2f} dB   (over-fits)")
print(f"    p = {p_bic1k:2d}  BIC, N = {N_FICTION:<4d}     "
      f"{s2_at(sweep, p_bic1k):.6f}   {s2_at(sweep, p_bic1k) / best_out:.2f}x   "
      f"{20 * np.log10(s2_at(sweep, p_bic1k) / best_out):+.2f} dB   (over-fits)")
print(f"    p = {p_bic64:2d}  BIC, the real N      {s2_at(sweep, p_bic64):.6f}   "
      f"{s2_at(sweep, p_bic64) / best_out:.2f}x   "
      f"{20 * np.log10(s2_at(sweep, p_bic64) / best_out):+.2f} dB   (under-fits)")
print(f"    noise variance, for scale: {NOISE_VAR:.5f}")
print(f"  Both criteria are wrong, in OPPOSITE directions, and by almost exactly "
      f"the same")
print(f"  amount: BIC under-fits at p = {p_bic64} ({s2_at(sweep, p_bic64) / best_out:.2f}x "
      f"worse), AIC over-fits at p = {p_aic1k} "
      f"({s2_at(sweep, p_aic1k) / best_out:.2f}x worse).")
print(f"  Neither is 'the better criterion'; the held-out minimum is the only one "
      f"of the")
print(f"  three numbers that is a measurement rather than a penalty.")

fig, axes = plt.subplots(1, 3, figsize=(16.4, 5.0))
ps = [r["p"] for r in sweep]

ax = axes[0]
for key, lab, col, ls in (("aic64", f"AIC, N = {N_SHORT}", theme.C_MEASURED, "-"),
                          ("aic1k", f"AIC, N = {N_FICTION} (fiction)",
                           theme.C_MEASURED, "--"),
                          ("bic64", f"BIC, N = {N_SHORT}", theme.C_ERROR, "-"),
                          ("bic1k", f"BIC, N = {N_FICTION} (fiction)",
                           theme.C_ERROR, "--")):
    vals = np.array([r[key] for r in sweep])
    ax.plot(ps, vals - vals.min(), lw=1.7, color=col, ls=ls, label=lab)
for p_sel, col, lab, dy, ha, dx in (
        (p_aic64, theme.C_MEASURED, f"AIC -> {p_aic64} (both N)", 76.0, "right", -1.0),
        (p_bic64, theme.C_ERROR, f"BIC -> {p_bic64}", 76.0, "left", 1.0),
        (p_bic1k, theme.C_ESTIMATE, f"BIC -> {p_bic1k}", 66.0, "left", 1.0)):
    ax.axvline(p_sel, color=col, ls=":", lw=1.4)
    ax.annotate(lab, xy=(p_sel, dy), xytext=(p_sel + dx, dy), fontsize=8.2,
                color=col, ha=ha)
ax.axhline(0.0, color=theme.C_AXIS, lw=1.0)
ax.set_xlim(1, 32)
ax.set_ylim(-3, 82)
ax.set_xlabel("model order p")
ax.set_ylabel("criterion - its own minimum")
ax.set_title("(a) AIC stands still, BIC moves %d -> %d\nwhen $N$ is pretended "
             "to be %d" % (p_bic64, p_bic1k, N_FICTION))
ax.legend(loc="upper left", fontsize=7.8)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
ax.plot(ps[1:], gain[1:], marker="o", ms=3.5, lw=1.4, color=theme.C_ESTIMATE,
        label="measured $g_p$")
for val, col, lab in ((2.0 / N_SHORT, theme.C_MEASURED,
                       f"AIC threshold 2/{N_SHORT} = {2.0 / N_SHORT:.5f}"),
                      (2.0 / N_FICTION, theme.C_MEASURED,
                       f"AIC threshold 2/{N_FICTION} = {2.0 / N_FICTION:.5f}"),
                      (np.log(N_SHORT) / N_SHORT, theme.C_ERROR,
                       f"BIC threshold ln({N_SHORT})/{N_SHORT} = {np.log(N_SHORT) / N_SHORT:.5f}"),
                      (np.log(N_FICTION) / N_FICTION, theme.C_ESTIMATE,
                       f"BIC threshold ln({N_FICTION})/{N_FICTION} = {np.log(N_FICTION) / N_FICTION:.5f}")):
    ax.axhline(val, color=col, ls="--", lw=1.2, label=lab)
ax.set_yscale("symlog", linthresh=1e-3)
ax.set_xlim(1, 32)
ax.set_xlabel("model order p")
ax.set_ylabel("$g_p = \\ln(\\sigma^2_{p-1}/\\sigma^2_p)$")
ax.set_title("(b) Why: a threshold comparison with $g_p$")
ax.legend(loc="upper right", fontsize=7.4, ncol=1)
ax.annotate(f"$g_{{30}}$ = {g30:+.4f}, $g_{{31}}$ = {g31:+.4f}:\n"
            f"both AIC thresholds sit between these two,\n"
            f"which is why both AIC curves turn at the same $p$",
            xy=(30.4, 0.01), xytext=(13.5, -0.030), fontsize=8.2,
            color=theme.C_REFERENCE, ha="left",
            arrowprops=dict(arrowstyle="-|>", color=theme.C_REFERENCE, lw=1.0))
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[2]
ax.semilogy(ps, np.array([r["s2_in"] for r in sweep]), lw=2.0,
            color=theme.C_REFERENCE, label="in-sample (monotone, selects nothing)")
ax.semilogy(ps, np.array([r["s2_out"] for r in sweep]), lw=1.9, marker="o", ms=3.5,
            color=theme.C_ERROR, label="held out")
theme.mark_truth_line(ax, NOISE_VAR, f"noise variance {NOISE_VAR:.2f}",
                      color=theme.C_TRUTH)
for p_sel, col, lab, yy in ((p_out, theme.C_TRUTH, f"held-out min $p$ = {p_out}", 0.30),
                            (p_aic1k, theme.C_MEASURED, f"AIC -> {p_aic1k}", 0.45),
                            (p_bic64, theme.C_ERROR, f"BIC -> {p_bic64}", 0.60)):
    ax.axvline(p_sel, color=col, ls=":", lw=1.4)
    ax.annotate(f"{lab}\n{s2_at(sweep, p_sel):.4f}",
                xy=(p_sel, yy), xytext=(p_sel - 0.8, yy), fontsize=8.0,
                color=col, ha="right")
ax.set_xlim(1, 32)
ax.set_ylim(8e-3, 1.2)
ax.set_xlabel("model order p")
ax.set_ylabel("prediction error power")
ax.set_title("(c) Both criteria land ~1.5x above\nthe held-out minimum, on "
             "either side of it")
ax.legend(loc="lower left", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle(r"Exercise 2 — only the penalty differs: AIC's $2p$ has no $N$ in it, "
             r"BIC's $p\ln N$ does", fontsize=12.5, y=1.06)
theme.save(fig, "sol11_penalty.png", subdir="solutions")
print("\nSaved: assets/solutions/sol11_penalty.png")


# ==========================================================================
# Exercise 3 — force a breakdown and check the guard
# ==========================================================================
theme.exercise(3, "forcing a Levinson/Burg breakdown")

print(f"\n  (a) a very high order on the {N_SHORT}-sample record")
print(f"      {'p':>4}{'Burg':>10}{'max |k|':>14}{'at stage m':>13}"
      f"{'Yule-Walker':>14}{'max |k|':>14}")
hi_rows = []
hi_trace = {}
for p in (32, 48, 56, 60, 62, 63, 64):
    tb, tw = [], []
    bu = burg(SIG_SHORT, p, trace=tb)
    yw = yule_walker(SIG_SHORT, p, trace=tw)
    hi_trace[p] = (tb, tw)
    kb = max(abs(k) for _, k, _ in tb) if tb else float("nan")
    kw = max(abs(k) for _, k, _ in tw) if tw else float("nan")
    mb = max(tb, key=lambda t: abs(t[1]))[0] if tb else 0
    hi_rows.append((p, bu is not None, kb, mb, yw is not None, kw))
    print(f"      {p:>4}{'accepted' if bu else 'REFUSED':>10}{kb:>14.9f}{mb:>13d}"
          f"{'accepted' if yw else 'REFUSED':>14}{kw:>14.9f}")
print(f"      Burg's reflection coefficient SATURATES at "
      f"{max(r[2] for r in hi_rows):.6f} and never approaches 1:")
print(f"      |k_m| = |2 sum f b / sum(f^2 + b^2)| <= 1 by the AM-GM inequality, "
      f"with equality only")
print(f"      when f = +/- b sample by sample, which noise never arranges. The "
      f"exercise's")
print(f"      expectation that |k_m| approaches 1 at p = {hi_rows[3][0]} does NOT "
      f"happen on this record:")
print(f"      at p = {hi_rows[3][0]} the largest is {hi_rows[3][2]:.9f}. The only "
      f"refusal is p >= N = {N_SHORT},")
print(f"      which is the p >= N guard, not the |k| guard.")

print(f"\n  (b) the constant record x[n] = 1, N = {N_SHORT}")
CONST = np.ones(N_SHORT)
rb, ru = biased_acf(CONST), unbiased_acf(CONST)
print(f"      biased   r[0..3] = {np.array2string(rb[:4], precision=6)}  -> "
      f"k_1 = {-rb[1] / rb[0]:+.6f}")
print(f"      unbiased r[0..3] = {np.array2string(ru[:4], precision=6)}  -> "
      f"k_1 = {-ru[1] / ru[0]:+.6f}")
print(f"      The exercise states r[0] = c^2 and r[k] = c^2 for every k. That is "
      f"true of the")
print(f"      UNBIASED estimator r[k] = (1/(N-k)) sum x[n] x[n+k], where r[k] = c^2")
print(f"      exactly. It is FALSE of the BIASED estimator the article's "
      f"yule_walker() uses,")
print(f"      which gives r[k] = c^2 (N-k)/N = "
      f"{rb[1]:.6f} c^2 at k = 1 -- so the Toeplitz matrix is not rank 1:")


def toeplitz_min_eig(r, n=6):
    M = np.array([[r[abs(i - j)] for j in range(n)] for i in range(n)])
    return float(np.linalg.eigvalsh(M)[0])


print(f"      smallest eigenvalue of the leading 6x6 Toeplitz block: "
      f"biased {toeplitz_min_eig(rb):.6f}, unbiased {toeplitz_min_eig(ru):.2e}")
t_b, t_u, t_bg = [], [], []
yw_b = yule_walker(CONST, 20, acf=biased_acf, trace=t_b)
yw_u = yule_walker(CONST, 20, acf=unbiased_acf, trace=t_u)
bu_c = burg(CONST, 20, trace=t_bg)
print(f"      Yule-Walker, biased ACF (the article's own): accepted = "
      f"{yw_b is not None}, "
      f"a_1 = {yw_b[0][0]:+.6f}, max pole radius = {pole_radii(yw_b[0])[0]:.9f}")
print(f"      Yule-Walker, unbiased ACF: REFUSED at m = {len(t_u)}, with "
      f"k_1 = {t_u[0][1]:+.17g}")
print(f"      Burg: REFUSED at m = {len(t_bg)}, with "
      f"k_1 = {t_bg[0][1]:+.17g} exactly")
print(f"      So the exercise's claim holds for the unbiased ACF and for Burg, and "
      f"fails for the")
print(f"      biased ACF. The reason is the one the article itself states: "
      f"dividing by N")
print(f"      rather than N-k keeps the Toeplitz matrix positive definite, which "
      f"is exactly what")
print(f"      keeps the Levinson recursion numerically safe. The biased estimator "
      f"is not a")
print(f"      sloppy version of the unbiased one -- it is the stabilised version.")

print(f"\n  (c) relaxing the guard from |k| >= 1.0 to |k| >= 1.0000001")
for guard in (1.0, 1.0000001):
    tu = []
    yw_ru = yule_walker(CONST, 20, acf=unbiased_acf, guard=guard, trace=tu)
    tbg = []
    bu_rg = burg(CONST, 20, guard=guard, trace=tbg)
    tail = f"last k = {tu[-1][1]:+.3g}" if yw_ru is None else \
        f"max pole radius = {pole_radii(yw_ru[0])[0]:.9f}"
    tailb = f"refused at m = {len(tbg)}" if bu_rg is None else \
        f"max pole radius = {pole_radii(bu_rg[0])[0]:.9f}"
    print(f"      guard {guard:.7f}:  YW (unbiased ACF) refused = {yw_ru is None}"
          f"  [{tail}];   Burg refused = {bu_rg is None}  [{tailb}]")
print(f"      Neither relaxation emits a nearly singular model: Yule-Walker hits "
      f"0/0 = nan at")
print(f"      stage 2 (E_1 = E_0 (1 - k_1^2) = 0 exactly) and Burg's two error "
      f"arrays collapse")
print(f"      to zero, so its denominator is exactly 0. The estimate is refused "
      f"either way.")
print(f"      So the exercise's third step does not do what it expects. The real "
      f"hazard is")
print(f"      elsewhere, and it does not need the guard relaxed at all:")

PERTURB = [1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7, 1e-8, 1e-9, 1e-10, 1e-11]
np.random.seed(7)
pert_rows = []
for delta in PERTURB:
    y = 1.0 + delta * np.random.randn(N_SHORT)
    tp = []
    res = burg(y, 20, guard=1.0, trace=tp)
    mk = max(abs(k) for _, k, _ in tp)
    pr = pole_radii(res[0])[0] if res is not None else float("nan")
    tw2 = []
    yw_p = yule_walker(y, 20, guard=1.0, trace=tw2)
    prw = pole_radii(yw_p[0])[0] if yw_p is not None else float("nan")
    pert_rows.append((delta, mk, pr, prw))
    print(f"      x = 1 + {delta:.0e}*noise:  Burg max |k| = {mk:.17f}, "
          f"max pole radius = {pr:.17f}  "
          f"{'OUTSIDE the unit circle' if pr > 1.0 else 'inside'}"
          f"   |   YW max pole radius = {prw:.9f}")
outside = [r for r in pert_rows if r[2] > 1.0]
print(f"      With the guard left at the strict |k| >= 1.0, Burg still ACCEPTS "
      f"every one of these")
print(f"      records, and for {len(outside)} of the {len(pert_rows)} levels the "
      f"returned model has a pole radius OUTSIDE")
print(f"      the unit circle (delta = "
      f"{', '.join(f'{r[0]:.0e}' for r in outside)}; worst "
      f"{max(r[2] for r in outside) - 1.0:.2e} outside).")
print(f"      Note which ones: 1e-9 lands INSIDE while 1e-10 and 1e-11 land "
      f"OUTSIDE. The sign of the")
print(f"      excursion is decided by rounding, not by the data, which is the "
      f"whole point.")
print(f"      The guard checks the reflection coefficient; the instability lives "
      f"in the pole")
print(f"      radius. Checking |k_m| < 1 is necessary and not sufficient, and the "
      f"gap between")
print(f"      the two is one ulp wide. So Burg's stability is guaranteed by "
      f"construction in real")
print(f"      arithmetic and by luck in floating point -- which is also why "
      f"Yule-Walker needs the")
print(f"      biased ACF: its pole radii never exceed "
      f"{max(r[3] for r in pert_rows):.6f} at any of these levels.")

fig, axes = plt.subplots(1, 3, figsize=(16.4, 5.0))

ax = axes[0]
P_HI = 60
stages = np.arange(1, P_HI + 1)
ks = np.array([abs(k) for _, k, _ in hi_trace[P_HI][0]])
kw_trace = np.array([abs(k) for _, k, _ in hi_trace[P_HI][1]])
ax.plot(stages, ks, marker="o", ms=3.0, lw=1.5, color=theme.C_MEASURED,
        label=f"Burg $|k_m|$, p = {P_HI}")
ax.plot(stages, kw_trace, lw=1.3, color=theme.C_TRUTH, ls="--",
        label=f"Yule-Walker $|k_m|$, p = {P_HI}")
theme.mark_truth_line(ax, 1.0, "the guard: |k| >= 1 is refused", color=theme.C_ERROR)
theme.mark_truth_line(ax, max(ks), f"measured ceiling {max(ks):.6f}",
                      color=theme.C_AXIS)
ax.annotate(f"Burg's ceiling is {max(ks):.6f},\n"
            f"{1.0 / max(ks):.2f}x short of the guard",
            xy=(stages[int(np.argmax(ks))], max(ks)), xytext=(4, 0.62),
            fontsize=9, color=theme.C_MEASURED,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_MEASURED, lw=1.1))
ax.set_ylim(0, 1.08)
ax.set_xlabel("recursion stage m")
ax.set_ylabel("$|k_m|$")
ax.set_title(f"(a) On this record |k_m| never gets near 1,\nso the |k| guard is "
             f"never what fires")
ax.legend(loc="lower right", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
kk = np.arange(0, 13)
ax.plot(kk, ru[kk], marker="s", ms=6, lw=2.0, color=theme.C_TRUTH,
        label=f"unbiased: $r[k] = c^2$ for every $k$, $k_1$ = {-ru[1] / ru[0]:+.6f}")
ax.plot(kk, rb[kk], marker="o", ms=6, lw=2.0, color=theme.C_ERROR,
        label=f"biased (the article's): $r[k] = c^2(N-k)/N$, $k_1$ = "
              f"{-rb[1] / rb[0]:+.6f}")
theme.mark_truth_line(ax, 1.0, "the rank-1 claim: $r[k] = c^2$", color=theme.C_TRUTH)
ax.set_xlim(-0.6, 12.6)
ax.set_ylim(0.80, 1.06)
ax.set_xlabel("lag k")
ax.set_ylabel(r"$r[k]$ for the record $x[n] \equiv 1$")
ax.set_title("(b) The rank-1 argument holds only for\nthe UNBIASED autocorrelation")
ax.legend(loc="upper right", fontsize=8.0)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[2]
ds = np.array([r[0] for r in pert_rows])
exc = np.array([r[2] - 1.0 for r in pert_rows])
for d, e in zip(ds, exc):
    ax.semilogx([d], [max(e, 0.0)], marker="o", ms=8, zorder=3,
                color=theme.C_ERROR if e > 0 else theme.C_TRUTH)
ax.axhline(0.0, color=theme.C_REFERENCE, lw=1.4)
ax.axhline(np.finfo(float).eps, color=theme.C_AXIS, ls="--", lw=1.2)
ax.annotate("one ulp = $2.220\\times10^{-16}$", xy=(2e-2, np.finfo(float).eps),
            xytext=(2e-9, 6e-16), fontsize=8.2, color=theme.C_AXIS)
ax.annotate("red = the pole sits OUTSIDE the unit circle,\n"
            "and the guard accepted every one of these",
            xy=(ds[7], exc[7]), xytext=(2e-6, 4.3e-15), fontsize=8.4,
            color=theme.C_ERROR, ha="left",
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.0))
ax.text(0.30, 0.58,
        f"green = pole inside the circle (plotted at 0)\n"
        f"Yule-Walker on the same records: outermost pole\n"
        f"radius {max(r[3] for r in pert_rows):.6f} at every $\\delta$.",
        transform=ax.transAxes, fontsize=8.4, color=theme.C_TRUTH, va="bottom")
ax.set_ylim(-7e-16, 5.6e-15)
ax.set_xlabel("perturbation $\\delta$ in $x[n] = 1 + \\delta\\,\\xi[n]$")
ax.set_ylabel("outermost pole radius $- 1$")
ax.set_title("(c) The guard passed every one of these;\nthe pole radius is what "
             "crosses")
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle("Exercise 3 — a breakdown guard that checks |k_m| is necessary, not "
             "sufficient: the pole radius is what actually has to be checked",
             fontsize=12.5, y=1.04)
theme.save(fig, "sol11_breakdown.png", subdir="solutions")
print("\nSaved: assets/solutions/sol11_breakdown.png")

theme.banner("Article 11 exercise solutions complete")