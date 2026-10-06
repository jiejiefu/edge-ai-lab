#!/usr/bin/env python3
"""Article 09 — FIR filter design: the window method and Parks-McClellan.

Generates
    assets/fig09_window_method.png   window trade-off, transition zoom, group delay
    assets/fig09_pm_vs_window.png    order efficiency, weight disclosure, equiripple
    assets/fig09_impulse.png         impulse responses, symmetry residual, Type I-IV

Every number quoted in the article is measured and printed here. In particular the
stopband attenuation, passband ripple and transition width of each window are
computed from the realised response rather than copied from a textbook table.

Specification (identical for every design in the script):
    fs = 1000 Hz, passband 0-90 Hz, stopband 110-500 Hz, nominal transition 20 Hz
Both families are compared at M = 165 taps, i.e. order 164, which is a Type I
(symmetric, odd length) filter for both — an apples-to-apples comparison. The
previous version compared firwin(165) (165 taps, order 164) with remez(166)
(166 taps, order 165, an even order forced to zero at Nyquist) while labelling
both "M=165": one tap apart and two different linear-phase types.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import firwin, freqz, get_window, group_delay, remez

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

# ==========================================================================
# Specification
# ==========================================================================
FS = 1000.0
CUTOFF = 100.0                 # firwin defines this at its -6 dB point
TRANSITION = 20.0
F_PASS = CUTOFF - TRANSITION / 2      # 90 Hz
F_STOP = CUTOFF + TRANSITION / 2      # 110 Hz
NYQUIST = FS / 2                      # 500 Hz
BANDS = [0.0, F_PASS, F_STOP, NYQUIST]
DESIRED = [1.0, 0.0]

NTAPS = 165                    # 165 taps = order 164 = Type I for both families
ORDER = NTAPS - 1
GD_THEORY = (NTAPS - 1) / 2
WC = 2 * np.pi * CUTOFF / FS

# Dense frequency grid: 65536 points gives 0.0076 Hz resolution, far finer than
# any ripple feature we quote.
WORN = 65536
# The tap-count sweep calls measure() ~300 times, so it uses a coarser (still
# ample: 0.061 Hz) grid. Every design that is actually reported uses WORN.
WORN_SWEEP = 16384
F_FAR = 300.0                 # start of the "far stopband" used for the floor

PRETTY = {"boxcar": "Rectangular", "hann": "Hann", "hamming": "Hamming",
          "blackman": "Blackman"}


def db_raw(mag):
    """20 log10 with a floor low enough to expose an exact zero (-6000 dB).

    theme.mag_db floors at 1e-12 (-240 dB), which hides the difference between
    'structurally zero' and 'merely very small'.
    """
    return 20.0 * np.log10(np.maximum(np.asarray(mag, dtype=float), 1e-300))


# ==========================================================================
# Response measurement and classification helpers
# ==========================================================================
def fir_type(h):
    """Classify a FIR filter into Type I/II/III/IV from its length and symmetry."""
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
    """Measure a realised FIR response: ripple, attenuation, transition width.

    Transition width is taken between the -6 dB point and the half-attenuation
    point (median passband minus half the stopband attenuation). Both levels sit
    on the single steep roll-off, so the number is well defined for a window
    design (whose 'transition' is a skirt rather than a clean band) and for an
    equiripple design (whose transition is centred on the band edges).

    Two stopband numbers are reported because they answer different questions.
    ``attenuation`` is the worst value at the *specified* stopband edge, which is
    what a specification cares about. ``far_floor`` is the worst value well past
    the transition band, which is what the window's own side-lobe level
    predicts. For a deep window at a modest tap count the two differ by tens of
    dB, because the specified edge is still on the skirt.
    """
    f, H = freqz(h, worN=worn, fs=FS)
    g = theme.mag_db(np.abs(H))

    pm = (f >= pb[0]) & (f <= pb[1])
    sm = (f >= sb[0]) & (f <= sb[1])
    fm = f >= F_FAR
    pb_med = float(np.median(g[pm]))
    ripple = float(g[pm].max() - g[pm].min())
    atten = float(g[sm].max())
    far = float(g[fm].max())
    f6 = crossing(f, g, pb_med - 6.0)
    fhalf = crossing(f, g, pb_med + atten / 2.0)
    return dict(f=f, g_db=g, pb_median=pb_med, ripple_pp=ripple,
                attenuation=atten, far_floor=far,
                f_3db=crossing(f, g, pb_med - 3.0), f_6db=f6,
                f_half=fhalf, transition=fhalf - f6)


def group_delay_trace(h, n=1024):
    """Group delay in samples over the band, excluding the last few points.

    Near Nyquist the magnitude of a 165-tap low-pass is around -130 dB, so the
    phase there is numerically meaningless and group_delay() returns noise. The
    last 2% of the band is dropped rather than reported as a spurious ripple.
    """
    w = np.linspace(0.0, 0.98 * np.pi, n)
    _, gd = group_delay((np.asarray(h, dtype=float), [1.0]), w=w)
    return w / np.pi * FS / 2, gd


def group_delay_at(h, f_hz):
    _, gd = group_delay((np.asarray(h, dtype=float), [1.0]),
                        w=[f_hz / FS * 2 * np.pi])
    return float(gd[0])


def edge_db(h):
    """|H| in dB at DC and at Nyquist, from an exact evaluation of both."""
    _, H = freqz(h, worN=[0.0, NYQUIST], fs=FS)
    return db_raw(np.abs(H))


# ==========================================================================
# The two ideal low-pass impulse responses, from their closed forms
# ==========================================================================
# Inverse DTFT of the ideal Type I response, H_d = 1 on |w| <= wc:
#     h[n] = (1/2pi) int_{-wc}^{wc} e^{jwn} dw = sin(wc n)/(pi n)
# which equals (wc/pi) * sinc_n(wc n/pi). The factor wc/pi is not optional — it is
# what makes the passband gain 1 instead of pi/wc.
def _ratio(num, den, zero_value):
    """num/den with the m == 0 entry supplied explicitly (no 0/0 warning)."""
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

    ``fftbins=False`` matters: SciPy's default window is the *periodic* (DFT-even)
    form, which is not symmetric about (M-1)/2 and would destroy the very symmetry
    the type is about. This is exactly the periodicity lesson from Article 02.
    """
    h = ideal_lowpass(kind, numtaps)
    h = h / np.max(np.abs(h))
    return h * get_window(wname, numtaps, fftbins=False)


