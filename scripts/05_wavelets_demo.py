#!/usr/bin/env python3
"""Article 05 — Advanced wavelet techniques: threshold denoising and packets.

Generates
    assets/fig05_denoising.png   hard vs. soft thresholding, coefficient level
    assets/fig05_wp.png          why wavelet packets beat the plain DWT

The scientific point this script has to get right
-----------------------------------------------
Wavelet denoising separates signal from noise by the fact that *signal*
coefficients are few and large while *noise* coefficients are many and small.
Hard thresholding deletes everything below lambda; soft thresholding deletes the
same coefficients but also shrinks the survivors by lambda. The two therefore
differ **only** in what they do to coefficients that exceed lambda.

That makes the demonstration fragile in a way that is easy to miss. If the
threshold exceeds every detail coefficient, both methods delete the entire
detail subband and the two reconstructions come out bit-identical — while the
code still "works" and the SNR still prints a plausible-looking number. Two
things have to be right for the demonstration to be real:

1. ``sigma`` must be estimated from a **detail** band that is dominated by
   noise. ``pywt.wavedec`` returns ``[cA_L, cD1, cD2, ..., cDL]``, so
   ``coeffs[-1]`` is cA_L — the coarsest *approximation*, which is exactly
   where the signal lives. The MAD estimator assumes a noise-dominated sample;
   applied to cA_L it is not measuring noise at all. ``coeffs[1]`` (cD1) is the
   textbook choice and is what this script uses.
2. The signal has to put energy *into the detail bands*. A stationary single
   tone does not: at level 5 all of it lands in cA5 and every detail band is
   pure noise, so any universal threshold correctly deletes 100 % of them and
   hard and soft become indistinguishable. ``estimator_check()`` below runs that
   failure case explicitly and prints ``max|hard - soft| = 0.0``, so the
   article can show rather than assert what went wrong.

The test signal is therefore transient-rich, which is also the class of signal
wavelet denoising is actually used on: a slow baseline, a step, a low-frequency
bump and three localised damped bursts at 80, 180 and 340 Hz. Those bursts put
surviving coefficients in all five detail bands.

SNR reporting
-------------
``NSNR = 10 log10(var(clean) / MSE)`` is the Donoho-Johnstone convention, and it
mixes two very different error sources: the noise that survived the threshold and
the deterministic bias the threshold introduced. Because the injected noise is
known exactly, the error is projected onto it and the two are reported
separately, so "soft thresholding is worse" can be attributed correctly.

Run from the repository root:
    python3.10 scripts/05_wavelets_demo.py
"""
from __future__ import annotations

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
import pywt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

# ==========================================================================
# Signal
# ==========================================================================
FS = 1000.0
N = 4096                          # 4.096 s
t = np.arange(N) / FS

WAVELET = "db4"
LEVEL = 5
MODE = "symmetric"
NOISE_STD = 0.15

T_ZOOM = 1.90                     # the 340 Hz burst, used for the close-up panel


def build_signal():
    """A transient-rich test signal spanning five wavelet scales.

    Each feature was chosen to light up a different detail band:

        0.8 sin(2 pi 5 t)          slow baseline           -> cA5 (kept intact)
        step at 1.60 s             discontinuity           -> cD4, cD5
        Gaussian bump at 2.20 s    slow transient          -> cD4
        80 Hz burst at 0.80 s      localised oscillation   -> cD3
        180 Hz burst at 1.20 s     localised oscillation   -> cD2
        340 Hz burst at 1.90 s     narrow spike            -> cD1
    """
    s = 0.80 * np.sin(2.0 * np.pi * 5.0 * t)
    s = s + 0.90 * (t >= 1.60)
    s = s + 0.90 * np.exp(-((t - 2.20) / 0.060) ** 2)
    s = s + 0.90 * np.exp(-((t - 0.80) / 0.025) ** 2) * np.cos(2.0 * np.pi * 80.0 * (t - 0.80))
    s = s + 1.00 * np.exp(-((t - 1.20) / 0.015) ** 2) * np.cos(2.0 * np.pi * 180.0 * (t - 1.20))
    s = s + 1.10 * np.exp(-((t - 1.90) / 0.008) ** 2) * np.cos(2.0 * np.pi * 340.0 * (t - 1.90))
    return s


CLEAN = build_signal()
NOISE = NOISE_STD * np.random.randn(N)
SIG = CLEAN + NOISE

P_CLEAN = float(np.var(CLEAN))
P_NOISE = float(np.var(NOISE))
SNR_IN = 10.0 * np.log10(P_CLEAN / P_NOISE)

