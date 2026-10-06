#!/usr/bin/env python3
"""Article 07 — Z-Transform & Digital System Analysis.

Generates
    assets/fig07_polezero.png
    assets/fig07_freqz.png
    assets/fig07_impulse.png

Three things are demonstrated numerically rather than asserted:

1. Stability is a statement about pole *moduli*, and it is checked by printing
   them. The unstable example really does have its poles outside the unit
   circle, and its impulse response really does grow.
2. The inverse Z-transform is computed twice by independent routes — power
   series (long division in z^-1) and residues of the partial-fraction
   expansion — and the two agree with ``lfilter`` to machine precision.
3. Where ``scipy.signal.butter``'s coefficients come from: an analogue
   Butterworth prototype, its frequency pre-warp, and the bilinear transform.
   The poles derived that way match ``tf2zpk(butter(...))`` to ~1e-15, and the
   numerator's zeros all sit at z = -1, which is the bilinear signature.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import (butter, freqz, group_delay, lfilter, tf2zpk,
                          zpk2tf)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

FS = 1000.0

# ==========================================================================
# The two systems
# ==========================================================================
# System 1: stable second-order low-pass. a1 = [1, -1.2, 0.5] gives poles at
# 0.6 +/- j0.374, modulus sqrt(0.5) = 0.7071. The numerator [0.1, 0.2, 0.1]
# factors as 0.1 (z + 1)^2, i.e. a double zero at z = -1.
#
# System 2: genuinely unstable. a2 = [1, -2.2, 1.32] gives poles at
# 1.1 +/- j0.3317, modulus sqrt(1.32) = 1.1489. The earlier version of this
# script used [1, -1.5, 0.7], whose poles are 0.75 +/- j0.3708 with modulus
# 0.8367: that system is STABLE, and calling it unstable made the figure's
# title contradict the curve it drew.
B1 = np.array([0.1, 0.2, 0.1])
A1 = np.array([1.0, -1.2, 0.5])
B2 = np.array([1.0, -0.5])
A2 = np.array([1.0, -2.2, 1.32])

Z1, P1, K1 = tf2zpk(B1, A1)
Z2, P2, K2 = tf2zpk(B2, A2)


def report_system(name, b, a, z, p, k):
    stable = bool(np.all(np.abs(p) < 1.0))
    print(f"\n{name}")
    print(f"  b = {np.array2string(b, precision=4)}   a = "
          f"{np.array2string(a, precision=4)}")
    print(f"  zeros : {np.array2string(z, precision=4, floatmode='fixed')}")
    print(f"  poles : {np.array2string(p, precision=4, floatmode='fixed')}")
    print(f"  |zeros|: {np.array2string(np.abs(z), precision=4, floatmode='fixed')}")
    print(f"  |poles|: {np.array2string(np.abs(p), precision=4, floatmode='fixed')}")
    print(f"  gain k: {float(np.real(k)):.6f}")
    print(f"  all poles inside the unit circle: {stable}")
    return stable


theme.banner("Pole locations and stability")
STABLE1 = report_system("System 1", B1, A1, Z1, P1, K1)
STABLE2 = report_system("System 2", B2, A2, Z2, P2, K2)
print(f"\nCross-check against the coefficients themselves")
for name, a in (("System 1", A1), ("System 2", A2)):
    # Jury/Schur necessary condition for a monic second order polynomial:
    # |a2| < 1, |a1| < 1 + a2 and |a1 - a2| < 1 - a2  <=>  all roots in |z|<1
    print(f"  {name}: a1 = {a[1]:+.4f}, a2 = {a[2]:+.4f}, "
          f"|a2| = {abs(a[2]):.4f}, a2-1 = {a[2] - 1:+.4f}, "
          f"1+a2 = {1 + a[2]:.4f}, |a1| = {abs(a[1]):.4f} -> "
          f"Jury test says {'stable' if (abs(a[2]) < 1 and abs(a[1]) < 1 + a[2]) else 'NOT stable'}")

# ==========================================================================
# Inverse Z-transform, computed two independent ways
# ==========================================================================
theme.banner("Inverse Z-transform: long division and residues")


def inv_z_series(b, a, n_max):
    """Causal inverse Z-transform by power-series (long division in z^-1).

    h[n] = b[n] - sum_k a[k] h[n-k] is exactly the long-division recursion:
    divide (b0 + b1 z^-1 + ...) by (1 + a1 z^-1 + ...) and read off the
    coefficients of the quotient.
    """
    b, a = np.atleast_1d(b).astype(float), np.atleast_1d(a).astype(float)
    order = a.size - 1
    h = np.zeros(n_max + 1)
    for n in range(n_max + 1):
        acc = b[n] if n < b.size else 0.0
        for k in range(1, min(n, order) + 1):
            acc -= a[k] * h[n - k]
        h[n] = acc
    return h


def inv_z_residue(b, a, n_max):
    """Causal inverse Z-transform from the partial-fraction residues.

    Padding matters: both polynomials must be written in *descending* powers of
    z and to the same degree, so a short numerator gains trailing zeros. With
    N(z) = sum_m b_m z^(na-1-m) (highest power first, np.polyval order) and
    D(z) = prod_k (z - p_k), the partial
    fractions are H(z) = b0 + sum_k r_k/(z - p_k) with r_k = N(p_k)/D'(p_k).
    Multiplying by z,

        z H(z) = h[0] z + h[1] + h[2] z^-1 + ... = b0 z + sum_k r_k z/(z - p_k),

    and since Z{z/(z-p)} = sum_n p^n z^-n, the coefficient of z^-(n-1) is
    r_k p_k^(n-1). Hence h[0] = b0 and h[n] = sum_k r_k p_k^(n-1) for n >= 1
    — one power lower than the naive reading, which shifts every sample.
    """
    b, a = np.atleast_1d(b).astype(float), np.atleast_1d(a).astype(float)
    na = a.size
    bp = np.zeros(na)
    bp[:min(b.size, na)] = b[:na]
    _, p, _ = tf2zpk(b, a)
    p = np.atleast_1d(p)
    r = np.array([np.polyval(bp, pi)
                  / np.prod([pi - pj for j, pj in enumerate(p) if j != i])
                  for i, pi in enumerate(p)])
    h = np.zeros(n_max + 1)
    h[0] = bp[0]
    n = np.arange(0, n_max)
    h[1:] = np.real(np.sum(r[:, None] * p[:, None] ** n, axis=0))
    return h, r, p


N_CHECK = 12
unit_imp = np.zeros(400)
unit_imp[0] = 1.0

RESIDUES = {}
for name, b, a in (("System 1", B1, A1), ("System 2", B2, A2)):
    h_ref = lfilter(b, a, unit_imp)[:N_CHECK + 1]
    h_series = inv_z_series(b, a, N_CHECK)
    h_res, r, p = inv_z_residue(b, a, N_CHECK)
    RESIDUES[name] = (r, p)
    print(f"\n{name}  h[0..{N_CHECK}]")
    print("  lfilter  : " + " ".join(f"{v:9.5f}" for v in h_ref))
    print("  long div : " + " ".join(f"{v:9.5f}" for v in h_series))
    print("  residues : " + " ".join(f"{v:9.5f}" for v in h_res))
    print(f"  residues r = {np.array2string(r, precision=5)}")
    print(f"  |long div - lfilter| = {np.max(np.abs(h_series - h_ref)):.3e}")
    print(f"  |residues - lfilter| = {np.max(np.abs(h_res - h_ref)):.3e}")

# ==========================================================================
# State space: the poles are the eigenvalues
# ==========================================================================
theme.banner("State-space realisation: eigenvalues = poles")


def direct_form_ii(b, a):
    """Direct-form II state-space realisation.

    Direct form II writes the recursion as

        w[n]   = x[n] - sum_k a_k w[n-k]
        y[n]   = sum_k b_k w[n-k]

    so with the state s = [w[n-1], w[n-2], ...], the update matrix is

        A = [[-a1, -a2, ..., -aN],
             [  1,   0, ...,   0],
             [  0,   1, ...,   0], ...],  B = [1, 0, ..., 0]^T

    Expanding y[n] with w[n] substituted gives
    C = [b1 - a1 b0, b2 - a2 b0, ..., bN - aN b0] and D = b0. The
    numerator has to be padded to the denominator's length first.
    """
    b, a = np.atleast_1d(b).astype(float), np.atleast_1d(a).astype(float)
    order = a.size - 1
    bb = np.zeros(order + 1)
    bb[:min(b.size, order + 1)] = b[:order + 1]
    A = np.zeros((order, order))
    A[0, :] = -a[1:order + 1]
    for i in range(1, order):
        A[i, i - 1] = 1.0
    Bmat = np.zeros(order)
    Bmat[0] = 1.0
    C = bb[1:order + 1] - a[1:order + 1] * bb[0]
    return A, Bmat, C, bb[0]


def simulate_ss(A, Bmat, C, D, u):
    n = u.size
    x = np.zeros(A.shape[0])
    y = np.zeros(n)
    for k in range(n):
        y[k] = C @ x + D * u[k]
        x = A @ x + Bmat * u[k]
    return y


for name, b, a in (("System 1", B1, A1), ("System 2", B2, A2)):
    A, Bmat, C, D = direct_form_ii(b, a)
    eig = np.linalg.eigvals(A)
    p = np.atleast_1d(tf2zpk(b, a)[1])
    y = simulate_ss(A, Bmat, C, D, unit_imp[:N_CHECK + 1])
    y_ref = lfilter(b, a, unit_imp)[:N_CHECK + 1]
    print(f"\n{name}")
    print(f"  A = {np.array2string(A, precision=4)}")
    print(f"  B = {np.array2string(Bmat, precision=4)}  "
          f"C = {np.array2string(C, precision=4)}  D = {D:.4f}")
    print(f"  eigenvalues(A) = {np.array2string(np.sort_complex(eig), precision=6, floatmode='fixed')}")
    print(f"  poles of H(z)  = {np.array2string(np.sort_complex(p), precision=6, floatmode='fixed')}")
    print(f"  max |eig - pole| = "
          f"{np.max(np.abs(np.sort_complex(eig) - np.sort_complex(p))):.3e}")
    print(f"  |state-space - lfilter| = {np.max(np.abs(y - y_ref)):.3e}")

# ==========================================================================
# Where butter()'s coefficients come from
# ==========================================================================
theme.banner("butter(): analogue prototype -> pre-warp -> bilinear transform")

ORDER, CUTOFF = 4, 20.0
WN = CUTOFF / (FS / 2)                      # 20 Hz / 500 Hz
b_but, a_but = butter(ORDER, WN, btype="low")
z_but, p_but, k_but = tf2zpk(b_but, a_but)

# Step 1: analogue Butterworth prototype — all poles on the |s| = 1 circle,
# equally spaced, at angles pi (2k + N + 1) / (2N).
proto = np.exp(1j * np.pi * (2 * np.arange(ORDER) + ORDER + 1) / (2 * ORDER))
print(f"  order N = {ORDER}, normalised cutoff Wn = {WN:.4f} "
      f"({CUTOFF:.0f} Hz of {FS / 2:.0f} Hz Nyquist)")
print(f"  1. prototype: |s| = 1 at angles "
      f"{np.array2string(np.round(np.degrees(np.angle(proto)), 1))} deg")

# Step 2: frequency pre-warp. The bilinear map s = 2 fs (z-1)/(z+1) squeezes
# the whole s-axis into z = e^{j w}, sending the analogue frequency w to
# Omega = 2 fs tan(w/2). The prototype is therefore scaled to
#     Omega_c = 2 fs tan(pi f_c / fs)
# so that its -3 dB point lands back on f_c after the map. Note the /2: with
# w = 2 pi f/fs the argument is pi f/fs, i.e. pi Wn / 2 in normalised units.
OMEGA_C = 2.0 * FS * np.tan(np.pi * WN / 2.0)
p_analogue = OMEGA_C * proto
print(f"  2. pre-warp: Omega_c = 2 fs tan(pi Wn/2) = {OMEGA_C:.4f} rad/s "
      f"(unwarped 2 pi f_c = {2 * np.pi * CUTOFF:.4f}, "
      f"ratio {OMEGA_C / (2 * np.pi * CUTOFF):.4f})")

# Step 3: Tustin's map, inverted: z = (2 fs + s) / (2 fs - s).
p_bl = (2.0 * FS + p_analogue) / (2.0 * FS - p_analogue)
# The prototype has no finite zeros, so the relative degree N puts all N of
# them at z = -1, the image of s = infinity.
z_bl = -np.ones(ORDER)
# Gain: k_z = k_a prod(2 fs - z_a) / prod(2 fs - p_a), with k_a = Omega_c^N.
k_a = OMEGA_C ** ORDER
k_bl = k_a * np.prod(2.0 * FS - p_analogue) ** -1
b_hand, a_hand = zpk2tf(z_bl, p_bl, k_bl)

print(f"  3. bilinear z = (2 fs + s)/(2 fs - s):")
print(f"     |z| hand-made  = {np.array2string(np.abs(np.sort_complex(p_bl)), precision=8, floatmode='fixed')}")
print(f"     |z| scipy      = {np.array2string(np.abs(np.sort_complex(p_but)), precision=8, floatmode='fixed')}")
print(f"     max |z_hand - z_scipy| = "
      f"{np.max(np.abs(np.sort_complex(p_bl) - np.sort_complex(p_but))):.3e}")
print(f"     max |b_hand - b_scipy| = {np.max(np.abs(b_hand - b_but)):.3e}")
print(f"     max |a_hand - a_scipy| = {np.max(np.abs(a_hand - a_but)):.3e}")
print(f"     b = {np.array2string(b_but, precision=6)}")
print(f"     a = {np.array2string(a_but, precision=6)}")
print(f"     numerator roots = "
      f"{np.array2string(np.abs(z_but), precision=4, floatmode='fixed')} on |z| = 1"
      f" at z = -1 (the bilinear image of s = infinity)")
print(f"  -> the coefficients have no closed form because they are the *result*")
print(f"     of a transcendental warp; only the warped pole locations do.")

# What the warp buys, measured on the filter scipy actually returns.
w_chk, h_chk = freqz(b_but, a_but, worN=16384, fs=FS)
g_db = theme.mag_db(np.abs(h_chk))


def first_freq_at(level_db):
    i = int(np.argmax(g_db < level_db))
    return float(np.interp(level_db, g_db[i - 1:i + 1][::-1], w_chk[i - 1:i + 1][::-1]))


f3_but, f6_but = first_freq_at(-3.0), first_freq_at(-6.0)
_, gd_but = group_delay((b_but, a_but), w=[5.0, 20.0, 45.0], fs=FS)
print(f"  measured on the returned filter:")
print(f"    |H(0)|      = {20 * np.log10(np.abs(h_chk[0])):.6f} dB (unity DC gain)")
print(f"    -3 dB point = {f3_but:.4f} Hz  (spec {CUTOFF:.0f} Hz, "
      f"error {f3_but - CUTOFF:+.4f} Hz)")
print(f"    -6 dB point = {f6_but:.4f} Hz  (so the -3 dB definition, not -6 dB, "
      f"matters when comparing IIR with the window method)")
print(f"    asymptote  = 6 x {ORDER} = {6 * ORDER} dB/octave; "
      f"|H| at 200 Hz = {theme.mag_db(np.abs(freqz(b_but, a_but, worN=[200.0], fs=FS)[1][0])):.3f} dB")
print(f"    group delay = "
      + "  ".join(f"{f:.0f} Hz {g:.2f}" for f, g in zip([5.0, 20.0, 45.0], gd_but))
      + " samples -> not linear phase, so a constant shift cannot align it")

# ==========================================================================
# Figure 1 — pole-zero plots
# ==========================================================================
theme.banner("Figure 1: assets/fig07_polezero.png")


def multiplicities(vals, tol=1e-6):
    """Group near-coincident values so a double zero can be labelled as one."""
    vals = np.atleast_1d(vals)
    groups: list[list[complex]] = []
    for v in vals:
        for g in groups:
            if abs(v - g[0]) < tol:
                g.append(v)
                break
        else:
            groups.append([v])
    return [complex(np.mean(g)) for g in groups], [len(g) for g in groups]


fig, axes = plt.subplots(1, 2, figsize=(12.6, 6.2))

for ax, b, a, z, p, title in (
        (axes[0], B1, A1, Z1, P1, "System 1: stable (poles inside the circle)"),
        (axes[1], B2, A2, Z2, P2, "System 2: unstable (poles outside)")):
    th = np.linspace(0, 2 * np.pi, 400)
    ax.plot(np.cos(th), np.sin(th), color=theme.C_AXIS, lw=1.0, ls="--",
            alpha=0.7, label="unit circle")

    zc, zm = multiplicities(z)
    pc, pm = multiplicities(p)

    # A second, larger marker is drawn when a zero or pole is repeated,
    # otherwise a double zero would be indistinguishable from a single one.
    # Labels are emitted once per distinct multiplicity so the legend does not
    # repeat "pole" for a conjugate pair.
    labelled = set()
    for v, m in zip(zc, zm):
        key = ("zero", m)
        lbl = None if key in labelled else (
            "zero" if m == 1 else f"zero (multiplicity {m})")
        ax.plot([v.real], [v.imag], "o", ms=11, mfc="none", mew=2.0,
                color=theme.C_MEASURED, label=lbl)
        labelled.add(key)
        if m > 1:
            ax.plot([v.real], [v.imag], "o", ms=18, mfc="none", mew=1.0,
                    color=theme.C_MEASURED, alpha=0.6)
            ax.text(v.real + 0.14, v.imag - 0.22, f"double zero,\n"
                    f"multiplicity {m}", fontsize=9, color=theme.C_MEASURED)
    for v, m in zip(pc, pm):
        key = ("pole", m)
        lbl = None if key in labelled else (
            "pole" if m == 1 else f"pole (multiplicity {m})")
        ax.plot([v.real], [v.imag], "x", ms=11, mew=2.2, color=theme.C_ERROR,
                label=lbl)
        labelled.add(key)
        # Keep the label inside the axes: the unstable poles sit at
        # Re{z} = 1.1, so an outward offset would be clipped.
        inward = -0.10 if v.real > 0.0 else 0.12
        ha = "right" if v.real > 0.0 else "left"
        ax.text(v.real + inward, v.imag + (0.16 if v.imag >= 0 else -0.24),
                f"|p| = {abs(v):.4f}", fontsize=9.5, color=theme.C_ERROR,
                ha=ha)

    # Shade the excluded half-plane outside the circle: stability means the ROC
    # (which must contain the unit circle for stability) reaches infinity.
    ax.axhspan(1.0, 1.55, xmin=0.0, xmax=1.0, color=theme.C_ERROR, alpha=0.06,
               zorder=0)
    ax.axhspan(-1.55, -1.0, color=theme.C_ERROR, alpha=0.06, zorder=0)

    ax.axhline(0, color=theme.C_AXIS, lw=0.6, alpha=0.5)
    ax.axvline(0, color=theme.C_AXIS, lw=0.6, alpha=0.5)
    ax.set_xlim(-1.70, 1.70)
    ax.set_ylim(-1.50, 1.50)
    ax.set_aspect("equal")
    ax.set_xlabel("Re{z}")
    ax.set_ylabel("Im{z}")
    ax.set_title(title)
    ax.legend(loc="lower left", fontsize=8.5)
    theme.style_axes(ax, grid="none")

theme.panel_label(axes[0], "a")
theme.panel_label(axes[1], "b")
fig.suptitle("Poles are red, zeros are blue; the shaded band outside "
             "|z| = 1 is where a pole must never sit", fontsize=12.5, y=1.02)
p1 = theme.save(fig, "fig07_polezero.png")
print(f"Saved: {p1}")

# ==========================================================================
# Figure 2 — frequency response, phase unwrapped
# ==========================================================================
theme.banner("Figure 2: assets/fig07_freqz.png")

W, H = freqz(B1, A1, worN=2048, fs=FS)
MAG_DB = theme.mag_db(np.abs(H))
# First downward crossing of -3 dB, located on the grid then interpolated.
_i = int(np.argmax(MAG_DB < -3.0))
f3_sys1 = float(np.interp(-3.0, MAG_DB[_i - 1:_i + 1][::-1],
                          W[_i - 1:_i + 1][::-1]))
# Unwrap, otherwise the raw angle folds into +/-180 deg at every crossing and
# reads as a discontinuity that is not there. A 2nd-order system happens not to
# wrap inside 0-fs/2, which is exactly why the mistake survives; the 4th-order
# Butterworth in the bottom row wraps at 19.9 Hz and is unwrapped here.
PH_DEG = np.unwrap(np.angle(H)) * 180.0 / np.pi
RAW_DEG = np.angle(H) * 180.0 / np.pi
_, GD = group_delay((B1, A1), w=W, fs=FS)

W_B, H_B = freqz(b_but, a_but, worN=2048, fs=FS)
MAG_DB_B = theme.mag_db(np.abs(H_B))
PH_B = np.unwrap(np.angle(H_B)) * 180.0 / np.pi
RAW_B = np.angle(H_B) * 180.0 / np.pi

step = np.abs(np.diff(RAW_B))
i_wrap = int(np.argmax(step))
n_wrap_sys1 = int(np.sum(np.abs(np.diff(RAW_DEG)) > 180.0))
n_wrap_but = int(np.sum(step > 180.0))

at = np.array([5.0, 20.0, 45.0, 100.0, 200.0, 400.0])
ph_at = np.unwrap(np.angle(freqz(B1, A1, worN=at, fs=FS)[1])) * 180.0 / np.pi
gd_at = group_delay((B1, A1), w=at, fs=FS)[1]
mag_at = 20 * np.log10(np.abs(freqz(B1, A1, worN=at, fs=FS)[1]))

print(f"  fs = {FS:.0f} Hz passed to freqz(), so the axis is Hz, not rad/sample")
print(f"  System 1 |H|: " + "  ".join(f"{f:.0f} Hz {m:+.2f}" for f, m in zip(at, mag_at)))
print(f"  |H| peaks at {MAG_DB.max():.3f} dB near {W[np.argmax(MAG_DB)]:.2f} Hz "
      f"(the double zero at z = -1 lifts the low-frequency passband), and falls")
print(f"  to -3 dB (absolute, not relative to that peak) at {f3_sys1:.2f} Hz")
print(f"  System 1 phase (unwrapped): "
      + "  ".join(f"{f:.0f} Hz {p:+.1f}" for f, p in zip(at, ph_at)) + " deg")
print(f"  System 1 group delay: "
      + "  ".join(f"{f:.0f} Hz {g:.2f}" for f, g in zip(at, gd_at)) + " samples")
print(f"  System 1 group delay over 0-500 Hz: {GD.min():.3f} .. {GD.max():.3f} samples"
      f" -> spread {GD.max() - GD.min():.3f}, so tau_g is not constant:")
print(f"  this IIR has no linear phase and no constant shift can align it.")
print(f"  raw np.angle wraps for System 1 (2nd order): {n_wrap_sys1} times in 0-500 Hz")
print(f"  raw np.angle wraps for butter(4, 20 Hz):  {n_wrap_but} times, the largest "
      f"jump {step[i_wrap]:.1f} deg between {W_B[i_wrap]:.2f} and {W_B[i_wrap + 1]:.2f} Hz")
print(f"  unwrapped butter(4) phase at 500 Hz = {PH_B[-1]:.2f} deg, i.e. exactly "
      f"one full turn: the 4 numerator")
print(f"     zeros at z = -1 each contribute -omega/2 = -90 deg (total -360), "
      f"while the 2 conjugate pole")
print(f"     pairs each contribute 0 net phase at Nyquist. It is NOT -N*pi: the "
      f"zeros and poles partially")
print(f"     cancel, which is why the net sweep depends on the whole layout and "
      f"not on the order alone.")

fig2 = plt.figure(figsize=(13.0, 8.6))
gs2 = fig2.add_gridspec(2, 2)
axm = fig2.add_subplot(gs2[0, 0])
axp = fig2.add_subplot(gs2[0, 1])
axmb = fig2.add_subplot(gs2[1, 0])
axpb = fig2.add_subplot(gs2[1, 1])

axm.plot(W, MAG_DB, color=theme.C_MEASURED, lw=1.4, label="System 1")
axm.axhline(-3.0, color=theme.C_TRUTH, ls="--", lw=1.2, label="-3 dB")
axm.axvline(f3_sys1, color=theme.C_TRUTH, ls=":", lw=1.2,
            label=f"$|H|$ = -3 dB (absolute) at {f3_sys1:.2f} Hz")
theme.annotate_peak(axm, f3_sys1, -3.0, f"{f3_sys1:.2f} Hz",
                     dx=60, dy=-22, color=theme.C_TRUTH)
axm.set_xlim(0, 500)
axm.set_ylim(-45, 8)
axm.set_xlabel("Frequency (Hz)")
axm.set_ylabel("Magnitude (dB)")
axm.set_title("(a) System 1 magnitude, fs passed to freqz()")
axm.legend(loc="upper right", fontsize=9)
theme.style_axes(axm)
theme.panel_label(axm, "a")

axp.plot(W, PH_DEG, color=theme.C_ESTIMATE, lw=1.6, label="unwrapped")
axp.plot(W, RAW_DEG, color=theme.C_NOISE, lw=1.0, ls="--",
         label="raw np.angle")
axp.set_xlim(0, 500)
axp.set_ylim(-200, 30)
axp.set_xlabel("Frequency (Hz)")
axp.set_ylabel("Phase (degrees)")
axp.set_title(f"(b) System 1 phase: no wrap here ({n_wrap_sys1} crossings), "
              f"so the two agree")
axp.legend(loc="lower left", fontsize=9)
theme.style_axes(axp)
theme.panel_label(axp, "b")

axmb.plot(W_B, MAG_DB_B, color=theme.C_MEASURED, lw=1.4,
          label=f"butter({ORDER}, {CUTOFF:.0f} Hz)")
axmb.axvline(CUTOFF, color=theme.C_TRUTH, ls=":", lw=1.2,
             label=f"{CUTOFF:.0f} Hz")
axmb.axhline(-3.0, color=theme.C_TRUTH, ls="--", lw=1.0, label="-3 dB")
axmb.set_xlim(0, 500)
axmb.set_ylim(-140, 8)
axmb.set_xlabel("Frequency (Hz)")
axmb.set_ylabel("Magnitude (dB)")
axmb.set_title(f"(c) 4th-order Butterworth: {6 * ORDER} dB/octave asymptote")
axmb.legend(loc="upper right", fontsize=9)
theme.style_axes(axmb)
theme.panel_label(axmb, "c")

axpb.plot(W_B, PH_B, color=theme.C_ESTIMATE, lw=1.6, label="unwrapped")
axpb.plot(W_B, RAW_B, color=theme.C_ERROR, lw=1.0, ls="--",
          label=f"raw np.angle (wraps {n_wrap_but}x)")
axpb.axvline(W_B[i_wrap], color=theme.C_ERROR, ls=":", lw=1.2)
theme.annotate_peak(axpb, W_B[i_wrap], 180.0,
                    f"spurious {step[i_wrap]:.0f} deg jump\nat "
                    f"{W_B[i_wrap]:.1f} Hz", dx=55, dy=-40,
                    color=theme.C_ERROR)
axpb.set_xlim(0, 500)
axpb.set_ylim(-430, 260)
axpb.set_xlabel("Frequency (Hz)")
axpb.set_ylabel("Phase (degrees)")
axpb.set_title("(d) Butterworth phase: unwrapping is what makes it readable")
axpb.legend(loc="center left", fontsize=9)
theme.style_axes(axpb)
theme.panel_label(axpb, "d")

fig2.suptitle("Frequency responses at fs = 1000 Hz; the raw angle always wraps, "
              "only sometimes inside the band", fontsize=12.5, y=1.015)
p2 = theme.save(fig2, "fig07_freqz.png")
print(f"Saved: {p2}")

# ==========================================================================
# Figure 3 — impulse responses
# ==========================================================================
theme.banner("Figure 3: assets/fig07_impulse.png")

N_IMP = 50
imp = np.zeros(N_IMP)
imp[0] = 1.0
h1 = lfilter(B1, A1, imp)
h2 = lfilter(B2, A2, imp)
n = np.arange(N_IMP)

def growth_rate(h, tail=10):
    """Per-sample exponential rate estimated over the last ``tail`` samples.

    For a complex pole pair h[n] = 2|r| |p|^(n-1) cos(...), so the local
    log-slope oscillates around log|p| rather than sitting on it.
    """
    n = len(h) - 1
    y0, y1 = np.log(max(abs(h[n - tail]), 1e-300)), np.log(max(abs(h[n]), 1e-300))
    return float((y1 - y0) / tail)


def envelope_ratio(h, r, p, n_max):
    """|h[n]| / |p|^(n-1) for n >= 1, together with its analytic bound.

    For a conjugate pole pair h[n] = r1 p1^(n-1) + r2 p2^(n-1), so
    |h[n]| <= 2|r| and the *ratio* h[n]/|p|^(n-1) is bounded and oscillatory.
    That makes the ratio, not the raw sequence, the object that confirms the
    geometric law: it saturates at the bound, which is only true if the
    envelope really does scale by exactly |p| per sample.
    """
    n = np.arange(0, len(h) - 1)
    ratio = np.abs(h[1:]) / np.abs(p[0]) ** n
    return ratio, float(np.sum(np.abs(r)))


rate1, rate2 = growth_rate(h1), growth_rate(h2)
rat1, bnd1 = envelope_ratio(h1, *RESIDUES["System 1"], N_IMP)
rat2, bnd2 = envelope_ratio(h2, *RESIDUES["System 2"], N_IMP)
print(f"  System 1: |h| decays from {np.abs(h1[0]):.4f} to {np.abs(h1[-1]):.3e} "
      f"over {N_IMP} samples")
print(f"           |h[n]|/|p|^(n-1) is bounded by sum|r_k| = {bnd1:.4f}; "
      f"measured max = {rat1.max():.4f} -> the envelope decays by exactly "
      f"|p| = {np.abs(P1)[0]:.4f} per sample")
print(f"           late-sample slope {rate1:+.5f}/sample vs log|p| = "
      f"{np.log(np.abs(P1)[0]):+.5f} (the gap is the cosine ripple, not an error)")
print(f"           sum of h^2 = {np.sum(h1 ** 2):.5f}; BIBO-stable, so it is finite")
print(f"  System 2: |h| grows from {np.abs(h2[0]):.4f} to {np.abs(h2[-1]):.4f}, "
      f"a factor of {np.abs(h2[-1]) / np.abs(h2[0]):.1f}x in {N_IMP} samples")
print(f"           |h[n]|/|p|^(n-1) is bounded by sum|r_k| = {bnd2:.4f}; "
      f"measured max = {rat2.max():.4f} -> the envelope grows by exactly "
      f"|p| = {np.abs(P2)[0]:.4f} per sample")
print(f"           |p|^{N_IMP - 1} = {np.abs(P2)[0] ** (N_IMP - 1):.1f}, while the "
      f"naive h[-1]/h[0] = {np.abs(h2[-1]) / np.abs(h2[0]):.1f}: the same |p|, but "
      f"the early samples are still a transient")
print(f"           late-sample slope {rate2:+.5f}/sample vs log|p| = "
      f"{np.log(np.abs(P2)[0]):+.5f}")
print(f"  System 2 peak |h| = {np.max(np.abs(h2)):.4f} at n = "
      f"{int(np.argmax(np.abs(h2)))}")

fig3, (axs, axu) = plt.subplots(2, 1, figsize=(11.0, 7.2))

markers, stems, baseline = axs.stem(n, h1, basefmt=" ")
markers.set_color(theme.C_MEASURED)
markers.set_markerfacecolor(theme.C_MEASURED)
markers.set_markersize(3.5)
stems.set_color(theme.C_MEASURED)
stems.set_linewidth(1.1)
axs.plot([], [], "o", color=theme.C_MEASURED, ms=3.5, label="h[n]")
axs.axhline(0, color=theme.C_AXIS, lw=0.6)
axs.set_xlim(-1, N_IMP)
axs.set_xlabel("Sample n")
axs.set_ylabel("Amplitude")
axs.set_ylim(-0.28, 0.52)
axs.set_title(f"(a) System 1: stable, |p| = {np.abs(P1)[0]:.4f} < 1, "
              f"h[{N_IMP - 1}] = {h1[-1]:.2e}")
axs.legend(loc="upper right", fontsize=9)
theme.style_axes(axs)
theme.panel_label(axs, "a")

# The growth spans five orders of magnitude, so a linear axis would show a
# flat line with one visible sample. semilogy is the only honest presentation.
# The ripple is real, not noise: for a conjugate pole pair
# h[n] = r1 p1^(n-1) + r2 p2^(n-1), so |h[n]| touches zero whenever the cosine
# vanishes. Plotting the analytic envelope 2|r| |p|^n next to it is what shows
# that the *envelope* grows by exactly |p| per sample.
env_hi = bnd2 * np.abs(P2)[0] ** n
axu.semilogy(n, np.maximum(np.abs(h2), 1e-3), color=theme.C_ERROR, lw=1.6,
             marker="o", ms=4.0, label="|h[n]| (clipped at 1e-3)")
axu.semilogy(n, env_hi, color=theme.C_REFERENCE, ls="--", lw=1.4,
             label=f"envelope $2|r||p|^n$ = {bnd2:.3f} x {np.abs(P2)[0]:.4f}$^n$")
axu.set_xlim(-1, N_IMP)
axu.set_ylim(1e-3, 6e4)
axu.set_xlabel("Sample n")
axu.set_ylabel("|h[n]| (log scale)")
axu.set_title(f"(b) System 2: unstable, |p| = {np.abs(P2)[0]:.4f} > 1, "
              f"growth of {np.abs(h2[-1]) / np.abs(h2[0]):.0f}x in {N_IMP} samples")
axu.legend(loc="upper left", fontsize=9)
theme.style_axes(axu)
theme.panel_label(axu, "b")

p3 = theme.save(fig3, "fig07_impulse.png")
print(f"Saved: {p3}")

theme.banner("Article 07 figures complete")
print(f"Summary: System 1 stable = {STABLE1}, System 2 stable = {STABLE2}")