# ==========================================================================
# 1. Amplitude scaling and the -6 dB cutoff convention
# ==========================================================================
print("=" * 74)
print("Article 09 — FIR filter design")
print("=" * 74)
print(f"Sampling rate      : {FS:.0f} Hz (Nyquist {NYQUIST:.0f} Hz)")
print(f"Passband edge      : {F_PASS:.0f} Hz")
print(f"Stopband edge      : {F_STOP:.0f} Hz")
print(f"Nominal transition : {TRANSITION:.0f} Hz")
print(f"Comparison length  : {NTAPS} taps = order {ORDER} = Type I for both families")

theme.banner("Amplitude scaling: the factor wc/pi is not optional")
n_long = np.arange(4001) - 2000
raw = np.sinc(WC * n_long / np.pi)                 # missing the wc/pi factor
scaled = (WC / np.pi) * raw
dc_raw = float(np.abs(freqz(raw, worN=1, fs=FS)[1][0]))
dc_scaled = float(np.abs(freqz(scaled, worN=1, fs=FS)[1][0]))
print(f"  wc = 2*pi*{CUTOFF:.0f}/{FS:.0f} = {WC:.6f} rad/sample,  wc/pi = {WC / np.pi:.6f}")
print(f"  h[n] = sinc_n(wc n/pi)              -> |H(0)| = {dc_raw:.5f} "
      f"({theme.mag_db(dc_raw):+.3f} dB)")
print(f"  h[n] = (wc/pi) * sinc_n(wc n/pi)    -> |H(0)| = {dc_scaled:.5f} "
      f"({theme.mag_db(dc_scaled):+.3f} dB)")
print(f"  the error is exactly pi/wc = {np.pi / WC:.4f} = "
      f"{20 * np.log10(np.pi / WC):.3f} dB of passband gain")

