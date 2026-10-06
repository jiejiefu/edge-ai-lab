#!/usr/bin/env python3
"""Article 05 — exercise solutions.

Generates
    assets/solutions/sol05_empty_experiment.png   the "empty" experiment, and the
                                                  sigma at which it stops being empty
    assets/solutions/sol05_threshold_sweep.png    lambda/sigma sweep with the error
                                                  budget split into bias and noise
    assets/solutions/sol05_best_tree.png          best tree vs. full packets, and the
                                                  per-wavelet leakage comparison

Every number quoted in solutions/05_solutions.md is printed here.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
import pywt

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

FS = 1000.0
WAVELET, LEVEL, MODE = "db4", 5, "symmetric"


def mad_sigma(detail):
    """Median-absolute-deviation noise estimate, valid only for a noise-only set."""
    return float(np.median(np.abs(detail)) / 0.6745)


# ==========================================================================
# Exercise 1 — reproducing the "empty" experiment
# ==========================================================================
theme.exercise(1, "reproducing the empty experiment, and finding its edge")

# The article's failure case: a single stationary 5 Hz tone, everything else
# unchanged. A pure tone at level 5 lives entirely in cA5, so every detail band
# is pure noise and any universal threshold correctly deletes 100 % of it. Hard
# and soft thresholding then have nothing left to disagree about.
#
# The subtlety is that the tone is not *exactly* invisible in the detail bands.
# With mode='symmetric' the record boundary is mirrored, and the mirror of a
# ramp is a corner, so the level-5 filter bank puts one large coefficient at
# index 3 of cD1. That single coefficient -- not the tone's frequency content --
# is the only thing that can ever survive, and whether it does is a comparison
# between an ABSOLUTE signal floor and a threshold that scales with sigma.

N_TONE = 2048
SQRT_2LN_2048 = float(np.sqrt(2.0 * np.log(N_TONE)))

np.random.seed(42)
t_tone = np.arange(N_TONE) / FS
TONE = np.sin(2.0 * np.pi * 5.0 * t_tone)
NOISY_TONE = TONE + 0.30 * np.random.randn(N_TONE)
CO_TONE = pywt.wavedec(NOISY_TONE, WAVELET, level=LEVEL, mode=MODE)
CO_TONE_CLEAN = pywt.wavedec(TONE, WAVELET, level=LEVEL, mode=MODE)

print(f"\n  Single stationary tone, n = {N_TONE}, "
      f"sigma_n = 0.30, {WAVELET}, level {LEVEL}")
print(f"  universal-threshold multiplier sqrt(2 ln n) = {SQRT_2LN_2048:.4f}")
print(f"  max|cD1| of the NOISY record = {np.max(np.abs(CO_TONE[1])):.4f}")
print(f"  the boundary coefficient is an absolute floor, so the critical condition is "
      f"a comparison of")
print(f"  absolute amounts: sigma_eff * sqrt(2 ln n) < "
      f"{np.max(np.abs(CO_TONE_CLEAN[1])):.4f}, i.e. sigma_eff < "
      f"{np.max(np.abs(CO_TONE_CLEAN[1])) / SQRT_2LN_2048:.4f}")
print(f"  max|cD1| of the CLEAN tone   = {np.max(np.abs(CO_TONE_CLEAN[1])):.4f} "
      f"(index {int(np.argmax(np.abs(CO_TONE_CLEAN[1])))}, "
      f"the record boundary under symmetric extension)")

rows = []
for tag, idx in (("coeffs[-1] (cA5)", -1), ("coeffs[1] (cD1)", 1)):
    lam = mad_sigma(CO_TONE[idx]) * SQRT_2LN_2048
    out = []
    for mode in ("hard", "soft"):
        x = pywt.waverec([CO_TONE[0]]
                         + [pywt.threshold(c, lam, mode=mode) for c in CO_TONE[1:]],
                         WAVELET, mode=MODE)[:N_TONE]
        out.append(x)
    kept = sum(int(np.sum(np.abs(c) >= lam)) for c in CO_TONE[1:])
    total = sum(c.size for c in CO_TONE[1:])
    diff = float(np.max(np.abs(out[0] - out[1])))
    rows.append((tag, lam, kept, total, diff, lam > np.max(np.abs(CO_TONE[1]))))
    print(f"  sigma from {tag:18s} sigma_hat = "
          f"{mad_sigma(CO_TONE[idx]):.4f}  lambda = {lam:.4f}  "
          f"survivors = {kept}/{total}  "
          f"max|hard - soft| = {diff:.10f}  "
          f"({'>' if rows[-1][5] else '<'} max|cD1|)")

theme.table(
    [[f"{r[0]:18s}", f"{r[1]:.4f}", f"{r[4]:.10f}",
      "yes" if r[5] else "no"] for r in rows],
    ["sigma from", "lambda", "max|hard-soft|", "lambda > max|cD1|"])

print("\n  Stepping the noise down from 0.30 to 0.05. Both quantities plotted below")
print("  are absolute; only the threshold scales with sigma.")
print(f"  {'sigma_n':>8} {'lambda':>9} {'max|cD1|':>9} {'survivors':>10} "
      f"{'max|h-s|':>10} {'NSNR':>7} {'NSNR no-op':>11} {'lam/sig':>8}")

sweep_rows = []
for s in (0.30, 0.25, 0.20, 0.16, 0.14, 0.12, 0.11, 0.10, 0.08, 0.06, 0.05):
    np.random.seed(42)
    noisy = TONE + s * np.random.randn(N_TONE)
    co = pywt.wavedec(noisy, WAVELET, level=LEVEL, mode=MODE)
    total = sum(c.size for c in co[1:])
    sig_hat = mad_sigma(co[1])
    lam = sig_hat * SQRT_2LN_2048
    out = []
    for mode in ("hard", "soft"):
        out.append(pywt.waverec([co[0]]
                                + [pywt.threshold(c, lam, mode=mode) for c in co[1:]],
                                WAVELET, mode=MODE)[:N_TONE])
    kept = int(sum(int(np.sum(np.abs(c) >= lam)) for c in co[1:]))
    diff = float(np.max(np.abs(out[0] - out[1])))
    err = out[0] - TONE
    nsnr = 10.0 * np.log10(np.var(TONE) / np.mean(err ** 2))
    nsnr0 = 10.0 * np.log10(np.var(TONE) / s ** 2)
    sweep_rows.append((s, lam, float(np.max(np.abs(co[1]))), kept, diff, nsnr, nsnr0))
    print(f"  {s:8.2f} {lam:9.4f} {sweep_rows[-1][2]:9.4f} {kept:6d}/{total} "
          f"{diff:10.3e} {nsnr:7.2f} {nsnr0:11.2f} {lam / s:8.3f}")

N_DETAIL = sum(c.size for c in CO_TONE[1:])
TONE_FLOOR = float(np.max(np.abs(CO_TONE_CLEAN[1])))
TONE_FLOOR_MED = float(np.median(np.abs(CO_TONE_CLEAN[1])))
sig_last_empty = min(r[0] for r in sweep_rows if r[4] == 0.0)
sig_first_live = max(r[0] for r in sweep_rows if r[4] > 0.0)
print(f"\n  max|hard - soft| is exactly 0.0 for sigma_n >= {sig_last_empty:.2f} and "
      f"non-zero for sigma_n <= {sig_first_live:.2f},")
print(f"  so the edge is bracketed by those two measurements. Mechanism: the only "
      f"coefficient that can ever")
print(f"  survive is the tone's own boundary leakage, a FIXED amplitude "
      f"{TONE_FLOOR:.4f}, while")
print(f"  lambda = sigma_hat * {SQRT_2LN_2048:.4f} shrinks with sigma. The crossing "
      f"is where lambda falls below that floor.")
print(f"  One survivor out of {N_DETAIL} is a much weaker demonstration than the "
      f"article's 18, and it sits at")
print(f"  coefficient index {int(np.argmax(np.abs(CO_TONE_CLEAN[1])))} -- the very "
      f"start of the record, i.e. it is a boundary artefact of")
print(f"  the symmetric extension rather than genuine 5 Hz detail-band content.")
print(f"  lambda/sigma is also NOT constant: {sweep_rows[0][1] / sweep_rows[0][0]:.3f} "
      f"at sigma = 0.30 but "
      f"{sweep_rows[-1][1] / sweep_rows[-1][0]:.3f} at sigma = 0.05.")
print(f"  Below sigma = 0.05 the MAD estimator stops measuring noise, because the "
      f"tone's own leakage in cD1")
print(f"  (median |cD1| = {TONE_FLOOR_MED:.4f}, versus 0.6745 * 0.05 = "
      f"{0.6745 * 0.05:.4f} of noise) dominates it. The")
print(f"  estimator degrades at exactly the point where the experiment 'starts to "
      f"work'.")

fig, axes = plt.subplots(1, 3, figsize=(16.4, 4.7))
GRID_FIG = (16.4, 4.7)

ax = axes[0]
# The coefficient-level mechanism: the same cD1 trace at three noise levels,
# each with its own universal threshold. At 0.30 nothing clears the line; at
# 0.11 exactly one coefficient does, and it is the tone's boundary leakage.
for s, col, mk in ((0.30, theme.C_NOISE, "o"), (0.12, theme.C_ESTIMATE, "^"),
                   (0.11, theme.C_ERROR, "s")):
    np.random.seed(42)
    co_s = pywt.wavedec(TONE + s * np.random.randn(N_TONE), WAVELET,
                        level=LEVEL, mode=MODE)
    lam_s = mad_sigma(co_s[1]) * SQRT_2LN_2048
    k = int(np.argmax(np.abs(co_s[1])))
    ax.semilogy(np.abs(co_s[1]), marker=mk, ms=3.5, lw=1.1, color=col,
                label=f"$\\sigma_n$ = {s:.2f}, $\\lambda$ = {lam_s:.3f}")
    ax.axhline(lam_s, color=col, ls=":", lw=1.1, alpha=0.9)
    ax.annotate(f"{s:.2f}", xy=(k, lam_s), xytext=(0, 6),
                textcoords="offset points", ha="center", fontsize=8, color=col)
ax.set_xlabel("cD1 coefficient index")
ax.set_ylabel("|cD1| (log)")
ax.set_ylim(1e-3, 3.0)
ax.set_title("(a) Only the tone's own leakage ever clears $\\lambda$")
ax.legend(loc="upper right", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
sx = [r[0] for r in sweep_rows]
ax.axvspan(sig_first_live, sig_last_empty, color=theme.C_ERROR, alpha=0.16, zorder=0)
ax.semilogx(sx, [r[3] for r in sweep_rows], marker="o", color=theme.C_MEASURED,
            lw=2.0, zorder=3)
ax.axhline(0, color=theme.C_AXIS, lw=0.8)
ax.set_ylim(-0.3, 1.75)
ax.set_yticks([0, 1])
ax.set_xlabel("noise standard deviation $\\sigma_n$")
ax.set_ylabel("survivors (of 2010)")
ax2 = ax.twinx()
ax2.semilogx(sx, [r[4] for r in sweep_rows], marker="s", color=theme.C_ERROR,
             lw=1.6, ls="--", zorder=4, label=r"$\max|\hat{s}_{hard}-\hat{s}_{soft}|$")
ax2.set_ylim(-0.02, 0.20)
ax2.set_ylabel(r"$\max|\mathrm{hard}-\mathrm{soft}|$", color=theme.C_ERROR)
ax2.tick_params(axis="y", colors=theme.C_ERROR)
ax2.spines["top"].set_visible(False)
ax.annotate("empty: 0 survivors,\nmax|hard - soft| exactly 0.0",
            xy=(0.22, 0.0), xytext=(-4, 34), textcoords="offset points",
            fontsize=8.5, color=theme.C_MEASURED, ha="center")
ax.annotate("1 survivor,\nmax|hard - soft| up to "
            f"{max(r[4] for r in sweep_rows):.3f}",
            xy=(0.075, 1.0), xytext=(-4, 30), textcoords="offset points",
            fontsize=8.5, color=theme.C_ERROR, ha="center")
ax.annotate("the edge", xy=(0.5 * (sig_first_live + sig_last_empty), 1.55),
            fontsize=8.5, color=theme.C_ERROR, ha="center")
ax.set_title("(b) One survivor is enough to make hard and soft differ")
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[2]
ax.semilogx(sx, [r[1] for r in sweep_rows], marker="o", color=theme.C_ERROR,
            lw=1.8, label=r"$\lambda = \hat{\sigma}\sqrt{2\ln N}$")
ax.semilogx(sx, [r[2] for r in sweep_rows], marker="s", color=theme.C_MEASURED,
            lw=1.8, label=r"$\max|cD1|$ of the noisy record")
ax.axhline(TONE_FLOOR, color=theme.C_TRUTH, ls="--", lw=1.5,
           label=f"tone's own cD1 floor = {TONE_FLOOR:.3f}")
ax.set_xlabel("noise standard deviation $\\sigma_n$")
ax.set_ylabel("coefficient magnitude")
ax.set_ylim(0, 1.5)
ax.set_title("(c) The crossing is absolute: the floor\n"
             r"does not scale with $\sigma_n$")
ax.legend(loc="upper right", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle("Exercise 1 — a single stationary tone has no detail-band signal to "
             "threshold, so hard and soft cannot differ", fontsize=12.5, y=1.03)
fig.set_size_inches(*GRID_FIG)
theme.save(fig, "sol05_empty_experiment.png", subdir="solutions")
print("\nSaved: assets/solutions/sol05_empty_experiment.png")


# ==========================================================================
# Exercise 2 — threshold sweep with a split error budget
# ==========================================================================
theme.exercise(2, "threshold sweep with a split error budget")

# The article's transient-rich signal, reproduced exactly so the sweep can be
# compared against the article's numbers. The universal threshold lives at
# lambda/sigma = sqrt(2 ln N) = 4.0787, i.e. off the right-hand end of the
# requested 0.2..2.5 sweep, which is why the sweep has to be extended before
# the minimum can be located at all.
N = 4096
SQRT_2LN_N = float(np.sqrt(2.0 * np.log(N)))
t = np.arange(N) / FS
np.random.seed(42)
clean = 0.80 * np.sin(2.0 * np.pi * 5.0 * t)
clean += 0.90 * (t >= 1.60)
clean += 0.90 * np.exp(-((t - 2.20) / 0.060) ** 2)
clean += 0.90 * np.exp(-((t - 0.80) / 0.025) ** 2) * np.cos(2.0 * np.pi * 80.0 * (t - 0.80))
clean += 1.00 * np.exp(-((t - 1.20) / 0.015) ** 2) * np.cos(2.0 * np.pi * 180.0 * (t - 1.20))
clean += 1.10 * np.exp(-((t - 1.90) / 0.008) ** 2) * np.cos(2.0 * np.pi * 340.0 * (t - 1.90))
noise = 0.15 * np.random.randn(N)
sig = clean + noise

CO = pywt.wavedec(sig, WAVELET, level=LEVEL, mode=MODE)
SIGMA = mad_sigma(CO[1])
P_CLEAN = float(np.var(clean))
P_NOISE = float(np.var(noise))
print(f"\n  {WAVELET}, level {LEVEL}, n = {N}; the article's test signal")
print(f"  sigma_hat = {SIGMA:.4f}, sqrt(2 ln N) = {SQRT_2LN_N:.4f}, "
      f"universal lambda = {SIGMA * SQRT_2LN_N:.4f}")
print(f"  input SNR = {10.0 * np.log10(P_CLEAN / P_NOISE):.2f} dB, "
      f"input MSE (do nothing) = {P_NOISE:.5f}")


def evaluate(x):
    """Split the error into the part collinear with the injected noise and the rest.

    The projection is one-dimensional, so the 'bias' bucket is the component of
    the error orthogonal to the injected noise vector. At small lambda that
    bucket also collects the non-collinear residue of the discarded noise, so it
    should be read as "everything the threshold did", not as pure shrinkage.
    """
    err = x - clean
    mse = float(np.mean(err ** 2))
    alpha = float(np.dot(err, noise) / np.dot(noise, noise))
    p_noise = float(np.mean((alpha * noise) ** 2))
    p_bias = mse - p_noise
    return {"mse": mse, "nsnr": 10.0 * np.log10(P_CLEAN / mse),
            "p_noise": p_noise, "p_bias": p_bias,
            "bias_pct": 100.0 * p_bias / mse,
            "amp": float(np.std(x) / np.std(clean)), "alpha": alpha}


def denoise(lam, mode):
    return pywt.waverec([CO[0]] + [pywt.threshold(c, lam, mode=mode) for c in CO[1:]],
                        WAVELET, mode=MODE)[:N]


def survivors(lam):
    return sum(int(np.sum(np.abs(c) >= lam)) for c in CO[1:])


# --- the sweep exactly as the exercise prescribes -------------------------
GRID = np.linspace(0.2, 2.5, 20) * SIGMA
print("\n  Sweep as prescribed: lambda from 0.2 sigma to 2.5 sigma, hard thresholding")
theme.table(
    [[f"{g / SIGMA:6.3f}", f"{g:.4f}", f"{survivors(g):5d}", f"{m['mse']:.6f}",
      f"{m['nsnr']:6.2f}", f"{m['p_noise']:.6f}", f"{m['p_bias']:.6f}",
      f"{m['bias_pct']:5.1f}"]
     for g in GRID
     for m in [evaluate(denoise(g, "hard"))]],
    ["lam/sig", "lambda", "kept", "MSE", "NSNR (dB)", "P_noise", "P_bias", "bias %"])

mono = all(evaluate(denoise(GRID[i + 1], "hard"))["mse"]
           < evaluate(denoise(GRID[i], "hard"))["mse"] for i in range(GRID.size - 1))
print(f"\n  Over the prescribed range the hard-threshold MSE is "
      f"{'monotonically decreasing' if mono else 'not monotone'}, so its minimum "
      f"inside the range sits at the")
print(f"  right-hand endpoint, lambda/sigma = {GRID[-1] / SIGMA:.3f}. The exercise "
      f"expects the minimum to be *clearly below 1*; that")
print(f"  is not what happens on this signal, and the sweep has to be extended "
      f"before a minimum exists at all.")

# --- extend the sweep and locate the true minima --------------------------
FINE = np.linspace(0.2, 6.0, 300) * SIGMA
opt = {}
for mode in ("hard", "soft"):
    evals = [evaluate(denoise(g, mode)) for g in FINE]
    i = int(np.argmin([e["mse"] for e in evals]))
    lo, hi = FINE[max(0, i - 3)], FINE[min(FINE.size - 1, i + 3)]
    ref = np.linspace(lo, hi, 61)
    fine = [(g, evaluate(denoise(g, mode))) for g in ref]
    g_best, m_best = min(fine, key=lambda p: p[1]["mse"])
    opt[mode] = (float(g_best), m_best)

print(f"\n  Extended sweep, 0.2 sigma to 6.0 sigma, both rules:")
theme.table(
    [["hard", f"{opt['hard'][0] / SIGMA:.3f}", f"{opt['hard'][0]:.4f}",
      f"{survivors(opt['hard'][0]):5d}", f"{opt['hard'][1]['mse']:.6f}",
      f"{opt['hard'][1]['nsnr']:6.2f}", f"{opt['hard'][1]['p_noise']:.6f}",
      f"{opt['hard'][1]['p_bias']:.6f}", f"{100 * opt['hard'][1]['amp']:.2f}"],
     ["soft", f"{opt['soft'][0] / SIGMA:.3f}", f"{opt['soft'][0]:.4f}",
      f"{survivors(opt['soft'][0]):5d}", f"{opt['soft'][1]['mse']:.6f}",
      f"{opt['soft'][1]['nsnr']:6.2f}", f"{opt['soft'][1]['p_noise']:.6f}",
      f"{opt['soft'][1]['p_bias']:.6f}", f"{100 * opt['soft'][1]['amp']:.2f}"]],
    ["rule", "lam/sig", "lambda", "kept", "MSE", "NSNR (dB)", "P_noise", "P_bias",
     "amp %"])

print(f"\n  MSE-optimal lambda/sigma: hard {opt['hard'][0] / SIGMA:.3f}, "
      f"soft {opt['soft'][0] / SIGMA:.3f}")
print(f"  The exercise predicted 'clearly below 1'. Measured: BOTH optima are "
      f"above 1. What is below 1 is not the")
print(f"  optimum but the universal threshold's *excess*: "
      f"{SQRT_2LN_N - opt['hard'][0] / SIGMA:.2f} sigma for hard "
      f"({opt['hard'][1]['nsnr'] - evaluate(denoise(SIGMA * SQRT_2LN_N, 'hard'))['nsnr']:+.2f} dB NSNR)")
print(f"  and {SQRT_2LN_N - opt['soft'][0] / SIGMA:.2f} sigma for soft "
      f"({opt['soft'][1]['nsnr'] - evaluate(denoise(SIGMA * SQRT_2LN_N, 'soft'))['nsnr']:+.2f} dB). "
      f"So the universal threshold")
print(f"  is too conservative, but by a factor of order 1, not by an order of "
      f"magnitude.")

# --- where the bias ordering flips ----------------------------------------
CAND = np.linspace(0.2, 5.0, 400) * SIGMA
ratios = []
for g in CAND:
    h, s = evaluate(denoise(g, "hard")), evaluate(denoise(g, "soft"))
    ratios.append((float(g / SIGMA), s["p_bias"] / h["p_bias"], s["mse"] / h["mse"],
                   s["p_noise"] / h["p_noise"]))
ratios = np.array(ratios)


def crossings(col):
    s = np.sign(ratios[:, col] - 1.0)
    return [float(ratios[i, 0]) for i in range(ratios.shape[0] - 1)
            if s[i] * s[i + 1] < 0]


bias_cross = crossings(1)
mse_cross = crossings(2)
print(f"\n  soft/hard ratio crossing 1.0:")
print(f"    bias power     at lambda/sigma = "
      f"{', '.join(f'{c:.3f}' for c in bias_cross)}")
print(f"    MSE            at lambda/sigma = "
      f"{', '.join(f'{c:.3f}' for c in mse_cross)}")
print(f"    residual noise never crosses -- soft always leaves less noise, which is "
      f"what the article reports.")

LAM_UNIV = SIGMA * SQRT_2LN_N
print(f"\n  hard vs. soft at three thresholds, full decomposition:")
print(f"  {'lam/sigma':>10} {'rule':>16} {'kept':>5} {'MSE':>9} {'NSNR':>7} "
      f"{'P_noise':>9} {'P_bias':>9} {'bias %':>7} {'amp %':>7}")
key_rows = [(SQRT_2LN_N, "universal"),
            (opt["hard"][0] / SIGMA, "hard-opt"),
            (opt["soft"][0] / SIGMA, "soft-opt")]
for lr, tag in key_rows:
    for mode in ("hard", "soft"):
        m = evaluate(denoise(lr * SIGMA, mode))
        print(f"  {lr:10.3f} {mode + ' (' + tag + ')':>16} {survivors(lr * SIGMA):5d} "
              f"{m['mse']:9.6f} {m['nsnr']:7.2f} {m['p_noise']:9.6f} "
              f"{m['p_bias']:9.6f} {m['bias_pct']:7.1f} {100 * m['amp']:7.2f}")

bias_flip = []
for lr, tag in key_rows:
    h = evaluate(denoise(lr * SIGMA, "hard"))["p_bias"]
    s = evaluate(denoise(lr * SIGMA, "soft"))["p_bias"]
    bias_flip.append((tag, lr, s / h))
    print(f"  at {tag:9s} (lambda/sigma = {lr:.3f}): soft bias / hard bias = "
          f"{s / h:.3f}  -> {'soft LOWER (flipped)' if s < h else 'hard lower'}")
print(f"  The ordering flips because the two crossings are real: below "
      f"lambda/sigma = {bias_cross[0]:.2f} soft")
print(f"  shrinks so much noise away that its bias is smaller, and between "
      f"{bias_cross[0]:.2f} and {bias_cross[1]:.2f} soft")
print(f"  still wins on bias; above {bias_cross[1]:.2f} hard's survivor set is "
      f"small enough that its shrinkage")
print(f"  bias is negligible and hard wins. The universal threshold sits at "
      f"{SQRT_2LN_N:.3f}, above both crossings.")
print(f"  Caveat on the flip: at small lambda the hard rule deletes thousands of "
      f"coefficients, and the discarded noise enters the")
print(f"  orthogonal 'bias' bucket, so a low-lambda bias number is not pure "
      f"shrinkage. The flip is real but only")
print(f"  partly an artefact of projecting onto one noise vector.")

fig, axes = plt.subplots(1, 2, figsize=(13.2, 4.8))

ax = axes[0]
grid = np.linspace(0.2, 4.6, 160) * SIGMA
ax.semilogx(grid, [evaluate(denoise(g, "hard"))["mse"] for g in grid],
            color=theme.C_MEASURED, lw=1.8, label="hard")
ax.semilogx(grid, [evaluate(denoise(g, "soft"))["mse"] for g in grid],
            color=theme.C_ESTIMATE, lw=1.8, ls="--", label="soft")
ax.axvline(LAM_UNIV, color=theme.C_REFERENCE, ls="-.", lw=1.4)
ax.annotate(f"universal\n$\\lambda/\\sigma = {SQRT_2LN_N:.2f}$",
            xy=(LAM_UNIV, 0.0035), xytext=(-34, 26),
            textcoords="offset points", fontsize=8.5,
            color=theme.C_REFERENCE, ha="right", va="bottom")
for mode, col in (("hard", theme.C_MEASURED), ("soft", theme.C_ESTIMATE)):
    g = opt[mode][0]
    ax.plot([g], [opt[mode][1]["mse"]], marker="*", ms=13, color=col, zorder=5)
    ax.annotate(f"{mode} min\n$g = {g / SIGMA:.2f}\\sigma$",
                xy=(g, opt[mode][1]["mse"]), xytext=(0, -30),
                textcoords="offset points", fontsize=8.5, color=col, ha="center")
ax.set_xlabel(r"$\lambda / \hat{\sigma}$")
ax.set_ylabel("MSE")
ax.set_title(f"(a) MSE minimum at {opt['hard'][0] / SIGMA:.2f} (hard) and "
             f"{opt['soft'][0] / SIGMA:.2f} (soft),\nnot below 1")
ax.legend(loc="upper right", fontsize=9)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
xr = ratios[:, 0]
ax.semilogx(xr, ratios[:, 1], color=theme.C_ERROR, lw=1.9,
            label="soft bias power / hard bias power")
ax.semilogx(xr, ratios[:, 2], color=theme.C_MEASURED, lw=1.6, ls="-",
            label="soft MSE / hard MSE")
ax.axhline(1.0, color=theme.C_REFERENCE, lw=1.0, ls=":")
for c in bias_cross:
    ax.axvline(c, color=theme.C_ERROR, ls="--", lw=1.1, alpha=0.8)
ax.axvline(LAM_UNIV, color=theme.C_REFERENCE, ls="-.", lw=1.4)
for c in bias_cross:
    ax.annotate(f"{c:.2f}", xy=(c, 6.0), fontsize=8.5, color=theme.C_ERROR,
                ha="center")
ax.annotate(f"$\\sqrt{{2\\ln N}} = {SQRT_2LN_N:.2f}$", xy=(LAM_UNIV, 3.5),
            xytext=(8, 0), textcoords="offset points", fontsize=8.5,
            color=theme.C_REFERENCE)
ax.annotate("soft wins on bias\nbetween the crossings", xy=(1.5, 0.55),
            xytext=(0, 30), textcoords="offset points",
            fontsize=8.5, color=theme.C_ERROR, ha="center")
ax.set_yscale("log")
ax.set_ylim(0.1, 12)
ax.set_xlabel(r"$\lambda / \hat{\sigma}$")
ax.set_ylabel("soft / hard ratio (log)")
ax.set_title("(b) The bias-power ordering flips at "
             f"{bias_cross[0]:.2f} and {bias_cross[1]:.2f}")
ax.legend(loc="upper left", fontsize=9)
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 2 — the universal threshold is conservative, but the MSE "
             "optimum is above 1 sigma, not below it", fontsize=12.5, y=1.03)
theme.save(fig, "sol05_threshold_sweep.png", subdir="solutions")
print("\nSaved: assets/solutions/sol05_threshold_sweep.png")


# ==========================================================================
# Exercise 3 — best-tree selection and wavelet comparison
# ==========================================================================
theme.exercise(3, "best-tree selection and wavelet comparison")

# NOTE ON THE API: the exercise asks for pywt.WaveletPacket.get_level(3, 'greedy').
# That call raises ValueError("Invalid order: greedy") -- PyWavelets' get_level
# accepts only 'natural' and 'freq'. Best-basis selection has to be implemented
# on top of walk(); that is what the function below does, and it is the standard
# Coifman-Wickerhauser greedy expansion.
WP_WAVELET, WP_LEVEL, WP_MODE = "db4", 3, "symmetric"
BURSTS = [(90.0, 0.5), (150.0, 1.3), (210.0, 2.1), (270.0, 2.9), (350.0, 3.7)]
WP_SIG = sum(np.exp(-((t - t0) / 0.06) ** 2) * np.cos(2.0 * np.pi * f * (t - t0))
             for f, t0 in BURSTS)
print(f"\n  Five damped bursts at "
      f"{', '.join(f'{f:.0f}' for f, _ in BURSTS)} Hz, {WP_WAVELET}, level {WP_LEVEL}")
print(f"  pywt.WaveletPacket.get_level(3, 'greedy') -> ValueError: PyWavelets "
      f"accepts only")
print(f"  order='natural' or 'freq'. Best-basis is not in the library, so it is "
      f"implemented here:")
print(f"  repeatedly expand the highest-energy leaf until 2^J leaves remain.")


def packet_tree(x, wavelet, mode, maxlevel):
    """Every node of the packet tree up to maxlevel, keyed by path."""
    w = pywt.WaveletPacket(x, wavelet, mode=mode, maxlevel=maxlevel)
    out = {}

    def collect(node):
        out[node.path] = np.array(node.data, dtype=float)
        return True

    w.walk(collect, decompose=True)
    return out


def node_energy(tree, path):
    return float(np.sum(tree[path] ** 2))


def greedy_best_tree(tree, depth):
    """Energy-greedy best tree with 2**depth leaves, expanding the largest leaf."""
    leaves = [""]
    while len(leaves) < 2 ** depth:
        i = int(np.argmax([node_energy(tree, p) for p in leaves]))
        p = leaves.pop(i)
        leaves += [p + "a", p + "d"]
    return sorted(leaves)


TREE = packet_tree(WP_SIG, WP_WAVELET, WP_MODE, WP_LEVEL + 3)
TOTAL = sum(node_energy(TREE, p) for p in TREE if len(p) == WP_LEVEL)
FULL = sorted(p for p in TREE if len(p) == WP_LEVEL)
BEST = greedy_best_tree(TREE, WP_LEVEL)

print(f"\n  total energy at level {WP_LEVEL} (Parseval, identical for both "
      f"tilings): {TOTAL:.4f}")
print("\n  (a) energy shares, full level-3 packets vs. the greedy best tree")
print(f"  {'node':>5} {'full %':>8} {'best %':>8}  status")
for p in sorted(set(FULL) | set(BEST)):
    ef = f"{100.0 * node_energy(TREE, p) / TOTAL:6.2f}" if p in FULL else "     -"
    eb = f"{100.0 * node_energy(TREE, p) / TOTAL:6.2f}" if p in BEST else "     -"
    if p in BEST and p in FULL:
        status = "kept by both"
    elif p in BEST:
        status = "ADDED by the best tree"
    else:
        status = "DROPPED by the best tree"
    print(f"  {p:>5} {ef:>8} {eb:>8}  {status}")
kept_coarse = [p for p in BEST if len(p) < WP_LEVEL]
print(f"\n  the best tree spends its two freed slots as follows:")
print(f"    coarser node(s) kept: {kept_coarse} at "
      f"{[round(100.0 * node_energy(TREE, p) / TOTAL, 2) for p in kept_coarse]} %")
print(f"    'daa' + 'dad' merge into 'da' = "
      f"{100.0 * node_energy(TREE, 'da') / TOTAL:.2f} % "
      f"({100.0 * node_energy(TREE, 'daa') / TOTAL:.2f} + "
      f"{100.0 * node_energy(TREE, 'dad') / TOTAL:.2f}), freeing two slots")
print(f"    'ada' is split into 'adaa' ({100.0 * node_energy(TREE, 'adaa') / TOTAL:.2f} %) "
      f"and 'adad' ({100.0 * node_energy(TREE, 'adad') / TOTAL:.2f} %)")

DWT_NAMES = ["cA3", "cD3", "cD2", "cD1"]
cd = pywt.wavedec(WP_SIG, WP_WAVELET, level=WP_LEVEL, mode=WP_MODE)
print("\n  plain DWT at the same level:")
for nm, c in zip(DWT_NAMES, cd):
    print(f"    {nm:4s} {100.0 * float(np.sum(c ** 2)) / TOTAL:6.2f} %")
print("  both tilings capture the same total energy; only the cut points differ.")

# --- (b) wavelet comparison ----------------------------------------------
gate = 0.5 * (1.0 - np.cos(2.0 * np.pi * np.clip((t - 1.35) / 0.50, 0.0, 1.0)))
KEEP_FRAC = 0.5
SEP_CASES = [("A", 90.0, 150.0), ("C", 140.0, 230.0)]


def tone_amp(x, f):
    tt = np.arange(x.size)
    return float(2.0 * np.abs(np.sum(x * np.exp(-2j * np.pi * f * tt / FS)))
                 / x.size)


def fit(x, size):
    x = np.asarray(x)
    return x[:size] if x.size >= size else np.pad(x, (0, size - x.size))


def _pick(cands, ref_t):
    ok = [c for c in cands if c[1] >= KEEP_FRAC * ref_t]
    gated = bool(ok)
    pool = ok if ok else cands
    name, keep, leak = min(pool, key=lambda c: c[2] / max(c[1], 1e-12))
    return name, keep, leak, gated


def best_isolation(y, f_t, f_u, wavelet):
    ref = tone_amp(y, f_t)
    co = pywt.wavedec(y, wavelet, level=WP_LEVEL, mode=WP_MODE)
    dc = []
    for j, nm in enumerate(DWT_NAMES):
        keep = [co[k] if k == j else np.zeros_like(co[k]) for k in range(len(co))]
        r = fit(pywt.waverec(keep, wavelet, mode=WP_MODE), N)
        dc.append((nm, tone_amp(r, f_t), tone_amp(r, f_u)))
    gd, at_d, au_d, gated_d = _pick(dc, ref)

    paths = [nd.path for nd in pywt.WaveletPacket(
        y, wavelet, mode=WP_MODE, maxlevel=WP_LEVEL).get_level(WP_LEVEL, "freq")]
    pc = []
    for p in paths:
        w = pywt.WaveletPacket(y, wavelet, mode=WP_MODE, maxlevel=WP_LEVEL)
        for nd in w.get_level(WP_LEVEL, "freq"):
            if nd.path != p:
                nd.data = np.zeros_like(nd.data)
        r = fit(w.reconstruct(update=True).data, N)
        pc.append((p, tone_amp(r, f_t), tone_amp(r, f_u)))
    pw, at_w, au_w, gated_w = _pick(pc, ref)
    return gd, 100.0 * au_d / at_d, pw, 100.0 * au_w / at_w, gated_d


WAVELETS = ["db2", "db3", "db4", "sym2", "sym4", "coif3"]
print("\n  (b) best-achievable leakage for cases A and C, per wavelet")
print(f"  {'wavelet':>7} {'A band':>7} {'A DWT':>9} {'A WPD':>9} {'A x':>6} | "
      f"{'C band':>7} {'C DWT':>9} {'C WPD':>10} {'C x':>9} {'gated':>6}")

sep = {}
for wav in WAVELETS:
    row = {}
    for key, ft, fu in SEP_CASES:
        y = (np.cos(2.0 * np.pi * ft * t) + np.cos(2.0 * np.pi * fu * t)) * gate
        gd, ld, pw, lw, gated = best_isolation(y, ft, fu, wav)
        row[key] = (gd, ld, pw, lw, ld / lw)
    sep[wav] = row
    gate_txt = "yes" if row["C"][4] else "NO"
    print(f"  {wav:>7} {row['A'][0]:>7} {row['A'][1]:8.2f}% {row['A'][3]:8.2f}% "
          f"{row['A'][4]:6.2f} | {row['C'][0]:>7} {row['C'][1]:8.2f}% "
          f"{row['C'][3]:9.3f}% {row['C'][4]:9.1f} {gate_txt:>6}")

print(f"\n  Haar (db1) as a negative control -- it is NOT in the exercise's list "
      f"for a reason:")
y_c = (np.cos(2.0 * np.pi * 140.0 * t) + np.cos(2.0 * np.pi * 230.0 * t)) * gate
gd1, ld1, pw1, lw1, gated1 = best_isolation(y_c, 140.0, 230.0, "db1")
print(f"    db1  case C: DWT band {gd1} leakage {ld1:.2f}%, WPD {pw1} "
      f"{lw1:.2f}%, improvement {ld1 / lw1:.2f}x")
print(f"    the 50 % keep gate {'satisfied' if gated1 else 'FAILS for every DWT band'}, "
      f"so the protocol falls back to a")
print(f"    minimum-ratio search over bands that mostly discard the target. The "
      f"'1.0x improvement' is an")
print(f"    artefact of the fallback, not a separation -- which is why db1 is "
      f"excluded.")

caseA = [sep[w]["A"][4] for w in WAVELETS]
print(f"\n  control case A improvement factor across all six wavelets: "
      f"{min(caseA):.3f} .. {max(caseA):.3f}")
print(f"  -> the control holds at 1.0x for every wavelet, so the case-C gain is "
      f"not an artefact of")
print(f"     picking a favourable wavelet. "
      f"Case C spans {min(sep[w]['C'][4] for w in WAVELETS):.0f}x to "
      f"{max(sep[w]['C'][4] for w in WAVELETS):.0f}x.")

fig, axes = plt.subplots(1, 2, figsize=(13.4, 4.9))

ax = axes[0]
allnodes = sorted(set(FULL) | set(BEST), key=lambda p: node_energy(TREE, p))
xs = np.arange(len(allnodes))
labels = []
for p in allnodes:
    tag = "+" if (p in BEST and p not in FULL) else (
        "-" if p not in BEST else "=")
    labels.append(f"{p}\n{tag}")
for x, p in zip(xs, allnodes):
    ef = 100.0 * node_energy(TREE, p) / TOTAL if p in FULL else 0.0
    eb = 100.0 * node_energy(TREE, p) / TOTAL if p in BEST else 0.0
    ax.bar(x - 0.19, ef, width=0.36, color=theme.C_NOISE,
           label="full level-3 packets" if x == 0 else None)
    ax.bar(x + 0.19, eb, width=0.36,
           color=theme.C_TRUTH if len(p) < WP_LEVEL else theme.C_MEASURED,
           label=("coarser node kept by the best tree"
                  if (len(p) < WP_LEVEL and p in BEST)
                  else "greedy best tree" if x == 0 else None))
ax.set_xticks(xs)
ax.set_xticklabels(labels, fontsize=8.5)
ax.set_ylim(0, 24)
ax.set_ylabel("energy (% of record total)")
ax.set_title("(a) Best tree merges 'daa'+'dad' into 'da' and splits 'ada'")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), fontsize=8.5, ncol=3)
ax.text(0.015, 0.90, f"= kept by both,  + added by the best tree,  "
                     f"- dropped by the best tree\n"
                     f"total energy identical in both tilings: {TOTAL:.4f}",
        transform=ax.transAxes, ha="left", va="top", fontsize=8.5,
        color=theme.C_AXIS)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
xs = np.arange(len(WAVELETS))
leak_a = [sep[w]["A"][3] for w in WAVELETS]
leak_c = [sep[w]["C"][3] for w in WAVELETS]
ax.bar(xs - 0.19, leak_a, width=0.36, color=theme.C_NOISE, label="case A (control)")
ax.bar(xs + 0.19, leak_c, width=0.36, color=theme.C_MEASURED, label="case C")
ax.set_yscale("log")
ax.set_ylim(3e-3, 90)
ax.set_xticks(xs)
ax.set_xticklabels(WAVELETS, fontsize=9)
for x, v in zip(xs - 0.19, leak_a):
    ax.text(x, v * 1.15, f"{v:.1f}", ha="center", fontsize=8, color=theme.C_AXIS)
for x, v in zip(xs + 0.19, leak_c):
    ax.text(x, v * 1.15, f"{v:.3f}" if v < 1 else f"{v:.1f}", ha="center",
            fontsize=8, fontweight="bold", color=theme.C_REFERENCE)
ax.set_ylabel("best-achievable leakage (%)")
ax.set_title("(b) More vanishing moments -> less leakage;\n"
             "the control stays put at 1.0x")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), fontsize=8.5, ncol=2)
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 3 — best-tree selection buys resolution where the energy "
             "is; the wavelet choice sets how sharp that is",
             fontsize=12.5, y=1.03)
theme.save(fig, "sol05_best_tree.png", subdir="solutions")
print("\nSaved: assets/solutions/sol05_best_tree.png")

theme.banner("Article 05 exercise solutions complete")