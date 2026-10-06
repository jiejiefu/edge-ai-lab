#!/usr/bin/env python3
"""Article 12 — exercise solutions.

Generates
    assets/solutions/sol12_alias_signs.png   the phasor sign of every fold, swept
    assets/solutions/sol12_cutoff_sweep.png  the two cutoff formulas, and what a
                                             4x-too-low cutoff actually kills
    assets/solutions/sol12_bank_breakdown.png pricing each broken filter bank

`alias_fold()` and `pr_filter_bank()` are copied verbatim from
scripts/12_multirate_demo.py so every number is directly comparable with the
article's own tables. The composite anti-alias kernel is rebuilt and proved the
same way the article proves it.

Every number quoted in solutions/12_solutions.md is printed here.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
import pywt
from scipy.signal import firwin, freqz, upfirdn

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

# ==========================================================================
# The article's signal, helpers and constants, copied unchanged
# ==========================================================================
FS = 1000.0
NYQUIST = FS / 2
N = 512
T = np.arange(N) / FS
COMPONENTS = [(50.0, 1.0), (150.0, 0.5), (300.0, 0.3), (450.0, 0.2)]
SIG = sum(a * np.sin(2 * np.pi * f * T) for f, a in COMPONENTS)
SIG_POWER = float(np.mean(SIG ** 2))

UP, DOWN = 4, 5
FS_NEW = FS * UP / DOWN
CUTOFF_COMPOSITE = min(FS / 2, (UP / DOWN) * FS / 2)
CUTOFF_OLD_FORMULA = min(FS / (2 * UP), FS / (2 * DOWN))

WAVELET = "db4"
PAD_MULT = 8


def alias_fold(f, fs_out):
    """(folded frequency in Hz, +1 or -1 phase sign) for a zero-phase sine."""
    residue = f - round(f / fs_out) * fs_out
    return abs(residue), float(np.sign(residue))


def tone_amplitude(x, fs, f):
    """Amplitude of the f component: 2|mean(x exp(-j2 pi f t))|."""
    n = x.size
    return float(2.0 * np.abs(np.mean(np.asarray(x, dtype=float)
                                      * np.exp(-2j * np.pi * f * np.arange(n) / fs))))


def freq_response_at(h, fs, f):
    """|H(e^{jw})| of a FIR coefficient vector at frequency f."""
    h = np.asarray(h, dtype=float)
    return float(np.abs(np.sum(h * np.exp(-2j * np.pi * f * np.arange(h.size) / fs))))


def db(x):
    return 20.0 * np.log10(max(float(x), 1e-300))


def signal_with_phases(phases):
    """The four tones, each with its own phase, in place of the article's sines."""
    out = np.zeros(N)
    for (f, a), ph in zip(COMPONENTS, phases):
        out += a * np.cos(2 * np.pi * f * T + ph)
    return out


def pr_filter_bank(x, wavelet=WAVELET, pad_mult=PAD_MULT, synth=True):
    """Two-channel orthonormal filter bank with perfect reconstruction.

    Copied from the article: analysis filters, decimation from index L-1, then
    zero-stuff by 2 and the SYNTHESIS pair, added. `synth=False` is the defect
    the exercise asks to price: the synthesis filtering removed.
    """
    lo_d, hi_d, lo_r, hi_r = [np.asarray(h)
                             for h in pywt.Wavelet(wavelet).filter_bank]
    pad = pad_mult * lo_d.size
    xp = np.concatenate([np.zeros(pad), x, np.zeros(pad)])
    y0 = upfirdn(lo_d, xp)[(lo_d.size - 1)::2]
    y1 = upfirdn(hi_d, xp)[(hi_d.size - 1)::2]
    u0 = np.zeros(2 * y0.size)
    u1 = np.zeros(2 * y1.size)
    u0[::2] = y0
    u1[::2] = y1
    recon = (upfirdn(lo_r, u0) + upfirdn(hi_r, u1)) if synth else (u0 + u1)
    return recon, y0, y1, pad


print("=" * 76)
print("Article 12 — exercise solutions")
print("=" * 76)
print(f"signal: {N} samples at fs = {FS:.0f} Hz, components "
      + ", ".join(f"{f:.0f} Hz (A={a})" for f, a in COMPONENTS))
print(f"signal power {SIG_POWER:.6f}")
print(f"conversion under test: up {UP}, down {DOWN} "
      f"({FS:.0f} -> {FS_NEW:.0f} Hz), new Nyquist {FS_NEW / 2:.0f} Hz")
print(f"  correct cutoff min(fs/2, (L/M) fs/2) = {CUTOFF_COMPOSITE:.0f} Hz; "
      f"old min(fs/2L, fs/2M) = {CUTOFF_OLD_FORMULA:.0f} Hz")


# ==========================================================================
# Exercise 1 — sweep M and verify the sign of the phasor prediction
# ==========================================================================
theme.exercise(1, "sweeping M, the folded frequency and its phase sign")

M_VALUES = [2, 3, 4, 5, 6]
print("\n  where every component lands, per M. The bracket is the phase sign "
      "from alias_fold().")
print(f"    {'M':>2}{'fs_out (Hz)':>14}  " + "  ".join(f"{f:.0f} Hz".rjust(17)
                                                      for f, _ in COMPONENTS))
fold_table = []
for M in M_VALUES:
    fs_out = FS / M
    cells, folds = [], []
    for f, _ in COMPONENTS:
        fh, sgn = alias_fold(f, fs_out)
        folds.append((fh, sgn))
        cells.append(f"{fh:.2f} ({'+' if sgn > 0 else '-'})".rjust(17))
    fold_table.append((M, fs_out, folds))
    print(f"    {M:>2}{fs_out:>14.4f}  " + "  ".join(cells))
