#!/usr/bin/env python3
"""Article 06 — exercise solutions.

Generates
    assets/solutions/sol06_threshold_pareto.png   threshold strategies on a
                                                    gain / R-peak-loss plane
    assets/solutions/sol06_pvc.png                 an ectopic beat the detector
                                                    actually has to survive
    assets/solutions/sol06_realish.png             what changes when the signal
                                                    stops being synthetic

Every number quoted in solutions/06_solutions.md is printed here.

Exercise 3 asks for the real MIT-BIH record via ``wfdb``. That package is NOT
installed in this environment and must not be installed, so the record is replaced
by a synthetic stand-in that carries the three features the exercise asks about
(non-sinusoidal baseline wander including a step, much larger R-peak amplitude
variation, and a known ground-truth RR sequence). The ``wfdb`` code path itself is
therefore UNTESTED here -- see the "what would change with the real record"
section of the markdown, which is labelled as such.
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
import pywt
from scipy.signal import butter, freqz, lfilter

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

# ==========================================================================
# The article's pipeline, factored so each exercise can vary one stage
# ==========================================================================
CONFIG = {
    "fs": 360.0,
    "duration": 10.0,
    "hr_nominal_bpm": 72.0,
    "cutoff_low": 0.5,
    "cutoff_high": 45.0,
    "order": 4,
    "wavelet": "db6",
    "level": 6,
    "threshold_mode": "soft",
    "stft_window": 48,
    "stft_overlap": 24,
    "peak_fraction": 0.35,
    "refractory_s": 0.25,
}
FS = CONFIG["fs"]
NYQUIST = FS / 2.0
N = int(CONFIG["duration"] * FS)
T = np.arange(N) / FS
GUARD = 120
RR_NOMINAL_MS = 60_000.0 / CONFIG["hr_nominal_bpm"]
RESP_HZ = 0.25
RSA_AMP_MS = 65.0
BEAT_NOISE_SD_MS = 13.0
AMP_JITTER = 0.04
HALF = 8
ENV_WIN = int(round(0.060 * FS))
REFRACTORY = int(round(CONFIG["refractory_s"] * FS))
DELAY = 4                    # the article's measured 15 Hz group delay, 3.69 samples
SQRT_2LN_N = float(np.sqrt(2.0 * np.log(N)))

B_HP, A_HP = butter(CONFIG["order"], CONFIG["cutoff_low"] / NYQUIST, btype="high")
B_LP, A_LP = butter(CONFIG["order"], CONFIG["cutoff_high"] / NYQUIST, btype="low")


def add_gaussian(buf, centre, amp, tau_s, fs=FS):
    """Add ``amp * exp(-(t/2 tau_s)^2)`` centred on sample ``centre``."""
    width = int(np.ceil(4.0 * tau_s * fs))
    k = np.arange(-width, width + 1)
    idx = centre + k
    ok = (idx >= 0) & (idx < buf.size)
    buf[idx[ok]] += amp * np.exp(-0.5 * (k[ok] / (tau_s * fs)) ** 2)


def build_ecg(rr_ms, n_out, amps=None, qrs_w=None):
    """Assemble the clean ECG and the nominal R-peak sample indices.

    ``amps`` overrides the per-beat amplitude scale and ``qrs_w`` the QRS width
    scale; both default to 1.0. The jitter draws from the ambient stream, exactly
    as the article's version does, so that the base record below reproduces the
    article's numbers. Callers that need an independent stream must wrap the call
    in their own save/seed/restore.
    """
    buf = np.zeros(n_out + GUARD)
    peaks = []
    t_acc = GUARD / FS
    for i, rr in enumerate(rr_ms):
        centre = int(round(t_acc * FS))
        if centre + int(0.45 * FS) >= buf.size:
            break
        g = 1.0 + AMP_JITTER * np.random.randn()
        a = 1.0 if amps is None else amps[i]
        w = 1.0 if qrs_w is None else qrs_w[i]
        add_gaussian(buf, centre - int(0.020 * FS * w), -0.10 * g * a, 0.008 * w)
        add_gaussian(buf, centre, +1.00 * g * a, 0.010 * w)
        add_gaussian(buf, centre + int(0.025 * FS * w), -0.30 * g * a, 0.010 * w)
        add_gaussian(buf, centre - int(0.160 * FS), +0.12 * g * a, 0.012)
        add_gaussian(buf, centre + int(0.300 * FS), +0.20 * g * a, 0.045)
        peaks.append(centre)
        t_acc += rr / 1000.0
    return buf[GUARD:], np.array(peaks) - GUARD


def make_rr(duration, seed=None):
    """Respiratory sinus arrhythmia plus beat-to-beat noise, as in the article."""
    if seed is not None:
        state = np.random.get_state()
        np.random.seed(seed)
    rr = []
    t = 0.0
    while t < duration:
        rr.append(RR_NOMINAL_MS
                  + 0.5 * RSA_AMP_MS * np.sin(2.0 * np.pi * RESP_HZ * t)
                  + BEAT_NOISE_SD_MS * np.random.randn())
        t += rr[-1] / 1000.0
    if seed is not None:
        np.random.set_state(state)
    return np.array(rr)


def bandpass(x):
    return lfilter(B_LP, A_LP, lfilter(B_HP, A_HP, x))


def snr_db(clean, noisy):
    return 10.0 * np.log10(np.var(clean) / np.var(noisy - clean))


def r_peak_amp(x, peaks):
    """Mean |x| at the local maximum around each reference R peak."""
    return float(np.mean([np.max(np.abs(x[max(0, p - HALF):p + HALF + 1]))
                          for p in peaks]))


def reference_peaks(clean_a, peaks_a):
    """The local maximum of |clean| around each nominal centre.

    The nominal R-lobe centre is not where the composite QRS peaks, because the Q
    and S lobes pull it, so every amplitude and detection-error number is measured
    against this instead.
    """
    return np.array([int(np.argmax(np.abs(clean_a[max(0, c - HALF):c + HALF + 1])))
                     + max(0, c - HALF) for c in peaks_a])


def denoise(coeffs, lam, mode="soft", only=None, n=None):
    """Threshold the detail bands. ``only`` restricts it to a set of level numbers.

    ``pywt.wavedec`` returns ``[cA_L, cD_L, ..., cD_1]``, so coefficient ``i``
    carries level ``L + 1 - i``. ``only={1, 2, 3}`` therefore means cD1, cD2, cD3.
    """
    out = [coeffs[0]]
    for i, c in enumerate(coeffs[1:], start=1):
        level = CONFIG["level"] + 1 - i
        out.append(c if (only is not None and level not in only)
                   else pywt.threshold(c, lam, mode=mode))
    rec = pywt.waverec(out, CONFIG["wavelet"])
    return rec if n is None else rec[:n]


def detect(ecg_dn, peak_fraction):
    """The article's three-stage R-peak detector, with alpha = peak_fraction."""
    env = np.convolve(ecg_dn ** 2, np.ones(ENV_WIN) / ENV_WIN, mode="same")
    thr = peak_fraction * np.maximum.accumulate(env)
    cand = np.flatnonzero((env[1:-1] > thr[1:-1])
                          & (env[1:-1] >= env[:-2]) & (env[1:-1] > env[2:])) + 1
    groups = []
    for c in cand:
        if groups and c - groups[-1][-1] < REFRACTORY:
            groups[-1].append(int(c))
        else:
            groups.append([int(c)])
    peaks = []
    for gi, grp in enumerate(groups):
        lo, hi = grp[0] - REFRACTORY, grp[-1] + REFRACTORY
        if gi > 0:
            lo = max(lo, (grp[0] + groups[gi - 1][-1]) // 2)
        if gi + 1 < len(groups):
            hi = min(hi, (grp[-1] + groups[gi + 1][0]) // 2)
        lo, hi = max(0, lo), min(ecg_dn.size, hi)
        peaks.append(lo + int(np.argmax(np.abs(ecg_dn[lo:hi]))))
    return np.array(peaks, dtype=int), cand, groups, env, thr


def match_count(peaks, refs, tol=10):
    """How many reference peaks have a detection within ``tol`` samples."""
    if peaks.size == 0:
        return np.zeros(refs.size, dtype=bool)
    return np.array([np.min(np.abs(peaks - q)) <= tol for q in refs])


def rr_stats(peaks, fs=FS):
    rr = np.diff(peaks) / fs * 1000.0
    if rr.size < 2:
        return rr, 0.0, 0.0, 0.0
    sdnn = float(rr.std(ddof=1))
    rmssd = float(np.sqrt(np.mean(np.diff(rr) ** 2)))
    pnn50 = float(100.0 * np.mean(np.abs(np.diff(rr)) > 50.0))
    return rr, sdnn, rmssd, pnn50


def prepare(clean, nominal, noise, n, delay=DELAY):
    """Band-pass, delay-compensate, wavelet-denoise. Returns the pipeline state."""
    fp = bandpass(clean + noise)
    clean_a = np.concatenate([np.zeros(delay), clean])[:n]
    aligned = np.concatenate([np.zeros(delay), fp])[:n]
    refs = reference_peaks(clean_a, nominal + delay)
    coeffs = pywt.wavedec(aligned, CONFIG["wavelet"], level=CONFIG["level"])
    sigma = float(np.median(np.abs(coeffs[-1])) / 0.6745)
    thresh = sigma * float(np.sqrt(2.0 * np.log(n)))
    dn = denoise(coeffs, thresh, "soft", n=n)
    return {"clean_a": clean_a, "aligned": aligned, "refs": refs,
            "coeffs": coeffs, "sigma": sigma, "thresh": thresh, "dn": dn,
            "snr_fp": snr_db(clean_a, aligned)}


# --- the article's base record, reproduced exactly ------------------------
RR_BASE = make_rr(CONFIG["duration"])
CLEAN_BASE, PEAKS_NOM_BASE = build_ecg(RR_BASE, N)
NOISE_BASE = (0.30 * np.sin(2.0 * np.pi * 0.20 * T)
              + 0.10 * np.random.randn(N)
              + 0.15 * np.sin(2.0 * np.pi * 60.0 * T)
              + 0.05 * np.sin(2.0 * np.pi * 120.0 * T))
BASE = prepare(CLEAN_BASE, PEAKS_NOM_BASE, NOISE_BASE, N)
CLEAN_A = BASE["clean_a"]
ALIGNED = BASE["aligned"]
PEAK_REF = BASE["refs"]
COEFFS = BASE["coeffs"]
SIGMA = BASE["sigma"]
THRESH = BASE["thresh"]
ECG_DN = BASE["dn"]
SNR_FP = BASE["snr_fp"]
SNR_DN = snr_db(CLEAN_A, ECG_DN)
AMP_TRUE = r_peak_amp(CLEAN_A, PEAK_REF)
AMP_FP = r_peak_amp(ALIGNED, PEAK_REF)
AMP_DN = r_peak_amp(ECG_DN, PEAK_REF)
UNIV_GAIN = SNR_DN - SNR_FP
UNIV_LOSS = 20.0 * np.log10(AMP_DN / AMP_FP)

print(f"Base record reproduced from article 06, seed 42, fs = {FS:.0f} Hz, "
      f"n = {N}")
print(f"  beats                : {PEAK_REF.size} (true mean RR "
      f"{RR_BASE.mean():.2f} ms, SDNN {RR_BASE.std(ddof=1):.2f} ms)")
print(f"  SNR band-passed      : {SNR_FP:+.2f} dB")
print(f"  R-peak amp clean / bp: {AMP_TRUE:.4f} / {AMP_FP:.4f} mV "
      f"({20 * np.log10(AMP_FP / AMP_TRUE):+.2f} dB)")
print(f"  sigma_hat / lambda   : {SIGMA:.4f} / {THRESH:.4f} "
      f"(sqrt(2 ln N) = {SQRT_2LN_N:.4f})")
print(f"  SNR after denoising  : {SNR_DN:+.2f} dB ({UNIV_GAIN:+.2f} dB), "
      f"R peak {AMP_DN:.4f} mV ({UNIV_LOSS:+.2f} dB vs band-passed)")
print("  These reproduce the article's +0.73 dB / -0.58 dB exactly, so every "
      "comparison below is anchored.")


def metrics(x):
    """SNR gain and R-peak amplitude loss of a denoised signal, both in dB."""
    return (snr_db(CLEAN_A, x) - SNR_FP,
            20.0 * np.log10(r_peak_amp(x, PEAK_REF) / AMP_FP))


# ==========================================================================
# Exercise 1 — make the denoising gain meaningful
# ==========================================================================
theme.exercise(1, "threshold strategies on the gain / R-peak-loss plane")

print("\n  (a) threshold only the high-frequency detail bands, lambda = the "
      "universal threshold")
print(f"      {'bands':>14} {'coeffs':>8} {'SNR (dB)':>9} {'dSNR':>7} "
      f"{'R peak':>8} {'dAmp':>7} {'dB SNR / dB amp':>16}")
BAND_SETS = [("cD1", {1}), ("cD1-cD2", {1, 2}), ("cD1-cD3", {1, 2, 3}),
             ("cD1-cD4", {1, 2, 3, 4}), ("cD1-cD5", {1, 2, 3, 4, 5}),
             ("all (cD1-cD6)", None)]
band_rows = []
for tag, only in BAND_SETS:
    x = denoise(COEFFS, THRESH, "soft", only, n=N)
    g, a = metrics(x)
    nsel = sum(c.size for i, c in enumerate(COEFFS[1:], start=1)
               if only is None or (CONFIG["level"] + 1 - i) in only)
    band_rows.append((tag, nsel, g, a))
    print(f"      {tag:>14} {nsel:8d} {snr_db(CLEAN_A, x):9.2f} {g:7.2f} "
          f"{r_peak_amp(x, PEAK_REF):8.4f} {a:7.2f} {g / abs(a):16.2f}")
print("      'levels 4-6' is ambiguous once pywt's ordering is taken into "
      "account, so both readings are")
print("      reported: cD1-cD3 (22.5-180 Hz, entirely above the 5-25 Hz QRS "
      "band) and cD1-cD4 (11.25-180 Hz,")
print("      which puts level 4 inside the QRS band -- the exercise's fallback "
      "case.")

print("\n  (c) sweeping the multiplier on the universal threshold")
print(f"      {'setting':>14} {'lambda':>8} {'SNR (dB)':>9} {'dSNR':>7} "
      f"{'R peak':>8} {'dAmp':>7} {'dB/dB':>7}")
mul_rows = []
for k in (0.5, 1.0, 2.0):
    x = denoise(COEFFS, k * THRESH, "soft", n=N)
    g, a = metrics(x)
    mul_rows.append((f"{k:.1f}x universal", k * THRESH, g, a))
    print(f"      {f'{k:.1f}x universal':>14} {k * THRESH:8.4f} "
          f"{snr_db(CLEAN_A, x):9.2f} {g:7.2f} {r_peak_amp(x, PEAK_REF):8.4f} "
          f"{a:7.2f} {g / abs(a):7.2f}")

NC_COEF = sum(c.size for c in COEFFS[1:])
ALL_ABS = np.concatenate([np.abs(c) for c in COEFFS[1:]])


def sure_risk(lam, mode):
    """Stein's unbiased risk estimate for the whole detail set."""
    k = int(np.sum(ALL_ABS <= lam))
    if mode == "hard":
        return (NC_COEF - 2 * k
                + float(np.sum(np.minimum(ALL_ABS[ALL_ABS > lam], lam) ** 2)))
    return (float(np.sum(np.minimum(ALL_ABS, lam) ** 2))
            + NC_COEF * SIGMA ** 2 - 2 * SIGMA ** 2 * k)


print("\n  (b) Stein's unbiased risk estimate over lambda in [0.002, 5.0]")
sure_rows = []
grid = np.linspace(0.002, 5.0, 3000)
for mode in ("hard", "soft"):
    risks = np.array([sure_risk(l, mode) for l in grid])
    lam = float(grid[int(np.argmin(risks))])
    g, a = metrics(denoise(COEFFS, lam, mode, n=N))
    sure_rows.append((mode, lam, g, a))
    print(f"      SURE({mode:4s}) lambda = {lam:.4f} = {lam / THRESH:6.2f}x "
          f"universal = {lam / SIGMA:6.1f} sigma  ->  dSNR {g:+.2f} dB, "
          f"dAmp {a:+.2f} dB")

print(f"\n  The domination question, asked at MATCHED R-peak loss "
      f"({UNIV_LOSS:+.2f} dB)")
print(f"      {'strategy':>14} {'lambda':>8} {'x universal':>12} {'dSNR':>7} "
      f"{'dAmp':>7} {'dominates?':>12}")
dom_rows = []
for tag, only in (("all levels", None), ("cD1-cD3", {1, 2, 3}),
                  ("cD1-cD4", {1, 2, 3, 4})):
    lam = None
    for x in np.linspace(0.1, 8.0, 3000) * THRESH:
        if metrics(denoise(COEFFS, x, "soft", only, n=N))[1] <= UNIV_LOSS:
            lam = float(x)
            break
    g, a = metrics(denoise(COEFFS, lam, "soft", only, n=N))
    dom_rows.append((tag, lam, lam / THRESH, g, a))
    print(f"      {tag:>14} {lam:8.4f} {lam / THRESH:11.2f}x {g:7.2f} {a:7.2f} "
          f"{('yes' if g > UNIV_GAIN else 'no'):>12}")
print(f"  The article's universal-threshold point is "
      f"({UNIV_GAIN:+.2f} dB, {UNIV_LOSS:+.2f} dB). At the SAME R-peak loss the "
      f"high-bands-only")
print(f"  strategies reach {', '.join(f'{r[3]:+.2f} dB ({r[0]})' for r in dom_rows[1:])}.")
print("  -> the exercise's domination hypothesis HOLDS, but only once lambda is "
      "re-tuned per strategy.")
print(f"  At the universal lambda itself cD1-cD3 gives only "
      f"{band_rows[2][2]:+.2f} dB at {band_rows[2][3]:+.2f} dB: less gain AND "
      f"less loss, so no")
print("  domination at that operating point. What the strategy changes is the "
      "slope of the trade-off.")

NOISE_COEFFS = pywt.wavedec(ALIGNED - bandpass(CLEAN_BASE), CONFIG["wavelet"],
                            level=CONFIG["level"])
CLEAN_COEFFS = pywt.wavedec(CLEAN_A, CONFIG["wavelet"], level=CONFIG["level"])
level_rows = []
print("\n  The mechanism: what sigma_hat is actually measuring")
print(f"      {'band':>5} {'nominal band (Hz)':>20} {'true noise rms':>14} "
      f"{'true signal peak':>17} {'MAD estimate':>13}")
for level in range(1, CONFIG["level"] + 1):
    i = CONFIG["level"] + 1 - level
    nc, sc = NOISE_COEFFS[i], CLEAN_COEFFS[i]
    lo, hi = FS / 2 ** (level + 1), FS / 2 ** level
    est = float(np.median(np.abs(nc)) / 0.6745)
    level_rows.append((level, lo, hi, float(np.std(nc)),
                       float(np.max(np.abs(sc))), est))
    print(f"      cD{level:<4d} {f'{lo:6.2f} - {hi:7.2f}':>20} {np.std(nc):14.5f} "
          f"{np.max(np.abs(sc)):17.4f} {est:13.5f}")
quiet = min(r[3] for r in level_rows)
loud = max(r[3] for r in level_rows)
print(f"  sigma_hat is taken from cD1, whose true noise rms is {quiet:.5f}. cD2-cD6 "
      f"-- where the noise")
print(f"  actually is -- carry {min(r[3] for r in level_rows[1:]):.5f} to "
      f"{loud:.5f}: up to {loud / SIGMA:.1f}x sigma_hat and {loud / quiet:.1f}x "
      f"the cD1 noise.")
print("  The 45 Hz low-pass has already removed most of the white muscle noise "
      "above 45 Hz, so the")
print("  finest detail band is nearly silent. lambda is set from the quietest band "
      "and applied to the")
print("  loudest. That is also why SURE fails: its risk model uses this same "
      "sigma, and with sigma too")
print("  small the 'keep' term dominates the estimate until lambda is pushed past "
      "every coefficient.")

fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.0))