theme.banner("Signal and noise")
print(f"fs = {FS:.0f} Hz, n = {N} ({N / FS:.3f} s), "
      f"{WAVELET}, level {LEVEL}, mode '{MODE}'")
print(f"signal power {P_CLEAN:.4f}, injected noise variance {P_NOISE:.5f} "
      f"(sigma = {NOISE_STD}), input SNR = {SNR_IN:.2f} dB")
print(f"input MSE = MSE of doing nothing = {P_NOISE:.5f}")


# ==========================================================================
# Denoising
# ==========================================================================
COEFFS = pywt.wavedec(SIG, WAVELET, level=LEVEL, mode=MODE)
COEFFS_CLEAN = pywt.wavedec(CLEAN, WAVELET, level=LEVEL, mode=MODE)
LABELS = ["cA5"] + [f"cD{i}" for i in range(1, LEVEL + 1)]


def mad_sigma(detail):
    """Median-absolute-deviation noise estimate, valid for a noise-only sample.

    For half-normal coefficients ``median|d| = 0.6745 * sigma``, hence the
    constant. The estimator is only meaningful when the coefficients being
    measured are dominated by noise.
    """
    return float(np.median(np.abs(detail)) / 0.6745)


def denoise(threshold, mode):
    """Threshold every detail band and reconstruct. cA is never thresholded."""
    processed = [COEFFS[0]] + [pywt.threshold(c, threshold, mode=mode)
                               for c in COEFFS[1:]]
    return pywt.waverec(processed, WAVELET, mode=MODE)[:N]


def evaluate(x, label):
    """Separate the residual noise from the threshold's bias.

    ``err = x - clean`` contains both the noise that survived and the systematic
    shrinkage the threshold introduced. Because the injected noise vector is
    known, the projection of ``err`` onto it is exactly the surviving noise and
    the orthogonal remainder is bias.
    """
    err = x - CLEAN
    mse = float(np.mean(err ** 2))
    alpha = float(np.dot(err, NOISE) / np.dot(NOISE, NOISE))
    noise_left = alpha * NOISE
    bias = err - noise_left
    p_noise_left = float(np.mean(noise_left ** 2))
    p_bias = float(np.mean(bias ** 2))
    return {
        "label": label,
        "x": x,
        "mse": mse,
        "rel_mse": mse / P_NOISE,
        "nsnr": 10.0 * np.log10(P_CLEAN / mse),
        "snr_noise": 10.0 * np.log10(P_CLEAN / max(p_noise_left, 1e-30)),
        "p_noise_left": p_noise_left,
        "p_noise_pct": 100.0 * p_noise_left / P_NOISE,
        "p_bias": p_bias,
        "bias_pct": 100.0 * p_bias / mse,
        "gain": alpha,
        "amplitude": float(np.std(x) / np.std(CLEAN)),
    }


theme.banner("Noise estimation: which coefficient set is sigma measured from?")
sigma_cd1 = mad_sigma(COEFFS[1])
sigma_ca = mad_sigma(COEFFS[-1])
LAMBDA = sigma_cd1 * np.sqrt(2.0 * np.log(N))
print(f"coeffs[1]  (cD1, finest DETAIL, noise-dominated) : sigma = {sigma_cd1:.4f}"
      f"  -> lambda = {LAMBDA:.4f}")
print(f"coeffs[-1] (cA5, coarsest APPROXIMATION, holds the 5 Hz baseline) : "
      f"sigma = {sigma_ca:.4f}"
      f"  -> lambda = {sigma_ca * np.sqrt(2.0 * np.log(N)):.4f}")
print("cA5 is not a noise sample, so its MAD is contaminated by signal; cD1 is "
      "the textbook estimator and is what this script uses.")
print(f"max|cD1| = {np.max(np.abs(COEFFS[1])):.4f}, "
      f"max|cA5| = {np.max(np.abs(COEFFS[-1])):.4f}, lambda = {LAMBDA:.4f}")

theme.banner(f"Universal threshold lambda = sigma * sqrt(2 ln N) = {LAMBDA:.4f}")
print(f"{'band':>6} {'n coeff':>9} {'max|c|':>8} {'kept':>6} {'kept %':>8} "
      f"{'energy kept %':>14}")