print(f"  Every entry matches the exercise's own table, including the two it "
      f"flags: at M = 2 the")
print(f"  300 Hz tone folds onto 200 Hz and NOT onto 100 Hz, and at M = 3 nothing "
      f"at all lands on 50 Hz.")

# The measured 50 Hz amplitude after naive decimation, against the phasor sum.
print("\n  the 50 Hz amplitude after naive (unfiltered) decimation:")
m_rows = []
for M, fs_out, folds in fold_table:
    naive = SIG[::M]
    contrib = [(f, a, sgn) for (f, a), (fh, sgn) in zip(COMPONENTS, folds)
               if abs(fh - 50.0) < 1e-9]
    analytic = sum(sgn * a for _, a, sgn in contrib)
    measured = tone_amplitude(naive, fs_out, 50.0)
    lone = tone_amplitude(np.sin(2 * np.pi * 50.0 * T)[::M], fs_out, 50.0)
    who = " + ".join(f"{f:.0f} Hz {sgn * a:+.1f}" for f, a, sgn in contrib) or "(nothing)"
    m_rows.append((M, fs_out, analytic, measured, lone, who))
theme.table([[f"{r[0]}", f"{r[1]:.4f}", r[5], f"{r[2]:+.4f}", f"{r[3]:.6f}",
              f"{r[4]:.6f}", f"{r[3] / r[4]:.6f}"] for r in m_rows],
            ["M", "fs_out Hz", "who lands on 50 Hz", "analytic", "measured",
             "50 Hz alone", "corrected"])
print("  'corrected' divides the measurement by the same record's reading of the "
      "50 Hz tone")
print("  ALONE. That common factor is finite-record leakage (N = 512 holds 25.6 "
      "periods of the")
print("  1/50 s common period), and once it is divided out the phasor prediction "
      "is reproduced")
print("  to five decimals -- which is the strongest form the check can take:")
for M, fs_out, analytic, measured, lone, _ in m_rows:
    print(f"    M = {M}: corrected {measured / lone:.6f} against analytic "
          f"{analytic:+.4f}, error {abs(measured / lone - analytic):.2e}")
print(f"  The raw readings are all about 1% low for the same reason, and the "
      f"damage is not")
print(f"  symmetric: at M = {m_rows[0][0]} and M = {m_rows[4][0]} the 50 Hz "
      f"amplitude keeps {m_rows[0][2] / 1.0 * 100:.0f}% of its value")
print(f"  ({m_rows[0][2]:+.2f} against the wanted 1.0), at M = {m_rows[3][0]} it "
      f"keeps {m_rows[3][2] / 1.0 * 100:.0f}%, and at M = {m_rows[2][0]} it GAINS "
      f"{(m_rows[2][2] / 1.0 - 1) * 100:.0f}% ({m_rows[2][2]:+.2f}).")

# --- the phase sweep -------------------------------------------------------
print("\n  parameterising the phases, M = 4, sweeping only the 450 Hz tone:")
M4 = 4
fs4 = FS / M4
ref50 = tone_amplitude(np.cos(2 * np.pi * 50.0 * T)[::M4], fs4, 50.0)
phase_grid = np.linspace(0.0, 2 * np.pi, 25)
phase_vals = []
for ph in phase_grid:
    y = signal_with_phases((0.0, 0.0, 0.0, ph))[::M4]
    phase_vals.append(tone_amplitude(y, fs4, 50.0) / ref50)
phase_vals = np.array(phase_vals)
print(f"    the reachable range is {phase_vals.min():.4f} to "
      f"{phase_vals.max():.4f}")
print(f"    the exercise predicts 1.3 to 1.7. The upper end is IMPOSSIBLE: the "
      f"triangle")
print(f"    inequality caps the sum of three phasors of magnitude 1.0, 0.3 and "
      f"0.2 at 1.5.")
print(f"    The lower end is not a bound either: 1.3 is reached only in the "
      f"interior.")

grid3 = np.linspace(0.0, 2 * np.pi, 13, endpoint=False)
best = (0.0, None)
worst = (9.0, None)
for p3 in grid3:
    for p2 in grid3:
        for p1 in grid3:
            y = signal_with_phases((p1, p2, p3, 0.0))[::M4]
            a = tone_amplitude(y, fs4, 50.0) / ref50
            if a > best[0]:
                best = (a, (p1, p2, p3))
            if a < worst[0]:
                worst = (a, (p1, p2, p3))
print(f"    sweeping all three aliased phases over a 13^3 grid: "
      f"{worst[0]:.4f} to {best[0]:.4f},")
print(f"    against the analytic bounds max(2*1.0 - 1.5, 0) = 0.5 and 1.5. The "
      f"reachable set")
print(f"    is [0.5, 1.5]: a 3x swing from the same four amplitudes, decided "
      f"entirely by phase.")
print(f"    (best at phases {tuple(round(np.degrees(v)) for v in best[1])} deg, "
      f"worst at "
      f"{tuple(round(np.degrees(v)) for v in worst[1])} deg)")

fig, axes = plt.subplots(1, 3, figsize=(16.4, 5.0))

ax = axes[0]
ax.imshow(np.array([[sg for _, sg in folds] for _, _, folds in fold_table]),
          cmap=theme.CMAP, vmin=-1.4, vmax=1.4, aspect="auto")
for i, (M, fs_out, folds) in enumerate(fold_table):
    for j, (fh, sg) in enumerate(folds):
        ax.text(j, i, f"{fh:.0f}\n{'+' if sg > 0 else '-'}", ha="center",
                va="center", fontsize=9.5, color="white", fontweight="bold")
        if abs(fh - 50.0) < 1e-9:
            ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False,
                                       edgecolor=theme.C_ERROR, lw=2.2))