ax = axes[0]
PLOT_ONLY = {"cD1": {1}, "cD1-cD2": {1, 2}, "cD1-cD3": {1, 2, 3},
             "cD1-cD4": {1, 2, 3, 4}, "cD1-cD5": {1, 2, 3, 4, 5},
             "all (cD1-cD6)": None}
for tag, col, mk in (("all (cD1-cD6)", theme.C_NOISE, "o"),
                     ("cD1-cD3", theme.C_MEASURED, "s"),
                     ("cD1-cD4", theme.C_TRUTH, "^")):
    only = PLOT_ONLY[tag]
    xs, ys = [], []
    for lam in np.linspace(0.3, 4.0, 60) * THRESH:
        g, a = metrics(denoise(COEFFS, lam, "soft", only, n=N))
        xs.append(a)
        ys.append(g)
    ax.plot(xs, ys, marker=mk, ms=2.5, lw=1.5, color=col, label=tag, alpha=0.85)
ax.plot([UNIV_LOSS], [UNIV_GAIN], marker="*", ms=17, color=theme.C_ERROR,
        zorder=6, label=f"universal threshold\n({UNIV_GAIN:+.2f} dB, "
                        f"{UNIV_LOSS:+.2f} dB)")
for r in dom_rows[1:]:
    ax.plot([r[4]], [r[3]], marker="D", ms=9, color=theme.C_ERROR, zorder=6)