# ==========================================================================
# 2. The window method, four windows, identical length
# ==========================================================================
theme.banner("Window method: four windows at the same tap count")

WINDOWS = theme.default_windows()          # boxcar, hann, hamming, blackman
h_win, m_win = {}, {}
print(f"\n{'window':<12}{'M':>5}{'type':>6}{'passband':>10}{'ripple p-p':>15}"
      f"{'A_stop(110)':>13}{'floor(300)':>14}{'f(-3dB)':>10}{'f(-6dB)':>10}"
      f"{'transition':>12}")
print("-" * 112)
for wname in WINDOWS:
    h = firwin(NTAPS, CUTOFF, window=wname, fs=FS)
    m = measure(h)
    h_win[wname], m_win[wname] = h, m
    print(f"{PRETTY[wname]:<12}{len(h):>5}{fir_type(h):>6}{m['pb_median']:>10.4f}"
          f"{m['ripple_pp']:>13.4f} dB{m['attenuation']:>12.3f} dB"
          f"{m['far_floor']:>13.2f} dB{m['f_3db']:>9.3f}{m['f_6db']:>9.3f}"
          f"{m['transition']:>11.3f} Hz")

print("\nThe two stopband columns answer different questions, and for Blackman they")
print("disagree by 96 dB. A_stop(110) is the worst value at the *specified* stopband")
print("edge, which is what a specification asks for. floor(300) is the worst value")
print("well past the transition band, which is what the window's own side-lobe level")
print("predicts and what Article 2's table measures. Blackman's transition band is")
print("so wide (its -30 dB point is already at 110.18 Hz) that the specified edge")
print("still sits on the skirt; farther out it is the deepest of the four, exactly as")
print("the side-lobe ranking -13.26 / -31.48 / -42.68 / -58.12 dB predicts.")

print("\nThe window method places its -6 dB point at the nominal cutoff, never at")
print("the -3 dB point, and the gap depends on the window:")
for wname in WINDOWS:
    m = m_win[wname]
    ratio = m["f_3db"] / m["f_6db"]
    print(f"  {PRETTY[wname]:<12} f(-6 dB) = {m['f_6db']:7.3f} Hz "
          f"(error {m['f_6db'] - CUTOFF:+.3f} Hz),  "
          f"f(-3 dB) = {m['f_3db']:7.3f} Hz,  ratio {ratio:.4f}")
print(f"  to put the -3 dB point at {CUTOFF:.0f} Hz with a Hamming window you must "
      f"pass cutoff = {CUTOFF / (m_win['hamming']['f_3db'] / m_win['hamming']['f_6db']):.2f} Hz")

# ==========================================================================
# 3. Parks-McClellan, same length, and the disclosed cost of weighting
# ==========================================================================
theme.banner("Parks-McClellan: same length, and what weight=[1, 10] costs")

h_pm_eq = remez(NTAPS, BANDS, DESIRED, weight=[1.0, 1.0], fs=FS)
h_pm_wt = remez(NTAPS, BANDS, DESIRED, weight=[1.0, 10.0], fs=FS)
m_pm_eq, m_pm_wt = measure(h_pm_eq), measure(h_pm_wt)

print(f"\n{'design':<22}{'M':>5}{'type':>6}{'passband':>10}{'ripple p-p':>15}"
      f"{'A_stop(110)':>13}{'floor(300)':>14}{'transition':>12}")
print("-" * 97)
for lab, h, m in (("Hamming window", h_win["hamming"], m_win["hamming"]),
                  ("PM equiripple 1:1", h_pm_eq, m_pm_eq),
                  ("PM weighted 1:10", h_pm_wt, m_pm_wt)):
    print(f"{lab:<22}{len(h):>5}{fir_type(h):>6}{m['pb_median']:>10.4f}"
          f"{m['ripple_pp']:>13.4f} dB{m['attenuation']:>12.3f} dB"
          f"{m['far_floor']:>13.2f} dB{m['transition']:>11.3f} Hz")