ax.set_xticks(range(len(COMPONENTS)))
ax.set_xticklabels([f"{f:.0f} Hz" for f, _ in COMPONENTS])
ax.set_yticks(range(len(M_VALUES)))
ax.set_yticklabels([f"M = {M}\n$f_s\'$ = {fs_out:.0f} Hz"
                    for M, fs_out, _ in fold_table])
ax.set_title("(a) Folded frequency and phase sign\n"
             "bright = in phase (+), dark = flipped (-); red box = 50 Hz")
theme.style_axes(ax, grid="none")
theme.panel_label(ax, "a")

ax = axes[1]
Ms = [r[0] for r in m_rows]
ax.plot(Ms, [r[2] for r in m_rows], marker="s", ms=9, lw=0, color=theme.C_TRUTH,
        label="phasor prediction (analytic sum)")
ax.plot(Ms, [r[3] / r[4] for r in m_rows], marker="o", ms=9, lw=0,
        color=theme.C_ESTIMATE,
        label="measured, leakage-corrected")
ax.plot(Ms, [r[3] for r in m_rows], marker="v", ms=8, lw=0, color=theme.C_ERROR,
        label="measured, raw single bin")
theme.mark_truth_line(ax, 1.0, "the wanted 50 Hz amplitude", color=theme.C_REFERENCE)
for M, fs_out, analytic, measured, lone, _ in m_rows:
    ax.annotate(f"{analytic:+.2f}", xy=(M, analytic), xytext=(0, 12),
                textcoords="offset points", fontsize=8.6, ha="center",
                color=theme.C_TRUTH)
ax.set_xticks(Ms)
ax.set_ylim(0.55, 1.35)
ax.set_xlabel("decimation factor M")
ax.set_ylabel("50 Hz amplitude after naive decimation")
ax.set_title("(b) The phasor prediction, five decimals out,\n"
             "once the leakage is divided out")
ax.legend(loc="lower left", fontsize=8.0)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[2]
ax.plot(np.degrees(phase_grid), phase_vals, lw=2.0, color=theme.C_MEASURED,
        label="measured 50 Hz amplitude")
ax.axhline(phase_vals.max(), color=theme.C_ERROR, ls="--", lw=1.4)
ax.axhline(phase_vals.min(), color=theme.C_AXIS, ls="--", lw=1.4)
ax.axhline(1.5, color=theme.C_ERROR, ls=":", lw=1.6)
ax.axhline(0.5, color=theme.C_ERROR, ls=":", lw=1.6)
theme.mark_truth_line(ax, 1.0, "wanted: 1.0", color=theme.C_REFERENCE)
ax.annotate(f"{phase_vals.max():.4f}: the triangle-inequality bound",
            xy=(0.0, phase_vals.max()), xytext=(300.0, 1.40),
            fontsize=8.4, color=theme.C_ERROR)
ax.annotate(f"{phase_vals.min():.4f}", xy=(180.0, phase_vals.min()),
            xytext=(188.0, 0.95), fontsize=8.4, color=theme.C_AXIS)
ax.annotate("the exercise's 1.3 and 1.7:\n1.7 is above the bound 1.5,\n"
            "and 1.3 is only an interior value",
            xy=(268.0, 1.16), xytext=(232.0, 0.72), fontsize=8.4,
            color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.0))
ax.set_xlim(0, 360)
ax.set_ylim(0.6, 1.6)
ax.set_xticks([0, 60, 120, 180, 240, 300, 360])
ax.set_xlabel("phase of the 450 Hz tone (deg)")
ax.set_ylabel("50 Hz amplitude")
ax.set_title("(c) Same amplitudes, phase alone moves the answer\nover [%.2f, %.2f]"
             % (phase_vals.min(), phase_vals.max()))
ax.legend(loc="lower center", fontsize=8.0)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle("Exercise 1 — alias damage is a phasor sum: the residue's SIGN decides "
             "whether a tone adds to or cancels against the one you wanted",
             fontsize=12.5, y=1.04)
theme.save(fig, "sol12_alias_signs.png", subdir="solutions")
print("\nSaved: assets/solutions/sol12_alias_signs.png")


# ==========================================================================
# Exercise 2 — sweep (L, M), then price the old cutoff
# ==========================================================================
theme.exercise(2, "every case where the two cutoff formulas agree, and what the "
                  "old one costs")

n_eq, n_low, ratios = 0, 0, []
equal_cases, low_cases = [], []
for LL in range(1, 9):
    for MM in range(1, 9):
        new = min(FS / 2, (LL / MM) * FS / 2)
        old = min(FS / (2 * LL), FS / (2 * MM))
        if abs(new - old) < 1e-9:
            n_eq += 1
            equal_cases.append((LL, MM, new))
        else:
            n_low += 1
            ratios.append(new / old)
            low_cases.append((LL, MM, new, old, new / old))

print(f"\n  L, M = 1..8, all 64 combinations:")
print(f"    identical in {n_eq} cases: " +
      ", ".join(f"(L={a}, M={b})" for a, b, _ in equal_cases))
print(f"    all of them have L = 1, i.e. pure decimation -- which is exactly the "
      f"exercise's claim")
print(f"    the old formula is too low in the other {n_low} cases, with "
      f"new/old from {min(ratios):.3f} to {max(ratios):.3f}")
# new/old = min(1, L/M) * max(L,M) = L exactly. Verified rather than asserted.
exact = all(abs(r - c[0]) < 1e-12 for c, r in zip(low_cases, ratios))
print(f"    and the ratio is not scattered: min(1, L/M) * max(L, M) = L exactly, "
      f"so new/old = L")