kept_total = 0
coeff_total = 0
survivor_counts = []
for label, c in zip(LABELS[1:], COEFFS[1:]):
    kept = int(np.sum(np.abs(c) >= LAMBDA))
    kept_total += kept
    coeff_total += c.size
    survivor_counts.append(kept)
    energy_kept = 100.0 * float(np.sum(c[np.abs(c) >= LAMBDA] ** 2)
                                / np.sum(c ** 2))
    print(f"{label:>6} {c.size:>9} {np.max(np.abs(c)):>8.3f} {kept:>6} "
          f"{100.0 * kept / c.size:>7.2f}% {energy_kept:>13.2f}%")
KEEP_PCT = 100.0 * kept_total / coeff_total
print(f"detail coefficients surviving the hard threshold: "
      f"{kept_total}/{coeff_total} = {KEEP_PCT:.2f}%")
print("That is a small fraction by design: the universal threshold is set above "
      "the largest expected noise coefficient, so a healthy denoiser SHOULD "
      "delete most of the detail band. What matters is that it is not zero -- "
      "a non-zero survivor set is the only thing that makes hard and soft "
      "thresholding different at all.")

RES_HARD = evaluate(denoise(LAMBDA, "hard"), "hard")
RES_SOFT = evaluate(denoise(LAMBDA, "soft"), "soft")
HS_DIFF = float(np.max(np.abs(RES_HARD["x"] - RES_SOFT["x"])))

theme.banner("Hard vs. soft thresholding: the reconstructions DO differ")
for r in (RES_HARD, RES_SOFT):
    print(f"  {r['label']:5s} MSE = {r['mse']:.6f} ({r['rel_mse']:.3f} x the "
          f"injected noise variance)")
    print(f"        NSNR = {r['nsnr']:.2f} dB          "
          f"amplitude retained = {100 * r['amplitude']:.2f}%")
    print(f"        residual NOISE power = {r['p_noise_left']:.6f}  "
          f"= {r['p_noise_pct']:.2f} % of the injected noise variance  ->  "
          f"SNR w.r.t. surviving noise only = {r['snr_noise']:.2f} dB")
    print(f"        threshold BIAS power   = {r['p_bias']:.6f}  "
          f"= {r['bias_pct']:.1f} % of the MSE")
print(f"  max|hard - soft| = {HS_DIFF:.4f}  ({HS_DIFF:.3f} to 3 d.p.)   "
      f"(rms {np.std(RES_HARD['x'] - RES_SOFT['x']):.4f})")
print(f"  NSNR(hard) - NSNR(soft) = {RES_HARD['nsnr'] - RES_SOFT['nsnr']:.2f} dB")
print("Both keep almost all the noise out (the surviving-noise SNR is far above "
      "the input SNR); soft thresholding loses more because it subtracts lambda "
      "from every survivor, which is bias, not noise.")


def estimator_check():
    """Reproduce the failure mode: a stationary tone has empty detail bands.

    Reported separately because it is the reason a plausible-looking script can
    produce bit-identical hard and soft reconstructions.
    """
    np.random.seed(42)
    n = 2048
    tt = np.arange(n) / FS
    pure = np.sin(2.0 * np.pi * 5.0 * tt)
    noisy = pure + 0.30 * np.random.randn(n)
    co = pywt.wavedec(noisy, WAVELET, level=5, mode=MODE)
    lam_ca = mad_sigma(co[-1]) * np.sqrt(2.0 * np.log(n))
    lam_cd = mad_sigma(co[1]) * np.sqrt(2.0 * np.log(n))
    out = {}
    for tag, lam in (("coeffs[-1] (cA5)", lam_ca), ("coeffs[1] (cD1)", lam_cd)):
        hard = pywt.waverec([co[0]] + [pywt.threshold(c, lam, mode="hard")
                                       for c in co[1:]], WAVELET, mode=MODE)[:n]
        soft = pywt.waverec([co[0]] + [pywt.threshold(c, lam, mode="soft")
                                       for c in co[1:]], WAVELET, mode=MODE)[:n]
        kept = sum(int(np.sum(np.abs(c) >= lam)) for c in co[1:])
        total = sum(c.size for c in co[1:])
        out[tag] = (lam, kept, total, float(np.max(np.abs(hard - soft))))
    return np.max(np.abs(co[1])), out


theme.banner("Failure mode: a stationary 5 Hz tone carries no detail-band energy")
max_cd1_control, ctrl = estimator_check()
print(f"max|cD1| = {max_cd1_control:.4f} for that record")
for tag, (lam, kept, total, diff) in ctrl.items():
    print(f"  sigma from {tag:20s} lambda = {lam:.4f}  "
          f"survivors = {kept}/{total}  max|hard - soft| = {diff:.10f}")