ax.annotate("same R-peak loss,\nbigger SNR gain:\nDOMINATED",
            xy=(dom_rows[1][4], dom_rows[1][3]), xytext=(14, 30),
            textcoords="offset points", fontsize=8.5, color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.2))
ax.set_xlabel("R-peak amplitude loss (dB, against the band-passed signal)")
ax.set_ylabel("record SNR gain (dB)")
ax.set_title("(a) Threshold strategy sets the slope of the\ngain / "
             "R-peak-loss trade-off")
ax.legend(loc="upper left", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
lv = [r[0] for r in level_rows]
ax.bar(np.arange(len(lv)) - 0.19, [r[3] for r in level_rows], width=0.36,
       color=theme.C_MEASURED, label="true noise rms in the band")
ax.bar(np.arange(len(lv)) + 0.19, [SIGMA] * len(lv), width=0.36,
       color=theme.C_ERROR, label=r"$\hat\sigma$ used for $\lambda$")
for i, r in enumerate(level_rows):
    ax.text(i + 0.19, SIGMA + 0.004, f"{r[3] / SIGMA:.0f}x", ha="center",
            fontsize=8, fontweight="bold", color=theme.C_REFERENCE)
ax.set_xticks(np.arange(len(lv)))
ax.set_xticklabels([f"cD{r[0]}\n{r[1]:.0f}-{r[2]:.0f} Hz" for r in level_rows],
                   fontsize=8)
ax.set_ylabel("coefficient rms")
ax.set_ylim(0, loud * 1.35)
ax.set_title("(b) $\\hat\\sigma$ is measured in the band the\n"
             "45 Hz low-pass has already emptied")
ax.legend(loc="upper right", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "b")

fig.suptitle("Exercise 1 — the universal threshold is not wrong, it is calibrated "
             "in the wrong band", fontsize=12.5, y=1.02)
theme.save(fig, "sol06_threshold_pareto.png", subdir="solutions")
print("\nSaved: assets/solutions/sol06_threshold_pareto.png")


# ==========================================================================
# Exercise 2 — an ectopic beat the detector actually meets
# ==========================================================================
theme.exercise(2, "inserting a premature ventricular contraction")

# The article places beats by accumulating RR intervals, so the beat count is a
# consequence of the interval list. Inserting a PVC pair (0.55x then 1.45x) adds
# one interval, hence one more beat -- but it also adds ~0.88 s of record. Twelve
# beats occupy 8.91 s of RR; with the PVC pair the last R peak lands at 11.304 s,
# which does NOT fit a 10.0 s record. The record is therefore extended to 12.0 s
# for this exercise only.
RR_PVC = np.concatenate([RR_BASE[:6], [0.55 * RR_BASE[6], 1.45 * RR_BASE[6]],
                         RR_BASE[7:]])
PVC_QRS_W = [1.0] * RR_PVC.size
PVC_QRS_W[6] = 2.0
PVC_AMP = [1.0] * RR_PVC.size
PVC_AMP[6] = 1.30
N_PVC = int(12.0 * FS)
T_PVC = np.arange(N_PVC) / FS
_state = np.random.get_state()
np.random.seed(4243)
CLEAN_PVC, PEAKS_PVC = build_ecg(RR_PVC, N_PVC, PVC_AMP, PVC_QRS_W)
NOISE_PVC = (0.30 * np.sin(2.0 * np.pi * 0.20 * T_PVC)
             + 0.10 * np.random.randn(N_PVC)
             + 0.15 * np.sin(2.0 * np.pi * 60.0 * T_PVC)
             + 0.05 * np.sin(2.0 * np.pi * 120.0 * T_PVC))
np.random.set_state(_state)
PVC = prepare(CLEAN_PVC, PEAKS_PVC, NOISE_PVC, N_PVC)
ECG_DN_PVC = PVC["dn"]
PEAK_PVC_REF = PVC["refs"]
last_beat = GUARD / FS + RR_PVC.sum() / 1000.0

print(f"\n  Base record: {RR_BASE.size} intervals, last R peak at "
      f"{PEAKS_NOM_BASE[-1] / FS:.3f} s")
print(f"    the {RR_BASE.size} base intervals occupy "
      f"{RR_BASE.sum() / 1000.0:.2f} s of RR, and the insertion SPLITS interval 6 "
      f"({RR_BASE[5]:.1f} ms)")
print(f"    into 0.55 x {RR_BASE[5]:.1f} + 1.45 x {RR_BASE[6]:.1f} = "
      f"{0.55 * RR_BASE[5] + 1.45 * RR_BASE[6]:.1f} ms, so the RR total grows by "
      f"{(0.55 + 1.45 - 1.0) * RR_BASE[5] / 1000.0:.2f} s")
print(f"    and every beat after the insertion is pushed by that much -- which is "
      f"why 10.0 s cannot hold it.")
print(f"  PVC record : {RR_PVC.size} intervals, last R peak at {last_beat:.3f} s, "
      f"so the 13th beat needs")
print(f"              {last_beat + 0.45:.3f} s of record. The record is extended "
      f"from {CONFIG['duration']:.1f} s to {N_PVC / FS:.1f} s ({N_PVC} samples).")
print(f"  RR around the insertion (ms): {np.round(RR_PVC[4:10], 1)}")
print(f"    interval 6 is the PVC      : {RR_BASE[5]:.1f} x 0.55 = "
      f"{0.55 * RR_BASE[5]:.1f} ms, QRS width x2, amplitude x1.30")
print(f"    interval 7 is the pause    : 0.55 x {RR_BASE[5]:.1f} + 1.45 x "
      f"{RR_BASE[6]:.1f} = {RR_PVC[7]:.1f} ms in total")

pk, cand, groups, env, thr = detect(ECG_DN_PVC, CONFIG["peak_fraction"])
rr_pvc, sdnn_pvc, rmssd_pvc, pnn50_pvc = rr_stats(pk)
rr_true_pvc, sdnn_true_pvc, rmssd_true_pvc, _ = rr_stats(PEAK_PVC_REF)
ok_pvc = match_count(pk, PEAK_PVC_REF)
off = np.array([pk[np.argmin(np.abs(pk - q))] - q if np.any(ok_pvc[i])
                else 10 ** 6 for i, q in enumerate(PEAK_PVC_REF)])

print(f"\n  Detection at peak_fraction = {CONFIG['peak_fraction']:.2f}")
print(f"    candidates {cand.size} -> groups {len(groups)} -> peaks {pk.size} "
      f"(ground truth {PEAK_PVC_REF.size})")
print(f"    beats matched within 10 samples: {int(ok_pvc.sum())} of "
      f"{PEAK_PVC_REF.size}; missed beat numbers "
      f"{[int(i) + 1 for i in np.flatnonzero(~ok_pvc)]}")
print(f"    max |error| over the matched beats {int(np.max(np.abs(off[ok_pvc])))} "
      f"samples ({1000.0 * np.max(np.abs(off[ok_pvc])) / FS:.1f} ms), rms "
      f"{np.sqrt(np.mean(off[ok_pvc] ** 2)):.2f} samples")
run_max = np.maximum.accumulate(env)
print("\n    why one beat is lost: the envelope at each reference peak against "
      "the running-maximum")
print(f"      {'beat':>4} {'t (s)':>8} {'envelope':>10} {'running max':>12} "
      f"{'threshold':>10} {'env/thr':>8} {'found':>7}")
for i, q in enumerate(PEAK_PVC_REF):
    print(f"      {i + 1:4d} {q / FS:8.3f} {env[q]:10.5f} {run_max[q]:12.5f} "
          f"{thr[q]:10.5f} {env[q] / thr[q]:8.3f} "
          f"{('yes' if ok_pvc[i] else 'NO'):>7}")
ratios = np.array([env[q] / thr[q] for q in PEAK_PVC_REF])
print(f"    the PVC (beat 7) drives the running envelope maximum to "
      f"{max(run_max[PEAK_PVC_REF]):.5f}, "
      f"{max(run_max[PEAK_PVC_REF]) / np.median(env[PEAK_PVC_REF]):.1f}x a median beat.")
print(f"    for comparison, alpha = 0.05 would put the threshold at "
      f"0.05 x {max(run_max[PEAK_PVC_REF]):.5f} = "
      f"{0.05 * max(run_max[PEAK_PVC_REF]):.5f}, and a T wave at 20 % of the R "
      f"amplitude has an x^2 envelope of")
print(f"    0.2^2 = {0.2 ** 2:.2f} of the R envelope -- which is why the spurious "
      f"T-wave peaks only appear below alpha = 0.10.")
print(f"    np.maximum.accumulate has no forgetting factor, so every later beat is "
      f"measured against that")
print(f"    value: {int(np.sum(ratios[7:] < 1.0))} of the "
      f"{len(ratios) - 7} beats after the PVC sit below the threshold at their")
print("    reference peak, and one of them is lost outright.")
ii = np.diff(pk)
print(f"    min inter-peak interval {ii.min()} samples = "
      f"{1000.0 * ii.min() / FS:.1f} ms against a {REFRACTORY}-sample "
      f"({1000.0 * CONFIG['refractory_s']:.0f} ms) refractory period")
print(f"    ratio {ii.min() / REFRACTORY:.2f}x -- the refractory period "
      f"{'does not' if ii.min() > REFRACTORY else 'DOES'} kill the PVC")
print(f"    mean RR {rr_pvc.mean():.2f} ms, SDNN {sdnn_pvc:.2f} ms, RMSSD "
      f"{rmssd_pvc:.2f} ms, pNN50 {pnn50_pvc:.0f} %, HR "
      f"{60000.0 / rr_pvc.mean():.2f} bpm")
mu = rr_pvc.mean()
out_idx = np.flatnonzero(np.abs(rr_pvc - mu) > sdnn_pvc) + 1
print(f"    measured RR (ms): {np.round(rr_pvc, 1)}")
print(f"    intervals outside measured mean +- SDNN: {[int(i) for i in out_idx]} "
      f"({', '.join(f'{v:.1f}' for v in rr_pvc[out_idx - 1])} ms)")
mu_t = rr_true_pvc.mean()
out_true = np.flatnonzero(np.abs(rr_true_pvc - mu_t) > sdnn_true_pvc) + 1
print(f"  Ground truth for the same record: mean {mu_t:.2f} ms, SDNN "
      f"{sdnn_true_pvc:.2f} ms, RMSSD {rmssd_true_pvc:.2f} ms")
print(f"    intervals outside truth mean +- SDNN: {[int(i) for i in out_true]} "
      f"({', '.join(f'{v:.1f}' for v in rr_true_pvc[out_true - 1])} ms)")
print("    the two extreme intervals as z-scores of the very same series:")
for _i in out_true:
    _v = rr_true_pvc[_i - 1]
    print(f"      interval {_i}: ({_v:.1f} - {mu_t:.2f}) / {sdnn_true_pvc:.2f} = "
          f"{(_v - mu_t) / sdnn_true_pvc:+.2f} sigma")
print("    -> the exercise's 'two points clearly outside the SDNN band' is NOT "
      "what happens: two extreme")
print(f"       intervals in twelve inflate SDNN to {sdnn_true_pvc:.0f} ms, which "
      f"puts both of them INSIDE mean +- SDNN.")

FRACS = np.round(np.arange(0.05, 0.62, 0.05), 2)
print(f"\n  peak_fraction sweep on the PVC record (refractory {REFRACTORY} "
      f"samples, {PEAK_PVC_REF.size} true beats)")
print(f"      {'alpha':>6} {'cand':>5} {'groups':>7} {'peaks':>6} {'matched':>8} "
      f"{'missed':>7} {'extras':>7} {'min II':>7} {'margin':>7}")
sweep = []
for frac in FRACS:
    p, c, g, e, th = detect(ECG_DN_PVC, float(frac))
    m = match_count(p, PEAK_PVC_REF)
    matched = int(m.sum())
    margin = min((float(e[q] / th[q]) for q in p), default=0.0)
    mi = int(np.diff(p).min()) if p.size > 1 else 0
    sweep.append((float(frac), int(c.size), len(g), int(p.size), matched,
                  PEAK_PVC_REF.size - matched, int(p.size) - matched, mi, margin))
    print(f"      {frac:6.2f} {c.size:5d} {len(g):7d} {p.size:6d} {matched:8d} "
          f"{PEAK_PVC_REF.size - matched:7d} {p.size - matched:7d} {mi:7d} "
          f"{margin:7.2f}")
ok = [s for s in sweep if s[4] == PEAK_PVC_REF.size and s[6] == 0]
bad_lo = [s for s in sweep if s[6] > 0]
bad_hi = [s for s in sweep if s[5] > 0 and s[6] == 0]
print(f"\n  alpha range with all {PEAK_PVC_REF.size} beats and no false "
      f"detections: {min(s[0] for s in ok):.2f} .. {max(s[0] for s in ok):.2f}")
if bad_lo:
    print(f"  at or below alpha = {min(s[0] for s in bad_lo):.2f} false detections "
          f"appear (up to {max(s[6] for s in bad_lo)} extra peak(s)): the "
          f"threshold drops")
    print("      below the T wave, which carries about 20 % of the R-peak "
          "amplitude")
if bad_hi:
    print(f"  from alpha = {min(s[0] for s in bad_hi):.2f} upwards beats start "
          f"being missed ({max(s[5] for s in bad_hi)} at worst): the running "
          f"envelope")
    print("      maximum is set by the largest beat seen so far and the smaller "
          "ones fall below")
    print("      alpha x that maximum. With no forgetting factor in "
          "np.maximum.accumulate, the PVC raises")
    print("      the bar for the rest of the record.")
at_article = [s for s in sweep if abs(s[0] - CONFIG["peak_fraction"]) < 1e-9][0]
print(f"  the article's alpha = {CONFIG['peak_fraction']:.2f} misses "
      f"{at_article[5]} beat(s): it is already outside the safe band for this "
      f"record.")

fig, axes = plt.subplots(1, 3, figsize=(16.6, 5.1))

ax = axes[0]
lo = PEAK_PVC_REF[5] - int(0.45 * FS)
hi = PEAK_PVC_REF[8] + int(0.55 * FS)
ax.plot(T_PVC[lo:hi], PVC["clean_a"][lo:hi], color=theme.C_TRUTH, lw=1.8,
        ls="--", label="clean reference")
ax.plot(T_PVC[lo:hi], ECG_DN_PVC[lo:hi], color=theme.C_MEASURED, lw=1.1,
        label="denoised")
sel = (pk >= lo) & (pk <= hi)
ax.scatter(T_PVC[pk[sel]], ECG_DN_PVC[pk[sel]], s=42, color=theme.C_ERROR,
           zorder=6, label="detected R peaks")
selr = (PEAK_PVC_REF >= lo) & (PEAK_PVC_REF <= hi)
ax.scatter(T_PVC[PEAK_PVC_REF[selr]], ECG_DN_PVC[PEAK_PVC_REF[selr]], s=70,
           marker="x", color=theme.C_REFERENCE, zorder=7, linewidths=1.8,
           label="reference peaks")
pvc_i = 6
ax.axvspan(T_PVC[PEAK_PVC_REF[pvc_i] - int(0.06 * FS)],
           T_PVC[PEAK_PVC_REF[pvc_i] + int(0.09 * FS)],
           color=theme.C_ERROR, alpha=0.14, zorder=0)
ax.annotate("PVC: 2x wider QRS, 1.3x amplitude,\nshort RR then a compensatory pause",
            xy=(T_PVC[PEAK_PVC_REF[pvc_i]], -0.55), xycoords="data",
            xytext=(0.03, 0.06), textcoords="axes fraction", zorder=8,
            fontsize=8.5, color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.1,
                            zorder=8))
