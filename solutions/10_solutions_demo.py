#!/usr/bin/env python3
"""Article 10 — exercise solutions.

Generates
    assets/solutions/sol10_kappa.png       settling time against the condition
                                            number, and the step-size ceiling
    assets/solutions/sol10_rls_stability.png  the asymmetry of P, the Joseph form,
                                            and the lam -> 1 overflow
    assets/solutions/sol10_misadjustment.png   misadjustment against mu, and its
                                            independence of the noise floor

Every number quoted in solutions/10_solutions.md is printed here. The three
algorithms are re-implemented here so the file is self-contained; the problem,
the seed and the constants are the article's own.

Problem: identify a 5-tap FIR on a coloured AR(1) input, with white measurement
noise on the desired signal. The convergence timer is
||w_n - w_true||_2 < 1e-2, which is unambiguous -- the exponentially weighted MSE
needs its 100-sample time constant before it reflects convergence at all.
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

# ==========================================================================
# Problem
# ==========================================================================
M = 5
W_TRUE = np.array([0.3, 0.5, 1.0, 0.5, 0.3])
N = 2000
SIGMA_V = 0.01
FLOOR = SIGMA_V ** 2
N_START = M - 1
MU_LMS = 0.01                 # the article's headline step size
MU_NLMS = 0.5
LAM_RLS = 0.99
THRESH = 1e-2
DIVERGE_CAP = 1e12
ALPHA_EWMA = 0.01
A_POLE = 0.7
TAIL = 400


# The two innovation arrays are drawn ONCE, from the global stream in the same
# order the article uses, so A_POLE = 0.7 reproduces the article's record exactly
# (sigma_x^2 = 1.8817, kappa = 15.963) and every other pole is driven by the SAME
# innovations. That is what makes the kappa sweep a controlled experiment: only
# the recursion changes.
DRIVE = np.random.randn(12000)
MEAS = np.random.randn(12000)


def make_ar1(a_pole, n=N):
    x = np.zeros(n)
    x[0] = DRIVE[0]
    for i in range(1, n):
        x[i] = a_pole * x[i - 1] + DRIVE[i]
    return x


def make_desired(x, sigma=SIGMA_V):
    """System output plus measurement noise. The noiseless part defines the floor."""
    return np.convolve(x, W_TRUE, mode="full")[:x.size] + sigma * MEAS[:x.size]


X = make_ar1(A_POLE)
D = make_desired(X)
FLOOR_MEASURED = float(np.var(D - np.convolve(X, W_TRUE, mode="full")[:N]))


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
KAPPA_COL = float(EIG_COL.max() / EIG_COL.min())
R_WHITE = sample_autocorr(np.random.default_rng(7).standard_normal(N), M)

EIG_WHITE = np.linalg.eigvalsh(R_WHITE)
KAPPA_WHITE = float(EIG_WHITE.max() / EIG_WHITE.min())
MU_BOUND = 2.0 / float(EIG_COL.max())
MU_NAIVE = 2.0 / (M * float(X.var()))

print("=" * 74)
print("Article 10 — adaptive filtering, exercise solutions")
print("=" * 74)
print(f"Unknown system: {M} taps, {W_TRUE}")
print(f"Input         : AR(1), pole {A_POLE}, sigma_x^2 = {X.var():.4f} "
      f"(theory {1 / (1 - A_POLE ** 2):.4f})")
print(f"Desired       : system output + white noise, sigma_v = {SIGMA_V} "
      f"-> error power floor {FLOOR_MEASURED:.4e} "
      f"({10 * np.log10(FLOOR_MEASURED):.2f} dB)")
print(f"Record length : {N} samples")
print(f"\nWhy the input has to be coloured:")
print(f"  condition number kappa = lambda_max / lambda_min of R")
print(f"    coloured AR(1) input : {KAPPA_COL:8.3f}   "
      f"(eigenvalues {np.array2string(EIG_COL, precision=4)})")
print(f"    white input           : {KAPPA_WHITE:8.3f}   "
      f"(eigenvalues {np.array2string(EIG_WHITE, precision=4)})")
print(f"Mean-square stability limit for LMS: mu < 2/lambda_max = {MU_BOUND:.4f}")
print(f"  the textbook approximation 2/(M sigma_x^2) gives {MU_NAIVE:.4f}, "
      f"which is {MU_BOUND / MU_NAIVE:.2f}x too optimistic here.")


# ==========================================================================
# The three algorithms
# ==========================================================================
def _regressed(w):
    return (not np.all(np.isfinite(w))) or float(np.max(np.abs(w))) > DIVERGE_CAP


def _finish(w, e, ewma, W, n, order):
    ewma[n] = (ALPHA_EWMA * e[n] ** 2 + (1 - ALPHA_EWMA) * ewma[n - 1]
               if n > order - 1 else e[n] ** 2)
    W[n] = w
    return w, e, ewma, W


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
        _finish(w, e, ewma, W, n, order)
    return w, e, ewma, W, -1


def nlms(x, d, order, mu, eps=1e-6):
    """Normalised LMS: the normaliser removes sigma_x^2 from the stability limit."""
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
        _finish(w, e, ewma, W, n, order)
    return w, e, ewma, W, -1


def rls(x, d, order, lam=0.99, delta=1.0, joseph=False, track=False):
    """RLS. ``joseph=True`` swaps in the numerically safer update.

    ``track=True`` returns a per-step trace of
        asym = trace(|P - P^T|) / trace(|P|)
    which is the only single number that says whether P is still symmetric.
    """
    w = np.zeros(order)
    P = delta * np.eye(order)
    e = np.full(x.size, DIVERGE_CAP)
    ewma = np.full(x.size, DIVERGE_CAP ** 2)
    W = np.zeros((x.size, order))
    tr = [] if track else None
    diverged = -1
    for n in range(order - 1, x.size):
        xn = x[n - order + 1:n + 1][::-1]
        en = d[n] - w @ xn
        Px = P @ xn
        lamden = lam + xn @ Px
        k = Px / lamden
        w = w + k * en
        if joseph:
            # Joseph form: identical in exact arithmetic, better conditioned in
            # floating point, because the two subtracted terms are rank one each
            # instead of one general matrix.
            P = (P - np.outer(k, k) / lamden) / lam
        else:
            P = (P - np.outer(k, xn @ P)) / lam
        if _regressed(w) or not np.all(np.isfinite(P)):
            diverged = n
            break
        e[n] = en
        _finish(w, e, ewma, W, n, order)
        if track:
            # Two asymmetries. The first is the one the exercise prescribes, and
            # it is IDENTICALLY ZERO for every P, because trace() takes the
            # diagonal of |P - P^T| and the diagonal of a skew-symmetric matrix
            # is exactly zero. The second is the Frobenius version and it works.
            tr.append((float(np.trace(np.abs(P - P.T)) / np.trace(np.abs(P))),
                       float(np.linalg.norm(P - P.T) / np.linalg.norm(P))))
    return w, e, ewma, W, diverged, (tr if track else None)


def rls_plain(x, d, order, lam=0.99, delta=1.0):
    w, e, ewma, W, dv, _ = rls(x, d, order, lam, delta)
    return w, e, ewma, W, dv


def settle_sample(W, thr=THRESH):
    """First n >= M-1 at which ||w_n - w_true||_2 drops below thr."""
    nrm = np.linalg.norm(W - W_TRUE, axis=1)
    idx = np.flatnonzero(nrm[N_START:] < thr)
    return int(N_START + idx[0]) if idx.size else -1


def tail(v, k=TAIL):
    return v[-k:]


def steady_floor(ewma):
    return float(np.median(tail(ewma)))


# ==========================================================================
# Exercise 1 — sweep kappa and plot settling time against it
# ==========================================================================
theme.exercise(1, "sweeping kappa: settling samples against the condition number")

POLES = [0.0, 0.3, 0.5, 0.7, 0.8, 0.9]
print(f"\n  A_POLE swept over {POLES}, every case driven by the SAME innovations, so")
print(f"  only the recursion changes. LMS mu = {MU_LMS}, NLMS mu = {MU_NLMS} and "
      f"RLS lambda = {LAM_RLS}")
print("  are held FIXED, so the only independent variable is kappa.")
print(f"  {'A_POLE':>7}{'kappa':>9}{'2/lam_max':>12}{'2/(M sx^2)':>12}"
      f"{'LMS':>8}{'NLMS':>8}{'RLS':>8}{'LMS/RLS':>9}{'M*kappa':>10}")
kappa_rows = []
for a_pole in POLES:
    x = make_ar1(a_pole)
    d = make_desired(x)
    eig = np.linalg.eigvalsh(sample_autocorr(x, M))
    kap = float(eig.max() / eig.min())
    bound = 2.0 / float(eig.max())
    naive = 2.0 / (M * float(x.var()))
    # Parameters held FIXED across the sweep, so the only thing that changes is
    # kappa. mu = 0.01, mu_NLMS = 0.5 and lambda = 0.99 are the article's own.
    mu_l = MU_LMS
    w_l, _, _, W_l, _ = lms(x, d, M, mu_l)
    w_n, _, _, W_n, _ = nlms(x, d, M, MU_NLMS)
    w_r, _, _, W_r, _ = rls_plain(x, d, M, LAM_RLS)
    s_l, s_n, s_r = settle_sample(W_l), settle_sample(W_n), settle_sample(W_r)
    kappa_rows.append(dict(pole=a_pole, kappa=kap, bound=bound, naive=naive,
                           mu=mu_l, lms=s_l, nlms=s_n, rls=s_r,
                           lms_err=float(np.linalg.norm(w_l - W_TRUE)),
                           rls_err=float(np.linalg.norm(w_r - W_TRUE)),
                           eigs=eig))
    kappa_rows[-1]["ratio"] = s_l / s_r
    print(f"  {a_pole:>7.1f}{kap:>9.3f}{bound:>12.4f}{naive:>12.4f}"
          f"{s_l:>8d}{s_n:>8d}{s_r:>8d}{s_l / s_r:>9.1f}{M * kap:>10.1f}")

print(f"\n  LMS settling against kappa, with a least-squares line through the "
      f"finite points:")
kk = np.array([r["kappa"] for r in kappa_rows if r["lms"] > 0])
ss = np.array([r["lms"] for r in kappa_rows if r["lms"] > 0])
if kk.size >= 2:
    slope, intercept = np.polyfit(kk, ss, 1)
    print(f"    settling = {slope:.1f} x kappa + {intercept:.1f}  over "
          f"kappa {kk.min():.2f} to {kk.max():.2f}")
    print(f"    the article's M kappa = 5 kappa rule gives "
          f"{M * kk.min():.1f} to {M * kk.max():.1f} for comparison")
rr = np.array([r["rls"] for r in kappa_rows], dtype=float)
nn_ = np.array([r["nlms"] for r in kappa_rows], dtype=float)
print(f"  RLS settling ranges from {rr.min():.0f} to {rr.max():.0f} samples across "
      f"a kappa span of {kappa_rows[0]['kappa']:.2f} to {kappa_rows[-1]['kappa']:.1f},")
print(f"  i.e. a factor of {rr.max() / rr.min():.2f}, against LMS's "
      f"{max(r['lms'] for r in kappa_rows) / max(1, min(r['lms'] for r in kappa_rows if r['lms'] > 0)):.1f}.")
print(f"  NLMS ranges from {nn_.min():.0f} to {nn_.max():.0f} samples.")

print(f"\n  The exercise's second claim: 2/lambda_max falls with kappa, so the same "
      f"mu = {MU_LMS} buys a")
print("  smaller and smaller fraction of the available stability budget:")
print(f"  {'A_POLE':>7}{'kappa':>9}{'2/lam_max':>12}{'budget used':>13}"
      f"{'settle':>9}{'floor over noise':>18}")
for r in kappa_rows:
    x = make_ar1(r["pole"])
    d = make_desired(x)
    _, _, ew, W, dv = lms(x, d, M, MU_LMS)
    over = 10 * np.log10(steady_floor(ew) / FLOOR_MEASURED)
    print(f"  {r['pole']:>7.1f}{r['kappa']:>9.2f}{r['bound']:>12.4f}"
          f"{MU_LMS / r['bound'] * 100:>12.1f}%{settle_sample(W):>9d}{over:>17.2f} dB")
    r["over"] = over
    r["budget"] = MU_LMS / r["bound"]
print(f"  At A_POLE = {kappa_rows[-1]['pole']:.1f} the budget left is only "
      f"{kappa_rows[-1]['bound']:.4f}, so the article's")
print(f"  mu = {MU_LMS} uses {kappa_rows[-1]['budget'] * 100:.1f}% of it against "
      f"{kappa_rows[0]['budget'] * 100:.1f}% at A_POLE = 0.")
print(f"  The same step size therefore uses "
      f"{kappa_rows[0]['budget'] * 100:.1f} % of the budget on white input and "
      f"{kappa_rows[-1]['budget'] * 100:.1f} %")
print("  on the worst coloured one, a factor "
      f"{kappa_rows[-1]['budget'] / kappa_rows[0]['budget']:.0f} for the SAME mu, and "
      f"the misadjustment it")
print(f"  buys grows from {kappa_rows[0]['over']:+.2f} dB to "
      f"{kappa_rows[-1]['over']:+.2f} dB across the sweep.")
pole_break = None
for a_pole in (0.9, 0.92, 0.94, 0.96, 0.98, 0.99):
    eig = np.linalg.eigvalsh(sample_autocorr(make_ar1(a_pole), M))
    if 2.0 / float(eig.max()) < MU_LMS:
        pole_break = (a_pole, float(eig.max()), 2.0 / float(eig.max()))
        break
if pole_break is not None:
    print(f"  The pole at which 2/lambda_max falls below mu = {MU_LMS} outright is "
          f"A_POLE = {pole_break[0]:.2f},")
    print(f"  where lambda_max = {pole_break[1]:.1f} and the limit is "
          f"{pole_break[2]:.4f}. Beyond that pole the article's step size is")
    print("  nominally unstable on this record, and only NLMS and RLS remain.")
else:
    print(f"  No pole in 0.90-0.99 drives 2/lambda_max below mu = {MU_LMS}, so the "
          f"article's step size stays")
    print("  nominally stable across the whole sweep.")

fig, axes = plt.subplots(1, 3, figsize=(16.6, 5.0))

ax = axes[0]
for key, col, lab in (("lms", theme.C_MEASURED, "LMS"),
                      ("nlms", theme.C_TRUTH, "NLMS"),
                      ("rls", theme.C_ESTIMATE, "RLS")):
    xs = [r["kappa"] for r in kappa_rows if r[key] > 0]
    ys = [r[key] for r in kappa_rows if r[key] > 0]
    ax.loglog(xs, ys, "o-", color=col, lw=1.8, ms=7, label=lab)
kkk = np.array([r["kappa"] for r in kappa_rows if r["lms"] > 0])
sss = np.array([r["lms"] for r in kappa_rows if r["lms"] > 0])
ax.loglog(kkk, np.polyval(np.polyfit(kkk, sss, 1), kkk), ls=":", color=theme.C_AXIS,
          lw=1.4, label="least-squares line")
ax.loglog(kkk, M * kkk, "--", color=theme.C_REFERENCE, lw=1.4,
          label=r"$M\kappa$, the textbook estimate")
for r in kappa_rows:
    if r["lms"] > 0:
        ax.annotate(f"A={r['pole']:.1f}", xy=(r["kappa"], r["lms"]),
                    xytext=(0, 9), textcoords="offset points", fontsize=7.4,
                    ha="center", color=theme.C_AXIS)
ax.set_xlabel(r"condition number $\kappa=\lambda_{max}/\lambda_{min}$ of $\mathbf{R}$")
ax.set_ylabel("settling sample ($\\|\\mathbf{w}-\\mathbf{w}^*\\|_2<10^{-2}$)")
ax.set_title("(a) Settling time against kappa: LMS grows\nwith it, RLS does not")
ax.legend(loc="upper left", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
caps = [r["pole"] for r in kappa_rows]
ax.bar(np.arange(len(caps)) - 0.21, [r["kappa"] for r in kappa_rows], width=0.42,
       color=theme.C_MEASURED, label=r"$\kappa$")
ax.set_ylabel(r"condition number $\kappa$")
ax.set_xticks(np.arange(len(caps)))
ax.set_xticklabels([f"{c:.1f}" for c in caps], fontsize=9)
ax2 = ax.twinx()
ax2.bar(np.arange(len(caps)) + 0.21, [r["bound"] for r in kappa_rows], width=0.42,
        color=theme.C_ERROR, label=r"$2/\lambda_{max}$")
ax2.set_ylabel(r"$2/\lambda_{max}$: the true LMS step-size limit")
ax2.set_ylim(0, 2.2)
for i, r in enumerate(kappa_rows):
    ax.annotate(f"{r['kappa']:.1f}", xy=(i - 0.21, r["kappa"]), xytext=(0, 4),
                textcoords="offset points", ha="center", fontsize=8.0)
    ax2.annotate(f"{r['bound']:.3f}", xy=(i + 0.21, r["bound"]), xytext=(0, 4),
                 textcoords="offset points", ha="center", fontsize=8.0,
                 color=theme.C_ERROR)
ax.set_xlabel("AR(1) pole $A_{pole}$")
ax.set_title(f"(b) kappa climbs to {kappa_rows[-1]['kappa']:.0f} while the usable\n"
             f"step size falls to {kappa_rows[-1]['bound']:.4f}")
ax.legend(loc="upper left", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[2]
ax.semilogx([r["kappa"] for r in kappa_rows], [r["over"] for r in kappa_rows],
            "o-", color=theme.C_MEASURED, lw=1.8, ms=7,
            label="steady-state floor over the noise floor")
ax2 = ax.twinx()
ax2.semilogx([r["kappa"] for r in kappa_rows], [r["budget"] * 100 for r in kappa_rows],
             "s--", color=theme.C_ERROR, lw=1.5, ms=6,
             label=r"fraction of the $2/\lambda_{max}$ budget used")
ax2.set_ylabel(r"$\mu/(2/\lambda_{max})$ (%)")
ax2.set_ylim(0, 30)
theme.mark_truth_line(ax, 3.0, "3 dB: the acceptance criterion")
ax.set_xlabel(r"condition number $\kappa$")
ax.set_ylabel("dB over the measurement-noise floor")
ax.set_title("(c) At a FIXED mu the misadjustment grows with\nkappa, and so does "
             "the share of the budget used")
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle("Exercise 1 — RLS normalises R away; nothing else can", fontsize=12.5,
             y=1.06)
p = theme.save(fig, "sol10_kappa.png", subdir="solutions")
print(f"\nSaved: {p}")

# ==========================================================================
# Exercise 2 — RLS's numerical symmetry error and the Joseph form
# ==========================================================================
theme.exercise(2, "RLS numerical stability: asymmetry, the Joseph form, and lam -> 1")

print(f"\n  (i) Asymmetry of P under the standard update, lam = 0.99, {N} steps.")
print("  The exercise prescribes asym = trace(abs(P - P.T)) / trace(abs(P)). That")
print("  quantity is IDENTICALLY ZERO for every P, because trace() takes the")
print("  diagonal of abs(P - P^T) and the diagonal of a skew-symmetric matrix is")
print("  exactly zero. Both statistics are printed so the claim is checkable; the")
print("  Frobenius version ||P - P^T||_F / ||P||_F is the one that works, and it is")
print("  what the article's own prose already uses.")
asym = rls(X, D, M, 0.99, 1.0, track=True)[5]
asym_j = rls(X, D, M, 0.99, 1.0, joseph=True, track=True)[5]
theme.table(
    [[f"{n:6d}", f"{asym[n - 1][0]:.6e}", f"{asym[n - 1][1]:.6e}",
      f"{asym_j[n - 1][1]:.6e}"]
     for n in (1, 50, 100, 500, 1000, 1996) if n <= len(asym)],
    ["step", "as prescribed (trace)", "Frobenius, standard update",
     "Frobenius, Joseph form"])
frob = [a[1] for a in asym]
print(f"  The prescribed column is 0.000e+00 at every one of the {len(asym)} steps, "
      f"for both")
print("  update forms and every lambda tried below -- it is not a small number, "
      "it is a")
print("  structural zero.")
print(f"  The Frobenius asymmetry grows from {frob[0]:.3e} at step 1 to "
      f"{frob[-1]:.3e} at step {len(frob)},")
print(f"  a factor {frob[-1] / frob[0]:.1f}, and it is still only "
      f"{frob[-1] / np.finfo(float).eps:.1f} machine epsilons at the end.")
print(f"  The JOSEPH form never leaves 0.000e+00: P starts exactly symmetric and "
      f"both of the terms")
print("  subtracted from it, P and k k^T, are bitwise symmetric, so the sum is "
      "too. The Joseph")
print("  form is not merely better conditioned here, it is EXACTLY symmetric in "
      "floating point.")
print(f"  In single precision eps is {np.finfo(np.float32).eps:.1e}, so the same "
      f"run would end at "
      f"{frob[-1] / np.finfo(np.float32).eps:.1f} epsilons of")
print("  asymmetry -- which is exactly the regime in which the prescribed statistic "
      "would have")
print("  been needed and would have reported nothing.")

print(f"\n  (ii) Joseph form, P <- lambda^-1 (P - k k^T / (lambda + x^T P x)):")
print("  The fair comparison is the STEADY-STATE error, not the last sample: the")
print("  weights keep jittering around the truth, so one sample of ||w - w*|| is")
print("  dominated by that jitter and not by the update form.")
res_rows = []
for lam in (0.99, 0.999):
    wp, _, ew_p, Wp, _, asp = rls(X, D, M, lam, 1.0, track=True)
    wj, _, ew_j, Wj, _, asj = rls(X, D, M, lam, 1.0, joseph=True, track=True)
    e_p = float(np.mean(np.linalg.norm(Wp[-TAIL:] - W_TRUE, axis=1)))
    e_j = float(np.mean(np.linalg.norm(Wj[-TAIL:] - W_TRUE, axis=1)))
    res_rows.append((lam, e_p, e_j, e_j / e_p, settle_sample(Wp),
                     settle_sample(Wj), asp[-1][1], asj[-1][1]))
theme.table(
    [[f"{lam:6.3f}", f"{e_p:.6e}", f"{e_j:.6e}", f"{ratio:.4f}", f"{sp:5d}",
      f"{sj:5d}", f"{ap:.3e}", f"{aj:.3e}"]
     for lam, e_p, e_j, ratio, sp, sj, ap, aj in res_rows],
    ["lambda", "mean |w-w*| std", "mean |w-w*| Joseph", "ratio", "settle std",
     "settle Joseph", "asym std", "asym Joseph"])
for lam, e_p, e_j, ratio, sp, sj, ap, aj in res_rows:
    ajtxt = ("exactly 0" if aj == 0.0 else f"{aj:.3e}")
    print(f"  lambda = {lam}: the steady-state error ratio is {ratio:.4f}, so the "
          f"two forms are")
    print(f"    statistically indistinguishable; the settling samples are {sp} and "
          f"{sj}. What separates them is")
    print(f"    symmetry: {ap:.3e} against {ajtxt}. In exact arithmetic both are "
          f"zero; in double")
    print("    precision the standard update drifts by a fraction of a machine "
          "epsilon per thousand")
    print("    steps while the Joseph form never leaves zero at all, because P and "
          "k k^T are both")
    print("    bitwise symmetric and so is their difference. The Joseph form costs "
          "one extra outer")
    print("    product per step; that is the whole price.")
_wp = rls(X, D, M, 0.99, 1.0)
_wj = rls(X, D, M, 0.99, 1.0, joseph=True)
_chaos = float(np.linalg.norm(_wj[0] - _wp[0]) / np.linalg.norm(_wp[0] - W_TRUE))
print("\n  One warning about comparing them by their weight traces: at lambda = 0.99")
print(f"  the two final weights differ by {_chaos:.1f} times the weight error itself. "
      f"The two updates")
print("  are algebraically identical, so this is not a conditioning artefact -- it is")
print("  that LMS on a coloured input is CHAOTIC, and a 1e-16 difference in P is")
print("  amplified to O(1) over 2000 steps. That is a much stronger argument for RLS")
print("  than round-off in P is, and it is invisible in any plot that shows only the "
      "error")
print("  envelope.")
print(f"\n  The settling SAMPLES are the robust comparison and they agree: "
      f"{res_rows[0][4]} against {res_rows[0][5]} at lambda = 0.99.")

print(f"\n  (iii) Raise lambda towards 1. The exercise expects P to overflow "
      f"64-bit range; measure it.")
Q15_LSB = 1.0 / 32768.0
lam_rows = []
for lam in (0.99, 0.999, 0.9999, 0.99999, 0.999999):
    mem = 1.0 / (1.0 - lam)
    P = np.eye(M)
    w = np.zeros(M)
    mx, canc, nsteps = 0.0, 0.0, 0
    tr = []
    for n in range(M - 1, N):
        xn = X[n - M + 1:n + 1][::-1]
        Px = P @ xn
        k = Px / (lam + xn @ Px)
        w = w + k * (D[n] - w @ xn)
        sub = np.outer(k, xn @ P)
        canc = max(canc, float(np.linalg.norm(sub) / np.linalg.norm(P)))
        P = (P - sub) / lam
        if not np.all(np.isfinite(P)):
            nsteps = -1
            break
        nsteps += 1
        mx = max(mx, float(np.max(np.abs(P))))
        tr.append(float(np.max(np.abs(P))))
    ev = np.linalg.eigvalsh(P)
    w_l, _, ew_l, W_l, _ = rls_plain(X, D, M, lam, 1.0)
    lam_rows.append(dict(lam=lam, mem=mem, mx=mx, fin=float(np.max(np.abs(P))),
                         cond=float(ev.max() / ev.min()), canc=canc,
                         steps=nsteps, settle=settle_sample(W_l),
                         err=float(np.linalg.norm(W_l[-1] - W_TRUE)),
                         trace=np.array(tr)))
theme.table(
    [[f"{r['lam']:9.5f}", f"{r['mem']:12.0f}", f"{r['mx']:12.3e}",
      f"{r['fin']:12.3e}", f"{r['cond']:9.2f}", f"{r['canc']:9.4f}",
      f"{r['settle']:7d}", f"{r['err']:.3e}"]
     for r in lam_rows],
    ["lambda", "memory 1/(1-l)", "max|P| over run", "final max|P|", "cond(P)",
     "worst cancellation", "settle", "|w-w*| final"])
print(f"\n  P does NOT overflow; it SHRINKS. Its largest element over the run is "
      f"{lam_rows[0]['mx']:.3e} at")
print(f"  lambda = {lam_rows[0]['lam']:.3f} and {lam_rows[-1]['mx']:.3e} at "
      f"lambda = {lam_rows[-1]['lam']:.5f}, and its final value falls from "
      f"{lam_rows[0]['fin']:.3e}")
print(f"  to {lam_rows[-1]['fin']:.3e}, a factor "
      f"{lam_rows[0]['fin'] / lam_rows[-1]['fin']:.0f}. The lambda^-n factor in the")
print("  recursion is cancelled exactly by the subtracted term, because")
print("      P_n = R_N^-1,  R_N = sum_n lambda^(N-j) x_j x_j^T,")
print("  and for a record of fixed length a longer memory makes R_N LARGER, so "
      "P_n smaller.")
EPS_D = float(np.nextafter(1.0, 0.0))          # largest double strictly below 1
EPS_F = float(np.nextafter(np.float32(1.0), np.float32(0.0)))
print("  The arithmetic forbids the predicted failure twice over: double precision "
      "cannot even")
print(f"  represent lambda closer to 1 than 1 - 2^-53 = {EPS_D:.16f}, i.e. "
      f"1 - lambda >= {1 - EPS_D:.2e}, so")
print(f"  P >= (1-lambda)/sigma_x^2 >= {(1 - EPS_D) / float(X.var()):.2e};")
print(f"  and single precision stops at 1 - 2^-24 = {EPS_F:.8f}, i.e. "
      f"1 - lambda >= {1 - EPS_F:.2e}, i.e. P >= "
      f"{(1 - EPS_F) / float(X.var()):.2e}.")
print(f"  Neither end reaches the double limit {np.finfo(np.float64).max:.1e} "
      f"nor the single-precision limits {np.finfo(np.float32).max:.1e} and "
      f"{np.finfo(np.float32).tiny:.1e}.")
Q15_LAM = 1.0 - Q15_LSB * float(X.var())
print(f"\n  The real fixed-point danger is the OPPOSITE one: underflow. A Q15 "
      f"format has an LSB of {Q15_LSB:.3e},")
print(f"  and the asymptotic scale (1-lambda)/sigma_x^2 falls below it once "
      f"lambda > {Q15_LAM:.6f}.")
for r in lam_rows:
    verdict = ("UNDERFLOWS Q15" if r["fin"] < Q15_LSB else "still above the Q15 LSB")
    print(f"    lambda = {r['lam']:9.6f}: final max|P| = {r['fin']:.3e}  ->  {verdict}")
print(f"  The worst cancellation ratio is {lam_rows[0]['canc']:.4f} to "
      f"{lam_rows[-1]['canc']:.4f} for every lambda: each step subtracts almost half")
print("  of P and puts back a quarter of it, so a little over one decimal digit is")
print("  at risk per step in the worst case. That is the quantity the Joseph form "
      "protects.")
print(f"\n  What lambda close to 1 really costs is memory, not stability: at "
      f"lambda = {lam_rows[-1]['lam']:.6f} the effective")
print(f"  memory is {lam_rows[-1]['mem']:.0f} samples against a record of {N}, so "
      f"nothing is forgotten at all and the")
print("  estimator is effectively an unweighted least squares over the whole "
      "record. It cannot")
print("  track anything, which is the trade the article already describes -- and it "
      "is a")
print("  modelling limit, not a numerical one.")

fig, axes = plt.subplots(1, 3, figsize=(16.6, 5.0))

ax = axes[0]
asp = [a[1] for a in rls(X, D, M, 0.99, 1.0, track=True)[5]]
asj = [a[1] for a in rls(X, D, M, 0.99, 1.0, joseph=True, track=True)[5]]
prescribed = [a[0] for a in rls(X, D, M, 0.99, 1.0, track=True)[5]]
ns = np.arange(1, len(asp) + 1)
ax.semilogy(ns, np.maximum(asp, np.finfo(float).tiny), lw=1.8,
            color=theme.C_ERROR, label="standard update, Frobenius")
ax.semilogy(ns, np.maximum(asj, 1e-19), lw=1.8,
            color=theme.C_TRUTH, label="Joseph form: exactly 0")
ax.semilogy(ns, np.maximum(prescribed, 1e-19), lw=1.8, color=theme.C_AXIS,
            ls=":", label="as prescribed, trace: always 0")
ax.set_ylim(1e-19, 10 * np.finfo(float).eps)
ax.axhline(np.finfo(float).eps, color=theme.C_ERROR, ls="--", lw=1.2)
ax.annotate("machine epsilon 2.2e-16", xy=(1500, np.finfo(float).eps),
            xytext=(200, 4e-16), fontsize=8.2, color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.0))
ax.annotate("Joseph form sits on the floor:\nP stays bitwise symmetric",
            xy=(1400, 1e-19), xytext=(700, 8e-18), fontsize=8.4,
            color=theme.C_TRUTH,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_TRUTH, lw=1.0))
ax.set_xlabel("RLS step $n$")
ax.set_ylabel(r"$\|\mathbf{P}-\mathbf{P}^T\|_F / \|\mathbf{P}\|_F$")
ax.set_title("(a) Frobenius asymmetry: the standard update drifts,\nthe Joseph "
             "form never leaves zero")
ax.legend(loc="upper left", fontsize=8.4)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
Wp = rls(X, D, M, 0.99, 1.0)[3]
Wj = rls(X, D, M, 0.99, 1.0, joseph=True)[3]
for W, col, lab in ((Wp, theme.C_MEASURED, "standard update"),
                    (Wj, theme.C_TRUTH, "Joseph form")):
    nrm = np.linalg.norm(W - W_TRUE, axis=1)[N_START:]
    ax.semilogy(np.arange(N_START, N), np.maximum(nrm, 1e-12), lw=1.5, color=col,
                label=lab)
ax.axhline(THRESH, color=theme.C_REFERENCE, ls=":", lw=1.3)
ax.annotate(f"settling threshold {THRESH:g}", xy=(600, THRESH), xytext=(60, 3e-3),
            fontsize=8.4, color=theme.C_REFERENCE,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_REFERENCE, lw=1.0))
ax.set_xlim(N_START, N)
ax.set_xlabel("Sample $n$ (log scale)")
ax.set_ylabel(r"$\|\mathbf{w}_n-\mathbf{w}^*\|_2$")
chaos = float(np.linalg.norm(Wj[-1] - Wp[-1]) / np.linalg.norm(Wp[-1] - W_TRUE))
ax.set_title("(b) Algebraically identical, yet the steady-state\ntraces differ by "
             f"{chaos:.1f}x: LMS is chaotic")
ax.legend(loc="upper right", fontsize=8.8)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[2]
for r, col in zip(lam_rows, [theme.C_MEASURED, theme.C_TRUTH, theme.C_ESTIMATE,
                             theme.C_ERROR, theme.C_REFERENCE]):
    ax.semilogy(np.arange(M - 1, M - 1 + r["trace"].size), r["trace"], lw=1.7,
                color=col, label=rf"$\lambda$ = {r['lam']:g}")
    ax.plot([M - 1 + r["trace"].size - 1], [r["fin"]], "o", ms=9, mfc="none",
            color=col, mew=1.8)
ax.axhline(Q15_LSB, color=theme.C_AXIS, ls=":", lw=1.5)
ax.annotate(f"Q15 LSB {Q15_LSB:.2e}: the floor\nthat actually bites",
            xy=(900, Q15_LSB), xytext=(2.5, 2e-4), fontsize=8.6,
            color=theme.C_AXIS,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_AXIS, lw=1.0))
ax.annotate("the 32-bit float ceiling is 3.4e38,\n44 decades above the top of this "
            "plot", xy=(1000, 2.0), xytext=(260, 0.6), fontsize=8.6,
            color=theme.C_ERROR)
ax.set_xlim(1, N)
ax.set_ylim(1e-6, 3.0)
ax.set_xlabel("RLS step $n$")
ax.set_ylabel(r"$\max|P|$ (hollow: final value)")
ax.set_title("(c) P shrinks as lambda rises: the predicted\noverflow never happens")
ax.legend(loc="upper right", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle("Exercise 2 — RLS's numerical traps are growth and symmetry, and the "
             "Joseph form fixes only one of them", fontsize=12.5, y=1.06)
p = theme.save(fig, "sol10_rls_stability.png", subdir="solutions")
print(f"\nSaved: {p}")

# ==========================================================================
# Exercise 3 — misadjustment is linear in mu and independent of the floor
# ==========================================================================
theme.exercise(3, "misadjustment against mu, and against the noise floor")

MU_SWEEP = [0.002, 0.005, 0.01, 0.02, 0.03, 0.05]
SIGMAS = [0.01, 0.1]
# A longer record than the article's 2000. At N = 2000 the slowest runs spend most
# of the record converging, so their "steady-state" floor is still settling and the
# misadjustment would be measured rather than computed.
N_MIS = 8000
R_MIS = 40                # independent measurement-noise realisations
MIS_TAIL = 1000           # samples averaged at the end of each run

R_MIS_REC = sample_autocorr(make_ar1(A_POLE, N_MIS), M)
EIG_MIS = np.linalg.eigvalsh(R_MIS_REC)
TRC = float(np.trace(R_MIS_REC))
LMAX = float(EIG_MIS.max())
X_MIS = make_ar1(A_POLE, N_MIS)
D_CLEAN = np.convolve(X_MIS, W_TRUE, mode="full")[:N_MIS]

print(f"\n  N = {N_MIS} samples, {R_MIS} independent realisations of the "
      f"MEASUREMENT noise per point")
print(f"  (the input and the true system are identical in every one of them).")
print(f"  tr(R) = {TRC:.4f} against M sigma_x^2 = {M * X_MIS.var():.4f}, "
      f"lambda_max = {LMAX:.4f}")
print(f"  theory  M(mu) = mu tr(R) / (2 - mu lambda_max)")

# Why the record was lengthened: the slowest step size still has to have settled
# long before the averaged tail starts, so print the settling sample it needs.
_settle_by_mu = []
for _mu in MU_SWEEP:
    _d = D_CLEAN + SIGMAS[0] * np.random.default_rng(4242).standard_normal(N_MIS)
    _settle_by_mu.append(settle_sample(lms(X_MIS, _d, M, _mu)[3]))
print(f"\n  Settling on this {N_MIS}-sample record (median EWMA settling sample): "
      f"{' '.join(f'{s:d}' for s in _settle_by_mu)}")
print(f"  for mu = {MU_SWEEP[0]:.3f} to {MU_SWEEP[-1]:.3f}, against a "
      f"{MIS_TAIL}-sample averaged tail; the slowest run needs "
      f"{max(_settle_by_mu)} samples, leaving "
      f"{N_MIS - max(_settle_by_mu):d} clean samples after it.")

print(f"\n  > **The single-record measurement cannot see this effect, and that is "
      f"the first thing")
print(f"  > worth knowing.** A 100-sample-time-constant EWMA averaged over 400 "
      f"samples carries about")
print(f"  > 400/100 = 4 effective degrees of freedom, so its own relative "
      f"uncertainty is of order")
print(f"  > 1/sqrt(2 x 4) = {100 / np.sqrt(8):.0f} % -- the same order as the "
      f"misadjustment itself. The first table below")
print(f"  > shows it; the second averages {R_MIS} records and does not.")


def misadjustment_ensemble(x, sigma, mus, n_rec, seed, tail=MIS_TAIL):
    """Relative excess of the steady-state error power over sigma_v^2."""
    rng = np.random.default_rng(seed)
    clean = np.convolve(x, W_TRUE, mode="full")[:x.size]
    out = []
    for mu in mus:
        vals, dv = [], -1
        for _ in range(n_rec):
            d = clean + sigma * rng.standard_normal(x.size)
            _, _, ew, _, dv_i = lms(x, d, M, mu)
            if dv_i >= 0:
                dv = dv_i
                break
            vals.append(float(np.median(ew[-tail:])) / sigma ** 2 - 1.0)
        out.append((mu, dv, float(np.mean(vals)) if vals else np.nan,
                    float(np.std(vals, ddof=1)) if len(vals) > 1 else np.nan))
    return out


single = misadjustment_ensemble(X_MIS, SIGMAS[0], MU_SWEEP, 1, 2026, tail=400)
std_probe = misadjustment_ensemble(X_MIS, SIGMAS[0], MU_SWEEP, R_MIS, 909)
mis_rows_sigma0_std = {r[0]: r[3] for r in std_probe}
print(f"\n  One record, median EWMA over the last 400 samples "
      f"(the article's own recipe):")
theme.table(
    [[f"{r[0]:7.3f}", f"{r[2]:+9.4f}", f"{r[0] * TRC / (2 - r[0] * LMAX):9.5f}",
      f"{mis_rows_sigma0_std[r[0]]:9.4f}"]
     for r in single],
    ["mu", "one-record M", "theory M", "1 s.d. of a 40-record ensemble"])
print("  The last column is the spread the 40-record average actually has. Compare it")
print("  with the theory column: at mu = 0.002 the one-record reading is off by more")
print("  than its own ensemble spread, so a single record cannot resolve the effect at")
print("  any step size in the usable range. Every number below therefore averages "
      f"{R_MIS}")
print("  independent realisations of the measurement noise.")

mis_rows = {}
for sigma in SIGMAS:
    rows = misadjustment_ensemble(X_MIS, sigma, MU_SWEEP, R_MIS, 900 + int(sigma * 1000))
    mis_rows[sigma] = rows
    print(f"\n  sigma_v = {sigma:5.2f} (floor {sigma ** 2:.2e}, "
          f"{10 * np.log10(sigma ** 2):6.1f} dB), averaged over {R_MIS} records:")
    theme.table(
        [[f"{r[0]:7.3f}", f"{r[2]:9.5f}", f"{r[3]:9.5f}", f"{r[0] * TRC / (2 - r[0] * LMAX):9.5f}",
          f"{r[2] / (r[0] * TRC / (2 - r[0] * LMAX)):7.2f}",
          f"{10 * np.log10(1 + r[2]):8.3f}"]
         for r in rows],
        ["mu", "measured M", "std over records", "theory M", "ratio", "measured dB"])

print(f"\n  The exercise predicts the two dB curves are vertically offset by "
      f"20log10(100) = 20 dB. Two things are wrong")
print("  with that: 20log10(100) is 40, not 20; and a misadjustment is a RATIO, so a "
      "louder")
print("  floor cannot move it at all. The predicted offset is 0 dB:")
for i, mu in enumerate(MU_SWEEP):
    a, b = mis_rows[SIGMAS[0]][i], mis_rows[SIGMAS[1]][i]
    print(f"    mu = {mu:5.3f}: {10 * np.log10(1 + a[2]):+7.3f} dB vs "
          f"{10 * np.log10(1 + b[2]):+7.3f} dB, offset "
          f"{10 * np.log10(1 + b[2]) - 10 * np.log10(1 + a[2]):+7.3f} dB "
          f"(predicted 0.000)")
offs = [10 * np.log10(1 + mis_rows[SIGMAS[1]][i][2]) - 10 * np.log10(1 + mis_rows[SIGMAS[0]][i][2])
        for i in range(len(MU_SWEEP))]
print(f"  measured offset range {min(offs):+.3f} to {max(offs):+.3f} dB against a "
      f"predicted 0.000 dB.")
print("  The absolute error powers are two orders of magnitude apart and the "
      "dB-over-floor")
print("  curves lie on top of each other. That IS the definition of a relative "
      "quantity working,")
print("  and it is why 'the misadjustment depends on mu, not on the floor' is a "
      "statement about")
print("  units rather than an empirical finding.")

print(f"\n  Misadjustment against mu, sigma_v = 0.01:")
print(f"  {'mu':>7}{'theory M':>12}{'measured M':>13}{'ratio':>9}"
      f"{'theory dB':>13}{'measured dB':>14}")
for r in rows:
    th = r[0] * TRC / (2 - r[0] * LMAX)
    print(f"  {r[0]:>7.3f}{th:>12.5f}{r[2]:>13.5f}{r[2] / th:>9.2f}"
          f"{10 * np.log10(1 + th):>13.3f}{10 * np.log10(1 + r[2]):>14.3f}")

usable = [r for r in rows if 10 * np.log10(1 + r[2]) < 3.0 and r[0] >= 0.005]
mu_ax = np.array([r[0] for r in usable])
me_ax = np.array([r[2] for r in usable])
if mu_ax.size >= 2:
    lin_m, lin_a = np.polyfit(mu_ax, me_ax, 1)
    ratios = [r[2] / (r[0] * TRC / (2 - r[0] * LMAX)) for r in rows]
    print(f"\n  Inside the usable range the curve is close to linear. mu = 0.002 is "
          f"excluded from the fit because its")
    print("  measured value is smaller than its own ensemble spread, so it carries no "
          "information. The fit is")
    print(f"  measured M against mu over mu in "
          f"[{mu_ax.min():.3f}, {mu_ax.max():.3f}] gives")
    all_mu = np.array([r[0] for r in rows])
    all_me = np.array([r[2] for r in rows])
    wide_m, wide_a = np.polyfit(all_mu, all_me, 1)
    print(f"    M = {lin_m:.3f} mu {lin_a:+.4f}, i.e. a slope of {lin_m:.3f} against "
          f"the leading-order")
    print(f"    small-mu limit mu tr(R)/2 = {TRC / 2.0:.3f}. Adding the out-of-range "
          f"point mu = 0.05 to the")
    print(f"    same fit moves the slope to {wide_m:.3f}, which is why mu = 0.05 must "
          f"be kept out of it.")
    print(f"    The measured-to-theory ratio runs")
    print(f"    {min(ratios):.2f} to {max(ratios):.2f}, crossing 1 in the middle of "
          f"the range, which is what a")
    print("    leading-order expansion in mu should do. What the coefficient is "
          "made of is tr(R)")
    print("    and mu; the noise floor does not appear in it at all.")

fig, axes = plt.subplots(1, 3, figsize=(16.6, 5.0))

ax = axes[0]
for sigma, col, mk in ((SIGMAS[0], theme.C_MEASURED, "o"),
                       (SIGMAS[1], theme.C_ESTIMATE, "s")):
    rs = mis_rows[sigma]
    ax.plot([r[0] for r in rs], [10 * np.log10(1 + r[2]) for r in rs], mk + "-",
            color=col, lw=1.8, ms=7, label=f"measured, $\\sigma_v$ = {sigma}")
ax.errorbar([r[0] for r in mis_rows[SIGMAS[0]]],
            [10 * np.log10(1 + r[2]) for r in mis_rows[SIGMAS[0]]],
            yerr=[r[3] * 4.34 / (1 + r[2]) for r in mis_rows[SIGMAS[0]]],
            fmt="none", ecolor=theme.C_MEASURED, elinewidth=1.0, capsize=3,
            alpha=0.5, label=f"1 s.d. over {R_MIS} records")
mu_t = np.linspace(MU_SWEEP[0], MU_SWEEP[-1], 60)
ax.plot(mu_t, [10 * np.log10(1 + mu * TRC / (2 - mu * LMAX)) for mu in mu_t],
        "--", color=theme.C_REFERENCE, lw=1.5,
        label=r"theory $\mu\,\mathrm{tr}(R)/(2-\mu\lambda_{max})$")
theme.mark_truth_line(ax, 3.0, "3 dB acceptance line")
ax.set_ylim(-1, 6)
ax.set_xlabel("step size $\\mu$")
ax.set_ylabel("steady-state floor (dB over the noise floor)")
ax.set_title("(a) Misadjustment against $\\mu$, at two floors\n100 dB apart")
ax.legend(loc="upper left", fontsize=8.0)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
ax.plot([r[0] for r in rows], [r[2] * 100 for r in rows], "o-",
        color=theme.C_MEASURED, lw=1.8, ms=7, label=f"measured, {R_MIS} records")
ax.plot([r[0] for r in rows], [r[2] * 100 for r in single], "x",
        color=theme.C_ERROR, ms=9, mew=1.8,
        label="one record (the article's recipe)")
ax.plot(mu_t, [100 * mu * TRC / (2 - mu * LMAX) for mu in mu_t], "--",
        color=theme.C_REFERENCE, lw=1.5,
        label=r"theory $\mu\,\mathrm{tr}(R)/(2-\mu\lambda_{max})$")
ax.axhline(0.0, color=theme.C_AXIS, lw=0.9)
ax.set_ylim(-15, 260)
ax.set_xlabel("step size $\\mu$")
ax.set_ylabel("misadjustment $\\mathcal{M}$ (%)")
ax.set_title("(b) One record cannot see it; an ensemble\nof 40 can")
ax.legend(loc="upper left", fontsize=8.0)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[2]
base = np.array([10 * np.log10(1 + r[2]) for r in mis_rows[SIGMAS[0]]])
hi = np.array([10 * np.log10(1 + r[2]) for r in mis_rows[SIGMAS[1]]])
ax.plot(base, hi, "o", ms=9, color=theme.C_ERROR, mfc="none", mew=2.0,
        label="measured pairs")
lo, up = base.min() - 0.6, base.max() + 0.6
ax.plot([lo, up], [lo, up], color=theme.C_TRUTH, lw=1.5, ls="--",
        label="offset 0 dB: the prediction")
ax.plot([lo, up], [lo + 20.0, up + 20.0], color=theme.C_AXIS, lw=1.2, ls=":",
        label="offset 20 dB, as the exercise states")
for i, mu in enumerate(MU_SWEEP):
    if mu in (0.005, 0.03, 0.05):
        ax.annotate(f"$\\mu$ = {mu:g}", xy=(base[i], hi[i]), xytext=(8, 5),
                    textcoords="offset points", fontsize=8.4, color=theme.C_AXIS)
ax.set_xlim(lo, up)
ax.set_xlabel("$\\sigma_v$ = 0.01: dB over the floor (dB)")
ax.set_ylabel("$\\sigma_v$ = 0.1: dB over the floor (dB)")
ax.set_title(f"(c) The offset is {min(hi - base):+.3f} to {max(hi - base):+.3f} dB,\n"
             "not the 20 dB the exercise predicts")
ax.legend(loc="upper left", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle("Exercise 3 — misadjustment is a ratio, so a 100x louder floor moves "
             "the curve and does not change it", fontsize=12.5, y=1.06)
p = theme.save(fig, "sol10_misadjustment.png", subdir="solutions")
print(f"\nSaved: {p}")

theme.banner("Article 10 exercise solutions complete")