print("Every detail coefficient is deleted either way, so the hard and soft "
      "reconstructions are bit-identical: the demonstration is empty. Choosing "
      "cD1 fixes the estimator, but the signal must also carry detail-band "
    "energy -- which is why this script's test signal is transient-rich.")

# ==========================================================================
# Figure 1 — denoising
# ==========================================================================
theme.banner("Figure 1: hard vs. soft thresholding")

ZOOM = (T_ZOOM - 0.07, T_ZOOM + 0.07)
zoom_idx = (t >= ZOOM[0]) & (t <= ZOOM[1])

fig, axes = plt.subplots(2, 3, figsize=(15.4, 8.8))

ax = axes[0, 0]
ax.plot(t, SIG, color=theme.C_NOISE, lw=0.6, label="noisy (input)")
ax.plot(t, CLEAN, color=theme.C_REFERENCE, lw=1.6, ls="--", label="clean")
ax.set_xlim(0, 2.0)
ax.set_ylabel("Amplitude")
ax.set_title(f"(a) Input: transient-rich signal + white Gaussian noise\n"
             f"input SNR = {SNR_IN:.2f} dB, noise variance = {P_NOISE:.5f}")
ax.legend(loc="lower right")
theme.style_axes(ax)
theme.panel_label(ax, "a")

ax = axes[0, 1]
ax.plot(t, RES_HARD["x"], color=theme.C_MEASURED, lw=1.0,
        label=f"hard  (NSNR {RES_HARD['nsnr']:.2f} dB)")
ax.plot(t, RES_SOFT["x"], color=theme.C_ESTIMATE, lw=1.0,
        label=f"soft  (NSNR {RES_SOFT['nsnr']:.2f} dB)")
ax.plot(t, CLEAN, color=theme.C_REFERENCE, lw=1.5, ls="--", label="clean")
ax.set_xlim(0, 2.0)
ax.set_ylabel("Amplitude")
ax.set_title(f"(b) Both reconstructions, lambda = {LAMBDA:.3f}\n"
             f"NSNR gap hard-soft = "
             f"{RES_HARD['nsnr'] - RES_SOFT['nsnr']:.2f} dB")
ax.legend(loc="lower right")
theme.style_axes(ax)
theme.panel_label(ax, "b")

# (c) The residual, in dB. On a linear axis the two denoised residuals are
# indistinguishable; on a dB axis the whole denoising gain is visible, and the
# hard-minus-soft trace isolates what the two rules actually disagree about.
ax = axes[0, 2]
tt = t[:N]
ax.plot(tt, theme.mag_db(np.abs(SIG - CLEAN)), color=theme.C_NOISE, lw=1.2,
        label="input residual")
ax.plot(tt, theme.mag_db(np.abs(RES_SOFT["x"] - CLEAN)),
        color=theme.C_ESTIMATE, lw=1.0, label="soft residual")
ax.plot(tt, theme.mag_db(np.abs(RES_HARD["x"] - CLEAN)),
        color=theme.C_MEASURED, lw=1.0, label="hard residual")
ax.plot(tt, theme.mag_db(np.abs(RES_HARD["x"] - RES_SOFT["x"])),
        color=theme.C_ERROR, lw=1.0, ls="--", label="|hard - soft|")
ax.set_xlim(0, 2.0)
ax.set_ylim(-70, 5)
ax.set_ylabel("|amplitude| (dB)")
ax.set_title("(c) Residual error in dB. The red trace is\n"
             "|hard - soft| -- exactly what the two rules disagree about")
ax.legend(loc="lower left", fontsize=8)
theme.style_axes(ax)
theme.panel_label(ax, "c")

# (d) The coefficient view — where the whole hard/soft difference lives.
band = int(np.argmax(survivor_counts)) + 1
cd_noisy = COEFFS[band]
cd_clean = COEFFS_CLEAN[band]
cd_hard = pywt.threshold(cd_noisy, LAMBDA, mode="hard")
cd_soft = pywt.threshold(cd_noisy, LAMBDA, mode="soft")
ax = axes[1, 0]
ax.plot(cd_noisy, color=theme.C_NOISE, lw=0.7, label="noisy coefficients")
ax.plot(cd_clean, color=theme.C_REFERENCE, lw=1.1, ls="--",
        label="clean coefficients")
ax.plot(cd_hard, color=theme.C_MEASURED, lw=1.1, label="hard: survivors kept")
ax.plot(cd_soft, color=theme.C_ESTIMATE, lw=1.1, label="soft: survivors shrunk")
theme.mark_truth_line(ax, LAMBDA, f"$\\lambda$ = {LAMBDA:.3f}",
                      color=theme.C_ERROR)
