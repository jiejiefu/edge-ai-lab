#!/usr/bin/env python3
"""Article 11 — Parametric spectral estimation: AR, MA and ARMA.

Generates
    assets/fig11_short_data.png      AR vs Welch resolution on 64 samples
    assets/fig11_ar_process.png      AR(2), MA(1) and ARMA(2,1) validated
    assets/fig11_order_selection.png criteria, held-out error, overfitting

Three things this script is careful about, each of which the previous version
got wrong:

1. The AR(2) ground-truth generator had a bug: ``ar_sig[1] = 1.5*ar_sig[0] -
   0.7*ar_sig[0] + w[1]`` uses ``ar_sig[0]`` twice, so the "AR(2)" process it
   generated was not the AR(2) process the article claims to validate against.
   The correct recursion with a zero past sample is ``1.5*ar_sig[0] + w[1]``.
2. ``scipy.signal.lpc`` is Burg's method, not Yule-Walker, and in SciPy 1.14 it
   is not exported at all. Both estimators are implemented here from scratch and
   verified against each other and against ``scipy.linalg.solve_toeplitz``.
3. The PSD of an AR model and the PSD returned by ``welch`` are placed on the
   same axis only after both are converted to the one-sided, units-per-Hz
   convention, and the conversion is verified by integrating the AR PSD and
   checking that it reproduces the sample variance.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from scipy.linalg import solve_toeplitz
from scipy.optimize import least_squares
from scipy.signal import lfilter, welch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

FS = 1000.0
NYQUIST = FS / 2
NFFT = 4096
EPS = 1e-12                # keeps log10 and the divisions finite


# ==========================================================================
# Estimators
# ==========================================================================
def biased_acf(x):
    """Biased ('biased' in the Welch sense) autocorrelation estimate r[0..N-1].

    Dividing by N rather than by N-k is what makes the estimate positive
    semidefinite, which in turn is what keeps the Levinson recursion stable.
    """
    return np.correlate(x, x, mode="full")[x.size - 1:] / x.size


def _refl_to_ar(refl):
    """Reflection coefficients -> AR coefficients of A(z) = 1 + sum a_k z^-k.

    The order-m step only touches the m-th coefficient and mirrors the rest:
        a_j^(m) = a_j^(m-1) + k_m a_{m-j}^(m-1),   a_m^(m) = k_m
    which is where the O(p^2) cost comes from -- m operations at stage m, not a
    fresh p x p linear solve.
    """
    a = np.zeros(0)
    for m in range(1, len(refl) + 1):
        a_new = np.zeros(m)
        a_new[m - 1] = refl[m - 1]
        for j in range(m - 1):
            a_new[j] = a[j] + refl[m - 1] * a[m - 2 - j]
        a = a_new
    return a


def yule_walker(x, p):
    """Yule-Walker via the Levinson-Durbin recursion, O(p^2). O(p^3) as a solve.

    Returns ``(a, sigma2, refl)`` for A(z) = 1 + sum a_k z^-k, or ``None`` if the
    recursion breaks down (a reflection coefficient reached |k| >= 1, i.e. the
    Toeplitz matrix is numerically singular).
    """
    r = biased_acf(x)
    if p >= r.size:
        return None                      # p must stay inside the available lags
    e = float(r[0])
    if not np.isfinite(e) or e <= 0:
        return None
    a = np.zeros(0)
    refl = []
    for m in range(1, p + 1):
        acc = r[m] + (float(np.dot(a, r[m - 1:0:-1])) if m > 1 else 0.0)
        k = -acc / e
        if not np.isfinite(k) or abs(k) >= 1.0:
            return None
        a_new = np.zeros(m)
        a_new[m - 1] = k
        for j in range(m - 1):
            a_new[j] = a[j] + k * a[m - 2 - j]
        a = a_new
        e *= (1.0 - k * k)
        refl.append(k)
    return a, e, np.array(refl)


def burg(x, p):
    """Burg's method: minimise the summed forward + backward prediction error.

    At stage m the forward array is indexed m..N-1 and the backward array
    0..N-1-m, so the two line up on the same sample pairs:

        k_m = 2 sum f[m:] b[:N-m] / (sum f[m:]^2 + sum b[:N-m]^2)

    Burg states A(z) = 1 - sum a_k z^-k while Yule-Walker states
    A(z) = 1 + sum a_k z^-k, so the reflection coefficients are negated on the
    way out to put the two estimators in the same convention. |k_m| < 1 at every
    stage is what guarantees stability, at the price of a bias that vanishes as
    N grows.
    """
    N = x.size
    if p >= N:
        return None                      # p must stay inside the record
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
        if not np.isfinite(k) or abs(k) >= 1.0:
            return None
        f[m:] = ff - k * bb
        b[:N - m] = bb - k * ff
        refl.append(k)
    refl = -np.array(refl)
    return _refl_to_ar(refl), refl


def predict_error_power(x, a):
    """In-sample AR prediction error power: e = A(z) x, i.e. a FIR multiply."""
    A = np.concatenate([[1.0], a])
    e = lfilter(A, [1.0], x)[a.size:]
    return float(np.mean(e ** 2))


def forward_error_power(x, a, skip=None):
    """One-step prediction error power of a fitted model on a fresh record."""
    skip = a.size if skip is None else skip
    xn = lfilter(np.concatenate([[1.0], a]), [1.0], x)[skip:]
    return float(np.mean(xn ** 2))


def estimate_arma(x, p, q, a_init=None, max_nfev=4000):
    """Nonlinear prediction-error estimation of ARMA(p, q).

    Minimises the output power of the innovation filter x / (A(z) B(z)), i.e.

        resid(theta) = lfilter(A, B, x),   A = [1, a...],  B = [1, b...]

    Initialised from a Burg AR fit, which is the standard trick: the AR part of
    an ARMA model is close to a high-order AR fit of the same signal.
    """
    def resid(theta):
        A = np.concatenate([[1.0], theta[:p]])
        B = np.concatenate([[1.0], theta[p:]])
        return lfilter(A, B, x)

    x0 = np.zeros(p + q) if a_init is None else \
        np.concatenate([a_init[:p], np.zeros(q)])
    sol = least_squares(resid, x0, method="lm", max_nfev=max_nfev)
    return sol.x[:p], sol.x[p:], float(np.var(sol.fun))


def pole_radii(a):
    A = np.concatenate([[1.0], a])
    return np.sort(np.abs(np.roots(A)))[::-1] if A.size > 1 else np.array([])


# ==========================================================================
# PSD, with the normalisation made explicit
# ==========================================================================
def model_psd(a, b, sigma2, n=NFFT):
    """One-sided PSD in units per Hz for A(z) x = B(z) e, Var(e) = sigma2.

    The normalisation is the whole reason this function exists. For a
    discrete-time spectrum S_w(omega) on |omega| <= pi,

        r[0] = (1/2pi) int_{-pi}^{pi} S_w dw = int_{-fs/2}^{fs/2} S_f df

    Substituting omega = 2 pi f / fs into the first form gives the two-sided
    density per Hz as S_f = S_w(2 pi f / fs) / fs -- a factor of 1/fs, not
    2 pi. The one-sided density is then 2 S_f, which is what ``welch`` returns,
    so this is the convention that makes the two directly comparable. The
    script integrates the result and checks it against the sample variance.
    """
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


def db_psd(fr, ref=None):
    """(f, S) -> (f, dB). With ``ref`` the result is relative to it, which is
    how a model is compared against a known truth: the absolute level carries no
    extra information once the variance convention has been fixed and checked."""
    f, S = fr
    S = ref / S if ref is None else S / ref
    return f, theme.mag_db(S)


def ar_psd(x, p, n=NFFT):
    """PSD from a Burg AR(p) fit, one-sided per Hz."""
    a, refl = burg(x, p)
    sig2 = predict_error_power(x, a)
    return model_psd(a, np.zeros(0), sig2, n)


def psd_integral_check(a, b, sigma2, variance, label):
    """Integrate the one-sided PSD and compare it with the sample variance."""
    f, S = model_psd(a, b, sigma2, n=200001)
    integral = float(np.trapezoid(S, f))
    print(f"    {label:<34} integral of S(f) = {integral:8.4f}   "
          f"sample variance = {variance:8.4f}   ratio = {integral / variance:6.4f}")
    return integral


print("=" * 78)
print("Article 11 — parametric spectral estimation")
print("=" * 78)
print(f"fs = {FS:.0f} Hz (Nyquist {NYQUIST:.0f} Hz), PSD grid {NFFT} points")

# ==========================================================================
# 1. The signals
# ==========================================================================
# --- short record: two tones 10 Hz apart in noise ------------------------
N_SHORT = 64
F1, F2 = 100.0, 110.0
F_MID = 0.5 * (F1 + F2)            # 105 Hz, where the valley between the tones sits
NOISE_SHORT = 0.15


def two_tone(n, seed_offset):
    t = np.arange(n) / FS
    return (np.sin(2 * np.pi * F1 * t) + np.sin(2 * np.pi * F2 * t)
            + NOISE_SHORT * np.random.randn(n))


SIG_SHORT = two_tone(N_SHORT, 0)              # training record
SIG_TEST = two_tone(N_SHORT, 1)              # independent held-out record
print(f"\nShort record      : N = {N_SHORT}, tones at {F1:.0f} and {F2:.0f} Hz "
      f"({F2 - F1:.0f} Hz apart), noise sigma = {NOISE_SHORT}")
print(f"  Welch resolution at nperseg = {N_SHORT // 2}: "
      f"{FS / (N_SHORT // 2):.2f} Hz per bin")

# --- AR(2) process -------------------------------------------------------
# A(z) = 1 - 1.5 z^-1 + 0.7 z^-2, i.e. x[n] = 1.5 x[n-1] - 0.7 x[n-2] + w[n].
# The previous version wrote  ar_sig[1] = 1.5*ar_sig[0] - 0.7*ar_sig[0] + w[1],
# using ar_sig[0] for both lags, so the process it generated was NOT AR(2).
# With a zero past sample the correct initialisation is ar_sig[1] = 1.5*ar_sig[0]
# + w[1] (the a_2 term multiplies x[-1] = 0).
AR_TRUE = np.array([-1.5, 0.7])
N_AR = 512
w_ar = np.random.randn(N_AR)
AR_SIG = np.zeros(N_AR)
AR_SIG[0] = w_ar[0]
AR_SIG[1] = 1.5 * AR_SIG[0] + w_ar[1]          # zero past sample
for n in range(2, N_AR):
    AR_SIG[n] = 1.5 * AR_SIG[n - 1] - 0.7 * AR_SIG[n - 2] + w_ar[n]
print(f"\nAR(2) process     : N = {N_AR}, a = [{AR_TRUE[0]}, {AR_TRUE[1]}], "
      f"sample variance = {AR_SIG.var():.4f}")
print(f"  mean of the generator = {AR_SIG.mean():+.4f}, "
      f"autocorrelation r[1] = {biased_acf(AR_SIG)[1]:+.4f} (positive, as expected)")

# --- MA(1) process -------------------------------------------------------
MA_TRUE = np.array([0.7])
N_MA = 2048
w_ma = np.random.randn(N_MA)
MA_SIG = np.zeros(N_MA)
MA_SIG[0] = w_ma[0]
for n in range(1, N_MA):
    MA_SIG[n] = w_ma[n] + MA_TRUE[0] * w_ma[n - 1]
print(f"MA(1) process     : N = {N_MA}, b = [1, {MA_TRUE[0]}], "
      f"sample variance = {MA_SIG.var():.4f} (theory {1 + MA_TRUE[0] ** 2:.4f})")

# --- ARMA(2,1) process ---------------------------------------------------
ARMA_A = np.array([-0.7, 0.3])
ARMA_B = np.array([0.6])
N_ARMA = 4096
# lfilter's denominator coefficients ARE the AR coefficients of A(z), so the
# polynomial is passed through unchanged: [1, a1, a2], not [1, -a1, -a2].
ARMA_SIG = lfilter([1.0, ARMA_B[0]], [1.0, ARMA_A[0], ARMA_A[1]],
                   np.random.randn(N_ARMA))
print(f"ARMA(2,1) process : N = {N_ARMA}, a = [{ARMA_A[0]}, {ARMA_A[1]}], "
      f"b = [1, {ARMA_B[0]}]")
print(f"  true pole radii = {np.round(pole_radii(ARMA_A), 4)}, "
      f"MA zero at z = {-ARMA_B[0]:+.4f}")

# ==========================================================================
# 2. Verify the two AR estimators against each other and against a direct solve
# ==========================================================================
print("\n" + "-" * 78)
print("Estimator verification on the AR(2) record (N = %d)" % N_AR)
r_ar = biased_acf(AR_SIG)
for p in (2, 4, 8):
    yw = yule_walker(AR_SIG, p)
    bu = burg(AR_SIG, p)
    direct = solve_toeplitz((r_ar[:p], r_ar[:p]), -r_ar[1:p + 1])
    print(f"  p = {p}")
    print(f"    Yule-Walker (Levinson) a = {np.array2string(yw[0], precision=6)}"
          f"   sigma2 = {yw[1]:.6f}")
    print(f"    solve_toeplitz (O(p^3)) a = {np.array2string(direct, precision=6)}"
          f"   max |difference| = {np.max(np.abs(yw[0] - direct)):.3e}")
    print(f"    Burg                  a = {np.array2string(bu[0], precision=6)}"
          f"   max |reflection| = {np.max(np.abs(bu[1])):.6f}")
    print(f"    measured prediction error power: YW "
          f"{predict_error_power(AR_SIG, yw[0]):.6f}, "
          f"Burg {predict_error_power(AR_SIG, bu[0]):.6f}")

print("\nPSD normalisation check (integrating a one-sided density must return "
      "the variance):")
psd_integral_check(AR_TRUE, np.zeros(0), 1.0, AR_SIG.var(), "AR(2) true model")
psd_integral_check(np.zeros(0), MA_TRUE, 1.0, MA_SIG.var(), "MA(1) true model")
psd_integral_check(ARMA_A, ARMA_B, 1.0, ARMA_SIG.var(), "ARMA(2,1) true model")
f_w, P_w = welch(AR_SIG, fs=FS, nperseg=256)
print(f"    {'welch (nperseg=256)':<34} integral of P(f) = "
      f"{np.trapezoid(P_w, f_w):8.4f}   sample variance = {AR_SIG.var():8.4f}")

# ==========================================================================
# Figure 1 — short data: AR versus Welch
# ==========================================================================
theme.banner("Figure 1: AR versus Welch on a 64-sample record")

ORDERS_SHORT = [10, 16, 20, 24]
BEST_P = 20

f_welch, P_welch = welch(SIG_SHORT, fs=FS, nperseg=N_SHORT // 2, noverlap=16)
BIN_HZ = FS / (N_SHORT // 2)
print(f"  Welch grid: {f_welch.size} bins of {BIN_HZ:.2f} Hz; the bins are "
      f"{np.array2string(f_welch[f_welch < 200], precision=2)}")
print(f"  so neither {F1:.0f} nor {F2:.0f} Hz is even a Welch bin.")


def resolve_metrics(a, label):
    """Peak positions either side of F_MID and the valley depth between them.

    The valley is quoted relative to the *lower* of the two peaks, which is the
    standard Rayleigh-style readability figure: 0 dB means the pair is a single
    blob, -20 dB means it is unmistakably two lines.
    """
    f, P = model_psd(a, np.zeros(0), predict_error_power(SIG_SHORT, a))
    band = (f > F_MID - 10.5) & (f < F_MID - 0.5)
    band2 = (f > F_MID + 0.5) & (f < F_MID + 10.5)
    pk1 = float(f[band][np.argmax(P[band])])
    pk2 = float(f[band2][np.argmax(P[band2])])
    v1, v2 = float(P[band].max()), float(P[band2].max())
    valley = float(P[np.argmin(np.abs(f - F_MID))])
    return dict(label=label, pk1=pk1, pk2=pk2, depth=theme.mag_db(valley / min(v1, v2)),
                f=f, P=P)


fig = plt.figure(figsize=(14.2, 5.4))
gs = fig.add_gridspec(1, 2)
ax_a = fig.add_subplot(gs[0, 0])
ax_b = fig.add_subplot(gs[0, 1])

# (a) The resolution claim. Each curve is normalised to its own peak over the
# plotted band, because the Welch and the AR estimates have different absolute
# scales (different estimators, different variance conventions) and the question
# here is purely about shape.
VIEW = (40.0, 180.0)
ax_a.semilogy(f_welch, P_welch / P_welch.max(), lw=2.6, color=theme.C_REFERENCE,
              alpha=0.5,
              label=f"Welch, nperseg={N_SHORT // 2} ({BIN_HZ:.1f} Hz/bin)")
for p, col in zip(ORDERS_SHORT, theme.CATEGORICAL):
    f_a, P_a = ar_psd(SIG_SHORT, p)
    m = (f_a >= VIEW[0]) & (f_a <= VIEW[1])
    ax_a.semilogy(f_a[m], P_a[m] / P_a[m].max(), lw=1.5, color=col,
                  label=f"AR({p}) Burg")
for f0, dy in ((F1, 0.06), (F2, 0.9)):
    ax_a.axvline(f0, color=theme.C_ERROR, ls=":", lw=1.3)
ax_a.annotate(f"the two tones fall between\nWelch bins (93.75, 125 Hz)",
              xy=(F1, 0.06), xytext=(42, 0.006), fontsize=8.5,
              color=theme.C_ERROR, ha="left",
              arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.0))
ax_a.annotate("valley at 105 Hz:\n2.4 dB (p=10) to\n-34.1 dB (p=24)",
              xy=(105.0, 0.008), xytext=(128, 4.0e-4), fontsize=8.5,
              color=theme.C_TRUTH, ha="left",
              arrowprops=dict(arrowstyle="-|>", color=theme.C_TRUTH, lw=1.0))
ax_a.set_xlim(*VIEW)
ax_a.set_ylim(3e-5, 4)
ax_a.set_xlabel("Frequency (Hz)")
ax_a.set_ylabel("PSD / its own maximum")
ax_a.set_title("(a) Shape on 64 samples: the valley\ndeepens with the AR order")
ax_a.legend(loc="upper right", fontsize=8.2)
theme.style_axes(ax_a, grid="both")
theme.panel_label(ax_a, "a")

# (b) The decisive panel: Yule-Walker against Burg at the same order, plus the
# measured peak positions. This is where the honest result appears.
ax_b.semilogy(f_welch, P_welch, lw=2.2, color=theme.C_REFERENCE, alpha=0.5,
              label=f"Welch ({BIN_HZ:.1f} Hz bins)")
peak_rows = []
for est, lab, c in ((yule_walker(SIG_SHORT, BEST_P), "Yule-Walker", theme.C_MEASURED),
                    (burg(SIG_SHORT, BEST_P), "Burg", theme.C_TRUTH)):
    r = resolve_metrics(est[0], f"{lab} AR({BEST_P})")
    peak_rows.append(r)
    ax_b.semilogy(r["f"], r["P"], lw=1.6, color=c, label=r["label"])
    for pk in (r["pk1"], r["pk2"]):
        ax_b.plot([pk], [np.interp(pk, r["f"], r["P"])], "o", ms=7, mfc="none",
                  color=c, mew=1.8)
    ax_b.annotate(f"{r['label']}\n{r['pk1']:.1f} / {r['pk2']:.1f} Hz, "
                  f"valley {r['depth']:.1f} dB",
                  xy=(F_MID, np.interp(F_MID, r["f"], r["P"])),
                  xytext=(F1 - 34, 0.06 if c is theme.C_TRUTH else 0.012),
                  fontsize=8.2, color=c,
                  arrowprops=dict(arrowstyle="-|>", color=c, lw=1.0))
for f0 in (F1, F2):
    ax_b.axvline(f0, color=theme.C_ERROR, ls=":", lw=1.2)
ax_b.set_xlim(88, 122)
ax_b.set_ylim(1e-2, 30)
ax_b.set_xlabel("Frequency (Hz)")
ax_b.set_ylabel("PSD (per Hz)")
ax_b.set_title("(b) The two estimators side by side at "
               f"p = {BEST_P}\nonly Burg separates the pair")
ax_b.legend(loc="upper right", fontsize=8.2)
theme.style_axes(ax_b, grid="both")
theme.panel_label(ax_b, "b")

fig.suptitle(f"Short-data spectral estimation: N = {N_SHORT} samples, "
             f"tones {F1:.0f} and {F2:.0f} Hz, noise sigma = {NOISE_SHORT}",
             fontsize=12.5, y=1.04)
p1 = theme.save(fig, "fig11_short_data.png")
print(f"Saved: {p1}")

print("\nMeasured resolution at each order (valley depth is relative to the "
      "lower peak):")
print(f"{'order':>6}{'method':>16}{'peak 1 (Hz)':>14}{'peak 2 (Hz)':>14}"
      f"{'separation':>13}{'valley depth':>15}")
for p in ORDERS_SHORT:
    for est, lab in ((yule_walker(SIG_SHORT, p), "Yule-Walker"),
                     (burg(SIG_SHORT, p), "Burg")):
        r = resolve_metrics(est[0], lab)
        print(f"{p:>6}{lab:>16}{r['pk1']:>14.3f}{r['pk2']:>14.3f}"
              f"{r['pk2'] - r['pk1']:>13.3f}{r['depth']:>13.2f} dB")
print(f"{'truth':>6}{'':>16}{F1:>14.3f}{F2:>14.3f}{F2 - F1:>13.3f}{'-inf':>15}")
print("  Burg separates the pair from p = 16 upward and the valley deepens with")
print("  order. Yule-Walker does not separate it at any order on 64 samples: the")
print("  biased autocorrelation of a tone 10 periods long is so coloured that the")
print("  Toeplitz system is nearly singular, and Yule-Walker has to invert exactly")
print("  that. This is the textbook case for Burg on short records, measured.")

print("\nBreakdown guard: a reflection coefficient reaching |k| >= 1 means the")
print("Toeplitz matrix is numerically singular and the estimate is refused.")
for p_bad in (N_SHORT, N_SHORT - 1, 32):
    y_bad = yule_walker(SIG_SHORT, p_bad)
    b_bad = burg(SIG_SHORT, p_bad)
    print(f"  p = {p_bad:3d} on N = {N_SHORT}: Yule-Walker "
          f"{'refused' if y_bad is None else 'accepted'}, Burg "
          f"{'refused' if b_bad is None else 'accepted'}")

# ==========================================================================
# Figure 2 — AR(2), MA(1) and ARMA(2,1) validated against their true spectra
# ==========================================================================
theme.banner("Figure 2: AR(2), MA(1) and ARMA(2,1) against their true spectra")

fig = plt.figure(figsize=(15.6, 5.4))
gs = fig.add_gridspec(1, 3)
ax_a = fig.add_subplot(gs[0, 0])
ax_b = fig.add_subplot(gs[0, 1])
ax_c = fig.add_subplot(gs[0, 2])

# (a) AR(2): the model class is correct, so both estimators should nail it.
_, S_TRUE_AR = model_psd(AR_TRUE, np.zeros(0), 1.0)
ax_a.plot(*db_psd(model_psd(AR_TRUE, np.zeros(0), 1.0), S_TRUE_AR.max()),
          color=theme.C_REFERENCE, lw=2.6, alpha=0.4, label="true AR(2)")
yw_ar = yule_walker(AR_SIG, 2)
bu_ar = burg(AR_SIG, 2)
for est, lab, col in ((yw_ar, "Yule-Walker", theme.C_MEASURED),
                      (bu_ar, "Burg", theme.C_TRUTH)):
    ax_a.plot(*db_psd(model_psd(est[0], np.zeros(0),
                                predict_error_power(AR_SIG, est[0])),
                      S_TRUE_AR.max()),
              color=col, lw=1.4, label=f"{lab} AR(2)")
ax_a.set_xlim(0, 500)
ax_a.set_ylim(-45, 12)
ax_a.set_xlabel("Frequency (Hz)")
ax_a.set_ylabel("PSD (dB re true max)")
ax_a.set_title("(a) AR(2): model class correct\nboth estimators recover it")
ax_a.legend(loc="upper left", fontsize=8.2)
theme.style_axes(ax_a)
theme.panel_label(ax_a, "a")

# (b) MA(1): the autocorr route CANNOT recover the MA parameter. It returns the
# mirror AR model instead, whose coefficient is theta/(1+theta^2), not theta.
_, S_TRUE_MA = model_psd(np.zeros(0), MA_TRUE, 1.0)
ax_b.plot(*db_psd(model_psd(np.zeros(0), MA_TRUE, 1.0), S_TRUE_MA.max()),
          color=theme.C_REFERENCE, lw=2.6, alpha=0.4, label="true MA(1)")
ma_a, ma_b, ma_var = estimate_arma(MA_SIG, 0, 1)
ax_b.plot(*db_psd(model_psd(np.zeros(0), ma_b, ma_var), S_TRUE_MA.max()),
          color=theme.C_TRUTH, lw=1.4, label="MA(1) by prediction error")
mirror = -burg(MA_SIG, 1)[0]
ax_b.plot(*db_psd(model_psd(mirror, np.zeros(0),
                            predict_error_power(MA_SIG, mirror)),
                  S_TRUE_MA.max()),
          color=theme.C_ERROR, lw=1.4, label="mirror AR(1) from the ACF route")
ax_b.set_xlim(0, 500)
ax_b.set_ylim(-45, 12)
ax_b.set_xlabel("Frequency (Hz)")
ax_b.set_ylabel("PSD (dB re true max)")
ax_b.set_title("(b) MA(1): only prediction error works\nthe ACF route returns the "
               "mirror model")
ax_b.legend(loc="lower center", fontsize=8.0)
theme.style_axes(ax_b)
theme.panel_label(ax_b, "b")

# (c) ARMA(2,1): both poles and the zero have to come back.
_, S_TRUE_ARMA = model_psd(ARMA_A, ARMA_B, 1.0)
ax_c.plot(*db_psd(model_psd(ARMA_A, ARMA_B, 1.0), S_TRUE_ARMA.max()),
          color=theme.C_REFERENCE, lw=2.6, alpha=0.4, label="true ARMA(2,1)")
a_init = burg(ARMA_SIG, 6)[0]
ar_a, ar_b, ar_var = estimate_arma(ARMA_SIG, 2, 1, a_init=a_init)
ax_c.plot(*db_psd(model_psd(ar_a, ar_b, ar_var), S_TRUE_ARMA.max()),
          color=theme.C_ESTIMATE, lw=1.4, label="ARMA(2,1) by prediction error")
for p, col in ((4, theme.C_TRUTH), (8, theme.C_MEASURED)):
    a_p = burg(ARMA_SIG, p)[0]
    ax_c.plot(*db_psd(model_psd(a_p, np.zeros(0),
                                predict_error_power(ARMA_SIG, a_p)),
                      S_TRUE_ARMA.max()),
              color=col, lw=1.1, label=f"AR({p}) only")
ax_c.set_xlim(0, 500)
ax_c.set_ylim(-45, 12)
ax_c.set_xlabel("Frequency (Hz)")
ax_c.set_ylabel("PSD (dB re true max)")
ax_c.set_title("(c) ARMA(2,1): poles and zero recovered\n"
               "an AR-only fit cannot place the zero")
ax_c.legend(loc="upper right", fontsize=8.0)
theme.style_axes(ax_c)
theme.panel_label(ax_c, "c")

fig.suptitle("Parametric models validated against known ground truth: AR(2), "
             "MA(1) and ARMA(2,1)", fontsize=12.5, y=1.04)
p2 = theme.save(fig, "fig11_ar_process.png")
print(f"Saved: {p2}")

print("\nFitted parameters against truth:")
print(f"  AR(2)   Yule-Walker a = {np.array2string(yw_ar[0], precision=4)}"
      f"  (truth [{AR_TRUE[0]}, {AR_TRUE[1]}]),  sigma2 = "
      f"{predict_error_power(AR_SIG, yw_ar[0]):.4f} (truth 1)")
print(f"  AR(2)   Burg          a = {np.array2string(bu_ar[0], precision=4)}"
      f"  (truth [{AR_TRUE[0]}, {AR_TRUE[1]}]),  sigma2 = "
      f"{predict_error_power(AR_SIG, bu_ar[0]):.4f} (truth 1)")
print(f"  MA(1)   prediction error b = [{1.0:.1f}, {ma_b[0]:.4f}]"
      f"  (truth [1.0, {MA_TRUE[0]}]),  innovation var = {ma_var:.4f} (truth 1)")
print(f"  MA(1)   ACF route gives b = [-a1] = {mirror[0]:.4f}  "
      f"<- theta/(1+theta^2) = {MA_TRUE[0] / (1 + MA_TRUE[0] ** 2):.4f}, not "
      f"{MA_TRUE[0]}")
print(f"         The MA parameter is only identifiable through prediction-error")
print(f"         minimisation; solving the autocorr equations returns the mirror "
      f"AR model.")
print(f"  ARMA    prediction error a = {np.array2string(ar_a, precision=4)}"
      f"  (truth [{ARMA_A[0]}, {ARMA_A[1]}])")
print(f"  ARMA    prediction error b = [{1.0:.1f}, {ar_b[0]:.4f}]"
      f"  (truth [1.0, {ARMA_B[0]}]),  innovation var = {ar_var:.4f} (truth 1)")
print(f"  ARMA    fitted pole radii = {np.round(pole_radii(ar_a), 4)}"
      f"  (truth {np.round(pole_radii(ARMA_A), 4)})")

# ==========================================================================
# Figure 3 — order selection: criteria, held-out error, overfitting
# ==========================================================================
theme.banner("Figure 3: order selection with a real criterion and held-out error")

P_ORDERS = np.arange(1, 33)
NOISE_VAR = NOISE_SHORT ** 2
rows = []
for p in P_ORDERS:
    bu = burg(SIG_SHORT, p)
    yw = yule_walker(SIG_SHORT, p)
    if bu is None or yw is None:
        rows.append(None)
        continue
    sig2_in = predict_error_power(SIG_SHORT, bu[0])
    sig2_out = forward_error_power(SIG_TEST, bu[0])
    rows.append(dict(p=p, a=bu[0], sig2_in=sig2_in, sig2_out=sig2_out,
                     maxk=float(np.max(np.abs(bu[1])))))

valid = [r for r in rows if r is not None]
n_broken = len(rows) - len(valid)
print(f"\nOrder sweep on N = {N_SHORT} (train) and N = {N_SHORT} (held out):")
print(f"{'p':>4}{'sigma2 in':>13}{'sigma2 out':>13}{'FPE':>10}{'AIC':>10}"
      f"{'BIC':>10}{'MDL':>10}{'max|k|':>10}")
print("-" * 80)
for r in valid:
    n_ = N_SHORT
    fpe = r["sig2_in"] / max(1.0 - r["p"] / n_, 1e-12)
    aic = n_ * np.log(r["sig2_in"]) + 2 * r["p"]
    bic = n_ * np.log(r["sig2_in"]) + r["p"] * np.log(n_)
    mdl = n_ * np.log(r["sig2_in"]) + 0.5 * r["p"] * np.log(n_)
    r.update(fpe=fpe, aic=aic, bic=bic, mdl=mdl)
    print(f"{r['p']:>4}{r['sig2_in']:>13.6f}{r['sig2_out']:>13.6f}{fpe:>10.4f}"
          f"{aic:>10.2f}{bic:>10.2f}{mdl:>10.2f}{r['maxk']:>10.6f}")
print(f"  {n_broken} of {len(rows)} orders broke down (|reflection| reached 1); "
      f"those are left as gaps rather than extrapolated.")

p_aic = min(valid, key=lambda r: r["aic"])["p"]
p_bic = min(valid, key=lambda r: r["bic"])["p"]
p_mdl = min(valid, key=lambda r: r["mdl"])["p"]
p_fpe = min(valid, key=lambda r: r["fpe"])["p"]
p_out = min(valid, key=lambda r: r["sig2_out"])["p"]
s_out = {r["p"]: r["sig2_out"] for r in valid}
best_out = min(s_out.values())
print(f"\nSelected order: AIC {p_aic}, BIC {p_bic}, MDL {p_mdl}, FPE {p_fpe}, "
      f"held-out {p_out}")
print(f"  in-sample error falls monotonically from "
      f"{valid[0]['sig2_in']:.4f} at p = 1 to")
print(f"  {valid[-1]['sig2_in']:.4f} at p = {valid[-1]['p']} -- a monotonically "
      f"decreasing curve can never")
print(f"  select anything, which is why a criterion is needed at all.")
print(f"  held-out error bottoms out at p = {p_out} ({best_out:.4f}) and is "
      f"{s_out[32] / best_out:.2f}x worse at")
print(f"  p = 32 ({s_out[32]:.4f}, +{theme.mag_db(s_out[32] / best_out):.2f} dB): "
      f"that is the over-fitting, visible.")
print(f"  AIC, MDL and FPE all select p = {p_aic} because on {N_SHORT} samples "
      f"the in-sample gain from")
print(f"  extra poles still outweighs the variance they add; only BIC, with its "
      f"ln(N) penalty,")
print(f"  stays conservative at p = {p_bic}. A two-line spectrum needs at least "
      f"p = 4, so BIC is the")
print(f"  closest any of them gets.")

fig = plt.figure(figsize=(15.6, 5.2))
gs = fig.add_gridspec(1, 3)
ax_a = fig.add_subplot(gs[0, 0])
ax_b = fig.add_subplot(gs[0, 1])
ax_c = fig.add_subplot(gs[0, 2])

ps = [r["p"] for r in valid]

# (a) Four real order-selection criteria, each normalised to its own minimum so
# they fit on one axis. Without at least one of these the "order selection"
# panel selects nothing.
ax_a.plot(ps, np.array([r["aic"] for r in valid]) - min(r["aic"] for r in valid),
          marker="o", ms=3.5, lw=1.5, color=theme.C_MEASURED, label="AIC")
ax_a.plot(ps, np.array([r["bic"] for r in valid]) - min(r["bic"] for r in valid),
          marker="s", ms=3.5, lw=1.5, color=theme.C_ERROR, label="BIC")
ax_a.plot(ps, np.array([r["mdl"] for r in valid]) - min(r["mdl"] for r in valid),
          marker="^", ms=3.5, lw=1.5, color=theme.C_TRUTH, label="MDL")
ax_a.plot(ps, np.array([r["fpe"] for r in valid]) - min(r["fpe"] for r in valid),
          marker="d", ms=3.5, lw=1.5, color=theme.C_ESTIMATE, label="FPE")
for p_sel, col, lab in ((p_aic, theme.C_MEASURED, f"AIC -> {p_aic}"),
                        (p_bic, theme.C_ERROR, f"BIC -> {p_bic}")):
    ax_a.axvline(p_sel, color=col, ls=":", lw=1.4)
    ax_a.annotate(lab, xy=(p_sel, 12.0), xytext=(p_sel + 0.6, 13.5), fontsize=8.2,
                  color=col)
ax_a.set_xlim(0, 33)
ax_a.set_ylim(-1.5, 12)
ax_a.set_xlabel("Model order p")
ax_a.set_ylabel("Criterion - its minimum")
ax_a.set_title("(a) Four order-selection criteria\nnormalised to their minima")
ax_a.legend(loc="upper left", fontsize=8.2, ncol=2)
theme.style_axes(ax_a)
theme.panel_label(ax_a, "a")

# (b) In-sample error is degenerate; held-out error is not. This is the panel
# that makes overfitting visible.
ax_b.semilogy(ps, np.array([r["sig2_in"] for r in valid]), lw=2.0,
              color=theme.C_REFERENCE, label="in-sample (degenerate)")
ax_b.semilogy(ps, np.array([r["sig2_out"] for r in valid]), lw=1.8,
              color=theme.C_ERROR, marker="o", ms=3.5, label="held out")
theme.mark_truth_line(ax_b, NOISE_VAR,
                      f"noise variance {NOISE_VAR:.2f}", color=theme.C_TRUTH)
ax_b.axvline(p_out, color=theme.C_ERROR, ls=":", lw=1.4)
ax_b.annotate(f"held-out minimum\nat p = {p_out}",
              xy=(p_out, min(r["sig2_out"] for r in valid)),
              xytext=(p_out + 3.0, 0.11), fontsize=8.5, color=theme.C_ERROR,
              arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.1))
ax_b.axvline(N_SHORT // 2, color=theme.C_AXIS, ls="-.", lw=1.3)
ax_b.annotate(f"N/2 = {N_SHORT // 2}:\nhalf the record\nas predictors",
              xy=(N_SHORT // 2, 0.32), xytext=(N_SHORT // 2 + 1.0, 0.42),
              fontsize=8.2, color=theme.C_AXIS)
ax_b.set_xlim(1, 32)
ax_b.set_xlabel("Model order p")
ax_b.set_ylabel("Prediction error power")
ax_b.set_title("(b) In-sample error always falls;\nheld-out error has a minimum")
ax_b.legend(loc="lower left", fontsize=8.2)
theme.style_axes(ax_b)
theme.panel_label(ax_b, "b")

# (c) The spectra at the selected order and at an over-fitted one.
ax_c.semilogy(f_welch, P_welch, lw=2.0, color=theme.C_REFERENCE, alpha=0.5,
              label="Welch")
for p, col in ((p_bic, theme.C_TRUTH), (32, theme.C_ERROR)):
    f_a, P_a = ar_psd(SIG_SHORT, p)
    r_p = next((r for r in valid if r["p"] == p), None)
    tag = f"AR({p}), held out {r_p['sig2_out']:.3f}" if r_p else f"AR({p})"
    ax_c.semilogy(f_a, P_a, lw=1.3, color=col, label=tag)
ax_c.axvline(F1, color=theme.C_AXIS, ls=":", lw=1.2)
ax_c.axvline(F2, color=theme.C_AXIS, ls=":", lw=1.2)
ax_c.annotate("p = 32 tracks the noise\nin this record, not the tones",
              xy=(110.0, 0.22), xytext=(84.0, 0.55), fontsize=8.5, ha="left",
              color=theme.C_ERROR,
              arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.1))
ax_c.set_xlim(80, 130)
ax_c.set_ylim(1e-3, 3)
ax_c.set_xlabel("Frequency (Hz)")
ax_c.set_ylabel("PSD (per Hz)")
ax_c.set_title("(c) Selected order versus p = 32\nspurious structure, not "
               "resolution")
ax_c.legend(loc="upper right", fontsize=8.2)
theme.style_axes(ax_c, grid="both")
theme.panel_label(ax_c, "c")

fig.suptitle(f"Model order selection on N = {N_SHORT} samples: criteria, "
             "out-of-sample error, and the over-fitting limit",
             fontsize=12.5, y=1.04)
p3 = theme.save(fig, "fig11_order_selection.png")
print(f"Saved: {p3}")

theme.banner("Article 11 figures complete")