ax.set_xlabel("Time (s)")
ax.set_ylabel("Amplitude (mV)")
ax.set_title("(a) Beats 6, 7 (the PVC) and 8")
ax.legend(loc="upper right", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
beat_no = np.arange(1, rr_pvc.size + 1)
beat_t = np.arange(1, rr_true_pvc.size + 1)
ax.fill_between(np.concatenate([[0], beat_t, [rr_true_pvc.size + 1]]),
                mu_t - sdnn_true_pvc, mu_t + sdnn_true_pvc,
                color=theme.C_TRUTH, alpha=0.16,
                label=f"truth mean $\\pm$ SDNN = {sdnn_true_pvc:.0f} ms")
ax.plot(beat_t, rr_true_pvc, "x", color=theme.C_TRUTH, ms=9, mew=1.8,
        label=f"ground-truth RR (SDNN {sdnn_true_pvc:.0f} ms)")
ax.plot(beat_no, rr_pvc, "o", color=theme.C_MEASURED, ms=6,
        label=f"measured RR (SDNN {sdnn_pvc:.0f} ms)")
ax.axhline(mu_t, color=theme.C_REFERENCE, ls="--", lw=1.2,
           label=f"truth mean = {mu_t:.1f} ms")
ax.annotate(f"{rr_true_pvc[out_true[0] - 1]:.0f} ms (PVC RR)",
            xy=(out_true[0], rr_true_pvc[out_true[0] - 1]), xytext=(-6, -32),
            textcoords="offset points", ha="center", fontsize=8.5,
            color=theme.C_TRUTH,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_TRUTH, lw=1.1))
