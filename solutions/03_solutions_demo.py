#!/usr/bin/env python3
"""Article 03 — exercise solutions.

Generates
    assets/solutions/sol03_linear_phase.png   symmetry is alignment, not values
    assets/solutions/sol03_fir_tradeoff.png   order is a resource an FIR pays for
    assets/solutions/sol03_circular.png       circular convolution wraps the tail

Every number quoted in solutions/03_solutions.md is printed here.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from numpy.fft import irfft, rfft
from scipy.signal import butter, firwin, freqz, group_delay

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

FS = 1000.0
CUTOFF = 20.0
TAPS = 257                       # the article's FIR length: odd, so the delay
                                 # (M-1)/2 = 128 samples is exactly integral


# ==========================================================================
# Exercise 1 — what breaks linear phase, and what puts it back
# ==========================================================================
theme.exercise(1, "linear phase is coefficient alignment, not coefficient values")

# The article states the condition and measures its consequence: a causal FIR is
# linear phase exactly when h[n] = +/- h[M-1-n], and then the group delay is
# (M-1)/2 samples at every frequency. Its printout of a group-delay spread of
# 2.0e-10 samples over 1-400 Hz is the eight-point measurement, and it is
# reproduced here digit for digit so the two documents agree.
#
# The exercise then adds 0.01 to the LAST tap. Two things have to be separated:
#
#   1. The passband ripple. This is the real, physical damage: the delay is no
#      longer constant where the filter actually passes signal.
#   2. The behaviour outside the passband. A 257-tap low-pass has |H| down at
#      -25 to -40 dB by 20-26 Hz, and the phase of a quantity that small is
#      mostly numerical noise, so its derivative is enormous and meaningless.
#      Reporting a 366-sample "group delay" there is reporting noise.
#
# So every group delay below is measured twice: on the article's eight-point
# 1-400 Hz list, and on a dense grid over the 1-20 Hz passband only.

W8 = np.array([1.0, 5.0, 10.0, 20.0, 50.0, 100.0, 200.0, 400.0])
WP = np.linspace(1.0, 20.0, 2000)
WD = np.linspace(1.0, 400.0, 2000)

H0 = firwin(TAPS, CUTOFF, fs=FS)
H_BROKEN = H0.copy()
H_BROKEN[-1] += 0.01
H_RESYM = H0.copy()
H_RESYM[0] += 0.01
H_RESYM[-1] += 0.01


def gd_report(hh, label: str) -> dict:
    """Group delay of ``hh`` on both grids, plus the response that produced it."""
    _, g8 = group_delay((hh, [1.0]), w=W8, fs=FS)
    _, gp = group_delay((hh, [1.0]), w=WP, fs=FS)
    _, gd = group_delay((hh, [1.0]), w=WD, fs=FS)
    w, H = freqz(hh, worN=2000, fs=FS)
    i_lo, i_hi = int(np.argmin(gd)), int(np.argmax(gd))
    rep = {
        "label": label,
        "h": hh,
        "mean8": float(g8.mean()),
        "spread8": float(g8.max() - g8.min()),
        "mean_pb": float(gp.mean()),
        "pp_pb": float(gp.max() - gp.min()),
        "rms_pb": float(np.std(gp - gp.mean())),
        "full_pp": float(gd.max() - gd.min()),
        "lo_at": (float(WD[i_lo]), float(np.abs(H[i_lo]))),
        "hi_at": (float(WD[i_hi]), float(np.abs(H[i_hi]))),
        "sum_h": float(hh.sum()),
    }
    print(f"\n  {label}")
    print(f"    8 points, 1-400 Hz : mean {rep['mean8']:9.4f} samples, spread "
          f"{rep['spread8']:.3e}")
    print(f"    2000 points, 1-20 Hz passband : mean {rep['mean_pb']:9.4f} "
          f"samples, peak-to-peak {rep['pp_pb']:.3e}, rms "
          f"{rep['rms_pb']:.3e}")
    print(f"    2000 points, 1-400 Hz : peak-to-peak {rep['full_pp']:.3e} samples "
          f"(min at {rep['lo_at'][0]:.2f} Hz where |H| = "
          f"{theme.mag_db(rep['lo_at'][1]):.1f} dB; max at {rep['hi_at'][0]:.2f} Hz "
          f"where |H| = {theme.mag_db(rep['hi_at'][1]):.1f} dB)")
    return rep


print(f"  257-tap window-method low-pass, cutoff {CUTOFF:.0f} Hz, fs = {FS:.0f} Hz")
print(f"  peak tap max|h| = {np.max(np.abs(H0)):.6f} at n = "
      f"{int(np.argmax(np.abs(H0)))}, so the +0.01 the exercise asks for is "
      f"{100 * 0.01 / np.max(np.abs(H0)):.1f}% of it")
print(f"  end taps: h[0] = {H0[0]:.6e}, h[M-1] = {H0[-1]:.6e} (symmetric to "
      f"{abs(H0[0] - H0[-1]):.1e})")

rep_sym = gd_report(H0, "symmetric h  (the article's filter)")
rep_broken = gd_report(H_BROKEN, "broken: h[M-1] += 0.01")
rep_resym = gd_report(H_RESYM, "restored: +0.01 on BOTH end taps")

print(f"\n  the article prints a spread of 2.0e-10 samples over 1-400 Hz for the "
      f"symmetric filter;\n  this script measures {rep_sym['spread8']:.3e} on the "
      f"same eight frequencies")
print(f"  breaking symmetry destroys it: the passband delay stops being a "
      f"constant at\n  {rep_broken['pp_pb']:.3f} samples peak-to-peak "
      f"(rms {rep_broken['rms_pb']:.3f}), a "
      f"{rep_broken['pp_pb'] / 128 * 100:.1f}% ripple on a nominal 128-sample "
      f"delay")
print(f"  over the full 1-400 Hz the spread is {rep_broken['full_pp']:.1f} "
      f"samples, but both extremes sit in the notch\n  "
      f"({rep_broken['lo_at'][0]:.1f} Hz at "
      f"{theme.mag_db(rep_broken['lo_at'][1]):.1f} dB and "
      f"{rep_broken['hi_at'][0]:.1f} Hz at "
      f"{theme.mag_db(rep_broken['hi_at'][1]):.1f} dB), where the phase of a "
      f"tiny magnitude carries no delay information")
print(f"  restoring symmetry by moving the value, not the position, puts it "
      f"back exactly:\n  spread {rep_resym['spread8']:.3e} samples, DC gain "
      f"{rep_resym['sum_h']:.6f} instead of {rep_sym['sum_h']:.6f}, peak gain "
      f"+{20 * np.log10(rep_resym['sum_h']):.4f} dB instead of 0")

# What a "roll" does. np.roll moves the last r taps to the front; that is not a
# delay, it is a different filter built from the same multiset of coefficients.
ROLLS = [1, 4, 8, 16]


def passband_stats(hh) -> tuple[float, float]:
    """(mean delay, peak-to-peak ripple) over the 1-20 Hz passband."""
    g = group_delay((hh, [1.0]), w=WP, fs=FS)[1]
    return float(np.mean(g)), float(np.ptp(g))


print(f"\n  now the exercise's 'roll the coefficients' step, measured rather than "
      f"assumed")
roll_rows = [(f"np.roll(h_broken, +{r})", *passband_stats(np.roll(H_BROKEN, r)))
             for r in ROLLS]
roll_rows += [(f"np.roll(h_symmetric, +{r})", *passband_stats(np.roll(H0, r)))
              for r in (1, 8)]
roll_rows += [(f"pure delay of {r} samples (zeros in front)",
               *passband_stats(np.concatenate([np.zeros(r), H0[:-r]])))
              for r in (1, 8)]
theme.table(
    [[f"{lbl:44s}", f"{mean:11.3f}", f"{pp:.4f}"] for lbl, mean, pp in roll_rows],
    ["operation", "mean delay (samples)", "passband peak-to-peak"])
roll_sym_1 = passband_stats(np.roll(H0, 1))[1]
delay_1 = passband_stats(np.concatenate([np.zeros(1), H0[:-1]]))
print(f"  a circular roll neither destroys nor restores linear phase. Rolling a "
      f"symmetric filter by one\n  sample injects {roll_sym_1:.3f} samples of "
      f"ripple on its own, because the taps that wrap past index 0 move the "
      f"mirror partner\n  of the peak away from it, so the coefficients are no "
      f"longer symmetric about (M-1)/2")
print(f"  what does move the flat curve bodily, with no ripple added, is a pure "
      f"causal delay:\n  +1 sample gives {delay_1[0]:.3f} samples with a "
      f"peak-to-peak of {delay_1[1]:.2e}")
print(f"  So the honest statement is: linear phase depends on the coefficients "
      f"being mirror-symmetric\n  about (M-1)/2. Delay slides the whole curve; "
      f"rolling reshuffles the taps and does\n  neither. The values of the taps "
      f"are irrelevant: re-symmetrising changed sum(h) from\n  "
      f"{rep_sym['sum_h']:.6f} to {rep_resym['sum_h']:.6f} and the delay stayed "
      f"at {rep_resym['mean8']:.3f} samples.")

fig, axes = plt.subplots(1, 2, figsize=(13.0, 4.7))

# (a) The passband, where the damage is real and where the delay is meaningful.
ax = axes[0]
_, g_sym = group_delay((H0, [1.0]), w=WP, fs=FS)
_, g_brk = group_delay((H_BROKEN, [1.0]), w=WP, fs=FS)
_, g_res = group_delay((H_RESYM, [1.0]), w=WP, fs=FS)
ax.plot(WP, g_sym, color=theme.C_TRUTH, lw=2.4,
        label=f"symmetric: flat at {(TAPS - 1) / 2:.0f} samples")
ax.plot(WP, g_brk, color=theme.C_ERROR, lw=1.6,
        label=f"h[M-1] += 0.01: {rep_broken['pp_pb']:.2f} samples peak-to-peak")
ax.plot(WP, g_res, color=theme.C_ESTIMATE, lw=1.6, ls="--",
        label=f"re-symmetrised: flat again ({rep_resym['sum_h']:.2f} DC gain)")
ax.annotate("symmetric\n(128.000)", xy=(6.0, 128.0), xytext=(2.0, 133.5),
            fontsize=8.5, color=theme.C_TRUTH,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_TRUTH, lw=1.0))
ax.annotate(f"restored\n({rep_resym['mean8']:.3f})", xy=(16.4, 128.0),
            xytext=(16.0, 131.5), fontsize=8.5, color=theme.C_ESTIMATE,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ESTIMATE, lw=1.0))
ax.set_xlim(0, 20)
ax.set_ylim(121, 136)
ax.set_xlabel("frequency (Hz)")
ax.set_ylabel("group delay (samples)")
ax.set_title("(a) The passband, where the delay is meaningful")
ax.legend(fontsize=8.5, loc="lower right")
theme.style_axes(ax)
theme.panel_label(ax, "a")

# (b) Where the broken filter's extremes actually are. The group-delay spike does
# not mean anything, so panel (b) shows the response instead and marks the two
# frequencies: both of them are 25-40 dB down, i.e. they sit in the notch, and
# the phase of a quantity that small carries no delay information.
NOMINAL = (TAPS - 1) / 2.0
ax = axes[1]
w_r, H_r = freqz(H_BROKEN, worN=4000, fs=FS)
gd_full = group_delay((H_BROKEN, [1.0]), w=WD, fs=FS)[1]
ax.plot(w_r, theme.mag_db(np.abs(H_r)), color=theme.C_TRUTH, lw=2.0,
        label="broken filter magnitude $|H|$")
_, H_s = freqz(H0, worN=4000, fs=FS)
ax.plot(w_r, theme.mag_db(np.abs(H_s)), color=theme.C_NOISE, lw=1.2,
        ls="--", label="symmetric filter magnitude")
for freq, mag, gd_val, dy, ha in (
        (rep_broken["lo_at"][0], rep_broken["lo_at"][1], float(np.min(gd_full)),
         12, "left"),
        (rep_broken["hi_at"][0], rep_broken["hi_at"][1], float(np.max(gd_full)),
         -30, "left")):
    ax.axvline(freq, color=theme.C_ERROR, ls=":", lw=1.3)
    ax.plot([freq], [theme.mag_db(mag)], "o", color=theme.C_ERROR, ms=7)
    ax.annotate(f"group delay {abs(gd_val - NOMINAL):.0f} samples off nominal,\n"
                f"here $|H|$ = {theme.mag_db(mag):.1f} dB",
                xy=(freq, theme.mag_db(mag)), xytext=(freq + 1.0, dy),
                fontsize=8.5, color=theme.C_ERROR, ha=ha,
                arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.1))
ax.set_xlim(15, 45)
ax.set_ylim(-95, 8)
ax.set_xlabel("frequency (Hz), the transition band around the 20 Hz cutoff")
ax.set_ylabel("magnitude (dB)")
ax.set_title("(b) Both extremes of the group delay sit in the\nnotch, "
             f"{theme.mag_db(rep_broken['lo_at'][1]):.0f} to "
             f"{theme.mag_db(rep_broken['hi_at'][1]):.0f} dB down")
ax.legend(fontsize=8.5, loc="lower left")
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 1 — adding 0.01 to one end tap costs 4.1 samples of "
             "passband ripple; putting it on both ends costs nothing",
             fontsize=12.5, y=1.03)
theme.save(fig, "sol03_linear_phase.png", subdir="solutions")
print("\nSaved: assets/solutions/sol03_linear_phase.png")


# ==========================================================================
# Exercise 2 — where an FIR's order has to be paid for
# ==========================================================================
theme.exercise(2, "attenuation against delay as the tap count grows")

# The window method truncates a Hamming-windowed ideal low-pass. Two things
# follow, and only one of them is "attenuation improves":
#
#   * The transition band narrows like 1/M. Past the transition band the
#     response sits on the *window's* side-lobe floor, so the achievable
#     stopband level stops improving and only the edge keeps sharpening.
#   * The delay is exactly (M-1)/2 samples, i.e. 0.5 samples per tap, with no
#     approximation and no negotiation.
#
# The exercise asks for the attenuation at 200 Hz. That single number is a poor
# estimator, because 200 Hz lands at a different point of the stopband ripple for
# every tap count. All four measures are reported so the claim can be judged on
# the one that is actually monotone.

LENGTHS = [65, 129, 257, 513, 1025, 2049]
FREQZ_POINTS = 32768


def crossing_down(f, gain, level):
    """Frequency where ``gain`` first falls through ``level``, interpolated."""
    below = np.where(gain <= level)[0]
    if below.size == 0 or below[0] == 0:
        return float("nan")
    i = int(below[0])
    f0, f1 = f[i - 1], f[i]
    g0, g1 = gain[i - 1], gain[i]
    return float(f0 + (g0 - level) * (f1 - f0) / (g0 - g1))


rows = []
print(f"\n  20 Hz cutoff, fs = {FS:.0f} Hz, window method "
      f"(scipy.signal.firwin, Hamming window)")
for m in LENGTHS:
    h = firwin(m, CUTOFF, fs=FS)
    w, H = freqz(h, worN=FREQZ_POINTS, fs=FS)
    db = theme.mag_db(np.abs(H))
    delay = float(group_delay((h, [1.0]), w=[CUTOFF], fs=FS)[1][0])
    f6 = crossing_down(w, db, -6.0)
    f50 = crossing_down(w, db, -50.0)
    sb = (w >= 2 * CUTOFF) & (w <= 500.0)
    rows.append({
        "m": m, "h": h, "db": db, "w": w,
        "delay": delay,
        "g200": float(db[np.argmin(np.abs(w - 200.0))]),
        "peak_sb": float(db[sb].max()),
        "mean_sb": float(db[sb].mean()),
        "tw": f50 - f6,
    })

theme.table(
    [[f"{r['m']:5d}", f"{r['delay']:8.1f}", f"{r['g200']:9.2f}",
      f"{r['peak_sb']:9.2f}", f"{r['mean_sb']:9.2f}", f"{r['tw']:8.3f}",
      f"{r['tw'] * r['delay']:9.1f}"] for r in rows],
    ["taps", "delay (smp)", "|H| at 200 Hz", "peak stopband",
     "mean stopband", "-6..-50 width", "width x delay"])
print("  delay (samples) = (M-1)/2 exactly: fitted slope "
      f"{np.polyfit([r['m'] for r in rows], [r['delay'] for r in rows], 1)[0]:.6f} "
      f"samples per tap")

tt = np.log2([r["delay"] for r in rows])
tw = np.array([r["tw"] for r in rows])
p_tw = -np.polyfit(tt, np.log2(tw), 1)[0]
r2_tw = float(np.corrcoef(tt, np.log2(tw))[0, 1] ** 2)
print(f"\n  transition width falls as delay^-{p_tw:.3f} "
      f"(R^2 = {r2_tw:.4f}; theory -1), i.e. width x delay is constant at "
      f"{np.mean(tw * np.array([r['delay'] for r in rows])):.0f} Hz.samples")
sl_mean = float(np.polyfit(tt, [-r["mean_sb"] for r in rows], 1)[0])
sl_peak = float(np.polyfit(tt, [-r["peak_sb"] for r in rows], 1)[0])
print(f"  mean stopband level improves {sl_mean:.2f} dB per octave of delay, "
      f"the peak stopband level {sl_peak:.2f} dB per octave")
print(f"  both curves flatten after a few hundred taps because the window "
      f"method's asymptote is the\n  Hamming window's own side-lobe floor; only "
      f"the transition edge keeps sharpening")
g200 = [r["g200"] for r in rows]
print(f"\n  the single-frequency probe the exercise asks for is NOT monotone: "
      f"{', '.join(f'{v:.1f}' for v in g200)} dB\n  over {LENGTHS[0]} -> "
      f"{LENGTHS[-1]} taps. 200 Hz lands at a different point of the stopband "
      f"ripple at\n  every length, so one bin is a lucky or unlucky sample of a "
      f"ripple, not a specification.")

# The IIR pays almost nothing in delay for the same attenuation.
b_iir, a_iir = butter(4, CUTOFF / (FS / 2), btype="low")
w_i, H_i = freqz(b_iir, a_iir, worN=FREQZ_POINTS, fs=FS)
db_i = theme.mag_db(np.abs(H_i))
sb_i = (w_i >= 2 * CUTOFF) & (w_i <= 500.0)
print(f"\n  for comparison, an order-4 Butterworth at the same cutoff: peak "
      f"stopband {db_i[sb_i].max():.2f} dB,\n  mean stopband "
      f"{db_i[sb_i].mean():.2f} dB, group delay "
      f"{float(group_delay((b_iir, a_iir), w=[CUTOFF], fs=FS)[1][0]):.2f} samples "
      f"at {CUTOFF:.0f} Hz -- but its delay is not constant, it runs from "
      f"{float(group_delay((b_iir, a_iir), w=[1.0], fs=FS)[1][0]):.1f} samples "
      f"at 1 Hz to\n  {float(group_delay((b_iir, a_iir), w=[400.0], fs=FS)[1][0]):.2f} "
      f"samples at 400 Hz")

fig, axes = plt.subplots(1, 2, figsize=(14.4, 4.7))

# (a) The trade-off curve, both axes logarithmic so the "logarithmic in
# attenuation, linear in delay" claim is a straightness claim.
ax = axes[0]
delays = np.array([r["delay"] for r in rows])
ax.loglog(delays, [-r["mean_sb"] for r in rows], "o-", color=theme.C_MEASURED,
          lw=1.9, ms=7, label="mean stopband level (measured)")
ax.loglog(delays, [-r["peak_sb"] for r in rows], "s-", color=theme.C_TRUTH,
          lw=1.7, ms=6, label="worst stopband ripple (measured)")
ax.loglog(delays, [-g for g in g200], "^--", color=theme.C_ERROR, lw=1.5,
          ms=6, label="single probe at 200 Hz (not monotone)")
ax.loglog(delays, 6.02 * np.log2(delays / delays[0]) + 18.0, ":",
          color=theme.C_AXIS, lw=1.2, label="6.02 dB per octave of delay")
for r, dx, dy, ha in ((rows[0], 9, 11, "left"), (rows[2], -10, -26, "right"),
                      (rows[-1], -10, -26, "right")):
    ax.annotate(f"{r['m']} taps\n{r['delay']:.0f} smp",
                xy=(r["delay"], -r["mean_sb"]), xytext=(dx, dy),
                textcoords="offset points", ha=ha, fontsize=8,
                color=theme.C_MEASURED)
ax.set_xlabel("group delay (samples), log scale")
ax.set_ylabel("attenuation (dB)")
ax.set_title("(a) Attenuation against delay: 0.5 samples of delay per tap")
ax.legend(fontsize=8, loc="lower right")
theme.style_axes(ax)
theme.panel_label(ax, "a")

# (b) Why the attenuation flattens: the responses on one dB axis. The transition
# edge tightens; the floor does not.
ax = axes[1]
SHOW = {65: (theme.C_MEASURED, 1.9), 257: (theme.C_ESTIMATE, 1.4),
        1025: (theme.C_TRUTH, 1.2), 2049: (theme.C_NOISE, 0.9)}
for r in reversed(rows):
    if r["m"] in SHOW:
        col, lw = SHOW[r["m"]]
        ax.plot(r["w"], r["db"], color=col, lw=lw,
                label=f"{r['m']} taps, {r['delay']:.0f} smp, peak stopband "
                      f"{r['peak_sb']:.0f} dB")
ax.plot(w_i, db_i, color=theme.C_REFERENCE, lw=1.8, ls="--",
        label="Butterworth order 4 (IIR)")
ax.axvline(CUTOFF, color=theme.C_AXIS, ls=":", lw=1.1)
ax.axvline(2 * CUTOFF, color=theme.C_AXIS, ls=":", lw=1.1)
ax.annotate(f"-6..-50 dB width falls as delay^-{p_tw:.2f};\n"
            f"width x delay = "
            f"{np.mean(tw * delays):.0f} Hz.samples at every length",
            xy=(21.5, -22), xytext=(38, -13), fontsize=8.5, color=theme.C_AXIS,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_AXIS, lw=1.0))
ax.set_xlim(0, 140)
ax.set_ylim(-100, 6)
ax.set_xlabel("frequency (Hz)")
ax.set_ylabel("magnitude (dB)")
ax.set_title("(b) The edge sharpens; the floor is the window's")
ax.legend(fontsize=8, loc="center left", bbox_to_anchor=(1.01, 0.5),
          frameon=False)
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 2 — the FIR delay is exactly (M-1)/2, so order is a "
             "resource with no discount", fontsize=12.5, y=1.03)
theme.save(fig, "sol03_fir_tradeoff.png", subdir="solutions")
print("\nSaved: assets/solutions/sol03_fir_tradeoff.png")


# ==========================================================================
# Exercise 3 — circular convolution, made visible
# ==========================================================================
theme.exercise(3, "where circular convolution puts the wrapped tail")

# The linear convolution of an N-sample record and an M-tap kernel has N+M-1
# samples. Padding the FFT to N instead performs a *circular* convolution, which
# is the same sum folded onto N points:
#
#     y_circ[n] = sum_m y_lin[n + mN]
#
# so the samples of y_lin beyond index N-1 -- which is exactly the tail,
# indices N .. N+M-2, M-1 of them -- land back on the head of the record. The
# error therefore occupies the first M-1 samples *provided the tail is shorter
# than the record*, i.e. N >= M-1. The exercise's second half asks what happens
# when the record is halved; measured, the tail still wraps exactly once at
# N = 512, so the error still occupies exactly the first M-1 samples -- it just
# occupies half the record instead of a quarter of it.

N_LONG = 1024
M_TAPS = 257
KERNEL = firwin(M_TAPS, CUTOFF, fs=FS)
B_IIR = butter(4, CUTOFF / (FS / 2), btype="low")[0]      # the article's own
N_TAPS_IIR = len(B_IIR)


def record(n_rec: int) -> np.ndarray:
    n = np.arange(n_rec)
    return (np.sin(2 * np.pi * 5.0 * n / FS)
            + 0.5 * np.sin(2 * np.pi * 50.0 * n / FS)
            + 0.25 * np.random.default_rng(0).standard_normal(n_rec))


def circular_experiment(n_rec: int, kernel=KERNEL, m: int | None = None) -> dict:
    """Linear vs circular convolution of the same record and the same kernel."""
    m = len(kernel) if m is None else m
    x = record(n_rec)
    y_lin = np.convolve(x, kernel)
    y_circ = irfft(rfft(x, n_rec) * rfft(kernel, n_rec), n=n_rec)
    err = y_lin[:n_rec] - y_circ
    bad = np.where(np.abs(err) > 1e-12)[0]
    tail = err[m - 1:]
    return {
        "n": n_rec, "m": m, "x": x, "y_lin": y_lin, "y_circ": y_circ, "err": err,
        "lin_len": int(y_lin.size),
        "wraps": (n_rec + m - 1) / n_rec,
        "lo": int(bad.min()) if bad.size else -1,
        "hi": int(bad.max()) if bad.size else -1,
        "nbad": int(bad.size),
        "max_err": float(np.max(np.abs(err))),
        "peak": float(np.max(np.abs(y_lin[:n_rec]))),
        "tail_err": float(np.max(np.abs(tail))) if tail.size else float("nan"),
    }


# First the article's own case: the Butterworth numerator, 5 taps. This is the
# one-line edit the exercise asks for.
art = circular_experiment(N_LONG, kernel=B_IIR, m=N_TAPS_IIR)
print(f"\n  (a) the article's own filter: an order-4 Butterworth numerator, "
      f"{N_TAPS_IIR} taps")
print(f"      b = {np.array2string(B_IIR, precision=8)}")
print(f"      N = {N_LONG}, so the linear convolution needs "
      f"{N_LONG} + {N_TAPS_IIR} - 1 = {N_LONG + N_TAPS_IIR - 1} samples and "
      f"padding to {N_LONG} wraps the tail")
print(f"      error confined to samples [{art['lo']}, {art['hi']}] = the first "
      f"{N_TAPS_IIR - 1} = M-1")
print(f"      max |error| {art['max_err']:.6e}; samples "
      f"{N_TAPS_IIR - 1}..{N_LONG - 1} agree to {art['tail_err']:.1e}")
print(f"      first 6 samples linear : "
      f"{np.array2string(art['y_lin'][:6], precision=6)}")
print(f"      first 6 samples circular: "
      f"{np.array2string(art['y_circ'][:6], precision=6)}")

print(f"\n  (b) the same experiment with a {M_TAPS}-tap FIR, where the tail is "
      f"long enough to see")
circ_rows = [circular_experiment(n) for n in (2048, N_LONG, 512, 256, 128, 64)]
theme.table(
    [[f"{r['n']:6d}", f"{r['m']:4d}", f"{r['lin_len']:8d}", f"{r['wraps']:7.2f}",
      f"[{r['lo']:4d}, {r['hi']:4d}]", f"{r['nbad']:6d}",
      f"{100 * r['nbad'] / r['n']:5.0f}", f"{r['max_err']:9.4f}",
      f"{100 * r['max_err'] / r['peak']:6.1f}",
      "     n/a" if not np.isfinite(r["tail_err"]) else f"{r['tail_err']:.2e}"]
     for r in circ_rows],
    ["N", "M", "N+M-1", "wraps", "error in samples", "count", "share",
     "max |err|", "% of peak", "max |err| beyond M-1"])
ok = [r for r in circ_rows if r["n"] >= M_TAPS - 1]
print(f"\n  whenever N >= M - 1 = {M_TAPS - 1} the error sits in exactly the "
      f"first {M_TAPS - 1} samples and the\n  rest of the record agrees with "
      f"the linear convolution to {max(r['tail_err'] for r in ok):.1e}, i.e. "
      f"machine epsilon")
half = next(r for r in circ_rows if r["n"] == 512)
print(f"  the exercise's second case, N = 512 with a {M_TAPS}-tap kernel, is "
      f"still in that regime:\n  N + M - 1 = {half['lin_len']} = "
      f"{half['wraps']:.1f} N, so the {half['lin_len'] - 512}-sample tail folds "
      f"back exactly once and the error still\n  occupies samples 0.."
      f"{M_TAPS - 2}. It is half the record rather than a quarter of it, "
      f"not the whole record.")
small = next(r for r in circ_rows if r["n"] == 128)
print(f"  the error only reaches every sample once N < M - 1, i.e. once the tail "
      f"is longer than the record: at\n  N = 128 it wraps "
      f"{small['wraps']:.1f} times and {small['nbad']} of {small['n']} samples "
      f"are wrong")
print(f"  the padding length that makes the two answers identical is "
      f"N + M - 1 = {N_LONG + M_TAPS - 1} samples, or {2 ** int(np.ceil(np.log2(N_LONG + M_TAPS - 1)))} "
      f"if the FFT length\n  has to be a power of two")

fig, axes = plt.subplots(1, 2, figsize=(13.0, 4.7))

# (a) The article's own 5-tap case, first 20 samples: exactly what the exercise
# asks to compare, and the error is four samples wide, so it is visible.
ax = axes[0]
idx = np.arange(20)
ax.plot(idx, art["y_lin"][:20], "o-", color=theme.C_TRUTH, ms=6, lw=1.4,
        label="linear convolution (padding to $N+M-1$)")
ax.plot(idx, art["y_circ"][:20], "x--", color=theme.C_ERROR, ms=9, mew=2.0,
        lw=1.4, label="circular convolution (padding to $N$)")
for n in range(N_TAPS_IIR - 1):
    ax.plot([n, n], [art["y_lin"][n], art["y_circ"][n]], "-",
            color=theme.C_ERROR, lw=1.4, alpha=0.85)
ax.annotate(f"samples 0..{N_TAPS_IIR - 2} differ:\nthe tail folded back onto "
            f"them\nmax |error| {art['max_err']:.2e}",
            xy=(2, art["y_circ"][2]), xytext=(5.4, art["y_lin"][11] + 4.0e-5),
            fontsize=8.5, color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.1))
ax.annotate(f"samples {N_TAPS_IIR - 1}..19 are identical\n"
            f"(to {art['tail_err']:.0e})", xy=(14, art["y_lin"][14]),
            xytext=(8.0, art["y_lin"][11] - 6.0e-5), fontsize=8.5,
            color=theme.C_TRUTH,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_TRUTH, lw=1.1))
ax.set_xlim(-0.6, 19.6)
ax.set_xlabel("output sample $n$")
ax.set_ylabel("amplitude")
ax.set_title(f"(a) The article's own {N_TAPS_IIR}-tap numerator, "
             f"N = {N_LONG}: first 20 samples")
ax.legend(fontsize=8.5, loc="lower left")
theme.style_axes(ax)
theme.panel_label(ax, "a")

# (b) Where the error lives as the record shrinks. The transition is at
# N = M-1 and it is sharp: one sample either side of it changes the answer from
# "a fraction of the record" to "all of it".
ax = axes[1]
ns = [r["n"] for r in circ_rows]
ax.plot(ns, [100 * r["nbad"] / r["n"] for r in circ_rows], "o-",
        color=theme.C_ERROR, lw=1.9, ms=7,
        label="share of the record that is wrong")
ax.plot(ns, [100 * (M_TAPS - 1) / r["n"] for r in circ_rows], ":",
        color=theme.C_TRUTH, lw=1.6,
        label="$(M-1)/N$, the share the wrapped tail must occupy")
ax.axvline(M_TAPS - 1, color=theme.C_REFERENCE, ls="--", lw=1.4)
ax.annotate(f"$N = M-1 = {M_TAPS - 1}$: the point at which\nthe tail is as long "
            f"as the record", xy=(M_TAPS - 1, 300), xytext=(M_TAPS - 6, 330),
            fontsize=8.5, color=theme.C_REFERENCE,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_REFERENCE, lw=1.0))
ax.annotate("the tail now wraps more than once,\nso every sample is wrong",
            xy=(96, 99), xytext=(72, 150), fontsize=8.5, color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.0))
ax.set_xscale("log", base=2)
ax.set_xticks(ns)
ax.set_xticklabels([str(n) for n in ns], fontsize=8.5)
ax.set_ylim(0, 430)
ax.set_xlabel("record length N (samples)")
ax.set_ylabel("% of output samples that differ")
ax.set_title("(b) Confined to $M-1$ samples only while $N \\geq M-1$")
ax.legend(fontsize=8.5, loc="upper right")
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 3 — padding to N instead of N+M-1 folds the M-1 tail "
             "samples back onto the head", fontsize=12.5, y=1.03)
theme.save(fig, "sol03_circular.png", subdir="solutions")
print("\nSaved: assets/solutions/sol03_circular.png")

theme.banner("Article 03 exercise solutions complete")
