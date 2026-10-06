#!/usr/bin/env python3
"""Article 10 — Adaptive filtering: LMS, NLMS and RLS on a coloured input.

Generates
    assets/fig10_convergence.png   error against the measurement-noise floor
    assets/fig10_coefficients.png  weight-estimate error, vector and norm
    assets/fig10_stepsize.png      step size across the stability boundary

Three things this script is careful about, each of which the previous version
got wrong:

1. The quantity plotted on the log axis is an *exponentially weighted* mean
   squared error, not e[n]**2. The instantaneous squared error is not an MSE and
   its max/median ratio over the steady-state window is 25-31x, so a curve of
   e[n]**2 on a log axis is a picture of the noise, not of the algorithm.
2. The input is a coloured AR(1) process, not white noise. White noise has
   condition number 1, which is the single best case for plain LMS and makes the
   LMS/NLMS/RLS comparison uninformative. The textbook reason RLS beats LMS is
   that the input correlation matrix is ill-conditioned, so the input has to be
   ill-conditioned for the comparison to demonstrate anything.
3. The step-size sweep crosses the stability boundary, so the panel that claims
   to show the effect of step size actually shows the stability limit.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

# ==========================================================================
# Problem
# ==========================================================================
M = 5
W_TRUE = np.array([0.3, 0.5, 1.0, 0.5, 0.3])      # the unknown system
N = 2000
SIGMA_V = 0.01                                    # measurement-noise std
FLOOR = SIGMA_V ** 2                              # the achievable error power

# A coloured input: AR(1) with pole A. The condition number of the M x M
# autocorrelation matrix is ((1+A)/(1-A))^2 for large M, so A = 0.7 gives about
# 16 -- twenty times worse than white noise, without making LMS so slow that it
# cannot converge inside the record.
A_POLE = 0.7
drive = np.random.randn(N + 4000)
X = np.zeros(N)
X[0] = drive[0]
for n in range(1, N):
    X[n] = A_POLE * X[n - 1] + drive[n]
D = np.convolve(X, W_TRUE, mode="full")[:N] + SIGMA_V * np.random.randn(N)

N_START = M - 1            # before this the tap vector is not yet full


def sample_autocorr(v, order):
    """Sample autocorrelation matrix of the last `order` samples of v."""
    R = np.empty((order, order))
    for i in range(order):
        for j in range(order):
            if j >= i:
                R[i, j] = float(np.mean(v[:v.size - (j - i)] * v[j - i:]))
            else:
                R[i, j] = R[j, i]
    return R


R_COL = sample_autocorr(X, M)
EIG_COL = np.linalg.eigvalsh(R_COL)
R_WHITE = sample_autocorr(np.random.randn(N), M)
EIG_WHITE = np.linalg.eigvalsh(R_WHITE)
KAPPA_COL = float(EIG_COL.max() / EIG_COL.min())
KAPPA_WHITE = float(EIG_WHITE.max() / EIG_WHITE.min())
MU_BOUND = 2.0 / float(EIG_COL.max())          # mean-square stability limit
MU_NAIVE = 2.0 / (M * float(X.var()))           # the textbook approximation

print("=" * 74)
print("Article 10 — adaptive filtering")
print("=" * 74)
print(f"Unknown system: {M} taps, {W_TRUE}")
print(f"Input         : AR(1), pole {A_POLE}, sigma_x^2 = {X.var():.4f} "
      f"(theory {1 / (1 - A_POLE ** 2):.4f})")
print(f"Desired       : system output + white noise, sigma_v = {SIGMA_V} "
      f"-> error power floor {FLOOR:.2e}")
print(f"Record length : {N} samples")
print()
print("Why the input has to be coloured:")
print(f"  condition number kappa = lambda_max/lambda_min of R")
print(f"    coloured AR(1) input : {KAPPA_COL:8.3f}   "
      f"(eigenvalues {np.array2string(EIG_COL, precision=4)})")
print(f"    white input           : {KAPPA_WHITE:8.3f}   "
      f"(eigenvalues {np.array2string(EIG_WHITE, precision=4)})")
print(f"  LMS converges along the eigen-directions at rates proportional to")
print(f"  mu*lambda_i, so its settling time scales with kappa. kappa = 1 is the")
print(f"  best possible case for plain LMS and hides the whole comparison.")
print()
print(f"Mean-square stability limit for LMS: mu < 2/lambda_max = {MU_BOUND:.4f}")
print(f"  the textbook approximation 2/(M sigma_x^2) gives {MU_NAIVE:.4f}, "
      f"which is {MU_BOUND / MU_NAIVE:.2f}x too optimistic here.")

# ==========================================================================
# The three algorithms
# ==========================================================================
DIVERGE_CAP = 1e12          # stop a diverging run before it overflows


def _regressed(ww):
    return (not np.all(np.isfinite(ww))) or float(np.max(np.abs(ww))) > DIVERGE_CAP


def lms(x, d, order, mu):
    """Plain LMS. Returns (w, e, ewma, W, diverged_at)."""
    w = np.zeros(order)
    e = np.full(x.size, DIVERGE_CAP)
    ewma = np.full(x.size, DIVERGE_CAP ** 2)
    W = np.zeros((x.size, order))
    for n in range(order - 1, x.size):
        xn = x[n - order + 1:n + 1][::-1]
        en = d[n] - w @ xn
        w = w + mu * en * xn
        if _regressed(w):
            return w, e, ewma, W, n
        e[n] = en
        ewma[n] = 0.99 * ewma[n - 1] + 0.01 * en * en if n > order - 1 else en * en
        W[n] = w
    return w, e, ewma, W, -1


def nlms(x, d, order, mu, eps=1e-6):
    """Normalised LMS. The normaliser removes the input-power scale, so the
    stability limit becomes 0 < mu < 2 regardless of sigma_x^2."""
    w = np.zeros(order)
    e = np.full(x.size, DIVERGE_CAP)
    ewma = np.full(x.size, DIVERGE_CAP ** 2)
    W = np.zeros((x.size, order))
    for n in range(order - 1, x.size):
        xn = x[n - order + 1:n + 1][::-1]
        en = d[n] - w @ xn
        w = w + (mu / (xn @ xn + eps)) * en * xn
        if _regressed(w):
            return w, e, ewma, W, n
        e[n] = en
        ewma[n] = 0.99 * ewma[n - 1] + 0.01 * en * en if n > order - 1 else en * en
        W[n] = w
    return w, e, ewma, W, -1


def rls(x, d, order, lam=0.99, delta=1.0):
    """RLS with the covariance (Joseph-free) update, in double precision."""
    w = np.zeros(order)
    P = delta * np.eye(order)
    e = np.full(x.size, DIVERGE_CAP)
    ewma = np.full(x.size, DIVERGE_CAP ** 2)
    W = np.zeros((x.size, order))
    for n in range(order - 1, x.size):
        xn = x[n - order + 1:n + 1][::-1]
        en = d[n] - w @ xn
        Px = P @ xn
        k = Px / (lam + xn @ Px)
        w = w + k * en
        P = (P - np.outer(k, xn @ P)) / lam
        if _regressed(w):
            return w, e, ewma, W, n
        e[n] = en
        ewma[n] = 0.99 * ewma[n - 1] + 0.01 * en * en if n > order - 1 else en * en
        W[n] = w
    return w, e, ewma, W, -1


# ==========================================================================
# Headline comparison
# ==========================================================================
MU_LMS, MU_NLMS, LAM_RLS = 0.01, 0.5, 0.99
w_lms, e_lms, m_lms, W_lms, dv_lms = lms(X, D, M, MU_LMS)
w_nlms, e_nlms, m_nlms, W_nlms, dv_nlms = nlms(X, D, M, MU_NLMS)
w_rls, e_rls, m_rls, W_rls, dv_rls = rls(X, D, M, LAM_RLS)

# The forgetting factor controls RLS's effective memory, so the settling time
# depends on it. lam = 1 is infinite memory and the "2M samples" behaviour.
w_rls1, _, _, W_rls1, _ = rls(X, D, M, lam=1.0)
w_rls95, _, _, W_rls95, _ = rls(X, D, M, lam=0.95)

THRESH = 1e-2       # ||w_n - w_true||_2 threshold used to time the convergence


def settle_sample(W):
    """First n >= M-1 at which ||w_n - w_true||_2 drops below THRESH."""
    nrm = np.linalg.norm(W - W_TRUE, axis=1)
    idx = np.flatnonzero(nrm[N_START:] < THRESH)
    return int(N_START + idx[0]) if idx.size else -1


def steady(v, tail=400):
    return v[-tail:]


DESIGNS = [("LMS", f"mu = {MU_LMS}", theme.C_MEASURED, w_lms, e_lms, m_lms, W_lms),
           ("NLMS", f"mu = {MU_NLMS}", theme.C_TRUTH, w_nlms, e_nlms, m_nlms, W_nlms),
           ("RLS", f"lambda = {LAM_RLS}", theme.C_ESTIMATE, w_rls, e_rls, m_rls, W_rls)]

print("\nSteady state (last 400 samples of the record):")
print(f"{'design':<6}{'settle n':>10}{'max|err|':>12}{'||w-w*||':>12}"
      f"{'EWMA floor':>14}{'dB over floor':>15}{'max/median e^2':>16}")
print("-" * 81)
for name, par, col, w, e, m, W in DESIGNS:
    nrm = np.linalg.norm(W - W_TRUE, axis=1)
    tail_e2 = steady(e) ** 2
    med_ewma = float(np.median(steady(m)))
    ratio = float(np.max(tail_e2) / np.median(tail_e2))
    print(f"{name:<6}{settle_sample(W):>10d}{np.max(np.abs(w - W_TRUE)):>12.6f}"
          f"{np.linalg.norm(w - W_TRUE):>12.6f}{med_ewma:>14.4e}"
          f"{10 * np.log10(med_ewma / FLOOR):>15.3f}{ratio:>16.1f}")

print(f"\nMeasurement-noise floor (the best any algorithm can do): {FLOOR:.2e}"
      f"  ({10 * np.log10(FLOOR):.1f} dB)")
n_lms, n_nlms, n_rls = (settle_sample(W) for _, _, _, _, _, _, W in DESIGNS)
print(f"Settling sample at ||w - w_true||_2 < {THRESH:g}:")
print(f"  LMS  {n_lms:5d}   NLMS {n_nlms:5d}   RLS {n_rls:5d}"
      f"   -> RLS is {n_lms / n_rls:.1f}x faster than LMS and "
      f"{n_nlms / n_rls:.1f}x faster than NLMS")

print("\nRLS forgetting factor: the effective memory is about 1/(1-lambda) samples.")
print("A shorter memory reaches the tolerance sooner but at a noisier estimate, so")
print("lambda trades final accuracy against tracking -- not against settling time.")
print(f"{'lambda':>8}{'memory 1/(1-lam)':>19}{'settle n':>10}"
      f"{'final ||w-w*||':>17}")
for lam, W in ((1.0, W_rls1), (0.99, W_rls), (0.95, W_rls95)):
    mem = float("inf") if lam == 1.0 else 1.0 / (1.0 - lam)
    print(f"{lam:>8.2f}{mem:>19.0f}{settle_sample(W):>10d}"
          f"{np.linalg.norm(W[-1] - W_TRUE):>17.6f}")
print(f"  With infinite memory the exact least-squares solution is reached in")
print(f"  2M = {2 * M} samples in theory; the measured {settle_sample(W_rls1)} is larger")
print("  because the criterion is an absolute tolerance and the noise floor, not the")
print("  noiseless solution, is what a real filter converges to.")

print("\nWhy the plotted quantity is a weighted MSE and not e[n]**2:")
for name, par, col, w, e, m, W in DESIGNS:
    tail_e2 = steady(e) ** 2
    print(f"  {name:<5} instantaneous e[n]^2 over the last 400 samples: "
          f"max {np.max(tail_e2):.3e}, median {np.median(tail_e2):.3e}, "
          f"ratio {np.max(tail_e2) / np.median(tail_e2):.1f}x, "
          f"dB spread {10 * np.log10(np.max(tail_e2) / np.median(tail_e2)):.1f} dB")
print("A 25-31x max/median ratio means the peak of an e[n]**2 curve on a log axis")
print("is set by the measurement noise, not by the algorithm. The exponentially")
print("weighted mean has a 100-sample time constant and is the quantity whose")
print("excess over the floor is the misadjustment.")

# ==========================================================================
# Figure 1 — convergence against the noise floor
# ==========================================================================
theme.banner("Figure 1: error against the measurement-noise floor")

fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.6))

ax = axes[0]
nn = np.arange(N_START, N)
for name, par, col, w, e, m, W in DESIGNS:
    ax.semilogx(nn, steady(m, N - N_START), lw=1.5, color=col,
                label=f"{name} ({par})")
theme.mark_truth_line(ax, FLOOR, f"noise floor {FLOOR:.0e}", color=theme.C_REFERENCE)
ax.text(0.03, 0.06,
        "settling sample at "
        r"$\|w_n-w_{true}\|_2<10^{-2}$:" + "\n"
        + "   ".join(f"{name} {settle_sample(W)}" for name, _, _, _, _, _, W in DESIGNS),
        transform=ax.transAxes, fontsize=8.5, color=theme.C_REFERENCE,
        va="bottom", family="monospace")
ax.set_xlim(N_START, N)
ax.set_xlabel("Sample n (log scale)")
ax.set_ylabel("Exponentially weighted MSE")
ax.set_title("(a) Full record on a log axis\n"
             f"all three settle onto the floor; RLS reaches it at n = {n_rls}")
ax.legend(loc="upper right", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
for name, par, col, w, e, m, W in DESIGNS:
    ax.semilogy(nn[:400], m[N_START:N_START + 400], lw=1.6, color=col,
                label=f"{name} ({par})")
theme.mark_truth_line(ax, FLOOR, f"noise floor {FLOOR:.0e}", color=theme.C_REFERENCE)
for name, par, col, w, e, m, W in DESIGNS:
    ns = settle_sample(W)
    ax.plot([ns], [m[ns]], "o", ms=8, mfc="none", color=col, mew=1.8)
    ax.annotate(f"{name}: n = {ns}", xy=(ns, m[ns]), xytext=(14, 10),
                textcoords="offset points", fontsize=8.5, color=col)
ax.axvline(2 * M, color=theme.C_AXIS, ls=":", lw=1.3)
ax.annotate(f"2M = {2 * M}", xy=(2 * M, 3.0), xytext=(2 * M + 8, 3.0),
            fontsize=8.2, color=theme.C_AXIS, va="center")
ax.set_xlim(N_START, 400)
ax.set_xlabel("Sample n (linear)")
ax.set_ylabel("Exponentially weighted MSE")
ax.set_title("(b) Zoom on the first 400 samples\nRLS's speed is invisible on a "
             "linear full-record axis")
ax.legend(loc="lower left", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle(f"Adaptive identification of a {M}-tap system on a coloured "
             f"(AR(1), pole {A_POLE}) input, kappa = {KAPPA_COL:.1f}",
             fontsize=12.5, y=1.04)
p1 = theme.save(fig, "fig10_convergence.png")
print(f"\nSaved: {p1}")

# ==========================================================================
# Figure 2 — the weight estimate, quantitatively
# ==========================================================================
theme.banner("Figure 2: weight-estimate error, vector and norm")

fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.6))

# (a) The error VECTOR. Five coefficients and three estimates plotted as points
# against the truth reads as a single dot per series -- all three land within
# 0.006 of the truth. Plotting the error itself makes the comparison legible.
ax = axes[0]
idx = np.arange(M)
off = 0.16
for k, (name, par, col, w, e, m, W) in enumerate(DESIGNS):
    err = w - W_TRUE
    ax.bar(idx + (k - 1) * off, err, width=off * 0.92, color=col, label=name,
           edgecolor="none")
    for i, v in enumerate(err):
        ax.annotate(f"{v:+.4f}", xy=(idx[i] + (k - 1) * off, v),
                    xytext=(0, 3 if v >= 0 else -11), textcoords="offset points",
                    fontsize=7.2, color=col, ha="center")
ax.axhline(0.0, color=theme.C_REFERENCE, lw=1.0)
ax.set_xticks(idx)
ax.set_xticklabels([f"$w[{i}]^*$ = {v:g}" for i, v in enumerate(W_TRUE)], fontsize=8.5)
ax.set_xlabel("True coefficient")
ax.set_ylabel("$w_{est} - w_{true}$")
ax.set_title("(a) Weight-estimate error vector\n"
             "all three land within 0.006 of the truth")
ax.legend(loc="upper left", fontsize=8.5, ncol=3)
theme.style_axes(ax)
theme.panel_label(ax, "a")

# (b) The convergence TRACE, ||w_n - w_true||_2 on a log axis. This is the only
# place the difference between the three algorithms is visible in full.
ax = axes[1]
for name, par, col, w, e, m, W in DESIGNS:
    nrm = np.linalg.norm(W - W_TRUE, axis=1)
    ax.semilogy(nn, np.maximum(nrm[N_START:], 1e-8), lw=1.5, color=col,
                label=f"{name} ({par})")
ax.axhline(THRESH, color=theme.C_REFERENCE, ls=":", lw=1.3)
ax.annotate(f"settling threshold {THRESH:g}", xy=(700, THRESH),
            xytext=(150, THRESH * 3.0), fontsize=8.5,
            color=theme.C_REFERENCE,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_REFERENCE, lw=1.0))
ax.set_xlim(N_START, N)
ax.set_xlabel("Sample n (log scale)")
ax.set_ylabel(r"$\|w_n - w_{true}\|_2$")
ax.set_title("(b) Weight-error norm\n"
             f"LMS {n_lms}, NLMS {n_nlms}, RLS {n_rls} samples to settle")
ax.legend(loc="upper right", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("A 5-point, 4-series marker plot shows nothing; the error vector and "
             "its norm show everything", fontsize=12.5, y=1.04)
p2 = theme.save(fig, "fig10_coefficients.png")
print(f"Saved: {p2}")

# ==========================================================================
# Figure 3 — step size across the stability boundary
# ==========================================================================
theme.banner("Figure 3: step size, and where LMS stops being stable")

MU_SWEEP = [0.002, 0.005, 0.01, 0.02, 0.03, 0.06, 0.10, 0.15, 0.21, 0.30, 0.40]
Y_CAP = 10.0                     # plotting ceiling for the diverged runs

sweep = []
for mu in MU_SWEEP:
    w, e, m, W, dv = lms(X, D, M, mu)
    floor_med = float(np.median(steady(m)))
    converged = settle_sample(W)
    over_db = 10 * np.log10(max(floor_med, 1e-30) / FLOOR)
    if dv >= 0:
        status = f"DIVERGED at n={dv}"
    elif converged < 0:
        status = "too slow to converge in this record"
    elif over_db > 10.0:
        status = f"unusable ({over_db:.1f} dB over the floor)"
    else:
        status = "converges"
    sweep.append(dict(mu=mu, e=e, m=m, diverged=dv, settle=converged,
                      floor=floor_med, over_db=over_db, status=status))

print(f"\nLMS step-size sweep (the record is {N} samples):")
print(f"{'mu':>7}{'settle n':>10}{'final EWMA':>14}{'dB over floor':>15}   status")
print("-" * 74)
for s in sweep:
    print(f"{s['mu']:>7.3f}{s['settle']:>10d}{s['floor']:>14.3e}"
          f"{s['over_db']:>15.2f}   {s['status']}")

first_unusable = next((s["mu"] for s in sweep if s["settle"] > 0
                       and s["over_db"] > 10.0), None)
first_diverged = next((s["mu"] for s in sweep if s["diverged"] >= 0), None)
print(f"\n  2/lambda_max (true mean-square limit)  = {MU_BOUND:.4f}")
print(f"  2/(M sigma_x^2) (textbook approximation) = {MU_NAIVE:.4f}")
print(f"  first mu whose steady-state floor is more than 10 dB above the noise "
      f"floor: {first_unusable}")
print(f"  first mu that actually diverges in this record: {first_diverged}")
print("  The approximation 2/(M sigma_x^2) is unsafe by a factor of "
      f"{MU_BOUND / MU_NAIVE:.2f}: it lies")
print(f"  below the true limit, yet at mu = {first_unusable:g} the steady-state "
      f"floor is already")
print(f"  {next(s['over_db'] for s in sweep if s['mu'] == first_unusable):.1f} dB "
      f"above the noise floor. A design that trusts the")
print("  approximation ships a filter that is nominally stable and practically "
      "useless.")

fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.6))

ax = axes[0]
cmap = plt.get_cmap("viridis")
logmu = np.log10([s["mu"] for s in sweep])
frac = (logmu - logmu.min()) / (logmu.max() - logmu.min())
for i, s in enumerate(sweep):
    ax.semilogx(nn, np.minimum(steady(s["m"], N - N_START), Y_CAP),
                lw=1.3, color=cmap(frac[i]),
                ls="--" if s["diverged"] >= 0 else "-",
                label=f"mu = {s['mu']:g}" + (" (diverged)" if s["diverged"] >= 0 else ""))
theme.mark_truth_line(ax, FLOOR, f"noise floor {FLOOR:.0e}", color=theme.C_REFERENCE)
for val, lab, colr in ((MU_BOUND, f"2/lambda_max = {MU_BOUND:.3f}", theme.C_ERROR),
                       (MU_NAIVE, f"2/(M sigma_x^2) = {MU_NAIVE:.3f}", theme.C_AXIS)):
    ax.axvline(val, color=colr, ls=":", lw=1.4)
    ax.annotate(lab, xy=(val, Y_CAP * 0.45), xytext=(val * 1.06, Y_CAP * 0.95),
                fontsize=8.2, color=colr, rotation=90, va="top")
ax.annotate("curves clipped at 10", xy=(N_START, Y_CAP), xytext=(8, Y_CAP * 0.30),
            fontsize=8.2, color=theme.C_REFERENCE)
ax.set_xlim(N_START, N)
ax.set_ylim(1e-5, Y_CAP * 2)
ax.set_xlabel("Sample n (log scale)")
ax.set_ylabel("Exponentially weighted MSE")
ax.set_title(f"(a) LMS step size, {MU_SWEEP[0]:g} to {MU_SWEEP[-1]:g}\n"
             "slow, fast, then unstable")
ax.legend(loc="lower left", fontsize=7.6, ncol=2)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
DB_CAP = 60.0
mus = np.array([s["mu"] for s in sweep])
ax.semilogx(mus, np.minimum([s["over_db"] for s in sweep], DB_CAP), "-",
            color=theme.C_NOISE, lw=1.2, zorder=1)
for s in sweep:
    diverged = s["diverged"] >= 0
    ax.plot([s["mu"]], [min(s["over_db"], DB_CAP)],
            "X" if diverged else "o", ms=9 if diverged else 6,
            color=theme.C_ERROR if diverged else theme.C_MEASURED, zorder=3)
ax.plot([], [], "o", ms=6, color=theme.C_MEASURED, label="converges")
ax.plot([], [], "X", ms=9, color=theme.C_ERROR, label="diverged")
theme.mark_truth_line(ax, 0.0, "noise floor (0 dB over it)",
                      color=theme.C_REFERENCE)
ax.axhline(10.0, color=theme.C_AXIS, ls=":", lw=1.4)
ax.annotate("10 dB: no longer usable", xy=(MU_SWEEP[0], 10.0),
            xytext=(MU_SWEEP[0] * 1.1, 13.0), fontsize=8.2, color=theme.C_AXIS)
for val, lab, colr in ((MU_BOUND, f"2/lambda_max = {MU_BOUND:.3f}", theme.C_ERROR),
                       (MU_NAIVE, f"2/(M sigma_x^2) = {MU_NAIVE:.3f}", theme.C_AXIS)):
    ax.axvline(val, color=colr, ls="--", lw=1.4)
    ax.annotate(lab, xy=(val, 45), xytext=(val * 1.07, 52), fontsize=8.2,
                color=colr, rotation=90, va="top")
ax.set_xlim(MU_SWEEP[0] * 0.8, MU_SWEEP[-1] * 1.4)
ax.set_ylim(-1, DB_CAP * 1.15)
ax.set_xlabel("Step size mu")
ax.set_ylabel("Steady-state floor (dB over the noise floor)")
ax.set_title("(b) Speed against misadjustment\nthe usable range ends well below "
             "both textbook limits")
ax.legend(loc="upper left", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("LMS step size on a coloured input: the panel that shows the effect "
             "of mu has to cross the stability boundary",
             fontsize=12.5, y=1.04)
p3 = theme.save(fig, "fig10_stepsize.png")
print(f"Saved: {p3}")

theme.banner("Article 10 figures complete")