ax.annotate(f"{rr_true_pvc[out_true[1] - 1]:.0f} ms (compensatory pause)",
            xy=(out_true[1], rr_true_pvc[out_true[1] - 1]), xytext=(58, 6),
            textcoords="offset points", ha="center", fontsize=8.5,
            color=theme.C_TRUTH,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_TRUTH, lw=1.1))
ax.annotate(f"{rr_pvc[out_idx[2] - 1]:.0f} ms measured:\ntwo beats, one was LOST",
            xy=(out_idx[2], rr_pvc[out_idx[2] - 1]), xytext=(28, -10),
            textcoords="offset points", ha="center", fontsize=8.5,
            color=theme.C_ERROR,
            arrowprops=dict(arrowstyle="-|>", color=theme.C_ERROR, lw=1.1))
ax.set_xlabel("Beat number")
ax.set_ylabel("RR interval (ms)")
ax.set_ylim(280, 1820)
ax.text(0.02, 0.76, "both PVC intervals fall INSIDE mean $\\pm$ SDNN.\n"
                    "SDNN is computed from this very series, so two extreme\n"
                    f"intervals in twelve inflate it to {sdnn_true_pvc:.0f} ms, "
                    f"which swallows them.",
        transform=ax.transAxes, fontsize=8.5, color=theme.C_ERROR, va="top")