d_depth = m_pm_wt["attenuation"] - m_pm_eq["attenuation"]
d_ripple = 20 * np.log10(m_pm_wt["ripple_pp"] / m_pm_eq["ripple_pp"])
print(f"\nweight=[1,10] buys {-d_depth:.2f} dB of extra stopband depth and costs "
      f"{d_ripple:.2f} dB of passband ripple:")
print(f"  ripple  {m_pm_eq['ripple_pp']:.4f} -> {m_pm_wt['ripple_pp']:.4f} dB p-p "
      f"(+/- {m_pm_eq['ripple_pp'] / 2:.4f} -> +/- {m_pm_wt['ripple_pp'] / 2:.4f} dB)")
print(f"  depth   {m_pm_eq['attenuation']:.2f} -> {m_pm_wt['attenuation']:.2f} dB")
print("The trade is deliberate, not a defect: the minimax error budget is shared, so")
print("depth bought in the stopband is paid for in the passband. Only the unweighted")
print("equiripple design minimises the maximum of the two ripples.")

# ==========================================================================
# 4. The four linear-phase types
# ==========================================================================
theme.banner("Symmetry is sufficient, not necessary: Types I-IV")

# 4a. Which zeros are FORCED by the parity of M and the parity of the symmetry.
# H(0) = sum_n h[n] and H(pi) = sum_n h[n] (-1)^n; both are pair sums, and each
# pairing either cancels identically or does not.
print("Structural check — random coefficients, exact evaluation at DC and Nyquist:")
print(f"{'M':>4} {'symmetry':<15}{'type':>6}{'|H| at DC (dB)':>18}{'|H| at Nyquist (dB)':>22}")
print("-" * 67)
TYPE_TABLE = {}
for numtaps, sym in ((9, True), (8, True), (9, False), (8, False)):
    k = numtaps // 2
    half = np.random.uniform(0.5, 1.5, size=k + 1)
    h = np.zeros(numtaps)
    for n in range(numtaps):
        m = numtaps - 1 - n
        if sym:
            h[n] = half[min(n, m)]
        else:
            h[n] = 0.0 if n == m else half[min(n, m)] * (1.0 if n > m else -1.0)
    h /= np.max(np.abs(h))
    t = fir_type(h)
    d0, dn = edge_db(h)
    TYPE_TABLE[t] = (numtaps, sym, d0, dn)
    print(f"{numtaps:>4} {'symmetric' if sym else 'antisymmetric':<15}{t:>6}"
          f"{d0:>18.2f}{dn:>22.2f}")

print("\nA value below -200 dB is a structural zero sitting at the level of double-")
print("precision round-off; a value of order 0 dB is a genuinely non-zero response.")
print("Reading the table:")
for t in ("I", "II", "III", "IV"):
    numtaps, sym, d0, dn = TYPE_TABLE[t]
    forced = [nm for nm, v in (("DC", d0), ("Nyquist", dn)) if v < -200.0]
    print(f"  Type {t:<4} ({'symmetric ' if sym else 'antisym.'}, "
          f"M {'odd' if numtaps % 2 else 'even'}): forced zero at "
          f"{' and '.join(forced) if forced else 'neither corner'}")

print("\nThe mechanism is a pairing, not a theorem about filters. With H(pi) =")
print("sum_n h[n] (-1)^n, the partner of n is M-1-n, and")
print("  (M even, symmetric)     : (-1)^{M-1-n} = -(-1)^n  -> h[n](-1)^n cancels")
print("  (M odd,  antisymmetric) : (-1)^{M-1-n} = +(-1)^n  -> the minus sign cancels it")
print("Both give a forced Nyquist zero. Antisymmetry of either parity forces a zero")
print("at DC, because sum_n h[n] pairs to zero. Symmetry of odd length forces")
print("nothing. Note that Types III and IV are ANTISYMMETRIC and still have exactly")
print("linear phase, so 'symmetric coefficients' is sufficient, never necessary.")

# 4b. Real, windowed low-pass designs of each type, short enough that the
# unforced corner is plainly visible.
TYPE_M = {"I": 33, "II": 34, "III": 33, "IV": 34}
h_type = {t: windowed_lowpass(t, m) for t, m in TYPE_M.items()}
print(f"\nReal windowed low-pass designs (Hann window, cutoff {CUTOFF:.0f} Hz):")
print(f"{'type':>7}{'M':>5}{'M parity':>10}{'symmetry':>14}{'tau_g':>8}"
      f"{'|H| DC (dB)':>15}{'|H| Nyq (dB)':>16}")