ax.axhline(-LAMBDA, color=theme.C_ERROR, ls="--", lw=1.3, alpha=0.9)
ax.set_xlabel("Coefficient index")
ax.set_ylabel("cD{} value".format(band))
ax.set_title(f"(d) Band cD{band}: hard keeps the survivors,\n"
             f"soft subtracts lambda from every one of them")
ax.legend(loc="upper right", fontsize=8, ncol=2)
theme.style_axes(ax)
theme.panel_label(ax, "d")

# (e) Close-up on the narrowest burst, where hard/soft are visibly different.
ax = axes[1, 1]
ax.plot(t[zoom_idx], CLEAN[zoom_idx], color=theme.C_REFERENCE, lw=2.4,
        ls="--", label="clean")
ax.plot(t[zoom_idx], RES_HARD["x"][zoom_idx], color=theme.C_MEASURED, lw=1.2,
        label="hard")
ax.plot(t[zoom_idx], RES_SOFT["x"][zoom_idx], color=theme.C_ESTIMATE, lw=1.2,
        label="soft")
ax.set_xlabel("Time (s)")
ax.set_ylabel("Amplitude")
ax.set_title(f"(e) Close-up on the 340 Hz burst at t = {T_ZOOM:.2f} s\n"
             f"amplitude retained: hard {100 * RES_HARD['amplitude']:.1f}%, "
             f"soft {100 * RES_SOFT['amplitude']:.1f}%")
ax.legend(loc="lower left", fontsize=9)
theme.style_axes(ax)
theme.panel_label(ax, "e")

# (f) Survivors per band, so it is visible that all five contribute.
ax = axes[1, 2]
band_names = LABELS[1:]
pct = [100.0 * k / c.size for k, c in zip(survivor_counts, COEFFS[1:])]
xs = np.arange(len(band_names))
bars = ax.bar(xs, pct, width=0.6, color=theme.C_MEASURED)
for xi, (b, p, k) in enumerate(zip(bars, pct, survivor_counts)):
    ax.text(b.get_x() + b.get_width() / 2, p + 0.02,
            f"{k} kept\n({p:.2f} %)", ha="center", va="bottom", fontsize=8.5,
            color=theme.C_REFERENCE)
ax.set_xticks(xs)
ax.set_xticklabels(band_names)
ax.set_ylabel("Survivors (% of the band)")
ax.set_ylim(0, max(pct) * 1.35)
ax.set_title(f"(f) All five detail bands contribute\n"
             f"{kept_total}/{coeff_total} = {KEEP_PCT:.2f} % overall")
theme.style_axes(ax)
theme.panel_label(ax, "f")

fig.suptitle("Wavelet threshold denoising with db4 at level 5: "
             f"{kept_total} of {coeff_total} detail coefficients survive "
             f"lambda = {LAMBDA:.3f}", fontsize=12.5, y=1.02)
p1 = theme.save(fig, "fig05_denoising.png")
print(f"Saved: {p1}")

# ==========================================================================
# Wavelet packets
# ==========================================================================
theme.banner("Wavelet packets: measured tiling and the separation test")

WP_WAVELET, WP_LEVEL = "db4", 3
WP_MODE = "symmetric"

# Where does each level-3 packet actually respond? Rather than assume the
# nominal dyadic edges, drive the decomposition with unit tones on a grid and
# record which coefficient captures the most energy. The resulting bands are
# measured, not asserted.
NP_PROBE = 8192
t_probe = np.arange(NP_PROBE) / FS
ref = pywt.WaveletPacket(np.zeros(NP_PROBE), WP_WAVELET, mode=WP_MODE,
                         maxlevel=WP_LEVEL)
WP_PATHS = [nd.path for nd in ref.get_level(WP_LEVEL, "freq")]
DWT_NAMES = ["cA3", "cD3", "cD2", "cD1"]
PROBE_HZ = np.linspace(4.0, 496.0, 63)


def probe_bands():
    """Dominance band of every coefficient, measured with unit test tones."""
    wp_owner = {p: [] for p in WP_PATHS}
    dwt_owner = {g: [] for g in DWT_NAMES}
    for f in PROBE_HZ:
        tone = np.cos(2.0 * np.pi * f * t_probe)
        w = pywt.WaveletPacket(tone, WP_WAVELET, mode=WP_MODE,
                               maxlevel=WP_LEVEL)
        e = np.array([float(np.sum(nd.data ** 2))
                      for nd in w.get_level(WP_LEVEL, "freq")])
        wp_owner[WP_PATHS[int(np.argmax(e))]].append(float(f))
        cd = pywt.wavedec(tone, WP_WAVELET, level=WP_LEVEL, mode=WP_MODE)
        e = np.array([float(np.sum(c ** 2)) for c in cd])
        dwt_owner[DWT_NAMES[int(np.argmax(e))]].append(float(f))
    return ({p: (min(v), max(v)) for p, v in wp_owner.items()},
            {g: (min(v), max(v)) for g, v in dwt_owner.items()})