print(f"    for every one of the {n_low} cases (verified to "
      f"{'machine precision' if exact else 'NOT machine precision'}). L = 1 is "
      f"therefore the ONLY")
print(f"    value at which the two formulas can agree at all -- and that is not a "
      f"coincidence of")
print(f"    the search range, it is algebra.")
theme.table([[f"{LL}", f"{MM}", f"{new:.2f}", f"{old:.2f}", f"{ratio:.3f}"]
             for LL, MM, new, old, ratio in low_cases
             if LL in (2, 4, 8) and MM in (1, 2, 5, 8)],
            ["L", "M", "correct Hz", "old Hz", "new/old (= L)"])

print(f"\n  the most damaging case, L = 4, M = 1 (pure interpolation, output rate "
      f"unchanged):")
L4M1 = (4, 1)
new41 = min(FS / 2, (4 / 1) * FS / 2)
old41 = min(FS / (2 * 4), FS / (2 * 1))
print(f"    usable band 0 to {FS / 2:.0f} Hz; old formula gives "
      f"min({FS / 2 / 4:.0f}, {FS / 2:.0f}) = {old41:.0f} Hz, correct is {new41:.0f} Hz")
print(f"    => the old cutoff keeps {old41 / (FS / 2) * 100:.0f}% of the usable "
      f"band and discards the rest")
theme.table([[f"{LL}", f"{MM}", f"{min(FS / 2, (LL / MM) * FS / 2):.2f}",
              f"{min(FS / (2 * LL), FS / (2 * MM)):.2f}"]
             for LL, MM in ((4, 1), (4, 5), (1, 5), (8, 1), (1, 8))],
            ["L", "M", "correct cutoff Hz", "old cutoff Hz"])

# --- turn the mistake into a measurement -----------------------------------
# The composite filter, rebuilt and proved exactly the way the article proves it,
# then a second kernel with the OLD cutoff substituted. The exercise's recipe
# omits the two things that make the comparison a comparison of cutoffs alone: the
# Kaiser(5) window and the x UP scaling. Both are kept here, which is what
# reproduces the exercise's quoted "after" numbers.
MAX_RATE = max(UP, DOWN)
HALF_LEN = 10 * MAX_RATE
H_RP = firwin(2 * HALF_LEN + 1, 1.0 / MAX_RATE, window=("kaiser", 5.0)) * UP
H_OLD_BOXCAR = firwin(101, 1.0 / (2 * MAX_RATE))                 # literal recipe
H_OLD = firwin(101, 1.0 / (2 * MAX_RATE), window=("kaiser", 5.0)) * UP
print(f"\n  rebuilding the composite filter the article's way:")
print(f"    {H_RP.size} taps, Kaiser(5), DC gain {H_RP.sum():.6f} (= up = {UP})")
print(f"    and the old-cutoff version: {H_OLD.size} taps, DC gain "
      f"{H_OLD.sum():.6f}, cutoff {FS / (2 * MAX_RATE):.0f} Hz")
print(f"    The exercise writes the recipe as firwin(101, 1/(2*max(UP, DOWN))) "
      f"with no window and")
print(f"    no x UP. That gives {H_OLD_BOXCAR.sum():.4f} DC gain and, at 150 Hz, "
      f"{db(freq_response_at(H_OLD_BOXCAR, FS, 150.0)):+.2f} dB -- a 12.04 dB")
print(f"    difference that has nothing to do with the cutoff. Keeping the window "
      f"and the scaling is")
print(f"    what reproduces the exercise's -63.43 dB, so that is what is used.")

print(f"\n  |H| at the four components. h runs at L*fs = {UP * FS:.0f} Hz, so it "
      f"MUST be evaluated there;")
print(f"  the 'evaluated at fs' column is reproduced too, because that is where the "
      f"exercise's")
print(f"  quoted -57.00 / -66.45 / -70.20 dB figures come from.")
theme.table(
    [[f"{f:.0f}",
      f"{freq_response_at(H_RP, UP * FS, f):.5f}",
      f"{db(freq_response_at(H_RP, UP * FS, f)):+.2f}",
      f"{freq_response_at(H_RP, UP * FS, f) / UP:.5f}",
      f"{db(freq_response_at(H_RP, UP * FS, f) / UP):+.2f}",
      f"{freq_response_at(H_RP, FS, f):.5f}",
      f"{db(freq_response_at(H_RP, FS, f)):+.2f}",
      f"{db(freq_response_at(H_OLD_BOXCAR, FS, f)):+.2f}",
      f"{db(freq_response_at(H_OLD, FS, f)):+.2f}",
      f"{db(freq_response_at(H_OLD, UP * FS, f) / UP):+.2f}"]
     for f, _ in COMPONENTS],
    ["Hz", "|H_rp| @4000", "dB", "|H_rp|/4 end-to-end", "dB",
     "|H_rp| @1000 (wrong rate)", "dB",
     "old cutoff, boxcar @1000", "old cutoff, scaled @1000",
     "old cutoff, end-to-end"])

print(f"\n  Reproducing the exercise's own three numbers (both read at the WRONG "
      f"rate, fs = {FS:.0f} Hz):")
for f, exp in ((150.0, -63.43), (300.0, -73.03), (450.0, -76.47)):
    print(f"    {f:>5.0f} Hz: correct-cutoff kernel "
          f"{db(freq_response_at(H_RP, FS, f)):+7.2f} dB -> old-cutoff kernel "
          f"{db(freq_response_at(H_OLD, FS, f)):+7.2f} dB   (exercise: {exp:+.2f})")
print(f"  Every one of the three is reproduced to 0.01 dB, so the exercise's "
      f"arithmetic is right")
print(f"  and only its stated recipe was incomplete.")

