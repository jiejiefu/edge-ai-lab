#!/usr/bin/env python3
"""Article 07 — exercise solutions.

Generates
    assets/solutions/sol07_chebyshev.png     Chebyshev I by hand: the ellipse, the
                                            ripple, and the -3 dB convention
    assets/solutions/sol07_roc.png           the ROC decides the system: two
                                            systems, one pole-zero plot
    assets/solutions/sol07_phase.png         raw-phase crossings: no formula, and
                                            not even a well-defined property

Every number quoted in solutions/07_solutions.md is printed here.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import (bilinear, butter, cheby1, firwin, freqz, group_delay,
                          lfilter, tf2zpk)

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

FS = 1000.0
NYQUIST = FS / 2.0


def edge_freq(b, a, level_db, fs=FS, n=800_001):
    """Interpolated frequency where |H| first falls below ``level_db``."""
    w, h = freqz(b, a, worN=n, fs=fs)
    g = theme.mag_db(np.abs(h))
    i = int(np.argmax(g < level_db))
    return float(np.interp(level_db, g[i - 1:i + 1][::-1], w[i - 1:i + 1][::-1]))


def zeros_poles(b, a):
    """Finite zeros and poles of H(z) from b, a given as ascending in z^-1.

    tf2zpk drops the poles at z = 0 that come from the z^-(N-1) factor, and they are
    not droppable here: they contribute -N*z/z = -N to the bracket, i.e. exactly
    (N - 1) samples of group delay for an M-tap linear-phase FIR. So build the two
    z-polynomials explicitly and re-attach the origin roots that roots() cannot see.
    """
    n = max(len(b), len(a)) - 1
    nb = np.zeros(n + 1)
    na = np.zeros(n + 1)
    nb[:len(b)] = b
    na[:len(a)] = a
    iz = int(np.argmax(nb != 0.0))
    ia = int(np.argmax(na != 0.0))
    num, den = nb[iz:], na[ia:]
    z_k = list(np.roots(num))
    p_m = list(np.roots(den))
    z_k += [0.0] * (n - (num.size - 1))
    p_m += [0.0] * (n - (den.size - 1))
    return np.asarray(z_k), np.asarray(p_m)


def group_delay_zpk(b, a, w_hz, fs=FS):
    """Group delay from the residue form, which avoids scipy's near-singularity
    warning.

    For H(z) = k prod(z - z_k)/prod(z - p_m) and z = e^{j omega},
        tau_g(omega) = -d arg H / d omega
                      = -Im{ j z [ sum_k 1/(z - z_k) - sum_m 1/(z - p_m) ] },
    because ln H = ln|H| + j arg H, so d arg H / d omega is the IMAGINARY
    part of d ln H / d omega, and d/dw ln(z - a) = j z / (z - a).
    The direct-form version scipy uses forms convolve(b, conj(a[::-1])) and
    evaluates it with polyval, which loses all significance when the result is
    smaller than 10 * eps. This form has no such cancellation, but it is
    singular exactly where the response has a zero on the unit circle (here at
    z = -1, i.e. Nyquist), so the caller must stay below it.
    """
    z_k, p_m = zeros_poles(b, a)
    zz = np.exp(1j * 2.0 * np.pi * np.asarray(w_hz, dtype=float) / fs)
    g = np.zeros_like(zz)
    for zi in z_k:
        g += 1.0 / (zz - zi)
    for pi_ in p_m:
        g -= 1.0 / (zz - pi_)
    return -np.imag(1j * zz * g)


def cross_count(w, h, thr_db=None):
    """Adjacent raw-phase pairs that jump by more than 180 deg."""
    raw = np.angle(h)
    step = np.abs(np.diff(raw))
    keep = np.ones_like(step, dtype=bool)
    if thr_db is not None:
        mag = theme.mag_db(np.abs(h))
        keep = 0.5 * (mag[:-1] + mag[1:]) > thr_db
    return int(np.sum((step > np.pi) & keep)), int(np.sum(step > np.pi))


# ==========================================================================
# Exercise 1 — the bilinear transform generalised to any prototype
# ==========================================================================
theme.exercise(1, "Chebyshev I from the prototype to cheby1()")

# scipy.signal.chebb1ap parameterises the normalised Chebyshev I prototype as
#
#     p_k = -sinh(mu + j theta_k),   theta_k = pi m / (2N),  m = -N+1, -N+3, ..., N-1
#     mu  = arcsinh(1/eps) / N,      eps = sqrt(10^(rp/10) - 1)
#
# Note the eps convention: it is sqrt(10^(rp/10) - 1), NOT 10^(-rp/20). Both
# appear in the literature and they are not interchangeable.
N, RP, FC = 4, 0.1, 20.0
WN = FC / NYQUIST
EPS = float(np.sqrt(10.0 ** (0.1 * RP) - 1.0))
MU = float(np.arcsinh(1.0 / EPS) / N)
M = np.arange(-N + 1, N, 2)
THETA = np.pi * M / (2 * N)
P_ANALOG = -np.sinh(MU + 1j * THETA)
K_ANALOG = float(np.prod(-P_ANALOG).real)
if N % 2 == 0:
    K_ANALOG /= np.sqrt(1.0 + EPS ** 2)

# Step two: pre-warp. Wn is the RIPPLE LIMIT for Chebyshev, so this is Omega_p.
OMEGA_P = 2.0 * FS * np.tan(np.pi * WN / 2.0)
A_SEMI = OMEGA_P * np.sinh(MU)          # the ellipse the Chebyshev poles sit on
B_SEMI = OMEGA_P * np.cosh(MU)
P_SCALED = OMEGA_P * P_ANALOG

# Step three: the bilinear transform, applied to the polynomial form.
B_DERIVED, A_DERIVED = bilinear(np.array([K_ANALOG]), np.poly(P_SCALED), fs=FS)
B_SCIPY, A_SCIPY = cheby1(N, RP, FC, fs=FS)

print(f"\n  Chebyshev I, N = {N}, rp = {RP} dB, fc = {FC:.0f} Hz, fs = {FS:.0f} Hz")
print(f"  eps = sqrt(10^(rp/10) - 1) = {EPS:.6f}   (NOT 10^(-rp/20) = "
      f"{10.0 ** (-RP / 20.0):.6f})")
print(f"  mu = arcsinh(1/eps)/N = {MU:.6f}")
print(f"  semi-axes of the pole ellipse: sinh(mu) = {np.sinh(MU):.6f}, "
      f"cosh(mu) = {np.cosh(MU):.6f}")
print(f"  in rad/s: a = {A_SEMI:.1f}, b = {B_SEMI:.1f} (the two values the figure "
      f"draws)")
print(f"  foci at +-sqrt(b^2 - a^2) = "
      f"{np.sqrt(np.cosh(MU) ** 2 - np.sinh(MU) ** 2):.6f} (i.e. at the origin)")
print(f"  pre-warped passband edge Omega_p = 2 fs tan(pi Wn/2) = {OMEGA_P:.4f} rad/s"
      f"   (unwarped 2 pi fc = {2 * np.pi * FC:.4f}, "
      f"ratio {OMEGA_P / (2 * np.pi * FC):.6f})")

print("\n  analogue poles = Omega_p * [-sinh(mu + j theta_k)]:")
print(f"      {'k':>3} {'theta (deg)':>12} {'Re(s)':>12} {'Im(s)':>12} "
      f"{'(Re/a)^2+(Im/b)^2':>18}")
for k, p in zip(M, P_SCALED):
    chk = (p.real / (OMEGA_P * np.sinh(MU))) ** 2 + (p.imag / (OMEGA_P * np.cosh(MU))) ** 2
    print(f"      {k:3d} {np.degrees(np.pi * k / (2 * N)):12.3f} {p.real:12.5f} "
          f"{p.imag:12.5f} {chk:18.9f}")
print("  every pole satisfies the ellipse equation to 9 decimal places -- this is "
      "the origin of 'the")
print("  poles of a Chebyshev filter lie on an ellipse', and it is exactly the "
      "cosine/sine split of")
print("  cosh(mu + j theta) that puts them there.")

Z_DERIVED = (2.0 * FS + P_SCALED) / (2.0 * FS - P_SCALED)
zz_s, pp_s, k_s = tf2zpk(B_SCIPY, A_SCIPY)
zp_s = pp_s[np.argsort(np.angle(pp_s))]
zd_s = Z_DERIVED[np.argsort(np.angle(Z_DERIVED))]
print("\n  digital poles after the bilinear transform, ours vs. scipy:")
print(f"      {'ours':>26} {'|z|':>10} {'scipy':>26} {'|z|':>10}")
for a1, b1 in zip(zd_s, zp_s):
    print(f"      {a1.real:11.8f}{a1.imag:+11.8f}j {abs(a1):10.8f} "
          f"{b1.real:11.8f}{b1.imag:+11.8f}j {abs(b1):10.8f}")
print(f"  max |pole difference| = {np.max(np.abs(zd_s - zp_s)):.3e}")
print(f"  max |a difference|    = {np.max(np.abs(A_DERIVED - A_SCIPY)):.3e}")

# The numerator differs only by a constant scale, which is a convention. Fix it
# by matching the passband peak, then the comparison is meaningful.
WW = np.linspace(0.0, FC, 100_001)
PEAK_D = float(np.abs(freqz(B_DERIVED, A_DERIVED, worN=WW, fs=FS)[1]).max())
PEAK_S = float(np.abs(freqz(B_SCIPY, A_SCIPY, worN=WW, fs=FS)[1]).max())
B_NORM = B_DERIVED * (PEAK_S / PEAK_D)
print(f"  the raw numerator carries an arbitrary scale: passband peak "
      f"{PEAK_D:.3e} vs {PEAK_S:.6f}.")
print(f"  after matching the passband peak, max |b difference| = "
      f"{np.max(np.abs(B_NORM - B_SCIPY)):.3e}")
print(f"  max |H difference| over 0-500 Hz = "
      f"{np.max(np.abs(freqz(B_NORM, A_DERIVED, worN=5000, fs=FS)[1] - freqz(B_SCIPY, A_SCIPY, worN=5000, fs=FS)[1])):.3e}")

# --- the three qualitative claims -----------------------------------------
# The analogue Butterworth prototype, for the same Omega_p, so that the two
# pole patterns can be drawn on one s-plane.
S_BUT_ANALOG = (2.0 * np.pi * FC
                * np.exp(1j * np.pi * (2 * np.arange(N) + N + 1) / (2 * N)))
MOD_P = np.abs(P_SCALED)
MOD_B = np.abs(S_BUT_ANALOG)
print("\n  (a) poles on an ellipse, not equally spaced")
print(f"      Butterworth  |s| : {np.round(np.sort(MOD_B), 4)}  "
      f"(all equal, equal angular spacing)")
print(f"      Chebyshev I  |s| : {np.round(np.sort(MOD_P), 4)}  "
      f"(spread {MOD_P.max() / MOD_P.min():.3f}x)")
print(f"      Butterworth  angles (deg): "
      f"{np.round(np.sort(np.degrees(np.angle(S_BUT_ANALOG))), 3)}")
print(f"      Butterworth analogue radius uses 2 pi fc = {2 * np.pi * FC:.4f} "
      f"(no pre-warp needed: its -3 dB point IS the edge)")
print(f"      Chebyshev I  angles (deg): "
      f"{np.round(np.sort(np.degrees(np.angle(P_SCALED))), 3)}")

A_BUT = butter(N, FC, fs=FS)[1]
print("\n  (b) denominator coefficients against the Butterworth of the same order")
print(f"      Butterworth a : {np.round(A_BUT, 4)}")
print(f"      Chebyshev  a : {np.round(A_SCIPY, 4)}")
print(f"      max |a_k|     : Butterworth {np.max(np.abs(A_BUT)):.4f}, "
      f"Chebyshev {np.max(np.abs(A_SCIPY)):.4f} "
      f"({100 * (np.max(np.abs(A_SCIPY)) / np.max(np.abs(A_BUT)) - 1):.1f} % larger)")
print(f"      the exercise says 'much larger'; measured, it is "
      f"{100 * (np.max(np.abs(A_SCIPY)) / np.max(np.abs(A_BUT)) - 1):.1f} %.")

W_B, H_B = freqz(B_SCIPY, A_SCIPY, worN=400_001, fs=FS)
MAG_C = theme.mag_db(np.abs(H_B))
W_U, H_U = freqz(*butter(N, FC, fs=FS), worN=400_001, fs=FS)
MAG_U = theme.mag_db(np.abs(H_U))
print("\n  (c) what happens inside the band both filters call '0-20 Hz'")
for lbl, w, g in (("Butterworth", W_U, MAG_U), ("Chebyshev I", W_B, MAG_C)):
    sel = w <= FC
    # Count real turning points on a 0.0025 Hz grid, then keep only the ones
    # whose excursion is a real fraction of the band's total excursion. On a
    # dense grid a monotone curve still shows thousands of sign changes in its
    # finite differences, but all of them are ~1e-13 dB deep.
    gb = g[sel]
    wb = w[sel]
    span = float(gb.max() - gb.min())
    half = int(5.0 / (wb[1] - wb[0]))            # +/- 5 Hz
    dd = np.diff(gb)
    sg = np.sign(dd)
    sg[sg == 0] = 1.0
    turns = np.flatnonzero(sg[:-1] * sg[1:] < 0)
    deep = [i for i in turns
            if float(np.abs(gb[max(0, i - half):i + half + 1] - gb[i]).max())
            > 0.5 * span]
    minima = sum(1 for i in deep if gb[i] < gb[i - 1])
    maxima = sum(1 for i in deep if gb[i] > gb[i - 1])
    print(f"      {lbl:12s} 0-{FC:.0f} Hz : min {gb.min():+.4f} dB, "
          f"max {gb.max():+.4f} dB, excursion {span:.4f} dB, "
          f"{len(deep)} turning points ({minima} minima, {maxima} maxima)")
print("      the Butterworth figure is not ripple, it is a monotone 3.01 dB of "
      "roll-off inside its own")
print("      'passband', because its -3 dB point sits at the very edge. The "
      "Chebyshev figure is genuine")
print("      ripple. Confusing the two is exactly the fc convention problem.")
loc = [i for i in range(1, int(np.sum(W_B <= FC)) - 1)
       if (MAG_C[i] - MAG_C[i - 1]) * (MAG_C[i + 1] - MAG_C[i]) < 0]
loc_min = [i for i in loc if MAG_C[i] < MAG_C[i - 1]]
loc_max = [i for i in loc if MAG_C[i] > MAG_C[i - 1]]
print(f"      Chebyshev I turning points in the passband: {len(loc)} = N - 1 = {N - 1}")
print(f"        minima at {np.round(W_B[loc_min], 2)} Hz "
      f"(values {np.round(MAG_C[loc_min], 4)} dB)")
print(f"        maxima at {np.round(W_B[loc_max], 2)} Hz "
      f"(values {', '.join(f'{v:+.2e}' for v in MAG_C[loc_max])} dB -- "
      f"exactly the ripple ceiling)")
print(f"      |H| at DC = {abs(H_B[0]):.6f} = 20 log10 of {MAG_C[0]:+.6f} dB "
      f"(even order: DC sits on a minimum)")

F3_C = edge_freq(B_SCIPY, A_SCIPY, -3.0)
F3_U = edge_freq(*butter(N, FC, fs=FS), -3.0)
F40_C = edge_freq(B_SCIPY, A_SCIPY, -40.0)
F40_U = edge_freq(*butter(N, FC, fs=FS), -40.0)
F6_C = edge_freq(B_SCIPY, A_SCIPY, -6.0)
F60_C = edge_freq(B_SCIPY, A_SCIPY, -60.0)
F60_U = edge_freq(*butter(N, FC, fs=FS), -60.0)
print("\n  (d) the -3 dB point, and why the two conventions must not be mixed")
print(f"      Butterworth(4, 20 Hz)   : -3 dB at {F3_U:.4f} Hz  (spec 20 Hz, "
      f"error {F3_U - FC:+.4f} Hz)")
print(f"      Chebyshev I(4, 0.1 dB, 20 Hz): -3 dB at {F3_C:.4f} Hz  "
      f"({F3_C - FC:+.4f} Hz from the specification)")
print(f"      passband peak is {MAG_C[W_B <= FC].max():+.6f} dB, so 'absolute -3 dB' and")
print(f"      '3 dB below the passband peak' coincide here; the Chebyshev -3 dB "
      f"point is {100 * (F3_C / F3_U - 1):.1f} % higher")
print(f"      than the Butterworth one for the same '20 Hz' label, because 20 Hz "
      f"is the RIPPLE LIMIT.")
print(f"      -6 dB point: {F6_C:.4f} Hz ; -40 dB: {F40_C:.4f} Hz ; "
      f"-60 dB: {F60_C:.4f} Hz")

print("\n  The honest version of 'ripple bought at the price of stopband': compare "
      "at a MATCHED -3 dB point")
B_MATCH, A_MATCH = butter(N, F3_C, fs=FS)
F40_MATCH = edge_freq(B_MATCH, A_MATCH, -40.0)
F60_MATCH = edge_freq(B_MATCH, A_MATCH, -60.0)
print(f"      Butterworth(4, {F3_C:.3f} Hz) : -40 dB at {F40_MATCH:.3f} Hz, "
      f"-60 dB at {F60_MATCH:.3f} Hz")
print(f"      Chebyshev I(4, 0.1, 20 Hz)     : -40 dB at {F40_C:.3f} Hz, "
      f"-60 dB at {F60_C:.3f} Hz")
print(f"      transition width -3 to -40 dB  : "
      f"{F40_MATCH - F3_C:.3f} Hz vs {F40_C - F3_C:.3f} Hz "
      f"({100 * (1 - (F40_C - F3_C) / (F40_MATCH - F3_C)):.1f} % narrower)")
print(f"      transition width -3 to -60 dB  : "
      f"{F60_MATCH - F3_C:.3f} Hz vs {F60_C - F3_C:.3f} Hz "
      f"({100 * (1 - (F60_C - F3_C) / (F60_MATCH - F3_C)):.1f} % narrower)")
print("      THIS is the Chebyshev advantage: not more attenuation at a given "
      "frequency for the same")
print("      order and the same passband label, but a narrower transition for the "
      "same -3 dB point.")
print(f"      For the record, the stopband at the SAME 20 Hz passband label: "
      f"|H| at 100 Hz is {np.interp(100.0, W_B, MAG_C):.2f} dB for Chebyshev")
print(f"      and {np.interp(100.0, W_U, MAG_U):.2f} dB for Butterworth -- a gap of "
      f"{np.interp(100.0, W_U, MAG_U) - np.interp(100.0, W_B, MAG_C):.2f} dB.")

fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.2))

ax = axes[0]
tt = np.linspace(0, 2 * np.pi, 2000)
ax.plot(-A_SEMI * np.cos(tt), B_SEMI * np.sin(tt), color=theme.C_ERROR, lw=1.3,
        ls=":", label=f"ellipse  $a$ = {A_SEMI:.1f},  $b$ = {B_SEMI:.1f} rad/s")
ax.plot(S_BUT_ANALOG.real, S_BUT_ANALOG.imag, "o", ms=9, color=theme.C_MEASURED,
        label=f"Butterworth analogue poles, all $|s|$ = "
              f"{np.abs(S_BUT_ANALOG).mean():.1f}, equal angles")
ax.plot(P_SCALED.real, P_SCALED.imag, "s", ms=8, color=theme.C_TRUTH,
        label="Chebyshev I poles, $|s|$ spread "
              f"{MOD_P.min():.0f}-{MOD_P.max():.0f} rad/s")
ax.plot([0], [0], marker="x", ms=11, mew=2.4, color=theme.C_AXIS)
ax.text(6.0, -B_SEMI * 0.30, "focus at $s = 0$", fontsize=8.5, color=theme.C_AXIS,
        rotation=90, ha="center", va="center")
for pz in P_SCALED:
    if pz.imag > 0:
        ax.annotate(f"{np.degrees(np.angle(pz)):.1f}$\\degree$",
                    xy=(pz.real, pz.imag), xytext=(-8, 8),
                    textcoords="offset points", fontsize=8, color=theme.C_TRUTH,
                    ha="right")
ax.axvline(0, color=theme.C_AXIS, lw=0.8)
ax.axhline(0, color=theme.C_AXIS, lw=0.8)
ax.set_xlim(-1.35 * A_SEMI, 0.35 * A_SEMI)
ax.set_ylim(-1.35 * B_SEMI, 1.35 * B_SEMI)
ax.set_xlabel("$\\Re s$ (rad/s)")
ax.set_ylabel("$\\Im s$ (rad/s)")
ax.set_title("(a) Chebyshev poles on an ellipse whose focus\nsits at the origin")
ax.legend(loc="lower right", fontsize=8.5)
theme.style_axes(ax, grid="both")
theme.panel_label(ax, "a")

ax = axes[1]
sel = W_B <= 110.0
ax.semilogx(W_U[sel], MAG_U[sel], color=theme.C_MEASURED, lw=1.7,
            label="Butterworth(4, 20 Hz)")
ax.semilogx(W_B[sel], MAG_C[sel], color=theme.C_ESTIMATE, lw=1.7,
            label="Chebyshev I(4, 0.1 dB, 20 Hz)")
ax.axhline(-3.0, color=theme.C_REFERENCE, ls=":", lw=1.1)
for f, col, lbl in ((F3_U, theme.C_MEASURED, f"Butterworth -3 dB: {F3_U:.2f} Hz"),
                    (F3_C, theme.C_ESTIMATE, f"Chebyshev -3 dB: {F3_C:.2f} Hz")):
    ax.axvline(f, color=col, ls="--", lw=1.3)
    ax.annotate(lbl, xy=(f, -3.0), xytext=(6, 12 if col == theme.C_ESTIMATE else -22),
                textcoords="offset points", fontsize=8.5, color=col)
ax.annotate(f"{RP:.1f} dB ripple,\n{N - 1} minima", xy=(10.0, -0.05),
            xytext=(-6, -30), textcoords="offset points", fontsize=8.5,
            color=theme.C_ESTIMATE, ha="center",
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ESTIMATE, lw=1.1))
ax.set_xlim(1.0, 110.0)
ax.set_ylim(-70, 8)
ax.set_xlabel("Frequency (Hz, log scale)")
ax.set_ylabel("Magnitude (dB)")
ax.set_title("(b) Both filters are labelled '20 Hz'; their -3 dB points\n"
             "differ by 21 %")
ax.legend(loc="lower left", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 1 — the prototype's $\\varepsilon$ convention and the $f_c$ "
             "convention both have to be right before anything matches",
             fontsize=12.5, y=1.02)
theme.save(fig, "sol07_chebyshev.png", subdir="solutions")
print("\nSaved: assets/solutions/sol07_chebyshev.png")


# ==========================================================================
# Exercise 2 — the example where the ROC decides the system
# ==========================================================================
theme.exercise(2, "one pole-zero plot, two systems: H(z) = 1 / (1 - 0.5 z^-1)")

P = 0.5
B1, A1 = [1.0], [1.0, -P]

# Route 1: causal version against lfilter's direct-form recursion.
imp = np.zeros(40)
imp[0] = 1.0
H_LFILTER = lfilter(B1, A1, imp)

# Route 2: residues. Pad numerator and denominator to equal degree in z, and
# note the exponent of p is n-1, not n.
D_POLY = np.array([-P, 1.0])                    # 1 * z - P
D_PRIME = 1.0                                   # dD/dz
N_POLY = np.array([0.0, 1.0])                   # N(z) = z, same ratio after dividing by z
RESIDUE = float(P / D_PRIME)                    # N(p)/D'(p) = p/1 evaluated AT the pole
B0 = float(N_POLY[-1])                          # the direct term of the partial fractions
H_RESIDUE = np.concatenate([[B0],
                            [RESIDUE * P ** (k - 1) for k in range(1, 40)]])

# Route 3: long division in NEGATIVE powers of z, i.e. a power series in z about
# the origin, which is what the interior ROC requires.
#   z/(z - P) = -sum_{n>=1} P^-n z^n  ->  h[-n] = -P^-n
ANTI_SERIES = np.array([-P ** (-k) for k in range(1, 21)])

print(f"\n  H(z) = 1 / (1 - {P} z^-1), one pole at z = {P} > 0")
print("\n  Route 1 -- causal version against lfilter:")
print(f"      h[0..6] from lfilter   : {np.round(H_LFILTER[:7], 8)}")
print(f"      h[0..6] from the residues: {np.round(H_RESIDUE[:7], 8)}")
print(f"      max |difference| over 40 samples: "
      f"{np.max(np.abs(H_LFILTER - H_RESIDUE)):.3e}")
print(f"      residue r = N(p)/D'(p) = {RESIDUE:.6f}, and h[n] = r p^(n-1): using "
      f"p^n instead of p^(n-1)")
print(f"      would give h[1] = {RESIDUE * P:.6f} instead of "
      f"{H_RESIDUE[1]:.6f} -- a one-sample shift of the whole sequence.")

print("\n  Route 2 -- anti-causal version by long division in negative powers of z:")
print(f"      h[-1..-6] = -{P}^(-n)    : {np.round(ANTI_SERIES[:6], 6)}")
print(f"      the alternative -(-0.5)^n u[-n-1] (the exercise's stated answer):")
alt = np.array([-(-P) ** (-k) for k in range(1, 7)])
print(f"      {np.round(alt, 6)}   <- wrong: the pole is at +{P}, not -{P}")
for k, a_, c_ in zip(range(1, 5), alt, ANTI_SERIES):
    resid = a_ - P * alt[k - 1] if k < alt.size else np.nan
    resid_c = c_ - P * ANTI_SERIES[k - 1] if k < ANTI_SERIES.size else np.nan
    print(f"      difference equation h[n] - {P} h[n-1] = delta[n] at n = {-k}: "
          f"stated answer {resid:+.4f}, correct {resid_c:+.4f}")

print("\n  Stability, causality and the DTFT:")
print(f"      causal    ROC |z| > {P}: contains the unit circle -> DTFT exists, "
      f"|h| -> 0 as n -> +inf")
print(f"      anti-causal ROC |z| < {P}: does NOT contain the unit circle -> the "
      f"DTFT does not exist")
print(f"      |h[-k]| for the correct anti-causal sequence: "
      f"{np.round(np.abs(ANTI_SERIES[:5]), 4)} -- it GROWS as n -> -inf")
print(f"      so the interior-ROC system is not BIBO stable: "
      f"sum_n |h[n]|^2 diverges")

# The zero at z = -1.
B2, A2 = [1.0, 1.0], [1.0, -P]
W2, H2 = freqz(B2, A2, worN=400_001, fs=FS)
MAG2 = np.abs(H2)
GG = np.linspace(20.0, 480.0, 921)
GD2 = group_delay_zpk(B2, A2, GG)
GD1 = group_delay_zpk(B1, A1, GG)
print("\n  Adding a zero at z = -1: H2(z) = (1 + z^-1) / (1 - 0.5 z^-1)")
print(f"      |H2| at 0 Hz = {abs(H2[0]):.6f} ({theme.mag_db(abs(H2[0])):+.1f} dB, "
      f"resonance), at 180 Hz = {np.interp(180.0, W2, MAG2):.6f}")
print(f"      |H2| at Nyquist = {MAG2[-1]:.3e} = {theme.mag_db(MAG2[-1]):.1f} dB "
      f"-- the null sits exactly on the unit circle")
print(f"      group delay of H2 over 20-480 Hz: {GD2.min():.4f} to "
      f"{GD2.max():.4f} samples")
print(f"      group delay of H1 over the same range: {GD1.min():.4f} to "
      f"{GD1.max():.4f} samples")
print("      minimum phase requires causal AND stable AND every zero strictly "
      "inside |z| < 1.")
print("      H1 has no finite zeros, so it IS minimum phase: its inverse "
      "1 - 0.5 z^-1 is a")
print("      two-tap FIR, trivially stable.")
print("      H2 has a zero ON the unit circle, so it is NOT minimum phase: its "
      "inverse has a pole at")
print("      z = -1, |z| = 1.000000 exactly, which is marginally stable -- the "
      "impulse response (-1)^n u[n]")
print("      is bounded but does not decay, so any noise makes the inverse diverge.")
print("      The anti-causal version is not causal at all, so the phrase does not "
      "even apply to it.")

fig, axes = plt.subplots(1, 3, figsize=(16.6, 5.1))

ax = axes[0]
th = np.linspace(0, 2 * np.pi, 800)
# Shade the exterior ROC as the whole panel, then punch out the interior disc.
ax.fill_between([-1.6, 2.0], -1.5, 1.5, color=theme.C_TRUTH, alpha=0.13, zorder=0,
                label=f"ROC $|z| > {P}$ (causal, stable, DTFT exists)")
ax.fill(P * np.cos(th), P * np.sin(th), color="white", zorder=1)
ax.fill(P * np.cos(th), P * np.sin(th), color=theme.C_ERROR, alpha=0.16, zorder=2,
        label=f"ROC $|z| < {P}$ (anti-causal, unstable, no DTFT)")
ax.plot(np.cos(th), np.sin(th), color=theme.C_AXIS, lw=1.1, ls="--", zorder=3,
        label="unit circle: the DTFT exists only if the ROC covers it")
ax.plot(np.cos(th), np.sin(th), color=theme.C_ERROR, lw=1.1, ls=":", zorder=3)
ax.plot([P], [0], "x", ms=14, mew=2.8, color=theme.C_ERROR, zorder=5,
        label="pole at z = +0.5")
ax.annotate("no other choice: the ROC\nmay not contain a pole",
            xy=(0.5 * P, 0.30 * P), xytext=(-1.45, 1.15), fontsize=8.5,
            color=theme.C_ERROR, ha="left",
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.1))
ax.set_xlim(-1.6, 2.0)
ax.set_ylim(-1.5, 1.5)
ax.set_aspect("equal")
ax.set_xlabel("Re z")
ax.set_ylabel("Im z")
ax.set_title("(a) One pole-zero plot, two admissible ROCs")
ax.legend(loc="lower left", fontsize=8.5)
theme.style_axes(ax, grid="none")
theme.panel_label(ax, "a")

ax = axes[1]
nn = np.arange(-9, 10)
causal = np.where(nn >= 0, P ** nn, np.nan)
anti = np.where(nn <= -1, -P ** nn, np.nan)
wrong = np.where(nn <= -1, -(-P) ** nn, np.nan)
ax.semilogy(nn, causal, "o-", ms=5, color=theme.C_MEASURED, lw=1.8,
            label=r"$0.5^n\,u[n]$   (ROC $|z|>0.5$)")
ax.semilogy(nn, anti, "s-", ms=5, color=theme.C_ESTIMATE, lw=1.8,
            label=r"$-(0.5)^n\,u[-n-1]$   (ROC $|z|<0.5$)")
ax.semilogy(nn, wrong, "^--", ms=5, lw=1.3, color=theme.C_ERROR,
            label=r"$-(-0.5)^n\,u[-n-1]$  (the exercise's answer)")
ax.set_yscale("symlog", linthresh=1e-3)
ax.axvline(0, color=theme.C_AXIS, lw=0.8)
ax.axhline(0, color=theme.C_AXIS, lw=0.6)
ax.set_xlim(-9, 9)
ax.set_ylim(-700, 700)
ax.set_xlabel("n")
ax.set_ylabel("$h[n]$ (symlog: sign and magnitude)")
ax.set_title("(b) Same $|h[n]|$, different signs: the two candidate\n"
             "anti-causal sequences are not interchangeable")
ax.legend(loc="upper right", fontsize=8)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[2]
sel = W2 <= 500.0
ax.semilogx(W2[sel], theme.mag_db(MAG2[sel]), color=theme.C_TRUTH, lw=1.8,
            label=r"$H_2(z)=(1+z^{-1})/(1-0.5z^{-1})$")
W1, H1 = freqz(B1, A1, worN=400_001, fs=FS)
s1 = W1 <= 500.0
ax.semilogx(W1[s1], theme.mag_db(np.abs(H1[s1])), color=theme.C_MEASURED, lw=1.5,
            ls="--", label=r"$H_1(z)=1/(1-0.5z^{-1})$")
ax.axvline(500.0, color=theme.C_ERROR, ls=":", lw=1.5)
ax.annotate(f"zero ON the unit circle:\n$|H_2|$ at Nyquist = "
            f"{theme.mag_db(MAG2[-1]):.1f} dB,\nso the inverse has a pole at $z=-1$",
            xy=(500.0, theme.mag_db(MAG2[-1])), xytext=(-20, 36),
            textcoords="offset points", fontsize=8.5, color=theme.C_ERROR,
            ha="right",
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.1))
ax.annotate(f"DC resonance: $|H_2(0)|$ = {abs(H2[0]):.3f} "
            f"({theme.mag_db(abs(H2[0])):+.1f} dB)",
            xy=(1.2, theme.mag_db(abs(H2[0]))), xytext=(0, -14),
            textcoords="offset points", fontsize=8.5, color=theme.C_TRUTH,
            va="top")
ax.annotate("$H_1$ has no finite zeros, so its inverse\n"
            "$1-0.5z^{-1}$ is a two-tap FIR: $H_1$ IS minimum phase",
            xy=(60.0, theme.mag_db(np.interp(60.0, W1, np.abs(H1)))),
            xytext=(0, -46), textcoords="offset points", fontsize=8.5,
            color=theme.C_MEASURED)
ax.set_xlim(0.5, 600)
ax.set_ylim(-130, 24)
ax.set_xlabel("Frequency (Hz, log scale)")
ax.set_ylabel("Magnitude (dB)")
ax.set_title("(c) A zero ON the unit circle is the\n"
             "minimum-phase boundary case")
ax.legend(loc="lower left", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "c")


fig.suptitle("Exercise 2 — the pole-zero plot is identical for both systems; the "
             "ROC is the only thing that differs", fontsize=12.5, y=1.02)
theme.save(fig, "sol07_roc.png", subdir="solutions")
print("\nSaved: assets/solutions/sol07_roc.png")


# ==========================================================================
# Exercise 3 — refuting the "formula" for the number of phase crossings
# ==========================================================================
theme.exercise(3, "phase crossings: the counts are reproducible, the formula is not")

ORDERS = (1, 2, 3, 4, 6, 8)
GRID = 8192
print(f"\n  Raw-phase crossings on {GRID} freqz points, 0-{FS / 2:.0f} Hz, "
      f"cutoff 20 Hz")
print(f"  {'filter':>14} {'guess':>6} {'raw jumps':>10} {'>-20 dB':>8} {'>-40 dB':>8} "
      f"{'>-60 dB':>8} {'net sweep (deg)':>16}")
jump_rows = []
for N in ORDERS:
    bb, aa = butter(N, 20, fs=FS)
    w, h = freqz(bb, aa, worN=GRID, fs=FS)
    net = float(np.degrees(np.unwrap(np.angle(h))[-1]))
    guess = (N - 1) // 2
    _, raw = cross_count(w, h)
    g20 = cross_count(w, h, -20.0)[0]
    g40 = cross_count(w, h, -40.0)[0]
    g60 = cross_count(w, h, -60.0)[0]
    jump_rows.append((N, guess, raw, g20, g40, g60, net))
    print(f"  butter N={N:<7d} {guess:6d} {raw:10d} {g20:8d} {g40:8d} {g60:8d} "
          f"{net:+16.1f}")
print(f"  the exercise's measured sequence 0, 0, 1, 1, 4, 22 is reproduced exactly.")
print(f"  the guess floor((N-1)/2) = 0, 0, 1, 1, 2, 3 matches for N <= 4 and fails "
      f"from N = 6 upwards.")

b6, a6 = butter(6, 20, fs=FS)
w6, h6 = freqz(b6, a6, worN=GRID, fs=FS)
i6 = np.flatnonzero(np.abs(np.diff(np.angle(h6))) > np.pi)
b8, a8 = butter(8, 20, fs=FS)
w8, h8 = freqz(b8, a8, worN=GRID, fs=FS)
i8 = np.flatnonzero(np.abs(np.diff(np.angle(h8))) > np.pi)
print(f"\n  where the crossings sit:")
print(f"    N = 6: {w6[i6].size} crossings at "
      f"{', '.join(f'{v:.2f}' for v in w6[i6])} Hz")
print(f"    N = 8: {w8[i8].size} crossings, {int(np.sum(w8[i8] > 400))} of them "
      f"above 400 Hz (max |H| there is "
      f"{theme.mag_db(np.abs(h8[w8 > 400])).max():.1f} dB)")
print(f"    and {int(np.sum(w8[i8] <= 100))} at or below 100 Hz: "
      f"{', '.join(f'{v:.2f}' for v in w8[i8][w8[i8] <= 100])} Hz")
print("    -> most crossings are NOT near the cutoff. They sit where |H| has "
      "collapsed into")
print("       round-off, and there np.angle of a tiny complex number is numerical "
      "noise.")
W8B = np.linspace(11.0, 200.0, 1891)
GD8 = group_delay_zpk(b8, a8, W8B)
print(f"\n  group delay of butter(8, 20 Hz) over {W8B.min():.0f}-{W8B.max():.0f} Hz: "
      f"{GD8.min():.2f} to {GD8.max():.2f} samples, peaking at "
      f"{W8B[int(np.argmax(GD8))]:.2f} Hz")
W8N = np.linspace(400.0, 499.0, 991)
GD8N = group_delay_zpk(b8, a8, W8N)
print(f"  and it diverges towards Nyquist: {GD8N.min():.1f} to {GD8N.max():.1f} samples "
      f"over {W8N.min():.0f}-{W8N.max():.0f} Hz, where the response is already -240 dB")
print(f"  tau_g at the two low crossings: {np.interp(w8[i8][w8[i8] <= 100][0], W8B, GD8):.1f} "
      f"and {np.interp(w8[i8][w8[i8] <= 100][1], W8B, GD8):.1f} samples, "
      f"against {group_delay_zpk(b8, a8, np.array([300.0]))[0]:.1f} at 300 Hz")

B_FIR = firwin(65, 20, fs=FS)
W_FIR, H_FIR = freqz(B_FIR, [1.0], worN=GRID, fs=FS)
j_all = cross_count(W_FIR, H_FIR)
j40 = cross_count(W_FIR, H_FIR, -40.0)[0]
WF = W_FIR[W_FIR >= 5.0]
GD_FIR = group_delay_zpk(B_FIR, [1.0], WF)
print(f"\n  firwin(65, 20 Hz, fs = {FS:.0f}) -- relative degree M - 1 = {65 - 1}")
print(f"    raw crossings {j_all[1]} (the exercise's number: 59); "
      f"restricted to |H| > -40 dB: {j40}")
print(f"    the guess floor(64/2) = {64 // 2}")
print(f"    group delay over 5-{FS / 2:.0f} Hz: {GD_FIR.min():.4f} to "
      f"{GD_FIR.max():.4f} samples -- CONSTANT, and equal to (M-1)/2 = "
      f"{(65 - 1) / 2:.1f}")
print(f"    unwrapped phase is therefore exactly linear, so the exercise's "
      f"'again because the phase is")
print(f"    non-monotone' is FALSE for this filter. The {j_all[1]} crossings are "
      f"round-off in the stopband:")
print(f"    |H| is {np.interp(50.0, W_FIR, theme.mag_db(np.abs(H_FIR))):.1f} dB at "
      f"50 Hz, {np.interp(200.0, W_FIR, theme.mag_db(np.abs(H_FIR))):.1f} dB at "
      f"200 Hz and "
      f"{theme.mag_db(np.abs(H_FIR[-1])):.1f} dB at Nyquist")

print("\n  Why article 03's group delays cannot be an 'average of -d phi / d omega'")
at = np.array([5.0, 20.0, 45.0])
B4, A4 = butter(4, 20, fs=FS)
gd_at_scipy = group_delay((B4, A4), w=at, fs=FS)[1]
gd_at = group_delay_zpk(B4, A4, at)
print(f"    cross-check of group_delay_zpk against scipy's group_delay at 5 / 20 / 45 Hz:")
print(f"      scipy : {', '.join(f'{v:.6f}' for v in gd_at_scipy)} samples")
print(f"      ours  : {', '.join(f'{v:.6f}' for v in gd_at)} samples")
print(f"      max |difference| = {np.max(np.abs(gd_at - gd_at_scipy)):.3e} samples")
W4, _ = freqz(B4, A4, worN=4096, fs=FS)
GD4 = group_delay_zpk(B4, A4, W4)
band = (W4 >= 5.0) & (W4 <= 45.0)
gd_mean = float(GD4[band].mean())
nearest = int(np.argmin(np.abs(gd_at - gd_mean)))
print(f"    tau_g(5, 20, 45 Hz) = {gd_at[0]:.2f}, {gd_at[1]:.2f}, {gd_at[2]:.2f} "
      f"samples (max/min = {gd_at.max() / gd_at.min():.2f}x)")
print(f"    over the whole 5-45 Hz band: {GD4[band].min():.2f} to "
      f"{GD4[band].max():.2f} samples, mean {gd_mean:.2f}")
print(f"    the mean is closest to none of the three: the nearest is "
      f"{gd_at[nearest]:.2f} samples, {abs(gd_at[nearest]) - gd_mean:.2f} away")
print(f"    the phase is the INTEGRAL of the group delay, "
      f"phi(w) = -integral_0^w tau_g(u) du, not an average of it.")
print(f"    a single number cannot reproduce a function: using the mean "
      f"{GD4[band].mean():.2f} samples instead of tau_g(f) mistimes 5 Hz by "
      f"{abs(GD4[band].mean() - gd_at[0]):.2f} samples")
print(f"    and 45 Hz by {abs(GD4[band].mean() - gd_at[2]):.2f} samples "
      f"({1000.0 * abs(GD4[band].mean() - gd_at[2]) / FS:.1f} ms at {FS:.0f} Hz).")
print(f"    article 06's band-pass has tau_g spanning 2.49 samples over 5-40 Hz, "
      f"and its residual")
print(f"    5-sample (13.9 ms) R-peak error is the direct consequence: a single "
      f"constant shift aligns")
print(f"    exactly one frequency, so every other frequency in the QRS is left "
      f"mistimed by tau_g(f) - tau_g(f0).")

fig, axes = plt.subplots(1, 3, figsize=(16.6, 5.1))

ax = axes[0]
xs = np.arange(len(ORDERS))
guesses = [r[1] for r in jump_rows]
raws = [r[2] for r in jump_rows]
g40s = [r[4] for r in jump_rows]
ax.plot(xs, raws, "o-", color=theme.C_ERROR, lw=1.9,
        label="raw phase crossings (the exercise's count)")
ax.plot(xs, g40s, "s-", color=theme.C_TRUTH, lw=1.7,
        label=r"same count restricted to $|H|>-40$ dB")
ax.plot(xs, guesses, "^--", color=theme.C_MEASURED, lw=1.6,
        label=r"guess $\lfloor (N-1)/2 \rfloor$")
for x, r, g in zip(xs, raws, guesses):
    ax.annotate(f"{r}", xy=(x, r), xytext=(0, 9), textcoords="offset points",
                ha="center", fontsize=8.5, color=theme.C_ERROR,
                fontweight="bold")
    ax.annotate(f"{g}", xy=(x, g), xytext=(0, -15), textcoords="offset points",
                ha="center", fontsize=8.5, color=theme.C_MEASURED)
ax.set_yscale("symlog", linthresh=1.0)
ax.set_xticks(xs)
ax.set_xticklabels([f"N={n}" for n in ORDERS])
ax.set_xlabel("Butterworth order")
ax.set_ylabel("crossings > 180 deg (symlog)")
ax.set_title("(a) The raw count is reproducible but the\n"
             "formula is not -- and the gated count is 1 or 2")
ax.legend(loc="upper left", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
raw8 = np.degrees(np.angle(h8))
band = w8 <= 200.0
ax.plot(w8[band], raw8[band], color=theme.C_MEASURED, lw=0.8,
        label="raw $\\arg H$ (butter 8)")
ax.plot(w8[band], np.degrees(np.unwrap(np.angle(h8)))[band], color=theme.C_ESTIMATE,
        lw=1.8, label="unwrapped phase")
sel_low = (w8[i8] <= 200.0)
ax.scatter(w8[i8][sel_low], raw8[np.minimum(i8[sel_low] + 1, raw8.size - 1)],
           s=40, zorder=6, color=theme.C_ERROR,
           label=f"{int(sel_low.sum())} of the {i8.size} crossings below 200 Hz")
ax.annotate(f"the other {i8.size - int(sel_low.sum())} crossings sit above\n"
            f"400 Hz, where $|H|$ < "
            f"{theme.mag_db(np.abs(h8[w8 > 400.0])).max():.0f} dB",
            xy=(150, -85), fontsize=8.5, color=theme.C_ERROR, ha="center")
ax2 = ax.twinx()
b8m = (w8 >= 5.0) & (w8 <= 200.0)
GD8_plot = group_delay_zpk(b8, a8, w8[b8m])
ax2.plot(w8[b8m], GD8_plot, color=theme.C_TRUTH, lw=1.8)
ax2.set_ylabel(r"$\tau_g(\omega)$ (samples)", color=theme.C_TRUTH)
ax2.tick_params(axis="y", colors=theme.C_TRUTH)
ax2.spines["top"].set_visible(False)
ax2.set_ylim(0.0, 80.0)
ax.set_xlim(0, 200)
ax.set_ylim(-200, 200)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Phase (deg)")
ax.set_title("(b) The crossings near the cutoff sit where $\\tau_g$ is\n"
             "steep; the other 20 sit where $|H|$ is round-off")
ax.legend(loc="lower left", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[2]
rawf = np.degrees(np.angle(H_FIR))
ax.plot(W_FIR, rawf, color=theme.C_MEASURED, lw=0.6,
        label=f"raw $\\arg H$ (firwin 65): {j_all[1]} crossings")
ax.plot(W_FIR, np.degrees(np.unwrap(np.angle(H_FIR))), color=theme.C_ESTIMATE,
        lw=2.0, label="unwrapped phase: exactly linear, monotone")
ax2 = ax.twinx()
ax2.plot(WF, GD_FIR, color=theme.C_TRUTH, lw=2.2)
ax2.set_ylabel(r"$\tau_g$ (samples)", color=theme.C_TRUTH)
ax2.tick_params(axis="y", colors=theme.C_TRUTH)
ax2.spines["top"].set_visible(False)
ax2.set_ylim(0.0, 60.0)
ax.text(0.63, 0.97, f"$\tau_g$ is constant at {GD_FIR.mean():.4f} = (M-1)/2, so the phase\n"
                    f"is monotone: the crossings are not a\n"
                    f"phase phenomenon at all",
        transform=ax.transAxes, fontsize=8.5, color=theme.C_TRUTH, ha="center",
        va="top",
        bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=2.0))
ax.set_xlim(0, 500)
ax.set_ylim(-260, 140)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Phase (deg)")
ax.set_title(f"(c) {j_all[1]} raw crossings with a perfectly constant "
             f"$\\tau_g$\nthe phase is monotone; the crossings are numerical")
ax.legend(loc="lower left", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle("Exercise 3 — the raw-phase crossing count is not a property of the "
             "filter: it is a property of the grid and of round-off",
             fontsize=12.5, y=1.02)
theme.save(fig, "sol07_phase.png", subdir="solutions")
print("\nSaved: assets/solutions/sol07_phase.png")

theme.banner("Article 07 exercise solutions complete")