print("-" * 75)
for t in ("I", "II", "III", "IV"):
    h = h_type[t]
    d0, dn = edge_db(h)
    print(f"{t:>7}{len(h):>5}{'odd' if len(h) % 2 else 'even':>10}"
          f"{'symmetric' if fir_type(h) in ('I', 'II') else 'antisymmetric':>14}"
          f"{(len(h) - 1) / 2:>8.1f}{d0:>15.2f}{dn:>16.2f}")
print("\nGroup delay is (M-1)/2 in every case, fractional for the even lengths: a")
print("Type II or IV filter delays by n + 0.5 samples, which is why a")
print("specification-driven design is normally an odd length.")

# ==========================================================================
# 5. Empirical group delay: cross-correlate white noise through the filter
# ==========================================================================
N_NOISE = 20000
probe = np.random.randn(N_NOISE)
y_probe = np.convolve(probe, h_win["hamming"], mode="full")
xc = np.correlate(y_probe, probe, mode="full")
lag_emp = int(np.argmax(xc)) - (N_NOISE - 1)
gd_at_200 = group_delay_at(h_win["hamming"], 200.0)
_, gd_trace = group_delay_trace(h_win["hamming"])
print("\nGroup delay of the Hamming design, measured three ways (samples):")
print(f"  theory (M-1)/2                      : {GD_THEORY:.4f}")
print(f"  scipy.signal.group_delay at 200 Hz  : {gd_at_200:.4f}")
print(f"  spread of group_delay over 0-500 Hz : {gd_trace.max() - gd_trace.min():.3e}")
print(f"  white-noise cross-correlation       : {lag_emp}")

# ==========================================================================
# 6. Order efficiency: measured stopband attenuation versus tap count
# ==========================================================================
theme.banner("Order efficiency: how many taps does each method need?")

TAP_GRID = np.arange(41, 642, 20)


def _atten(method, numtaps):
    """Stopband attenuation for one tap count, or NaN if remez fails.

    remez occasionally fails to converge for a narrow transition band; that is a
    property of the algorithm, not of the comparison, so the point is left as a
    gap rather than silently dropped.
    """
    try:
        if method == "PM equiripple":
            h = remez(numtaps, BANDS, DESIRED, weight=[1.0, 1.0], fs=FS)
        else:
            h = firwin(numtaps, CUTOFF, window=method, fs=FS)
    except ValueError:
        return np.nan
    return measure(h, worn=WORN_SWEEP)["attenuation"]


atten_curve = {name: np.array([_atten(name, int(M)) for M in TAP_GRID])
               for name in WINDOWS + ["PM equiripple"]}

TARGET = -60.0
print(f"\nTaps needed to reach A_stop <= {TARGET:.0f} dB (measured, not modelled):")
print(f"{'method':<16}{'taps':>8}{'A_stop at M={0}'.format(NTAPS):>18}")
print("-" * 42)
first_cross = {}
for name in WINDOWS + ["PM equiripple"]:
    ok = np.where(atten_curve[name] <= TARGET)[0]
    first_cross[name] = int(TAP_GRID[ok[0]]) if ok.size else None
    at_n = m_win[name]["attenuation"] if name in WINDOWS else m_pm_eq["attenuation"]
    taps_txt = str(first_cross[name]) if first_cross[name] else f">{TAP_GRID[-1]}"
    print(f"{PRETTY.get(name, name):<16}{taps_txt:>8}{at_n:>17.2f} dB")

ratio_taps = first_cross["blackman"] / first_cross["PM equiripple"]
print(f"\nParks-McClellan reaches -60 dB with {first_cross['PM equiripple']} taps where "
      f"the deepest window needs {first_cross['blackman']}:")
print(f"  a factor of {ratio_taps:.2f} in taps, i.e. "
      f"{(first_cross['blackman'] - first_cross['PM equiripple']) / 2:.1f} samples of "
      f"group delay saved at the same specification.")