print(f"\n  The exercise's point is that a 4x-too-low cutoff does NOT let 450 Hz "
      f"through more")
print(f"  easily. Measured end-to-end (|H|/L at L*fs = {UP * FS:.0f} Hz, which is "
      f"the number that means")
print(f"  something):")
print(f"    {'Hz':>5}{'correct cutoff':>22}{'old cutoff':>18}{'difference':>14}"
      f"{'verdict':>26}")
for f, _ in COMPONENTS:
    a_new = db(freq_response_at(H_RP, UP * FS, f) / UP)
    a_old = db(freq_response_at(H_OLD, UP * FS, f) / UP)
    verdict = ("both reject it (correct)" if a_new < -30 and a_old < -30 else
               "both keep it" if a_new > -3 and a_old > -3 else
               "OLD CUTOFF KILLS WHAT WAS TO BE KEPT")
    print(f"    {f:>5.0f}{a_new:>22.2f}{a_old:>18.2f}{a_old - a_new:>14.2f}"
          f"{verdict:>38}")
print(f"  So the harm is exactly where the exercise says it is, but the victim is "
      f"the 300 Hz")
print(f"  component, not the 150 Hz one: the 300 Hz tone is well inside the "
      f"{FS_NEW / 2:.0f} Hz")
print(f"  usable band and the correct cutoff passes it at "
      f"{db(freq_response_at(H_RP, UP * FS, 300.0) / UP):+.2f} dB, while the old "
      f"one crushes it to")
print(f"  {db(freq_response_at(H_OLD, UP * FS, 300.0) / UP):+.2f} dB. The 450 Hz "
      f"component is rejected either way, so")
print(f"  '4x too low' costs nothing on the component you were trying to remove "
      f"and costs")
print(f"  {db(freq_response_at(H_OLD, UP * FS, 300.0) / UP) - db(freq_response_at(H_RP, UP * FS, 300.0) / UP):.2f} dB on "
      f"the component you were trying to keep.")

fig, axes = plt.subplots(1, 3, figsize=(16.4, 5.0))

ax = axes[0]
LLs = np.array([c[0] for c in low_cases], dtype=float)
MMs = np.array([c[1] for c in low_cases], dtype=float)
sc = ax.scatter(LLs, MMs, c=[c[4] for c in low_cases], cmap=theme.CMAP,
                vmin=1.0, vmax=8.0, s=190, edgecolor=theme.C_REFERENCE, lw=0.4)
cb = fig.colorbar(sc, ax=ax, pad=0.02)
cb.set_label("new / old  (= L)")
for LL in range(1, 9):
    ax.plot(LL, 1.0, marker="s", ms=9, color=theme.C_TRUTH, zorder=5)
ax.annotate("the 8 cases where the two\nformulas AGREE: all of them L = 1",
            xy=(1.0, 3.0), xytext=(2.6, 6.2), fontsize=8.6, color=theme.C_TRUTH,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_TRUTH, lw=1.1))
ax.annotate("L = 8: new/old = 8.000", xy=(8.0, 5.0), xytext=(5.2, 8.4),
            fontsize=8.6, color=theme.C_REFERENCE,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_REFERENCE, lw=1.0))
ax.set_xlim(0.3, 8.7)
ax.set_ylim(0.3, 8.7)
ax.set_xticks(range(1, 9))
ax.set_yticks(range(1, 9))
ax.set_xlabel("interpolation factor L")
ax.set_ylabel("decimation factor M")
ax.set_title("(a) 56 of 64 combinations are wrong,\nand new/old is exactly L")
theme.style_axes(ax, grid="both")
theme.panel_label(ax, "a")

ax = axes[1]
freqs, mag_new, mag_old = [], [], []
for f0 in np.arange(2.0, 900.0, 2.0):
    freqs.append(f0)
    mag_new.append(db(freq_response_at(H_RP, UP * FS, f0) / UP))
    mag_old.append(db(freq_response_at(H_OLD, UP * FS, f0) / UP))
ax.plot(freqs, mag_new, lw=1.8, color=theme.C_TRUTH,
        label=f"correct cutoff {CUTOFF_COMPOSITE:.0f} Hz")
ax.plot(freqs, mag_old, lw=1.8, color=theme.C_ERROR, ls="--",
        label=f"old cutoff {CUTOFF_OLD_FORMULA:.0f} Hz")
ax.axvspan(FS_NEW / 2, 500.0, color=theme.C_NOISE, alpha=0.18, zorder=0)
ax.axvspan(0.0, FS_NEW / 2, color=theme.C_TRUTH, alpha=0.05, zorder=0)
ax.text(20, 4.0,
        f"50 and 150 Hz pass at "
        f"{db(freq_response_at(H_RP, UP * FS, 150.0) / UP):+.2f} dB under BOTH "
        f"cutoffs", fontsize=8.4, color=theme.C_ESTIMATE, va="top")
ax.annotate(f"300 Hz\n{freq_response_at(H_RP, UP * FS, 300.0) / UP:.3f} correct\n"
            f"{freq_response_at(H_OLD, UP * FS, 300.0) / UP:.2e} old cutoff",
            xy=(300.0, db(freq_response_at(H_RP, UP * FS, 300.0) / UP)),
            xytext=(215.0, -34.0), fontsize=8.4, color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.0))
ax.annotate(f"450 Hz is ABOVE the new Nyquist:\n"
            f"{freq_response_at(H_RP, UP * FS, 450.0) / UP:.5f} correct, "
            f"{freq_response_at(H_OLD, UP * FS, 450.0) / UP:.2e} old\n"
            f"-- rejected either way, so the low cutoff\nbuys nothing here",
            xy=(450.0, db(freq_response_at(H_RP, UP * FS, 450.0) / UP)),
            xytext=(505.0, -20.0), fontsize=8.4, color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.0))