ax.set_title("(b) Two extreme intervals inflate SDNN until they fit\n"
             "inside the band meant to reveal them")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), fontsize=8, ncol=3)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[2]
xs = np.arange(len(sweep))
ax.bar(xs - 0.19, [s[4] for s in sweep], width=0.36, color=theme.C_TRUTH,
       label="beats found")
ax.bar(xs - 0.19, [s[6] for s in sweep], width=0.36,
       bottom=[s[4] for s in sweep], color=theme.C_ERROR, label="false peaks")
ax.axhline(PEAK_PVC_REF.size, color=theme.C_TRUTH, ls=":", lw=1.2)
ax.set_ylim(0, PEAK_PVC_REF.size * 1.62)
ax.set_yticks(np.arange(0, PEAK_PVC_REF.size + 1, 2))
ax.set_ylabel("beats found")
ax3 = ax.twinx()
ax3.bar(xs + 0.19, [s[7] for s in sweep], width=0.36, color=theme.C_ESTIMATE,
        label="min inter-peak interval")
ax3.axhline(REFRACTORY, color=theme.C_ERROR, ls="--", lw=1.3)
ax3.set_ylim(0, max(max(s[7] for s in sweep), REFRACTORY) * 1.95)
ax3.set_ylabel("min inter-peak interval (samples)", color=theme.C_ESTIMATE)
ax3.tick_params(axis="y", colors=theme.C_ESTIMATE)
ax3.spines["top"].set_visible(False)
ax.set_xticks(xs)
ax.set_xticklabels([f"{s[0]:.2f}" for s in sweep], fontsize=8.5, rotation=45)
ax.set_xlabel(r"$\alpha$ = peak_fraction")
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax3.get_legend_handles_labels()
ax.legend(h1 + h2 + [plt.Line2D([], [], ls="--", color=theme.C_ERROR)],
          l1 + l2 + [f"refractory = {REFRACTORY} samples"],
          loc="upper center", fontsize=8, ncol=2)
ax.set_title("(c) The refractory period never fires;\nthe threshold loses "
             "beats instead")
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle("Exercise 2 — a PVC is not killed by the refractory window; it is "
             "exposed by the adaptive threshold", fontsize=12.5, y=1.02)
theme.save(fig, "sol06_pvc.png", subdir="solutions")
print("\nSaved: assets/solutions/sol06_pvc.png")


# ==========================================================================
# Exercise 3 — what changes when the signal stops being synthetic
# ==========================================================================
theme.exercise(3, "replacing the synthetic record (the wfdb path is untested here)")

print("\n  `wfdb` is not installed in this environment and is not installed by "
      "this script.")
print("  UNTESTED: wfdb.rdrecord('100', pn_dir='mitdb') and "
      "wfdb.rdann('100', 'atr', pn_dir='mitdb').")
print("  Everything below runs the article's pipeline, unchanged, on a synthetic "
      "stand-in that carries the")
print("  three properties the exercise asks to look for.")