WP_BAND, DWT_BAND = probe_bands()
# Each packet node folds into whichever DWT coefficient dominates at that
# frequency. The four extra nodes exist precisely because the DWT tiling leaves
# those frequency ranges with no coefficient of their own.
GROUP = {}
for p in WP_PATHS:
    lo, hi = WP_BAND[p]
    containing = [g for g in DWT_NAMES
                  if DWT_BAND[g][0] <= lo and hi <= DWT_BAND[g][1]]
    if containing:
        GROUP[p] = containing[0]
    else:
        # No DWT band owns this range outright; it straddles two of them, and
        # that straddle is exactly the information the DWT throws away.
        GROUP[p] = max(DWT_NAMES,
                       key=lambda g: min(hi, DWT_BAND[g][1])
                       - max(lo, DWT_BAND[g][0]))

print("measured level-3 dominance bands (db4, fs = 1000 Hz, unit-tone probe):")
print("  wavelet packets:")
for p in WP_PATHS:
    lo, hi = WP_BAND[p]
    print(f"    {p}  {lo:6.1f} - {hi:6.1f} Hz")
print("  plain DWT:")
for g in DWT_NAMES:
    lo, hi = DWT_BAND[g]
    print(f"    {g}  {lo:6.1f} - {hi:6.1f} Hz")
print("so the packets give the DWT's four bands:")
for g in DWT_NAMES:
    members = [p for p in WP_PATHS if GROUP[p] == g]
    print(f"  {g}: {', '.join(members)}  ->  "
          f"{min(WP_BAND[p][0] for p in members):.0f} - "
          f"{max(WP_BAND[p][1] for p in members):.0f} Hz")
print("total energy captured, DWT vs. packets is identical (Parseval); only the "
      "cut points differ.")

# A signal with one burst per packet band, so the tiling is visible.
BURSTS = [(90.0, 0.5), (150.0, 1.3), (210.0, 2.1), (270.0, 2.9), (350.0, 3.7)]
WP_SIG = sum(np.exp(-((t - t0) / 0.06) ** 2) * np.cos(2.0 * np.pi * f * (t - t0))
             for f, t0 in BURSTS)
print("one damped burst per packet band, so the tiling is visible: "
      + ", ".join(f"{f:.0f} Hz at t={t0:.2f} s" for f, t0 in BURSTS))

cd_wp = pywt.wavedec(WP_SIG, WP_WAVELET, level=WP_LEVEL, mode=WP_MODE)
wp = pywt.WaveletPacket(WP_SIG, WP_WAVELET, mode=WP_MODE, maxlevel=WP_LEVEL)
wp_nodes = list(wp.get_level(WP_LEVEL, "freq"))
E_WP = np.array([float(np.sum(nd.data ** 2)) for nd in wp_nodes])
E_DWT_RE = np.array([sum(E_WP[i] for i, p in enumerate(WP_PATHS) if GROUP[p] == g)
                     for g in DWT_NAMES])

theme.banner("Energy distribution: DWT level 3 vs. wavelet packets level 3")
print("DWT, regrouped onto the four measured bands (% of total): " +
      ", ".join(f"{g} {100 * e / E_DWT_RE.sum():5.2f}"
                for g, e in zip(DWT_NAMES, E_DWT_RE)))
print("wavelet packets (% of total):")
for p, e in zip(WP_PATHS, 100.0 * E_WP / E_WP.sum()):
    lo, hi = WP_BAND[p]
    print(f"  {p}  {lo:6.1f} - {hi:6.1f} Hz  {e:6.2f} %   (folds into {GROUP[p]})")
print(f"total energy captured: DWT {E_DWT_RE.sum():.4f} vs. packets "
      f"{E_WP.sum():.4f} -- equal by Parseval, only the cut points differ")