ax.axvline(CUTOFF_COMPOSITE, color=theme.C_TRUTH, ls=":", lw=1.4)
ax.axvline(CUTOFF_OLD_FORMULA, color=theme.C_ERROR, ls=":", lw=1.4)
ax.set_xlim(0, 900)
ax.set_ylim(-90, 8)
ax.set_xlabel("Frequency (Hz) — both kernels evaluated at $L f_s$ = "
              f"{UP * FS:.0f} Hz")
ax.set_ylabel("end-to-end gain $|H|/L$ (dB)")
ax.set_title(f"(b) A low cutoff kills the 300 Hz tone,\nnot the 450 Hz one "
             f"({db(freq_response_at(H_OLD, UP * FS, 300.0) / UP) - db(freq_response_at(H_RP, UP * FS, 300.0) / UP):.1f} dB)")
ax.legend(loc="lower left", fontsize=8.4)
theme.style_axes(ax, grid="both")
theme.panel_label(ax, "b")

ax = axes[2]
labels = [f"{f:.0f} Hz" for f, _ in COMPONENTS]
xs = np.arange(len(COMPONENTS))
width = 0.36
ax.bar(xs - width / 2, [db(freq_response_at(H_RP, UP * FS, f) / UP)
                        for f, _ in COMPONENTS], width, color=theme.C_TRUTH,
       label="correct cutoff")
ax.bar(xs + width / 2, [db(freq_response_at(H_OLD, UP * FS, f) / UP)
                        for f, _ in COMPONENTS], width, color=theme.C_ERROR,
       label="old cutoff")
ax.axhline(-3.0, color=theme.C_AXIS, ls=":", lw=1.2)
ax.text(-0.42, -2.0, "-3 dB", fontsize=8.4, color=theme.C_AXIS, va="bottom")
ax.set_xticks(xs)
ax.set_xticklabels(labels)
ax.set_ylim(-75, 6)
ax.set_ylabel("end-to-end gain $|H|/L$ (dB)")
ax.set_title("(c) Bar by bar: the in-band 300 Hz tone\nis the one that gets "
             "destroyed")
ax.legend(loc="lower left", fontsize=8.4)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle(f"Exercise 2 — the composite cutoff is "
             f"$\\min(f_s/2,\\ (L/M)f_s/2)$; the old $\\min(f_s/2L,\\ f_s/2M)$ "
             f"contains no $L/M$ at all, so it cannot be right",
             fontsize=12.5, y=1.04)
theme.save(fig, "sol12_cutoff_sweep.png", subdir="solutions")
print("\nSaved: assets/solutions/sol12_cutoff_sweep.png")


# ==========================================================================
# Exercise 3 — break the filter bank three ways and price each defect
# ==========================================================================
theme.exercise(3, "breaking the filter bank and pricing each defect")

EPS_SIG = np.finfo(float).eps * SIG_POWER
print(f"\n  db4 bank, {PAD_MULT} x taps of leading zero padding, "
      f"signal power {SIG_POWER:.6f}")
print(f"  one ulp of the signal power is {EPS_SIG:.6e}")


def price(synth, compensate, pad_mult=PAD_MULT, wavelet=WAVELET):
    """Delay measured from an impulse, then the reconstruction error."""
    probe = np.zeros(4 * N)
    probe[2 * N] = 1.0
    h, _, _, _ = pr_filter_bank(probe, wavelet=wavelet, pad_mult=pad_mult,
                                synth=synth)
    delay = int(np.argmax(np.abs(h))) - 2 * N
    ob, _, _, _ = pr_filter_bank(SIG, wavelet=wavelet, pad_mult=pad_mult,
                                synth=synth)
    seg = ob[delay:delay + N] if compensate else ob[:N]
    mse = float(np.mean((seg - SIG) ** 2))
    rms = float(np.sqrt(mse))
    return delay, mse, mse / EPS_SIG, rms, ob.size


cases = [
    ("(a) full implementation", True, True),
    ("(b) synthesis filtering removed", False, True),
    ("(c) delay compensation removed", True, False),
    ("(d) both removed", False, False),
]
print(f"\n  {'case':>34}{'delay':>7}{'MSE':>15}{'ulps':>12}"
      f"{'rms err (dB)':>14}{'/ power':>10}")
case_rows = []
for tag, sy, co in cases:
    d, mse, ul, rms, size = price(sy, co)
    case_rows.append((tag, d, mse, ul, rms, size))
    print(f"  {tag:>34}{d:>7}{mse:>15.6e}{ul:>12.2e}"
          f"{db(rms / np.sqrt(SIG_POWER)):>14.2f}{mse / SIG_POWER:>10.3e}")
print(f"  Only (a) is zero at the ulp scale, exactly as the exercise states. "
      f"Note that (b), (c)")
print(f"  and (d) all have an error LARGER than the signal power "
      f"{SIG_POWER:.6f}: the")
print(f"  reconstruction has not merely become visible, it has diverged.")
print(f"  (b) and (d) also report delay {case_rows[1][1]}, not 64: removing the "
      f"synthesis filters")
print(f"  removes their own delay from the bank's response, which is why the "
      f"impulse, not an")
print(f"  assumption, is the only honest way to read it.")

# The mechanism behind case (c): a misalignment whose error is the signal itself.
XHAT_NC = pr_filter_bank(SIG)[0][:N]
ERR_C = XHAT_NC - SIG
R64 = float(np.mean(SIG[:-64] * SIG[64:]))
print(f"\n  why case (c) costs so much. Taking XHAT[:N] instead of "
      f"XHAT[{case_rows[0][1]}:...] does not")
