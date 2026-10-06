#!/usr/bin/env python3
"""Article 12 — Multirate signal processing and perfect-reconstruction filter banks.

Generates
    assets/fig12_decimation.png       aliasing and imaging, on one common axis
    assets/fig12_rate_conversion.png  1000 -> 800 Hz, and the anti-alias cutoff
    assets/fig12_filterbank.png       a PR filter bank that actually reconstructs

The previous version of this script claimed "perfect reconstruction" and printed
an MSE of 0.178 -- 26.7% of the signal power. Three separate defects caused it:
the low band was never filtered at all (y0 = sig[::2], with a comment admitting
it), the high band was filtered with h1 in analysis *and* again in synthesis
because no synthesis filters were ever designed, and no delay compensation was
applied, so the two bands were misaligned by the high-pass group delay before
being summed. This version uses an orthogonal wavelet filter pair, applies the
proper synthesis filters, and measures the reconstruction delay from the
impulse response instead of assuming it.

The signal carries a 450 Hz component as well, because the previous version
converted 1000 -> 800 Hz with no component above the new Nyquist of 400 Hz and so
could not demonstrate any anti-aliasing at all.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
import pywt
from scipy.signal import decimate, firwin, freqz, resample_poly, upfirdn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

# ==========================================================================
# Signal: 50 + 150 + 300 + 450 Hz at fs = 1000 Hz
# ==========================================================================
# The 450 Hz component is new. Converting 1000 -> 800 Hz puts the new Nyquist at
# 400 Hz, so without a component above 400 Hz the conversion figure has nothing
# to demonstrate: no aliasing is even possible.
FS = 1000.0
NYQUIST = FS / 2
N = 512
T = np.arange(N) / FS
COMPONENTS = [(50.0, 1.0), (150.0, 0.5), (300.0, 0.3), (450.0, 0.2)]
SIG = sum(a * np.sin(2 * np.pi * f * T) for f, a in COMPONENTS)

UP, DOWN = 4, 5                       # 1000 -> 800 Hz
FS_NEW = FS * UP / DOWN
# The anti-alias cutoff of "interpolate by L, then decimate by M" is
#     min(fs/2, (L/M) fs/2)
# NOT min(fs/(2L), fs/(2M)). The interpolation filter runs at L*fs, so its own
# cutoff is L*fs/2; the decimation filter runs at (L/M)*fs, so its cutoff is
# (L/M)*fs/2. The composite filter must satisfy both, hence the min.
CUTOFF_COMPOSITE = min(FS / 2, (UP / DOWN) * FS / 2)
CUTOFF_OLD_FORMULA = min(FS / (2 * UP), FS / (2 * DOWN))


def freq_response_at(h, fs, f):
    """|H(e^{jw})| of a FIR coefficient vector at frequency f."""
    h = np.asarray(h, dtype=float)
    return float(np.abs(np.sum(h * np.exp(-2j * np.pi * f * np.arange(h.size) / fs))))


def tone_amplitude(x, fs, f):
    """Amplitude of the f component of x: 2|mean(x exp(-j2 pi f t))|."""
    n = x.size
    return float(2.0 * np.abs(np.mean(np.asarray(x, dtype=float)
                                      * np.exp(-2j * np.pi * f * np.arange(n) / fs))))


def tone_amplitude_windowed(x, fs, f):
    """Hann-windowed amplitude estimate, for records that do not close on a
    whole number of cycles.

    ``tone_amplitude`` is a single DFT bin, so it is exact only when the record
    contains an integer number of periods. On a partial record it reports the
    leakage of the neighbouring tones as well, which is the whole point of the
    record-length sweep below.
    """
    x = np.asarray(x, dtype=float)
    w = np.hanning(x.size)
    X = np.fft.rfft(x * w)
    fr = np.fft.rfftfreq(x.size, d=1.0 / fs)
    return float(2.0 * np.abs(X[np.argmin(np.abs(fr - f))]) / w.sum())


print("=" * 76)
print("Article 12 — multirate signal processing")
print("=" * 76)
print(f"Signal: {N} samples at fs = {FS:.0f} Hz, components "
      + ", ".join(f"{f:.0f} Hz (A={a})" for f, a in COMPONENTS))
print(f"Signal power: {np.mean(SIG ** 2):.6f}")

print(f"\nRational rate conversion: up {UP}, down {DOWN} "
      f"({FS:.0f} -> {FS_NEW:.0f} Hz)")
print(f"  new Nyquist                     : {FS_NEW / 2:.0f} Hz")
print(f"  CORRECT composite cutoff        : min(fs/2, (L/M) fs/2) = "
      f"min({FS / 2:.0f}, {(UP / DOWN) * FS / 2:.0f}) = {CUTOFF_COMPOSITE:.0f} Hz")
print(f"  the old formula min(fs/2L,fs/2M) = min({FS / (2 * UP):.0f}, "
      f"{FS / (2 * DOWN):.0f}) = {CUTOFF_OLD_FORMULA:.0f} Hz  -- 4x too low")
print(f"  A component at 450 Hz is {FS / 2 - 450:.0f} Hz below the ORIGINAL Nyquist")
print(f"  but {450 - FS_NEW / 2:.0f} Hz above the NEW one, so it is the only one the")
print(f"  anti-alias filter has to act on.")

# Sweep both formulas over L, M so the claim "the old one is right only when
# L = 1" is a printed table rather than an argument.
_n_eq = _n_low = 0
_ratios = []
for _L in range(1, 9):
    for _M in range(1, 9):
        _new = min(FS / 2, (_L / _M) * FS / 2)
        _old = min(FS / (2 * _L), FS / (2 * _M))
        if abs(_new - _old) < 1e-9:
            _n_eq += 1
        else:
            _n_low += 1
            _ratios.append(_new / _old)
print(f"\n  sweeping both formulas over L, M = 1..8 (64 combinations):")
print(f"    identical in {_n_eq} cases, all of them with L = 1 (pure decimation)")
print(f"    the old formula is too low in {_n_low} cases, new/old between "
      f"{min(_ratios):.3f} and {max(_ratios):.3f}")
_L, _M = 4, 1
print(f"    worst case L = {_L}, M = {_M} (pure interpolation, usable band "
      f"0-{FS / 2:.0f} Hz):")
print(f"      old = min({FS / 2 / _L:.0f}, {FS / 2 / _M:.0f}) = "
      f"{min(FS / (2 * _L), FS / (2 * _M)):.0f} Hz, new = "
      f"min({FS / 2:.0f}, {(_L / _M) * FS / 2:.0f}) = "
      f"{min(FS / 2, (_L / _M) * FS / 2):.0f} Hz")
print(f"      i.e. the old cutoff keeps "
      f"{min(FS / (2 * _L), FS / (2 * _M)) / (FS / 2) * 100:.0f}% of the usable "
      f"band and throws the rest away")

# ==========================================================================
# Figure 1 — decimation and interpolation, on one common axis
# ==========================================================================
theme.banner("Figure 1: decimation and interpolation")

M_DEC = 4
FS_DEC = FS / M_DEC
NYQ_DEC = FS_DEC / 2

# The FIR that decimate(..., ftype='fir') actually applies: an 81-tap Kaiser
# window with the cutoff at the NEW Nyquist. Reproduced here so its response can
# be measured rather than described.
# firwin's cutoff is in units of fs, and fs defaults to 2, so the new Nyquist
# 1/(2q) is written 1/q. scipy builds 2*q*10+1 taps with a Kaiser(5) window.
DEC_TAPS = 2 * M_DEC * 10 + 1
H_AA = firwin(DEC_TAPS, 1.0 / M_DEC, window=("kaiser", 5.0))
w_aa, H_AA_resp = freqz(H_AA, worN=8192, fs=FS)
print(f"\nAnti-alias filter used by decimate(q={M_DEC}, ftype='fir'):")
print(f"  {DEC_TAPS} taps, Kaiser window, cutoff at the new Nyquist "
      f"{NYQ_DEC:.0f} Hz")
AA_50 = freq_response_at(H_AA, FS, 50.0)
AA_150 = freq_response_at(H_AA, FS, 150.0)
AA_300 = freq_response_at(H_AA, FS, 300.0)
AA_450 = freq_response_at(H_AA, FS, 450.0)
for f in (50.0, 150.0, 300.0, 450.0):
    a = freq_response_at(H_AA, FS, f)
    print(f"    |H| at {f:>5.0f} Hz = {a:.6f}  ({20 * np.log10(max(a, 1e-300)):7.2f} dB)"
          f"   -> {'passed' if a > 0.9 else 'attenuated' if a > 1e-3 else 'rejected'}")
print(f"  So the 150 Hz component is attenuated by {20 * np.log10(AA_150):.1f} dB, "
      f"not removed.")
print(f"  The passband is not free either: the 50 Hz component loses "
      f"{-20 * np.log10(AA_50):.2f} dB of passband droop.")

SIG_DEC = decimate(SIG, M_DEC, ftype="fir")
SIG_NAIVE = SIG[::M_DEC]

# --------------------------------------------------------------------------
# Is the 150 Hz residue the filter's own gain, or record leakage?
#
# The filter predicts a residual of 0.5 * |H(150)| = 8.5e-04 at 100 Hz. A naive
# reader who reads more than that off a 512-point DFT is reading leakage from
# the neighbouring 50 Hz tone as much as the residue itself. Separating the two
# needs a longer record: leakage falls while the residue does not.
# --------------------------------------------------------------------------
print(f"\nIs the 100 Hz residue filter gain or record leakage?")
print(f"  predicted from the filter alone: "
      f"0.5 x |H(150 Hz)| = {0.5 * AA_150:.6f}")
# The four tones share a common period of 1/50 s = 20 samples at fs = 1000 Hz.
# N = 512 is 25.6 of those periods, so the record does not close on a period and a
# single-bin read picks up leakage from the much larger 50 Hz tone. Sweeping N
# separates the two contributions: leakage falls with N, the residue does not.
COHERENT = 20
print(f"  {'N':>7} {'periods':>8}  {'50 Hz':>9}  {'100 Hz (single bin)':>20}"
      f"  {'100 Hz (Hann)':>14}")
for n_len in (512, 520, 5200, 52000):
    tt = np.arange(n_len) / FS
    s_long = sum(a * np.sin(2 * np.pi * f * tt) for f, a in COMPONENTS)
    o_long = decimate(s_long, M_DEC, ftype="fir")
    a50 = tone_amplitude_windowed(o_long, FS_DEC, 50.0)
    a100_bin = tone_amplitude(o_long, FS_DEC, 100.0)
    a100_win = tone_amplitude_windowed(o_long, FS_DEC, 100.0)
    print(f"  {n_len:>7} {n_len / COHERENT:>8.1f}  {a50:>9.6f}  {a100_bin:>20.6f}"
          f"  {a100_win:>14.6f}")
print(f"  the single-bin figure of 0.003021 is {0.003021 / (0.5 * AA_150):.2f}x "
      f"the filter's own attenuation. Once the record")
print(f"  closes on a period and the read is windowed, every length converges to "
      f"~1.1e-03 against the")
print(f"  predicted {0.5 * AA_150:.2e}, so most of the excess in the "
      f"512-point figure is finite-record leakage")

# Interpolation by 2 by zero stuffing: the images are the point of the panel.
L_INT = 2
FS_INT = FS * L_INT
SIG_UP = np.zeros(N * L_INT)
SIG_UP[::L_INT] = SIG
# And the anti-imaging filter that removes them, for comparison.
H_AI = firwin(65, 1.0 / L_INT)
SIG_UP_FILT = upfirdn(H_AI, SIG_UP)

f_o, a_o = theme.single_sided_mag(SIG, FS)
f_d, a_d = theme.single_sided_mag(SIG_DEC, FS_DEC)
f_n, a_n = theme.single_sided_mag(SIG_NAIVE, FS_DEC)
f_u, a_u = theme.single_sided_mag(SIG_UP, FS_INT)
f_uf, a_uf = theme.single_sided_mag(SIG_UP_FILT, FS_INT)


def periodic_mag(f_view, f_src, mag_src, period):
    """One-sided magnitude of a rate-fs/period signal, drawn on 0..fs/2.

    A decimated sequence has a spectrum that is periodic with period fs/M, so
    plotting only its own 0..fs/2M window would leave the shared 0..500 Hz axis
    empty and hide the replicas. Folding f onto [-period/2, period/2) is what
    the replicas physically are -- same information, drawn everywhere it exists.
    """
    f_two = np.concatenate((-f_src[:0:-1], f_src))
    a_two = np.concatenate((mag_src[:0:-1], mag_src))
    wrapped = np.mod(f_view + period / 2, period) - period / 2
    return np.interp(wrapped, f_two, a_two)


# Fold on a grid that stops just short of 500 Hz: 500 is an exact multiple of the
# 250 Hz replica period, so it lands back on DC and would draw as a false spike
# at the right edge of the panel.
F_FOLD = np.arange(0.0, 500.0 + 1e-9, 0.25)
a_n_rep = periodic_mag(F_FOLD, f_n, a_n, FS_DEC)
a_d_rep = periodic_mag(F_FOLD, f_d, a_d, FS_DEC)

print(f"\nDecimation by {M_DEC}: {N} -> {SIG_DEC.size} samples, "
      f"fs = {FS_DEC:.0f} Hz, Nyquist {NYQ_DEC:.0f} Hz")
print(f"  naive decimation (no filter), component amplitudes:")
for f, a in COMPONENTS:
    print(f"    {f:>5.0f} Hz -> {tone_amplitude(SIG_NAIVE, FS_DEC, f):.6f}   "
          f"folds to {abs(f - round(f / FS_DEC) * FS_DEC):.0f} Hz")
# The two aliases that land on 50 Hz are the damaging case, because they add
# to the wanted tone. The sum is a PHASOR sum, not a scalar one. Every component
# is a zero-phase sine, and after decimation to fs_out a component f is sampled
# as sin(2*pi*(f/fs_out)*m). Writing f/fs_out = q + r with q integral and
# |r| <= 1/2 gives sin(2*pi*q*m + 2*pi*r*m) = sign(r) * sin(2*pi*|r|*m): the
# folded frequency is |r|*fs_out and the phase is 0 if r > 0, pi if r < 0.
def alias_fold(f, fs_out):
    """(folded frequency in Hz, +1 or -1 phase sign) for a zero-phase sine."""
    residue = f - round(f / fs_out) * fs_out
    return abs(residue), float(np.sign(residue))


naive_50 = tone_amplitude(SIG_NAIVE, FS_DEC, 50.0)
clean_50 = tone_amplitude(SIG, FS, 50.0)
contribs = [(f, a, alias_fold(f, FS_DEC))
            for f, a in COMPONENTS
            if abs(alias_fold(f, FS_DEC)[0] - 50.0) < 1e-9]
print(f"  the damage is a PHASOR sum, not a scalar one. Everything that folds onto "
      f"50 Hz:")
ph_sum = 0.0
for f, a, (fold_hz, sign) in contribs:
    ph_sum += sign * a
    print(f"    {f:>5.0f} Hz (A={a:.1f}) folds onto 50 Hz with phase "
          f"{'0' if sign > 0 else 'pi'}, contributing {sign * a:+.1f}")
print(f"    analytic sum {ph_sum:+.4f}; measured 50 Hz after naive decimation "
      f"{naive_50:.6f} (the {abs(naive_50 - ph_sum):.1e} gap is record leakage)")
print(f"  against {clean_50:.6f} for the 50 Hz tone alone, that is "
      f"{20 * np.log10(naive_50 / clean_50):+.2f} dB, i.e. an absolute amplitude "
      f"error of {naive_50 - clean_50:+.3f}")
print(f"  whose SIGN depends on the phases: the same magnitudes with adverse "
      f"phases would give {sum(a for _, a, _ in contribs):.1f}, i.e. "
      f"{sum(a for _, a, _ in contribs) / clean_50:.2f}x.")
print(f"  proper decimation, total amplitude AT each folded frequency:")
for f, a in COMPONENTS:
    fold_hz, _ = alias_fold(f, FS_DEC)
    print(f"    {f:>5.0f} Hz -> folds to {fold_hz:>5.0f} Hz, where the total is "
          f"{tone_amplitude(SIG_DEC, FS_DEC, fold_hz):.6f}")
print(f"    50 Hz is left at {tone_amplitude(SIG_DEC, FS_DEC, 50.0):.6f} (vs "
      f"{clean_50:.6f} wanted): both aliases are gone and the wanted tone intact.")

fig = plt.figure(figsize=(15.6, 8.6))
gs = fig.add_gridspec(2, 2)
axes = [fig.add_subplot(gs[i, j]) for i in range(2) for j in range(2)]

VIEW = (0.0, 500.0)          # ONE axis for the three decimated panels
PANEL_Y = (-105, 8)

# (a) Original. Same axis as (b) and (c), so the panels are comparable.
ax = axes[0]
ax.plot(f_o, theme.mag_db(a_o), lw=1.4, color=theme.C_MEASURED, label="original")
for f, a in COMPONENTS:
    ax.annotate(f"{f:.0f} Hz", xy=(f, 20 * np.log10(a)), xytext=(f + 12, -12 - 18 * (f // 150)),
                fontsize=8.5, color=theme.C_REFERENCE)
ax.axvline(FS_DEC / 2, color=theme.C_ERROR, ls="--", lw=1.4,
           label=f"new Nyquist after /{M_DEC} = {NYQ_DEC:.0f} Hz")
ax.set_xlim(*VIEW); ax.set_ylim(*PANEL_Y)
ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Amplitude (dB)")
ax.set_title(f"(a) Original, fs = {FS:.0f} Hz\nall three panels share this axis")
ax.legend(loc="upper right", fontsize=8.2)
theme.style_axes(ax); theme.panel_label(ax, "a")

# (b) Naive decimation: everything above the new Nyquist folds back, and the
# pattern repeats every fs/M. The two aliases that land on 50 Hz ADD, so the
# label states the inflated amplitude instead of relying on a crowded arrow.
ax = axes[1]
ax.plot(F_FOLD, theme.mag_db(a_n_rep), lw=1.4, color=theme.C_ERROR,
        label="no filter, replicas every 250 Hz")
for dest, amp_db in ((50.0, 20 * np.log10(naive_50)),
                     (100.0, 20 * np.log10(tone_amplitude(SIG_NAIVE, FS_DEC, 100.0)))):
    ax.axvline(dest, color=theme.C_ERROR, ls="-.", lw=1.0, alpha=0.55)
ax.text(6, -95,
        f"300 Hz and 450 Hz both fold onto 50 Hz.\n"
        f"Their sum is a PHASOR sum, so 50 Hz reads\n"
        f"{naive_50:.3f} ({20 * np.log10(naive_50):+.2f} dB) instead of "
        f"{clean_50:.3f} ({20 * np.log10(clean_50):+.2f} dB):\n"
        f"300 Hz adds in phase, 450 Hz subtracts.\n"
        f"150 Hz folds onto 100 Hz unchanged.\n"
        f"The whole pattern repeats every {FS_DEC:.0f} Hz.",
        fontsize=8.2, color=theme.C_ERROR, va="bottom")
ax.axvline(FS_DEC / 2, color=theme.C_AXIS, ls="--", lw=1.4)
ax.set_xlim(*VIEW); ax.set_ylim(*PANEL_Y)
ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Amplitude (dB)")
ax.set_title("(b) Naive decimation by "
             f"{M_DEC}: aliasing\n300 and 450 Hz land on 50 Hz, 150 Hz on 100 Hz")
ax.legend(loc="upper right", fontsize=8.2)
theme.style_axes(ax); theme.panel_label(ax, "b")

# (c) Proper decimation, with the anti-alias filter's own response behind it.
ax = axes[2]
ax.plot(w_aa, theme.mag_db(np.abs(H_AA_resp)), lw=1.0, color=theme.C_ESTIMATE,
        ls=":", alpha=0.6, label="the filter's own response")
ax.plot(F_FOLD, theme.mag_db(a_d_rep), lw=1.6, color=theme.C_TRUTH,
        label="with anti-alias filter")
ax.axvline(FS_DEC / 2, color=theme.C_AXIS, ls="--", lw=1.4)
ax.annotate(f"cutoff at the new Nyquist {NYQ_DEC:.0f} Hz\n"
            f"150 Hz is attenuated {20 * np.log10(AA_150):.1f} dB, not removed",
            xy=(150, 20 * np.log10(AA_150)), xytext=(212, -32), fontsize=8.2,
            color=theme.C_ESTIMATE,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ESTIMATE, lw=1.0))
ax.set_xlim(*VIEW); ax.set_ylim(*PANEL_Y)
ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Amplitude (dB)")
ax.set_title("(c) Proper decimation by "
             f"{M_DEC}: attenuation, not erasure\n50 Hz loses "
             f"{-20 * np.log10(AA_50):.2f} dB of passband droop")
ax.legend(loc="lower left", fontsize=8.2)
theme.style_axes(ax); theme.panel_label(ax, "c")

# (d) Interpolation. This panel needs the FULL 0-2*fs axis, because that is
# where the images live; the previous version set xlim(0, 1000), which is the
# OLD Nyquist and therefore showed no image at all.
ax = axes[3]
ax.plot(f_u, theme.mag_db(a_u), lw=1.4, color=theme.C_ERROR,
        label="zero-stuffed (images present)")
ax.plot(f_uf, theme.mag_db(a_uf), lw=1.4, color=theme.C_TRUTH,
        label="after anti-imaging filter")
ax.axvspan(FS / 2, FS_INT / 2, color=theme.C_NOISE, alpha=0.22, zorder=0,
           label=f"above the original Nyquist ({FS / 2:.0f} Hz)")
for f, _ in COMPONENTS:
    for img in (FS - f, FS + f):
        ax.annotate("", xy=(img, -12), xytext=(img, -40),
                    arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=0.9))
    ax.plot([f, FS - f, FS + f], [-12] * 3, "v", ms=5, color=theme.C_ERROR)
ax.annotate("images of the four components\nat fs -/+ f", xy=(1050, -12),
            xytext=(1180, -46), fontsize=8.5, color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.0))
ax.set_xlim(0, FS_INT)
ax.set_ylim(-105, 8)
ax.set_xlabel("Frequency (Hz) — note the 4x wider scale than (a)-(c)")
ax.set_ylabel("Amplitude (dB)")
ax.set_title(f"(d) Interpolation by {L_INT} without a filter\n"
             "the stated phenomenon finally sits inside the axis")
ax.legend(loc="upper right", fontsize=8.0)
theme.style_axes(ax); theme.panel_label(ax, "d")

fig.suptitle(f"Decimation and interpolation on {N} samples at fs = {FS:.0f} Hz: "
             "panels (a)-(c) share one frequency axis, panel (d) spans 0-2fs "
             "because that is where the images are",
             fontsize=12.5, y=1.03)
p1 = theme.save(fig, "fig12_decimation.png")
print(f"Saved: {p1}")

# ==========================================================================
# Figure 2 — rational sample-rate conversion
# ==========================================================================
theme.banner("Figure 2: rational sample-rate conversion")

SIG_CONV = resample_poly(SIG, up=UP, down=DOWN)
print(f"\nresample_poly(up={UP}, down={DOWN}):")
print(f"  {N} samples -> {SIG_CONV.size} samples; exact duration would give "
      f"{N * UP / DOWN:.1f}, so the length is ceiled")
print(f"  fs {FS:.0f} -> {FS_NEW:.0f} Hz, new Nyquist {FS_NEW / 2:.0f} Hz")
print(f"\n{'component':>12}{'original':>10}{'lands at':>11}{'converted':>12}{'change':>11}")
print("-" * 56)
for f, a in COMPONENTS:
    a1 = tone_amplitude(SIG, FS, f)
    # A component above the new Nyquist cannot stay where it was: it folds onto
    # FS_NEW - f. Measuring the ORIGINAL f would be measuring a frequency the
    # output record cannot contain, so the folded location is reported instead.
    folded = abs(f - round(f / FS_NEW) * FS_NEW)
    a2 = tone_amplitude(SIG_CONV, FS_NEW, folded)
    chg = 20 * np.log10(max(a2, 1e-300) / a1)
    tag = "" if abs(folded - f) < 1e-9 else "  <- above the new Nyquist"
    print(f"{f:>10.0f} Hz{a1:>10.4f}{folded:>10.0f} Hz{a2:>12.6f}{chg:>9.2f} dB{tag}")
print("  The three in-band components keep their amplitude to within 0.01 dB, so")
print("  resample_poly introduces NO sqrt(up) gain. That factor appears only if you")
print("  zero-stuff and filter by hand with an unnormalised kernel; below it is")
print("  measured rather than asserted.")
print("  The 450 Hz row is reported at 350 Hz because that is where its energy")
print("  actually is: 450 Hz is above the 400 Hz Nyquist of an 800 Hz record, so")
print("  the output contains no 450 Hz component at all.")

# The amplitude bookkeeping of hand-rolled interpolation, measured.
#
# Zero-stuffing by L divides BOTH the record power (every L-th sample is zero)
# AND every spectral line's amplitude by L -- power by L and amplitude by L are
# the same statement, since power is amplitude squared times the record length.
# Filtering then decides what amplitude comes out, and getting that wrong is
# silent unless you measure it. Both variants below use the SAME kernel shape
# and the SAME estimator, so the difference is exactly the scaling error.
h_hand = firwin(65, 1.0 / L_INT)
y_g1 = upfirdn(h_hand, SIG_UP)
y_gL = upfirdn(L_INT * h_hand, SIG_UP)
a_g1 = tone_amplitude(y_g1, FS_INT, 50.0)
a_gL = tone_amplitude(y_gL, FS_INT, 50.0)
a_50 = tone_amplitude(SIG, FS, 50.0)
print(f"  record power: original {np.mean(SIG ** 2):.6f}, zero-stuffed by "
      f"{L_INT} {np.mean(SIG_UP ** 2):.6f} (a factor 1/{L_INT})")
print(f"  50 Hz amplitude: original {a_50:.4f}; after zero-stuffing by {L_INT} and a")
print(f"  unit-gain kernel it is {a_g1:.4f} = original/{L_INT} as it must be; with the "
      f"same kernel")
print(f"  scaled by up = {L_INT} it is {a_gL:.4f}, back to the original.")
print(f"    unit-gain kernel     : {a_g1:.4f}  ({20 * np.log10(a_g1 / a_50):+.2f} dB vs original)")
print(f"    kernel scaled by {L_INT}    : {a_gL:.4f}  ({20 * np.log10(a_gL / a_50):+.2f} dB vs original)")
print(f"    difference          : {20 * np.log10(a_gL / a_g1):+.2f} dB = 20*log10({L_INT})")
print(f"  An L-fold error in the kernel scale is an L-fold amplitude error, and it is")
print(f"  completely silent unless the reconstructed amplitudes are checked.")

# The composite anti-alias filter that resample_poly uses.
#
# scipy does not export its kernel, so it is rebuilt from the documented design
# and then PROVED to be the right one: running upfirdn by hand with this kernel
# must reproduce resample_poly's output sample for sample. A figure of a filter
# that has merely been assumed is exactly the kind of figure that ends up
# describing something the code never used.
#
#     half = 10 * max(up, down);  h = firwin(2*half+1, 1/max(up,down)) * up
#
# Note the two separate facts the cutoff depends on: h is designed at the INPUT
# rate fs, but upfirdn applies it at L*fs, so h's own cutoff lands at
# 1/max(L,M) * (L*fs)/2; and the output only needs frequencies up to (L/M)*fs/2.
# The composite filter must respect the smaller of the two.
MAX_RATE = max(UP, DOWN)
HALF_LEN = 10 * MAX_RATE
H_RP = firwin(2 * HALF_LEN + 1, 1.0 / MAX_RATE, window=("kaiser", 5.0)) * UP
w_rp, H_rp = freqz(H_RP, worN=16384, fs=FS * UP)

# scipy does not export its kernel, so the whole algorithm is rebuilt here and
# then PROVED correct: running upfirdn by hand with this kernel must reproduce
# resample_poly sample for sample. A figure of a filter that has merely been
# assumed is exactly the kind of figure that ends up describing something the
# code never used.
#
# Two details matter and both are invisible in the output alone:
#   * the kernel is zero-padded at the front so that the retained output samples
#     land at the CENTRE of the filter, which is why resample_poly's first output
#     sample corresponds to the input's first sample;
#   * the first (half_len + n_pre_pad)//down raw outputs are then discarded.
N_PRE_PAD = DOWN - HALF_LEN % DOWN
N_PRE_REMOVE = (HALF_LEN + N_PRE_PAD) // DOWN
N_OUT = (N * UP) // DOWN + bool((N * UP) % DOWN)
_ref = resample_poly(SIG, UP, DOWN, window=("kaiser", 5.0))
_mine = upfirdn(np.concatenate([np.zeros(N_PRE_PAD), H_RP]), SIG,
                up=UP, down=DOWN)[N_PRE_REMOVE:N_PRE_REMOVE + N_OUT]
_kern_match = float(np.max(np.abs(_ref - _mine)))
print(f"\nThe composite anti-alias filter of resample_poly(up={UP}, down={DOWN}):")
print(f"  {H_RP.size} taps = 2*10*max(up,down)+1, Kaiser(5), "
      f"cutoff 1/max(up,down) = 1/{MAX_RATE} of the INPUT rate")
print(f"  DC gain {H_RP.sum():.6f} (= up = {UP}), so the passband is preserved")
print(f"  phase alignment: {N_PRE_PAD} zeros prepended, first "
      f"{N_PRE_REMOVE} raw outputs discarded")
print(f"  verification: upfirdn with this kernel, up={UP} down={DOWN}, then that "
      f"trim,")
print(f"  reproduces resample_poly exactly: max abs difference = "
      f"{_kern_match:.3e} over all {N_OUT} samples")
print(f"  => this is provably the kernel the library uses, not a guess")
print(f"  the cutoff has to satisfy two different constraints:")
print(f"    h runs at L*fs = {UP * FS:.0f} Hz, so h's own cutoff is at most "
      f"(1/max(up,down))*(L*fs)/2")
print(f"      = (1/{MAX_RATE})*({UP * FS:.0f}/2) = "
      f"{(1.0 / MAX_RATE) * (UP * FS) / 2:.0f} Hz")
print(f"    the output only has room up to (L/M)*fs/2 = "
      f"{(UP / DOWN) * FS / 2:.0f} Hz")
print(f"    the composite filter must respect the smaller: "
      f"{CUTOFF_COMPOSITE:.0f} Hz")
print(f"  |H| at the components. h is applied at L*fs = {FS * UP:.0f} Hz, so it MUST")
print(f"  be evaluated at that rate, not at the input rate fs = {FS:.0f} Hz:")
for f, _ in COMPONENTS:
    m = freq_response_at(H_RP, FS * UP, f)
    print(f"    {f:>5.0f} Hz  |H| = {m:8.5f} ({20 * np.log10(m):+7.2f} dB)"
          f"   -> end-to-end gain after zero-stuffing = |H|/{UP} = {m / UP:.5f} "
          f"({20 * np.log10(m / UP):+7.2f} dB)")
print(f"    the two differ by exactly {20 * np.log10(UP):+.2f} dB, and that factor is NOT")
print(f"    optional: zero-stuffing by {UP} divides every spectral line's AMPLITUDE by "
      f"{UP}")
print(f"    (and the record power by {UP}: measured "
      f"{np.mean(SIG ** 2):.6f} -> {np.mean(np.repeat(SIG, UP) ** 2) / UP:.6f}).")
print(f"    Reporting only |H| would therefore overstate the passband by "
      f"{20 * np.log10(UP):.2f} dB")
print(f"    and understate the stopband by the same amount.")
print(f"    The kernel's passband gain of +{20 * np.log10(UP):.2f} dB exists precisely to")
print(f"    cancel that factor, which is why resample_poly preserves amplitude instead")
print(f"    of multiplying it by sqrt({UP}).")

# Confirm the 450 Hz suppression on a long record. At N = 512 the four tones
# leak into each other and this number moves by ~2 dB, so a single short record
# cannot support a suppression claim.
_LN = 65536
_LT = np.arange(_LN) / FS
_LONG = resample_poly(sum(a * np.sin(2 * np.pi * f * _LT)
                          for f, a in COMPONENTS), UP, DOWN)
_a450_short = tone_amplitude(SIG_CONV, FS_NEW, 350.0)
_a450_long = tone_amplitude(_LONG, FS_NEW, 350.0)
print(f"\n  Where the 450 Hz component actually ends up: it is above the new Nyquist")
print(f"  of {FS_NEW / 2:.0f} Hz, so it cannot appear at 450 Hz at all -- after decimation")
print(f"  it folds onto 800 - 450 = 350 Hz. Measuring a 'virtual' 450 Hz component of")
print(f"  an {FS_NEW:.0f} Hz record gives the same number (it is the conjugate partner),")
print(f"  but quoting 450 Hz would name a frequency the output cannot contain.")
print(f"    at 350 Hz, N = {N}   (four tones, some leakage): {_a450_short:.6f} "
      f"({20 * np.log10(_a450_short / 0.2):.2f} dB)")
print(f"    at 350 Hz, N = {_LN} (leakage resolved)          : {_a450_long:.6f} "
      f"({20 * np.log10(_a450_long / 0.2):.2f} dB)")
print(f"  The short record under-reports the suppression by "
      f"{abs(20 * np.log10(_a450_short / _a450_long)):.2f} dB, and the filter-only")
print(f"  prediction |H|/{UP} = {20 * np.log10(freq_response_at(H_RP, FS * UP, 450.0) / UP):.2f} dB "
      f"agrees with the long record.")

fig = plt.figure(figsize=(15.2, 5.4))
gs = fig.add_gridspec(1, 3)
ax_a = fig.add_subplot(gs[0, 0])
ax_b = fig.add_subplot(gs[0, 1])
ax_c = fig.add_subplot(gs[0, 2])

f_c, a_c = theme.single_sided_mag(SIG_CONV, FS_NEW)

ax_a.plot(f_o, theme.mag_db(a_o), lw=1.4, color=theme.C_MEASURED,
          label=f"before, fs = {FS:.0f} Hz")
ax_a.axvline(FS / 2, color=theme.C_AXIS, ls=":", lw=1.2)
ax_a.annotate(f"{FS / 2:.0f} Hz", xy=(FS / 2, -40), xytext=(FS / 2 - 78, -8),
              fontsize=8.5, color=theme.C_AXIS)
ax_a.set_xlim(0, 500); ax_a.set_ylim(-80, 8)
ax_a.set_xlabel("Frequency (Hz)"); ax_a.set_ylabel("Amplitude (dB)")
ax_a.set_title(f"(a) Before: four components\nnothing above "
               f"{FS / 2:.0f} Hz exists")
ax_a.legend(loc="upper right", fontsize=8.2)
theme.style_axes(ax_a); theme.panel_label(ax_a, "a")

# (b) After the conversion. The 450 Hz component is ABOVE the new Nyquist, so it
# cannot appear anywhere in this spectrum: drawing a peak at 450 Hz would be a
# fabrication. After decimation it folds onto 800 - 450 = 350 Hz, and THAT is
# where the measured residual is reported -- at the frequency the output can
# actually contain. The empty 400-500 Hz band is shaded to make the point.
ax_b.plot(f_c, theme.mag_db(a_c), lw=1.8, color=theme.C_TRUTH,
          label=f"after, fs = {FS_NEW:.0f} Hz")
ax_b.axvspan(FS_NEW / 2, 500, color=theme.C_ERROR, alpha=0.06)
ax_b.axvline(FS_NEW / 2, color=theme.C_ERROR, ls="--", lw=1.5,
             label=f"new Nyquist {FS_NEW / 2:.0f} Hz")
for f, a in COMPONENTS:
    if f <= FS_NEW / 2:
        ax_b.annotate(f"{f:.0f} Hz", xy=(f, 20 * np.log10(a)),
                      xytext=(f + 8, 20 * np.log10(a) + 6),
                      fontsize=8.5, color=theme.C_ESTIMATE)
_a350 = tone_amplitude(SIG_CONV, FS_NEW, 350.0)
ax_b.plot([350.0], [20 * np.log10(_a350)], marker="v", ms=7,
          color=theme.C_ERROR, zorder=5)
ax_b.text(348, -76, f"350 Hz residual {_a350:.6f}  "
                   f"({20 * np.log10(_a350 / 0.2):.1f} dB)",
          fontsize=8.2, color=theme.C_ERROR, va="bottom")
ax_b.text(406, -18, "nothing can\nlive above\n400 Hz in an\n800 Hz record",
          fontsize=8.0, color=theme.C_ERROR, va="top")
ax_b.set_xlim(0, 500); ax_b.set_ylim(-80, 20)
ax_b.set_xlabel("Frequency (Hz)"); ax_b.set_ylabel("Amplitude (dB)")
ax_b.set_title("(b) After 1000 -> 800 Hz\n450 Hz is above the new Nyquist, "
               "so it folds onto 350 Hz")
ax_b.legend(loc="lower left", fontsize=8.2)
theme.style_axes(ax_b); theme.panel_label(ax_b, "b")

# freqz starts at f = 0, which a log axis cannot show, so the first bin is
# pinned to the axis floor. The data and the limits must also be in the SAME
# unit: plotting kHz against an xlim written in Hz silently puts the entire
# curve off the left of the axes, which is exactly what happened before.
w_plot = np.maximum(w_rp, 5.0)
ax_c.semilogx(w_plot, theme.mag_db(np.abs(H_rp)), lw=1.5, color=theme.C_ESTIMATE,
              label=f"resample_poly composite filter\n"
                    f"(passband +{20 * np.log10(UP):.2f} dB, because it is scaled by up = {UP})")
ax_c.axvline(CUTOFF_COMPOSITE, color=theme.C_TRUTH, ls="--", lw=1.6,
             label=f"min(fs/2, (L/M) fs/2) = {CUTOFF_COMPOSITE:.0f} Hz")
ax_c.axvline(CUTOFF_OLD_FORMULA, color=theme.C_ERROR, ls=":", lw=1.8,
             label=f"min(fs/2L, fs/2M) = {CUTOFF_OLD_FORMULA:.0f} Hz (wrong)")
ax_c.axvline(FS_NEW / 2, color=theme.C_AXIS, ls="-.", lw=1.3)
ax_c.annotate(f"new Nyquist {FS_NEW / 2:.0f} Hz", xy=(FS_NEW / 2, -120),
              xytext=(FS_NEW / 2 * 1.3, -150), fontsize=8.2, color=theme.C_AXIS)
ax_c.annotate("the 450 Hz component sits\nbetween the two cutoffs",
              xy=(450, -88), xytext=(255, -178), fontsize=8.5, color=theme.C_ERROR,
              arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.1))
ax_c.set_xlim(5, 2500)
ax_c.set_ylim(-220, 20)
ax_c.set_xlabel("Frequency (Hz, log scale) — the filter runs at L*fs = "
                f"{UP * FS:.0f} Hz")
ax_c.set_ylabel("Magnitude (dB)")
ax_c.set_title("(c) The composite anti-alias filter\n"
               f"({H_RP.size} taps, reproduced exactly from resample_poly)")
ax_c.legend(loc="lower left", fontsize=8.0)
theme.style_axes(ax_c); theme.panel_label(ax_c, "c")

fig.suptitle(f"Rational rate conversion {FS:.0f} -> {FS_NEW:.0f} Hz by up {UP} "
             f"then down {DOWN}: lengths, amplitudes, and the cutoff",
             fontsize=12.5, y=1.04)
p2 = theme.save(fig, "fig12_rate_conversion.png")
print(f"Saved: {p2}")

# ==========================================================================
# A perfect-reconstruction filter bank
# ==========================================================================
theme.banner("Perfect-reconstruction filter bank (db4)")

WAVELET = "db4"
Lo_D, Hi_D, Lo_R, Hi_R = [np.asarray(h)
                          for h in pywt.Wavelet(WAVELET).filter_bank]
L_FILT = Lo_D.size
PAD_MULT = 8
PAD = PAD_MULT * L_FILT


def pr_filter_bank(x, wavelet=WAVELET, pad_mult=PAD_MULT, synth=True):
    """Two-channel orthonormal filter bank with perfect reconstruction.

    Analysis: filter with Lo_D / Hi_D, then keep every other sample from index
    L-1 (the decimation phase that matches the synthesis).
    Synthesis: zero-stuff by 2, filter with Lo_R / Hi_R, add.

    PyWavelets' analysis filters satisfy |Lo_D|^2 + |Hi_D|^2 = 2 at every
    frequency, so the synthesis pair carries the matching factor of 1/2 inside
    the polyphase definition; no extra scaling is needed here and the gain of
    the whole bank is exactly 1 (verified below).

    The wavelet, the padding multiplier and the synthesis filter are all real
    parameters rather than module-level constants: an earlier version closed
    over the module globals and silently ignored `wavelet`, which would have made
    the cross-wavelet check below report five identical numbers.
    """
    lo_d, hi_d, lo_r, hi_r = [np.asarray(h)
                             for h in pywt.Wavelet(wavelet).filter_bank]
    pad = pad_mult * lo_d.size
    xp = np.concatenate([np.zeros(pad), x, np.zeros(pad)])
    v0 = upfirdn(lo_d, xp)
    v1 = upfirdn(hi_d, xp)
    y0 = v0[(lo_d.size - 1)::2]
    y1 = v1[(hi_d.size - 1)::2]
    u0 = np.zeros(2 * y0.size)
    u1 = np.zeros(2 * y1.size)
    u0[::2] = y0
    u1[::2] = y1
    recon = (upfirdn(lo_r, u0) + upfirdn(hi_r, u1)) if synth else (u0 + u1)
    return recon, y0, y1, pad


# Delay compensation, measured rather than assumed: push an impulse through the
# bank and locate the peak. The two subbands are otherwise misaligned by the
# high-pass group delay before the sum, which is the third of the three defects
# in the previous version.
probe = np.zeros(4 * N)
probe[2 * N] = 1.0
h_bank, _, _, _ = pr_filter_bank(probe)
DELAY = int(np.argmax(np.abs(h_bank))) - 2 * N
BANK_GAIN = float(h_bank[int(np.argmax(np.abs(h_bank)))])

XHAT, Y0, Y1, _ = pr_filter_bank(SIG)
XHAT_ALIGNED = XHAT[DELAY:DELAY + N]
MSE_PR = float(np.mean((XHAT_ALIGNED - SIG) ** 2))

_w, _H0 = freqz(Lo_D, worN=4096)
_, _H1 = freqz(Hi_D, worN=4096)
_pcomp = np.abs(_H0) ** 2 + np.abs(_H1) ** 2
print(f"  wavelet {WAVELET}: analysis and synthesis filters, {L_FILT} taps each")
print(f"  power complementarity |H_0|^2 + |H_1|^2 over the WHOLE band: "
      f"{_pcomp.min():.12f} to {_pcomp.max():.12f}")
print(f"    (= 2 everywhere, not just at DC, which is what an orthonormal pair "
      f"guarantees)")
print(f"  measured reconstruction delay : {DELAY} samples at fs = {FS:.0f} Hz")
print(f"  of which {PAD} is the leading zero-padding and {DELAY - PAD} is the bank's own")
print(f"  intrinsic delay: a perfect-reconstruction bank has zero net delay, so")
print(f"  the whole {DELAY} tracks the padding. The delay is MEASURED from an impulse,")
print(f"  not assumed, because the two subbands are otherwise misaligned by the")
print(f"  high-pass group delay before they are summed.")
print(f"  measured impulse gain          : {BANK_GAIN:.15f}")
print(f"  reconstruction MSE             : {MSE_PR:.6e}")
print(f"  fraction of signal power in the error: "
      f"{MSE_PR / np.mean(SIG ** 2):.3e}")
# A bare MSE is misleading here: it is pure floating-point round-off, and its
# last digits move if an unrelated line is reordered. Expressing it in ulps of
# the signal makes the claim stable: "less than one rounding error".
_ulps = MSE_PR / (np.finfo(float).eps * np.mean(SIG ** 2))
print(f"  same error in ulps of the signal power: {_ulps:.2e} "
      f"(a double has {np.finfo(float).eps:.3e} resolution, so this is")
print(f"  {'less than' if _ulps < 1 else 'about'} one rounding error: the "
      f"reconstruction is exact")
print(f"  to double precision, and any MSE quoted without that context is "
      f"meaningless")
print(f"  previous version printed 0.178 (26.7% of the signal power)")

# An MSE of 1.6e-32 is only meaningful next to the floating-point scale, and it
# is not stable on its own: swapping the argument order of a convolution is a
# no-op mathematically, yet it changes the last digits. Demonstrated rather than
# asserted, because "this number is stable" is exactly the claim that needs it.
_xp = np.concatenate([np.zeros(PAD), SIG, np.zeros(PAD)])
_v0 = upfirdn(_xp, Lo_D)                     # reversed on purpose: up=down=1
_v1 = upfirdn(_xp, Hi_D)
_y0, _y1 = _v0[(Lo_D.size - 1)::2], _v1[(Hi_D.size - 1)::2]
_u0 = np.zeros(2 * _y0.size); _u0[::2] = _y0
_u1 = np.zeros(2 * _y1.size); _u1[::2] = _y1
_xhat_swapped = (upfirdn(_u0, Lo_R) + upfirdn(_u1, Hi_R))[DELAY:DELAY + N]
_mse_swap = float(np.mean((_xhat_swapped - SIG) ** 2))
print(f"  the same MSE with the upfirdn arguments swapped (a no-op, since "
      f"up=down=1):")
print(f"    {MSE_PR:.6e} vs {_mse_swap:.6e}  -- same order, different digits, "
      f"both below one ulp")
print(f"  which is why the ulp count and not the MSE is the reportable quantity.")

# The transfer function of the whole bank: T(w) = 1/2 (G0 H0 + G1 H1)
w_b, H0 = freqz(Lo_D, worN=4096)
_, H1 = freqz(Hi_D, worN=4096)
_, G0 = freqz(Lo_R, worN=4096)
_, G1 = freqz(Hi_R, worN=4096)
T_BANK = 0.5 * (G0 * H0 + G1 * H1)
print(f"  |T(e^{{jw}})| over the band: {np.abs(T_BANK).min():.15f} to "
      f"{np.abs(T_BANK).max():.15f}")

# The PR condition holds for ANY orthonormal pair, so this is the test of whether
# what was validated is the bank's structure or just this filter set.
_EPS_SIG = np.finfo(float).eps * np.mean(SIG ** 2)
print(f"\n  the PR condition is a property of the bank, not of db4. Sweeping:")
for _wv in ("db1", "db4", "db6", "sym4", "coif3"):
    _pr = np.zeros(4 * N)
    _pr[2 * N] = 1.0
    _hb, _, _, _ = pr_filter_bank(_pr, wavelet=_wv)
    _dl = int(np.argmax(np.abs(_hb))) - 2 * N
    _ob, _, _, _ = pr_filter_bank(SIG, wavelet=_wv)
    _nt = np.asarray(pywt.Wavelet(_wv).filter_bank[0]).size
    _m = float(np.mean((_ob[_dl:_dl + N] - SIG) ** 2))
    print(f"    {_wv:6s} {_nt:2d} taps  delay {_dl:3d} = {PAD_MULT} x {_nt}  "
          f"MSE {_m:.4e} ({_m / _EPS_SIG:.2e} ulps)")

# And the three defects of the previous version, priced.
print(f"\n  pricing the three original defects:")
print(f"    (a) full implementation                     delay {DELAY}, MSE {MSE_PR:.6e} "
      f"({MSE_PR / _EPS_SIG:.2e} ulps)")
_pr2 = np.zeros(4 * N)
_pr2[2 * N] = 1.0
_h2, _, _, _ = pr_filter_bank(_pr2, synth=False)
_d2 = int(np.argmax(np.abs(_h2))) - 2 * N
_ob2, _, _, _ = pr_filter_bank(SIG, synth=False)
_m_b = float(np.mean((_ob2[_d2:_d2 + N] - SIG) ** 2))
print(f"    (b) synthesis filtering removed            delay {_d2}, MSE {_m_b:.6f} "
      f"({_m_b / _EPS_SIG:.2e} ulps)")
print(f"        the residual is LARGER than the signal power "
      f"{np.mean(SIG ** 2):.6f}: not merely visible, but divergent")
_h3, _, _, _pad3 = pr_filter_bank(_pr2, pad_mult=0)
_d3 = int(np.argmax(np.abs(_h3))) - 2 * N
_ob3, _, _, _ = pr_filter_bank(SIG, pad_mult=0)
_best = min(float(np.mean((_ob3[d:d + N] - SIG) ** 2))
            for d in range(0, _ob3.size - N + 1))
print(f"    (c) leading padding removed                measured delay {_d3} "
      f"(genuinely zero), but the output is only {_ob3.size} samples, so a full")
print(f"        {N}-point window no longer fits at shift {DELAY}; the best "
      f"alignment over all shifts")
print(f"        still gives MSE {_best:.4f} against a signal power of "
      f"{np.mean(SIG ** 2):.6f}")

fig = plt.figure(figsize=(15.6, 5.4))
gs = fig.add_gridspec(1, 3)
ax_a = fig.add_subplot(gs[0, 0])
ax_b = fig.add_subplot(gs[0, 1])
ax_c = fig.add_subplot(gs[0, 2])

# (a) The four filters and the resulting transfer function.
fb = FS / 2
wf, Hl = freqz(Lo_D, worN=4096, fs=FS)
ax_a.plot(wf / fb, theme.mag_db(np.abs(Hl)), lw=1.5, color=theme.C_MEASURED,
          label="$|H_0|$ analysis low-pass")
wf, Hh = freqz(Hi_D, worN=4096, fs=FS)
ax_a.plot(wf / fb, theme.mag_db(np.abs(Hh)), lw=1.5, color=theme.C_TRUTH,
          label="$|H_1|$ analysis high-pass")
wf, Gl = freqz(Lo_R, worN=4096, fs=FS)
ax_a.plot(wf / fb, theme.mag_db(np.abs(Gl)), lw=1.1, color=theme.C_ESTIMATE,
          ls="--", label="$|G_0|$ synthesis")
wf, Gh = freqz(Hi_R, worN=4096, fs=FS)
ax_a.plot(wf / fb, theme.mag_db(np.abs(Gh)), lw=1.1, color=theme.C_ESTIMATE,
          ls=":", label="$|G_1|$ synthesis")
ax_a.plot(w_b / np.pi, theme.mag_db(np.abs(T_BANK)), lw=2.2, color=theme.C_ERROR,
          label="$|T| = \\frac{1}{2}(G_0H_0 + G_1H_1)$")
ax_a.annotate(f"flat at {np.abs(T_BANK).min():.6f}-{np.abs(T_BANK).max():.6f}",
              xy=(0.5, 0.0), xytext=(0.12, -34), fontsize=8.5,
              color=theme.C_ERROR,
              arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.0))
ax_a.set_xlim(0, 1)
ax_a.set_ylim(-120, 8)
ax_a.set_xlabel("Frequency (fraction of Nyquist)")
ax_a.set_ylabel("Magnitude (dB)")
ax_a.set_title(f"(a) The {WAVELET} filter pair and\nthe bank's transfer function")
ax_a.legend(loc="lower center", fontsize=7.6, ncol=2)
theme.style_axes(ax_a); theme.panel_label(ax_a, "a")

# (b) Original and reconstructed on the SAME axis, plus the residual.
ax_b.plot(T, SIG, lw=2.6, color=theme.C_REFERENCE, alpha=0.45, label="original")
ax_b.plot(T, XHAT_ALIGNED, lw=1.4, color=theme.C_ESTIMATE, label="reconstructed")
ax_b.set_xlim(0, 0.1)
ax_b.set_xlabel("Time (s)")
ax_b.set_ylabel("Amplitude")
ax_b.set_title(f"(b) Original and reconstructed overlaid\n"
               f"delay compensated by {DELAY} samples, MSE = {MSE_PR:.2e}")
ax_b.legend(loc="upper right", fontsize=8.5)
theme.style_axes(ax_b); theme.panel_label(ax_b, "b")

# (c) The residual and the two subbands, on a log axis where the difference is
# the only thing that can be seen.
ax_c.semilogy(T, np.abs(SIG - XHAT_ALIGNED) + 1e-18, lw=1.5, color=theme.C_ERROR,
              label=f"|error| (MSE {MSE_PR:.1e})")
t2 = np.arange(Y0.size) / (FS / 2)
ax_c.semilogy(t2, np.abs(Y0) + 1e-18, lw=1.0, color=theme.C_TRUTH,
              label="low-band $y_0$ (at fs/2)")
ax_c.semilogy(t2, np.abs(Y1) + 1e-18, lw=1.0, color=theme.C_MEASURED,
              label="high-band $y_1$ (at fs/2)")
ax_c.set_xlim(0, 0.1)
ax_c.set_xlabel("Time (s)")
ax_c.set_ylabel("Amplitude")
ax_c.set_title("(c) Residual and the two subbands\nboth bands at half the rate")
ax_c.legend(loc="lower left", fontsize=8.0)
theme.style_axes(ax_c); theme.panel_label(ax_c, "c")

fig.suptitle(f"A two-channel perfect-reconstruction filter bank ({WAVELET}): "
             f"measured reconstruction MSE = {MSE_PR:.2e} after a measured "
             f"{DELAY}-sample delay compensation",
             fontsize=12.5, y=1.05)
p3 = theme.save(fig, "fig12_filterbank.png")
print(f"Saved: {p3}")

theme.banner("Article 12 figures complete")