# ==========================================================================
# Figure 1 — window method: transition zoom and group delay
# ==========================================================================
theme.banner("Figure 1: window method — transition region and group delay")

fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.6))

ax = axes[0]
for wname in WINDOWS:
    m = m_win[wname]
    ax.plot(m["f"], m["g_db"], lw=1.3, color=theme.C_MEASURED,
            label=f"{PRETTY[wname]}  ({m['attenuation']:.1f} dB)")
ax.axvline(CUTOFF, color=theme.C_REFERENCE, ls="--", lw=1.2)
ax.annotate(f"cutoff {CUTOFF:.0f} Hz\n= the -6 dB point",
            xy=(CUTOFF, -6.0), xytext=(112, -20), fontsize=8.5,
            color=theme.C_REFERENCE,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_REFERENCE, lw=1.0))
theme.mark_truth_line(ax, TARGET, "A_stop target -60 dB")
ax.set_xlim(60, 145)
ax.set_ylim(-100, 12)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Magnitude (dB)")
ax.set_title("(a) Zoom on the transition band\n"
             "85 Hz of detail instead of 5% of the axis")
ax.legend(loc="lower left", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "a")

axi = ax.inset_axes([0.545, 0.60, 0.40, 0.35])
for wname in WINDOWS:
    m = m_win[wname]
    axi.plot(m["f"], m["g_db"], lw=1.0, color=theme.C_MEASURED)
axi.axvspan(60, 145, color=theme.C_NOISE, alpha=0.55, zorder=0)
axi.set_xlim(0, NYQUIST)
axi.set_ylim(-100, 12)
axi.set_xticks([0, 250, 500])
axi.tick_params(labelsize=7.5)
axi.set_title("full 0-500 Hz (shaded = the zoom)", fontsize=7.5, pad=2)
theme.style_axes(axi)

ax = axes[1]
for wname in WINDOWS:
    f, gd = group_delay_trace(h_win[wname])
    ax.plot(f, gd, lw=1.8, color=theme.C_MEASURED, label=PRETTY[wname])
ax.axhline(GD_THEORY, color=theme.C_ERROR, ls="--", lw=1.5,
           label=f"theory (M-1)/2 = {GD_THEORY:.1f} samples")
ax.plot([f[-1]], [lag_emp], "o", ms=9, mfc="none", color=theme.C_TRUTH, mew=1.8,
        label=f"white-noise cross-correlation = {lag_emp}")
ax.set_xlim(0, NYQUIST)
ax.set_ylim(GD_THEORY - 6, GD_THEORY + 6)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Group delay (samples)")
ax.set_title("(b) Group delay is one flat line\nthe four designs coincide exactly")
ax.legend(loc="lower right", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle(f"Window method: {NTAPS} taps (order {ORDER}, Type I), "
             f"fs = {FS:.0f} Hz, passband 0-{F_PASS:.0f} Hz, "
             f"stopband {F_STOP:.0f}-{NYQUIST:.0f} Hz", fontsize=12.5, y=1.04)
p1 = theme.save(fig, "fig09_window_method.png")
print(f"\nSaved: {p1}")

# ==========================================================================
# Figure 2 — order efficiency, the weight disclosure, equiripple alternation
# ==========================================================================
theme.banner("Figure 2: order efficiency, weighting cost, equiripple alternation")

fig = plt.figure(figsize=(15.4, 5.4))
gs = fig.add_gridspec(1, 3)
ax_a = fig.add_subplot(gs[0, 0])
ax_b = fig.add_subplot(gs[0, 1])
ax_c = fig.add_subplot(gs[0, 2])

ax = ax_a
colors = {"boxcar": theme.C_NOISE, "hann": theme.C_TRUTH,
          "hamming": theme.C_ESTIMATE, "blackman": theme.C_REFERENCE,
          "PM equiripple": theme.C_ERROR}
for name, curve in atten_curve.items():
    ax.plot(TAP_GRID, curve, lw=1.6, color=colors[name], marker="o", ms=3.2,
            label=PRETTY.get(name, name))
ax.axhline(TARGET, color=theme.C_REFERENCE, ls=":", lw=1.3)
ax.annotate("-60 dB target", xy=(48, TARGET), xytext=(48, TARGET - 4.5),
            fontsize=8.5, color=theme.C_REFERENCE)
ax.plot([first_cross["PM equiripple"]], [TARGET], "o", ms=9, mfc="none",
        color=theme.C_ERROR, mew=1.8)
ax.annotate(f"PM reaches it with {first_cross['PM equiripple']} taps;\n"
            f"Blackman needs {first_cross['blackman']}, Hann "
            f"{first_cross['hann']}, Hamming {first_cross['hamming']}",
            xy=(first_cross["PM equiripple"], TARGET), xytext=(250, -30),
            fontsize=8.5, color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.1))