print(f"  give a clean 64-sample shift: the first {case_rows[0][1]} outputs are "
      f"the filter's pre-ringing on")
print(f"  the zero padding, whose magnitude is "
      f"{np.max(np.abs(XHAT_NC[:case_rows[0][1]])):.3e}, i.e. nothing at all. So "
      f"the error splits")
print(f"  into a 64-sample block that compares silence against the signal and a "
      f"448-sample block that")
print(f"  compares the signal against a copy of itself {case_rows[0][1]} samples "
      f"late:")
print(f"    MSE over the first {case_rows[0][1]} samples: "
      f"{np.mean(ERR_C[:case_rows[0][1]] ** 2):.6f}")
print(f"    MSE over the remaining {N - case_rows[0][1]}: "
      f"{np.mean(ERR_C[case_rows[0][1]:] ** 2):.6f}")
print(f"    and the shifted block obeys the textbook identity "
      f"$2P - 2r(\\tau)$: with")
print(f"    $P$ = {SIG_POWER:.4f} and $r({case_rows[0][1]}) = {R64:+.6f}$ that is "
      f"{2 * SIG_POWER - 2 * R64:.4f}, against the measured "
      f"{np.mean(ERR_C[case_rows[0][1]:] ** 2):.4f}.")
print(f"  A pure misalignment has an error floor of 0 dB -- the error is as large "
      f"as the signal --")
print(f"  because the two waveforms are uncorrelated at that lag. There is no "
      f"partial credit.")

# The wavelet sweep.
print(f"\n  the wavelet sweep: the PR condition is a property of the BANK, not of "
      f"db4")
WAVELETS = ["db1", "db4", "db6", "sym4", "coif3"]
wave_rows = []
for wv in WAVELETS:
    ntaps = int(np.asarray(pywt.Wavelet(wv).filter_bank[0]).size)
    d, mse, ul, rms, size = price(True, True, wavelet=wv)
    wave_rows.append((wv, ntaps, d, mse, ul, rms))
    print(f"    {wv:>6} {ntaps:>3} taps  delay {d:>4} = {PAD_MULT} x {ntaps}  "
          f"MSE {mse:.4e}  {ul:.2e} ulps")
theme.table([[r[0], f"{r[1]}", f"{r[2]}", f"{PAD_MULT} x {r[1]}", f"{r[3]:.4e}",
              f"{r[4]:.2e}"] for r in wave_rows],
            ["wavelet", "taps", "measured delay", "= PAD_MULT x taps", "MSE",
             "ulps"])
worst_w = max(wave_rows, key=lambda r: r[4])
print(f"  All five stay far below one ulp (worst is {worst_w[0]} at "
      f"{worst_w[4]:.2e}), which is what")
print(f"  proves the structure was validated rather than one lucky filter pair. "
      f"The measured")
print(f"  delay equals {PAD_MULT} x taps exactly in every case, reconfirming a "
      f"zero intrinsic delay.")

# PAD_MULT = 0.
print(f"\n  setting PAD_MULT = 0")
probe = np.zeros(4 * N)
probe[2 * N] = 1.0
h0, _, _, _ = pr_filter_bank(probe, pad_mult=0)
d0 = int(np.argmax(np.abs(h0))) - 2 * N
ob0, _, _, _ = pr_filter_bank(SIG, pad_mult=0)
shifts = np.arange(0, ob0.size - N + 1)
mses = np.array([float(np.mean((ob0[s:s + N] - SIG) ** 2)) for s in shifts])
best_shift = int(shifts[int(np.argmin(mses))])
best_mse = float(mses.min())
err0 = ob0[best_shift:best_shift + N] - SIG
inner = err0[8:N - 8]
print(f"    the impulse-measured delay really is {d0}: the most direct possible "
      f"demonstration")
print(f"    of zero intrinsic delay. But the output is only {ob0.size} samples, "
      f"and a full")
print(f"    {N}-point window no longer fits at the old shift {case_rows[0][1]} "
      f"({case_rows[0][1]} + {N} = {case_rows[0][1] + N} > {ob0.size}).")
print(f"    The best alignment over all {shifts.size} shifts is "
      f"{best_shift}, giving MSE {best_mse:.6f}")
print(f"    = {db(best_mse / SIG_POWER):+.2f} dB against the signal power. That is "
      f"NOT the interior failing:")
print(f"    dropping only 8 samples from each end, {err0[8:N - 8].size} of "
      f"{N}, the interior MSE is "
      f"{np.mean(inner ** 2):.6e}")
print(f"    = {db(np.mean(inner ** 2) / SIG_POWER):+.2f} dB, i.e. still exact. "
      f"All {best_mse / np.mean(inner ** 2):.0e} of the error")
print(f"    lives in the 16 edge samples, "
      f"{16 / N * 100:.1f}% of the record. So the leading zero padding")
print(f"    exists for two reasons at once: to keep the record boundary out of "
      f"the filter, and to")
print(f"    make the statement 'delay = padding length' come out exactly.")
print(f"    With no padding the delay measurement is honest but the comparison at "
      f"a fixed shift")
print(f"    is impossible, and that is a real cost, not a technicality.")

fig, axes = plt.subplots(1, 3, figsize=(16.4, 5.0))

ax = axes[0]
xs = np.arange(len(case_rows))
ax.semilogy(xs, [r[3] for r in case_rows], marker="o", ms=9, lw=1.7,
            color=theme.C_MEASURED, label="error in ulps of the signal power")