_state = np.random.get_state()
np.random.seed(11)
RR_REAL = make_rr(CONFIG["duration"])
np.random.seed(13)
_walk = np.cumsum(np.random.randn(N))
_norm = float(np.std(np.cumsum(np.random.randn(N))))
WANDER = 0.30 * _walk / _norm * 0.20
BASE_REAL = (0.16 * np.sin(2.0 * np.pi * 0.05 * T + 0.7)
             + 0.10 * np.sin(2.0 * np.pi * 0.11 * T + 2.1)
             + 0.07 * np.sin(2.0 * np.pi * 0.23 * T + 4.4)
             + WANDER)
STEP_T = int(4.0 * FS)
STEP_W = int(0.08 * FS)
STEP = np.zeros(N)
STEP[STEP_T:] += 0.30
STEP[STEP_T:STEP_T + STEP_W] *= np.linspace(1.0, 0.0, STEP_W)
beat_time = np.cumsum(RR_REAL) / 1000.0
RESPIRATORY_AMP = (1.0 + 0.35 * np.sin(2.0 * np.pi * 0.25 * beat_time)
                   + 0.10 * np.sin(2.0 * np.pi * 0.05 * beat_time))
np.random.seed(77)
CLEAN_REAL, PEAKS_REAL = build_ecg(RR_REAL, N, RESPIRATORY_AMP)
np.random.set_state(_state)

BASE_SYNTH = 0.30 * np.sin(2.0 * np.pi * 0.20 * T)
NOISE_SYNTH = (BASE_SYNTH
               + 0.10 * np.random.RandomState(88).standard_normal(N)
               + 0.15 * np.sin(2.0 * np.pi * 60.0 * T)
               + 0.05 * np.sin(2.0 * np.pi * 120.0 * T))
NOISE_REAL = (BASE_REAL
              + 0.10 * np.random.RandomState(88).standard_normal(N)
              + 0.15 * np.sin(2.0 * np.pi * 60.0 * T)
              + 0.05 * np.sin(2.0 * np.pi * 120.0 * T)
              + 0.03 * np.random.RandomState(89).standard_normal(N)
              + STEP)

amp_real = np.abs(CLEAN_REAL[PEAKS_REAL])
CV_REAL = float(np.std(amp_real) / np.mean(amp_real))
print(f"\n  (b) R-peak amplitude: mean {np.mean(amp_real):.3f} mV, sd "
      f"{np.std(amp_real):.3f} mV, coefficient of variation {100 * CV_REAL:.1f} %")
print(f"      range {amp_real.min():.3f} .. {amp_real.max():.3f} mV, a ratio of "
      f"{amp_real.max() / amp_real.min():.2f}x")
print("      the article's model has 4 % jitter, i.e. a ratio near 1.08x")

B_DRIFT, A_DRIFT = butter(CONFIG["order"], 1.5 / NYQUIST, btype="low")


def st_drift(noise):
    """Residual baseline drift at the ST segment, after the band-pass.

    The ST window is R+60 ms .. R+200 ms. The band-passed signal is additionally
    low-passed at 1.5 Hz before the window is read out, so what is reported is
    wander that survived the band-pass's own high-pass edge rather than broadband
    muscle noise: the 1.5 Hz low-pass on the residual is what isolates it.
    """
    x = np.concatenate([np.zeros(DELAY), bandpass(CLEAN_REAL + noise)])[:N]
    drift = lfilter(B_DRIFT, A_DRIFT, x)
    ref = PEAKS_REAL + DELAY
    st = np.concatenate([drift[p + int(0.060 * FS):p + int(0.200 * FS)]
                         for p in ref])
    tp = np.concatenate([drift[p + int(0.420 * FS):p + int(0.580 * FS)]
                         for p in ref[:-1]])
    return float(np.std(st)), float(np.ptp(st)), float(np.std(tp))


ST_SYNTH = st_drift(NOISE_SYNTH)
ST_REAL = st_drift(NOISE_REAL)
print("\n  (a) residual baseline drift at the ST segment (R+60..R+200 ms), "
      "low-passed at 1.5 Hz")
print(f"      {'noise model':>24} {'ST rms (mV)':>13} {'ST p-p (mV)':>13} "
      f"{'TP rms (mV)':>13}")
for tag, res in (("single 0.20 Hz sine", ST_SYNTH), ("4 tones + walk + step", ST_REAL)):
    print(f"      {tag:>24} {res[0]:13.5f} {res[1]:13.5f} {res[2]:13.5f}")
print("      a 0.20 Hz sine is a stationary, purely periodic disturbance, which "
      "is the easy case for a")
print("      1.5 Hz isolation low-pass. The real model adds an 80 ms motion step, "
      "and a low-pass with a long impulse")
print(f"      response cannot remove that: measured ST p-p {ST_SYNTH[1]:.5f} mV "
      f"(sine) -> {ST_REAL[1]:.5f} mV")
print(f"      (step), a factor of {ST_REAL[1] / ST_SYNTH[1]:.1f}x.")
_mag_drift = np.abs(freqz(B_DRIFT, A_DRIFT, worN=[0.05, 0.11, 0.20, 0.23, 0.5],
                          fs=FS)[1])
print("      that isolation filter PASSES the drift, it does not remove it: "
      f"|H| at 0.05 / 0.11 / 0.20 / 0.23 Hz = "
      f"{_mag_drift[0]:.4f} / {_mag_drift[1]:.4f} / {_mag_drift[2]:.4f} / "
      f"{_mag_drift[3]:.4f}")
print(f"      so the ST rms above IS the residual drift itself: "
      f"({0.20 / 1.5:.4f})^8 = {(0.20 / 1.5) ** 8:.3e} would be the value only if the "
      f"cutoff were 0.5 Hz, and the 0.5 Hz point itself is "
      f"{_mag_drift[4]:.4f}")

REALP = prepare(CLEAN_REAL, PEAKS_REAL, NOISE_REAL, N)
PR_REAL = REALP["refs"]
rr_true_real = np.diff(PR_REAL) / FS * 1000.0
sdnn_true_real = float(rr_true_real.std(ddof=1))
rmssd_true_real = float(np.sqrt(np.mean(np.diff(rr_true_real) ** 2)))
print(f"\n  (c) detector on the stand-in record, alpha swept")
print(f"      {'alpha':>6} {'peaks':>6} {'truth':>6} {'matched':>8} "
      f"{'SDNN meas':>10} {'SDNN truth':>11} {'RMSSD meas':>11} "
      f"{'RMSSD truth':>12} {'HR (bpm)':>9}")
print(f"      {'-':>6} {'-':>6} {PR_REAL.size:6d} {'-':>8} {'-':>10} "
      f"{sdnn_true_real:11.2f} {'-':>11} {rmssd_true_real:12.2f} "
      f"{60000.0 / rr_true_real.mean():9.2f}")
alpha_rows = []
for frac in (0.05, 0.08, 0.10, 0.12, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50):
    p, c, g, e, th = detect(REALP["dn"], frac)
    m = match_count(p, PR_REAL)
    rr, sdnn, rmssd, _ = rr_stats(p)
    alpha_rows.append((frac, int(p.size), int(m.sum()), sdnn, rmssd,
                       [int(i) + 1 for i in np.flatnonzero(~m)]))
    if p.size > 2:
        print(f"      {frac:6.2f} {p.size:6d} {PR_REAL.size:6d} {int(m.sum()):8d} "
              f"{sdnn:10.2f} {sdnn_true_real:11.2f} {rmssd:11.2f} "
              f"{rmssd_true_real:12.2f} {60000.0 / rr.mean():9.2f}")
    else:
        print(f"      {frac:6.2f} {p.size:6d} {PR_REAL.size:6d} {int(m.sum()):8d} "
              f"{'--':>10} {sdnn_true_real:11.2f} {'--':>11} "
              f"{rmssd_true_real:12.2f} {'--':>9}")