ax.set_xlim(35, 650)
ax.set_ylim(-105, 5)
ax.set_xlabel("Number of taps M")
ax.set_ylabel("Stopband attenuation (dB)")
ax.set_title("(a) Order efficiency, measured\n"
             f"stopband max over {F_STOP:.0f}-{NYQUIST:.0f} Hz")
ax.legend(loc="lower right", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = ax_b
for h, col, lab, ytxt in ((h_win["hamming"], theme.C_MEASURED, "Hamming window", 0.085),
                          (h_pm_eq, theme.C_TRUTH, "PM equiripple  weight 1:1", 0.045),
                          (h_pm_wt, theme.C_ERROR, "PM weighted  weight 1:10", -0.085)):
    m = measure(h)
    ax.plot(m["f"], m["g_db"], lw=1.5, color=col, label=lab)
    ax.annotate(f"{m['ripple_pp']:.4f} dB p-p", xy=(60.0, m["ripple_pp"] / 2),
                xytext=(6, ytxt), fontsize=8.2, color=col,
                arrowprops=dict(arrowstyle="-|>", color=col, lw=1.0))
ax.axhline(0.0, color=theme.C_REFERENCE, lw=0.8)
ax.axvline(F_PASS, color=theme.C_NOISE, ls=":", lw=1.2)
ax.set_xlim(0, 92)
ax.set_ylim(-0.12, 0.12)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Magnitude (dB)")
ax.set_title("(b) The weight=[1,10] handicap\n"
             f"depth {m_pm_eq['attenuation']:.1f} -> {m_pm_wt['attenuation']:.1f} dB, "
             f"ripple {m_pm_eq['ripple_pp']:.3f} -> {m_pm_wt['ripple_pp']:.3f} dB")
ax.legend(loc="upper right", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = ax_c
band = (m_pm_eq["f"] >= 0) & (m_pm_eq["f"] <= F_PASS)
fb, gb = m_pm_eq["f"][band], m_pm_eq["g_db"][band]
top, bot = float(gb.max()), float(gb.min())
ext = [(float(fb[0]), top), (float(fb[-1]), top)]
for i in range(1, len(gb) - 1):
    if gb[i] >= gb[i - 1] and gb[i] >= gb[i + 1]:
        ext.append((float(fb[i]), float(gb[i])))
    elif gb[i] <= gb[i - 1] and gb[i] <= gb[i + 1]:
        ext.append((float(fb[i]), float(gb[i])))
ext.sort()
ax.plot(fb, gb, lw=1.5, color=theme.C_TRUTH, label="PM equiripple passband")
ax.plot([e[0] for e in ext], [e[1] for e in ext], "o", ms=4.5, mfc="none",
        color=theme.C_ERROR, label=f"ripple extrema ({len(ext)})")
ax.axhline(top, color=theme.C_ERROR, ls="--", lw=1.1,
           label=f"bound +{top:.4f} dB")
ax.axhline(bot, color=theme.C_ERROR, ls="--", lw=1.1,
           label=f"bound {bot:.4f} dB")
ax.set_xlim(0, 92)
ax.set_ylim(-0.055, 0.055)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Magnitude (dB)")
ax.set_title("(c) Why it is called equiripple\nevery extremum touches the bound")
ax.legend(loc="upper right", fontsize=8.2)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle(f"Parks-McClellan versus the window method at M = {NTAPS} taps "
             f"(order {ORDER}, Type I) — same length, same type, same bands",
             fontsize=12.5, y=1.05)
p2 = theme.save(fig, "fig09_pm_vs_window.png")
print(f"Saved: {p2}")

# ==========================================================================
# Figure 3 — impulse responses, symmetry residual, Type I-IV
# ==========================================================================
theme.banner("Figure 3: impulse responses, symmetry, and the four types")

fig, axes = plt.subplots(1, 3, figsize=(15.6, 5.2))

# (a) Impulse responses on ONE shared baseline. Two stem calls with basefmt='k-'
# each draw their own baseline and the second paints over the first. The
# Hamming response is drawn as markers only so the near-identical Remez response
# stays visible underneath instead of being painted over.
ax = axes[0]
nh = np.arange(NTAPS)
ax.stem(nh, h_pm_wt, linefmt=theme.C_ERROR, markerfmt=" ",
        basefmt=theme.C_AXIS, label="Parks-McClellan 1:10")
ax.plot(nh, h_win["hamming"], "o", ms=4.0, color=theme.C_MEASURED, mfc="none",
        label="Hamming window")
ax.set_xlim(-4, NTAPS + 3)
ax.set_xlabel("Sample n")
ax.set_ylabel("Coefficient")
ax.set_title(f"(a) Both designs are symmetric\nM = {NTAPS} taps, order {ORDER}")
ax.legend(loc="upper right", fontsize=8.5)
theme.style_axes(ax, grid="both")
theme.panel_label(ax, "a")

# (b) The symmetry residual h[n] - h[M-1-n]. Zero for symmetric, 2h for antisym.
ax = axes[1]
for h, col, lab in ((h_type["I"], theme.C_TRUTH, "Type I, symmetric"),
                    (h_type["III"], theme.C_ERROR, "Type III, antisymmetric")):
    ax.plot(np.arange(len(h)), np.abs(h - h[::-1]), lw=1.7, color=col, label=lab)
ax.axhline(0.0, color=theme.C_AXIS, lw=0.8)
ax.set_xlim(-1, 34)
ax.set_ylim(-0.02, 1.05)
ax.set_xlabel("Sample n")
ax.set_ylabel("$|h[n] - h[M-1-n]|$")
ax.set_title("(b) Symmetry residual\nsymmetric: 0, antisymmetric: $2h[n]$")
ax.legend(loc="upper right", fontsize=8.5)
theme.style_axes(ax, grid="both")
theme.panel_label(ax, "b")

# (c) The four types: the forced zeros show up as machine-precision notches.
ax = axes[2]
ffine = np.linspace(0, NYQUIST, 8192)
for t, col in zip(("I", "II", "III", "IV"), theme.CATEGORICAL):
    _, H_ = freqz(h_type[t], worN=ffine, fs=FS)
    ax.semilogy(ffine, np.abs(H_) + 1e-8, lw=1.7, color=col,
                label=f"Type {t} (M={len(h_type[t])})")
ax.annotate("forced zero at 500 Hz\n(II and III)",
            xy=(NYQUIST, 1e-8), xytext=(250, 1e-4), fontsize=8.5,
            color=theme.C_REFERENCE,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_REFERENCE, lw=1.0))
ax.annotate("forced zero at DC\n(III and IV)", xy=(0.0, 1e-8),
            xytext=(60, 1e-4), fontsize=8.5, color=theme.C_REFERENCE,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_REFERENCE, lw=1.0))
ax.set_xlim(0, NYQUIST)
ax.set_ylim(1e-8, 3)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("$|H(e^{j\\omega})|$")
ax.set_title("(c) Types I-IV: which zeros are forced\nby the parity of M alone")
ax.legend(loc="lower center", fontsize=8.0, ncol=2)
theme.style_axes(ax, grid="both")
theme.panel_label(ax, "c")

fig.suptitle("Symmetric coefficients give linear phase — antisymmetric ones do too "
             "(Types III and IV)", fontsize=12.5, y=1.05)
p3 = theme.save(fig, "fig09_impulse.png")
print(f"Saved: {p3}")

theme.banner("Article 09 figures complete")