# --- separation test: two tones, best achievable isolation ---------------
# The comparison has to be fair, or it proves nothing. For each method we
# consider every coefficient (DWT band or packet node) that preserves at least
# half of the target tone's amplitude, and among those we take the one with the
# smallest unwanted-tone leakage. Searching all bands automatically means
# neither side can be cherry-picked.
#
# Three cases, chosen to show that the size of the packet advantage depends
# entirely on where the pair sits relative to the DWT's cut points:
#   A  90 / 150 Hz  both inside DWT band cD3            -> packets cannot help
#   B 150 / 200 Hz  inside cD2, near an existing cut    -> modest gain
#   C 140 / 230 Hz  inside cD2, straddling a packet cut -> large gain
SEP_CASES = [
    ("A", "control: one DWT band already separates them", 90.0, 150.0),
    ("B", "near an existing DWT cut point", 150.0, 200.0),
    ("C", "straddling a cut only the packets have", 140.0, 230.0),
]
gate = 0.5 * (1.0 - np.cos(2.0 * np.pi * np.clip((t - 1.35) / 0.50, 0.0, 1.0)))
KEEP_FRAC = 0.5          # a coefficient qualifies if it keeps >= 50 % of the target


def tone_amp(x, f):
    tt = np.arange(x.size)
    return float(2.0 * np.abs(np.sum(x * np.exp(-2j * np.pi * f * tt / FS))) / x.size)


def fit(x, size):
    x = np.asarray(x)
    return x[:size] if x.size >= size else np.pad(x, (0, size - x.size))


def _pick(cands, ref_t):
    """Among coefficients that preserve the target, take the least leaky."""
    ok = [c for c in cands if c[1] >= KEEP_FRAC * ref_t] or cands
    return min(ok, key=lambda c: c[2] / max(c[1], 1e-12))


def dwt_candidates(y, f_t, f_u):
    cd = pywt.wavedec(y, WP_WAVELET, level=WP_LEVEL, mode=WP_MODE)
    out = []
    for j, name in enumerate(("cA3", "cD3", "cD2", "cD1")):
        keep = [cd[k] if k == j else np.zeros_like(cd[k]) for k in range(len(cd))]
        r = fit(pywt.waverec(keep, WP_WAVELET, mode=WP_MODE), N)
        out.append((name, tone_amp(r, f_t), tone_amp(r, f_u)))
    return out


def wp_candidates(y, f_t, f_u):
    paths = [nd.path for nd in
             pywt.WaveletPacket(y, WP_WAVELET, mode=WP_MODE,
                                maxlevel=WP_LEVEL).get_level(WP_LEVEL, "freq")]
    out = []
    for p in paths:
        w = pywt.WaveletPacket(y, WP_WAVELET, mode=WP_MODE, maxlevel=WP_LEVEL)
        for nd in w.get_level(WP_LEVEL, "freq"):
            if nd.path != p:
                nd.data = np.zeros_like(nd.data)
        r = fit(w.reconstruct(update=True).data, N)
        out.append((p, tone_amp(r, f_t), tone_amp(r, f_u)))
    return out


theme.banner("Separation test: best achievable isolation of two tones")
sep_report = {}
for key, note, f_t, f_u in SEP_CASES:
    y = (np.cos(2.0 * np.pi * f_t * t)
         + np.cos(2.0 * np.pi * f_u * t)) * gate
    ref_t, ref_u = tone_amp(y, f_t), tone_amp(y, f_u)
    gd, at_d, au_d = _pick(dwt_candidates(y, f_t, f_u), ref_t)
    pw, at_w, au_w = _pick(wp_candidates(y, f_t, f_u), ref_t)
    lk_d = 100.0 * au_d / at_d
    lk_w = 100.0 * au_w / at_w
    sep_report[key] = (lk_d, lk_w)
    print(f"[{key}] {note}")
    print(f"  target {f_t:.0f} Hz, unwanted {f_u:.0f} Hz, reference amplitudes "
          f"{ref_t:.4f} / {ref_u:.4f}")
    print(f"  best DWT band = {gd:4s} keeps {at_d:.4f}, leaks {au_d:.4f} "
          f"=> leakage {lk_d:8.2f} %")
    print(f"  best WPD node = {pw:4s} keeps {at_w:.4f}, leaks {au_w:.4f} "
          f"=> leakage {lk_w:8.2f} %")
    print(f"  packets isolate it {lk_d / lk_w:9.1f}x better "
          f"({20 * np.log10(lk_d / lk_w):5.1f} dB)")
print("Packets only help INSIDE a DWT band that they subdivide. Case A sits "
      "entirely inside one DWT band, so the packets add nothing; the advantage "
      "is local and geometric, not global.")

# ==========================================================================
# Figure 2 — wavelet packets
# ==========================================================================
theme.banner("Figure 2: wavelet packets vs. DWT band layout")