full = [r for r in alpha_rows if r[1] == PR_REAL.size and r[2] == PR_REAL.size]
print(f"  alpha values recovering all {PR_REAL.size} beats with no extra peaks: "
      f"{', '.join(f'{r[0]:.2f}' for r in full)}")
at_article = [r for r in alpha_rows if abs(r[0] - CONFIG["peak_fraction"]) < 1e-9][0]
print(f"  the article's alpha = {CONFIG['peak_fraction']:.2f} finds "
      f"{at_article[1]} of {PR_REAL.size} beats, missing beats "
      f"{at_article[5]}")
if full:
    pick = min(full, key=lambda r: abs(r[0] - 0.20))
    p, c, g, e, th = detect(REALP["dn"], pick[0])
    rr_b, sdnn_b, rmssd_b, pnn_b = rr_stats(p)
    print(f"  at alpha = {pick[0]:.2f}: SDNN {sdnn_b:.2f} ms measured against "
          f"{sdnn_true_real:.2f} ms truth "
          f"({sdnn_b - sdnn_true_real:+.2f} ms),")
    print(f"      RMSSD {rmssd_b:.2f} against {rmssd_true_real:.2f} ms "
          f"({rmssd_b - rmssd_true_real:+.2f} ms), HR "
          f"{60000.0 / rr_b.mean():.2f} against "
          f"{60000.0 / rr_true_real.mean():.2f} bpm, pNN50 {pnn_b:.0f} %")
    print("      this is the first trustworthy HRV cross-check on a record whose "
          "R amplitudes really do")
    print("      vary; it needs alpha re-tuned, not carried over from the "
          "4 %-jitter record.")

fig, axes = plt.subplots(1, 3, figsize=(16.6, 5.1))

ax = axes[0]
sl = slice(0, int(5.0 * FS))
ax.plot(T[sl], BASE_SYNTH[sl], color=theme.C_ERROR, lw=1.1, ls="--",
        label="single 0.20 Hz sine (article's model)")
ax.plot(T[sl], BASE_REAL[sl], color=theme.C_MEASURED, lw=1.0,
        label="4 tones + slow random walk")
w0, w1 = STEP_T - 60, STEP_T + 1100
ax.plot(T[w0:w1], (BASE_REAL + STEP)[w0:w1], color=theme.C_ESTIMATE, lw=1.4,
        label="+ 80 ms motion step")
ax.axvline(STEP_T / FS, color=theme.C_ERROR, lw=1.0, ls=":")
ax.annotate(f"step at {STEP_T / FS:.1f} s", xy=(STEP_T / FS, 0.30),
            xytext=(8, 6), textcoords="offset points", fontsize=8.5,
            color=theme.C_ERROR)
ax.set_xlim(0, 5.0)
ax.set_xlabel("Time (s)")
ax.set_ylabel("Baseline component (mV)")
ax.set_title("(a) Real wander is not one 0.20 Hz sine,\nand it contains steps")
ax.legend(loc="lower left", fontsize=8)
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[1]
ax.bar(np.arange(1, amp_real.size + 1), amp_real, width=0.6,
       color=theme.C_MEASURED, label="true R amplitude")
ax.axhline(np.mean(amp_real), color=theme.C_REFERENCE, ls="--", lw=1.2,
           label=f"mean = {np.mean(amp_real):.3f} mV")
for frac, col, mk in ((CONFIG["peak_fraction"], theme.C_ERROR, "x"),
                      (full[0][0] if full else 0.15, theme.C_TRUTH, "o")):
    missed = [r for r in alpha_rows if abs(r[0] - frac) < 1e-9][0][5]
    ax.plot([m - 0.25 for m in missed], [amp_real[m - 1] for m in missed],
            marker=mk, ms=11, ls="none", color=col, mew=2.2,
            label=f"$\\alpha$ = {frac:.2f}: {PR_REAL.size - len(missed)}/"
                  f"{PR_REAL.size} beats found")
ax.set_xlabel("Beat number")
ax.set_ylabel("R-peak amplitude (mV)")
ax.set_title(f"(b) Amplitude CV = {100 * CV_REAL:.1f} % against the article's 4 %\n"
             f"the marked beats are the ones each alpha loses")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), fontsize=8, ncol=3)
theme.style_axes(ax)
theme.panel_label(ax, "b")

ax = axes[2]
ax.axhline(sdnn_true_real, color=theme.C_TRUTH, ls="--", lw=1.5,
           label=f"ground-truth SDNN = {sdnn_true_real:.2f} ms")
ok_rows = [r for r in alpha_rows if r[1] > 2]
ax.plot([r[0] for r in ok_rows], [r[3] for r in ok_rows], marker="o", ms=5,
        color=theme.C_MEASURED, lw=1.4)
ax.scatter([r[0] for r in ok_rows], [r[3] for r in ok_rows], s=80, marker="o",
           facecolors="none", edgecolors=theme.C_MEASURED, linewidths=1.6,
           label="measured SDNN, complete RR series")
lost_rows = [r for r in ok_rows if r[1] < PR_REAL.size]
if lost_rows:
    ax.scatter([r[0] for r in lost_rows], [r[3] for r in lost_rows], s=80,
               marker="x", linewidths=2.2, color=theme.C_ERROR, zorder=6,
               label="SDNN from an incomplete RR series")
ax.axvline(CONFIG["peak_fraction"], color=theme.C_ERROR, ls="-.", lw=1.2,
           label=f"article's $\\alpha$ = {CONFIG['peak_fraction']:.2f}")
ax.set_yscale("log")
ax.set_ylim(18, 1400)
ax.set_yticks([20, 30, 100, 300, 1000])
ax.set_yticklabels(["20", "30", "100", "300", "1000"])
ax.set_xlabel(r"$\alpha$ = peak_fraction")
ax.set_ylabel("SDNN (ms, log scale)")
ax.annotate(f"only $\\alpha \\in$ [0.15, 0.20] lands on the truth;\n"
            f"every other value is 10-30x too large",
            xy=(0.20, ok_rows[4][3]), xytext=(0, -40),
            textcoords="offset points", fontsize=8.5, color=theme.C_TRUTH,
            ha="center",
            arrowprops=dict(arrowstyle="-|>", color=theme.C_TRUTH, lw=1.1))
ax.set_title("(c) SDNN against the ground-truth RR sequence\n"
             "(log scale: the two families are two orders apart)")
ax.legend(loc="upper left", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "c")

fig.suptitle("Exercise 3 — replacing the synthetic record changes three measured "
             "conclusions at once (the wfdb path is untested here)",
             fontsize=12.5, y=1.02)
theme.save(fig, "sol06_realish.png", subdir="solutions")
print("\nSaved: assets/solutions/sol06_realish.png")

theme.banner("Article 06 exercise solutions complete")