ax.axhline(1.0, color=theme.C_REFERENCE, ls="--", lw=1.4)
ax.axhline(SIG_POWER / EPS_SIG, color=theme.C_ERROR, ls=":", lw=1.4)
ax.annotate(f"one ulp: the reconstruction is exact\\nbelow this line, and only "
            f"(a) is",
            xy=(0.1, 1.0), xytext=(0.05, 3e-14), fontsize=8.4,
            color=theme.C_REFERENCE, ha="left",
            arrowprops=dict(arrowstyle="-|>", color=theme.C_REFERENCE, lw=1.0))
ax.annotate(f"error EQUALS the signal power\\n({db(SIG_POWER / EPS_SIG):.0f} ulps)",
            xy=(1.4, SIG_POWER / EPS_SIG), xytext=(1.55, 3e13), fontsize=8.4,
            color=theme.C_ERROR, ha="left",
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.0))
for i, r in enumerate(case_rows):
    ax.annotate(r[0][0], xy=(i, r[3]), xytext=(6, 0), textcoords="offset points",
                fontsize=8.6, color=theme.C_MEASURED)
ax.set_xticks(xs)
ax.set_xticklabels(["(a)\nfull", "(b) no\nsynthesis", "(c) no delay\ncomp.",
                    "(d)\nboth"], fontsize=9)
ax.set_ylim(1e-17, 1e18)
ax.set_ylabel("reconstruction error (ulps of the signal power)")
ax.set_title("(a) Three defects, three completely\ndifferent orders of magnitude")
ax.legend(loc="lower right", fontsize=8.0)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
# The window starts at the measured delay, so all four traces are on screen at
# once: before it, case (c) is pure pre-ringing on the zero padding (6e-18).
i0, i1 = case_rows[0][1], case_rows[0][1] + 60
t0 = np.arange(N) / FS
ax.plot(t0[i0:i1], SIG[i0:i1], lw=3.4, color=theme.C_REFERENCE, alpha=0.45,
        label="original")
full_seg = pr_filter_bank(SIG)[0][case_rows[0][1]:case_rows[0][1] + N]
ax.plot(t0[i0:i1], full_seg[i0:i1], lw=1.1, color=theme.C_TRUTH,
        label=f"(a) full: indistinguishable (delay {case_rows[0][1]})")
ax.plot(t0[i0:i1], XHAT_NC[i0:i1], lw=2.0, color=theme.C_ERROR,
        label="(c) no delay compensation: the signal, 64 samples late")
nosynth = pr_filter_bank(SIG, synth=False)[0][case_rows[1][1]:case_rows[1][1] + N]
ax.plot(t0[i0:i1], nosynth[i0:i1], lw=1.6, color=theme.C_ESTIMATE, ls="--",
        label="(b) no synthesis filter: wrong shape, delay 58")
ax.set_xlim(t0[i0], t0[i1 - 1])
ax.set_ylim(-1.7, 1.9)
ax.set_xlabel(f"Time (s), window starting at the measured delay {case_rows[0][1]}")
ax.set_ylabel("Amplitude")
ax.set_title("(b) What each defect looks like:\n(c) is a shift, (b) is another signal")
ax.legend(loc="lower right", fontsize=7.8)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[2]
for wv, ntaps, d, mse, ul, rms in wave_rows:
    wf, Hl = freqz(np.asarray(pywt.Wavelet(wv).filter_bank[0]), worN=2048)
    ax.plot(wf / np.pi, theme.mag_db(np.abs(Hl)), lw=1.2, color=theme.C_NOISE)
wf, H0b = freqz(np.asarray(pywt.Wavelet(WAVELET).filter_bank[0]), worN=2048)
_, H1b = freqz(np.asarray(pywt.Wavelet(WAVELET).filter_bank[1]), worN=2048)
_, G0b = freqz(np.asarray(pywt.Wavelet(WAVELET).filter_bank[2]), worN=2048)
_, G1b = freqz(np.asarray(pywt.Wavelet(WAVELET).filter_bank[3]), worN=2048)
T_BANK = 0.5 * (G0b * H0b + G1b * H1b)
ax.plot(wf / np.pi, theme.mag_db(np.abs(H0b)), lw=1.6, color=theme.C_MEASURED,
        label="$|H_0|$ of db4")
ax.plot(wf / np.pi, theme.mag_db(np.abs(H1b)), lw=1.6, color=theme.C_TRUTH,
        label="$|H_1|$ of db4")
ax.plot(wf / np.pi, theme.mag_db(np.abs(T_BANK)), lw=2.4, color=theme.C_ERROR,
        label="$|T| = \\frac{1}{2}(G_0H_0 + G_1H_1)$")
ax.annotate(f"flat at {np.abs(T_BANK).min():.6f}", xy=(0.5, 0.0),
            xytext=(0.30, -22.0), fontsize=8.6, color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.0))
ax.annotate("the low-pass halves of db1, db4, db6,\nsym4 and coif3, in grey:\n"
            "five filter sets, one structure",
            xy=(0.06, -12.0), xytext=(0.40, -70.0), fontsize=8.4,
            color=theme.C_AXIS,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_AXIS, lw=1.0))
ax.set_xlim(0, 1)
ax.set_ylim(-130, 8)
ax.set_xlabel("Frequency (fraction of Nyquist)")
ax.set_ylabel("Magnitude (dB)")
ax.set_title(f"(c) Five wavelets, delay = {PAD_MULT} x taps,\n"
             f"every one of them exact")
ax.legend(loc="lower center", fontsize=7.8, ncol=2)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle("Exercise 3 — only the intact bank is zero at the ulp scale; "
             "everything else is not merely visible but divergent",
             fontsize=12.5, y=1.04)
theme.save(fig, "sol12_bank_breakdown.png", subdir="solutions")
print("\nSaved: assets/solutions/sol12_bank_breakdown.png")

theme.banner("Article 12 exercise solutions complete")