fig2, (axa, axb) = plt.subplots(1, 2, figsize=(13.4, 5.4),
                                 gridspec_kw={"width_ratios": [1.55, 1.0]})

# (a) Energy vs. frequency. Wide translucent DWT bands behind narrow WPD bars.
group_colour = {"cA3": theme.C_ESTIMATE, "cD3": theme.C_MEASURED,
                "cD2": theme.C_TRUTH, "cD1": theme.C_ERROR}
axa.set_xlim(0, 500)
axa.set_ylim(-11, 26)
for gi, g in enumerate(DWT_NAMES):
    lo, hi = DWT_BAND[g]
    axa.axvspan(lo - 5, hi + 5, color=group_colour[g], alpha=0.11, zorder=0,
                label=f"DWT {g} ({DWT_BAND[g][0]:.0f}-{DWT_BAND[g][1]:.0f} Hz) "
                      f"{100 * E_DWT_RE[gi] / E_DWT_RE.sum():.1f} %")
    axa.text(0.5 * (lo + hi), -8.0, f"DWT {g}", fontsize=9.5,
             color=group_colour[g], ha="center", va="center",
             fontweight="bold")

for i, (p, e) in enumerate(zip(WP_PATHS, 100.0 * E_WP / E_WP.sum())):
    lo, hi = WP_BAND[p]
    axa.bar(0.5 * (lo + hi), e, width=(hi - lo) * 0.62,
            color=group_colour[GROUP[p]], edgecolor="white", lw=0.8, zorder=3)
    axa.text(0.5 * (lo + hi), e + 0.5, f"{e:.1f}", ha="center", va="bottom",
             fontsize=8.5, color=theme.C_REFERENCE, zorder=4)
    axa.text(0.5 * (lo + hi), -0.8, f"{lo:.0f}-{hi:.0f}", ha="center",
             va="top", fontsize=7.5, color=theme.C_AXIS, rotation=90)

for f, t0 in BURSTS:
    axa.axvline(f, color=theme.C_REFERENCE, ls=":", lw=1.0, zorder=2)
    axa.text(f, 24.8, f"{f:.0f} Hz", ha="center", va="top", fontsize=7.5,
             color=theme.C_REFERENCE, zorder=4)

axa.set_xlabel("Frequency (Hz)  —  rotated labels are each packet's measured band")
axa.set_ylabel("Energy (% of record total)")
axa.set_title("(a) Level 3: wavelet packets (solid bars, measured bands)\n"
              "vs. the DWT (shaded, four bands covering the same energy)")
axa.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), fontsize=8.5,
           ncol=2)
theme.style_axes(axa, grid="y")
theme.panel_label(axa, "a")

# (b) The consequence: which pairs can the packets separate that the DWT
# cannot? Expressed in dB relative to perfect isolation, because the ratios
# span orders of magnitude and a linear axis would hide the good case.
order = [k for k, _, _, _ in SEP_CASES]
leaks = [sep_report[k][0] for k in order] + [sep_report[k][1] for k in order]
bars = axb.bar(np.arange(2 * len(order)), 100.0 * np.array(leaks), width=0.62,
               color=[theme.C_NOISE] * len(order) + [theme.C_TRUTH] * len(order))
axb.set_xticks(np.arange(2 * len(order)))
axb.set_xticklabels(
    [f"DWT\n{k}" for k in order] + [f"WPD\n{k}" for k in order])
for xi, lk in zip(np.arange(2 * len(order)), leaks):
    axb.text(xi, lk * 1.06, f"{lk:.1f} %" if lk >= 1 else f"{lk:.2f} %",
             ha="center", va="bottom", fontsize=9.5, fontweight="bold",
             color=theme.C_REFERENCE)
axb.set_yscale("log")
axb.set_ylim(1e-3, 3e3)
axb.set_ylabel("unwanted tone in the target band (%, log scale)")
axb.set_title("(b) Best-achievable isolation, every band searched.\n"
              f"Packets win {sep_report[order[-1]][0] / sep_report[order[-1]][1]:.0f}x "
              f"in case {order[-1]}, {sep_report[order[0]][0] / sep_report[order[0]][1]:.1f}x "
              f"in case {order[0]}")
theme.style_axes(axb)
theme.panel_label(axb, "b")

fig2.suptitle("Wavelet packets subdivide the upper half of the spectrum, which the "
              "plain DWT lumps into a single coarse band", fontsize=12.5, y=1.03)
p2 = theme.save(fig2, "fig05_wp.png")
print(f"Saved: {p2}")

theme.banner("Article 05 figures complete")