#!/usr/bin/env python3
"""Article 06 — End-to-End ECG Analysis Pipeline.

Generates
    assets/fig06_pipeline.png
    <repo root>/pipeline_report.json

Determinism contract
--------------------
Everything under ``config`` and ``results`` in the JSON report is a pure
function of the seed. The wall-clock run timestamp lives in a separate
``run_metadata`` block and is read from the ``SP_PIPELINE_RUN_STAMP``
environment variable, so it is ``null`` unless you set it. Without that
separation the "reproducible" report would differ on every run, which makes
reproducibility untestable by construction. The script prints a SHA-256 digest
of the deterministic part, so checking reproducibility means comparing one
short string rather than diffing two files.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

import matplotlib.pyplot as plt
import numpy as np
import pywt
from scipy.signal import butter, freqz, get_window, group_delay, lfilter, stft

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme  # noqa: E402

theme.apply_theme()

np.random.seed(42)

# ==========================================================================
# Configuration
# ==========================================================================
CONFIG = {
    "fs": 360.0,               # MIT-BIH Arrhythmia Database sampling rate
    "duration": 10.0,          # seconds
    "hr_nominal_bpm": 72.0,    # ground-truth mean heart rate
    "cutoff_low": 0.5,         # Hz  - baseline wander
    "cutoff_high": 45.0,       # Hz  - EMG and power-line content
    "order": 4,                # Butterworth order per section
    "wavelet": "db6",
    "level": 6,
    "threshold_mode": "soft",
    "stft_window": 48,         # 133 ms: short enough to see QRS morphology
    "stft_overlap": 24,        # 50% overlap -> 66.7 ms frame advance
    "peak_fraction": 0.35,     # adaptive R-peak threshold, fraction of the
    "refractory_s": 0.25,      # running envelope peak
}

FS = CONFIG["fs"]
DT = 1.0 / FS
N = int(CONFIG["duration"] * FS)
T = np.arange(N) * DT
NYQUIST = FS / 2

theme.banner("Stage 0: configuration")
for k, v in CONFIG.items():
    print(f"  {k:16s} = {v}")
print(f"  {'samples':16s} = {N}")

# ==========================================================================
# Stage 1 — physiologically parameterised synthetic ECG
# ==========================================================================
# The QRS complex is built from Gaussian lobes rather than from one narrow
# spike, because a 4 ms-wide spike has a flat spectrum out to the sampling
# rate and cannot exhibit the 5-25 Hz QRS band that motivates the band-pass.
# Widths follow the clinical convention: QRS ~85 ms, P ~160 ms before R,
# T ~300 ms after R.
#
# Beat-to-beat variability is modelled as respiratory sinus arrhythmia (the
# dominant source of short-term HRV at rest) plus a small beat-to-beat noise
# term. Without it every RR interval is exactly fs/(bpm/60) samples long, the
# heart-rate-variability estimate is identically zero, and no statement about
# HRV can be checked.
GUARD = 120                     # samples of pre-roll, so beat 0's P wave and
                               # the detector's look-back window both fit
RR_NOMINAL_MS = 60_000.0 / CONFIG["hr_nominal_bpm"]
RESP_HZ = 0.25                  # 15 breaths / minute
RSA_AMP_MS = 65.0               # peak-to-peak sinus arrhythmia
BEAT_NOISE_SD_MS = 13.0
AMP_JITTER = 0.04               # 4% beat-to-beat R-peak amplitude jitter

theme.banner("Stage 1: synthetic ECG with respiratory sinus arrhythmia")


def add_gaussian(buf, centre, amp, tau_s, fs):
    """Add ``amp * exp(-(t/2 tau_s)^2)`` centred on sample ``centre``."""
    width = int(np.ceil(4.0 * tau_s * fs))
    k = np.arange(-width, width + 1)
    idx = centre + k
    ok = (idx >= 0) & (idx < buf.size)
    buf[idx[ok]] += amp * np.exp(-0.5 * (k[ok] / (tau_s * fs)) ** 2)


def build_ecg(rr_ms, fs, n_out):
    """Assemble the clean ECG and the R-peak sample indices (in output coords).

    Beats are placed by accumulating RR intervals, so the record contains
    exactly as many beats as its own intervals imply — no more, no fewer.
    """
    buf = np.zeros(n_out + GUARD)
    peaks = []
    t_acc = GUARD / fs                    # first R peak, in extended coords
    for rr in rr_ms:
        centre = int(round(t_acc * fs))
        if centre + int(0.45 * fs) >= buf.size:
            break
        g = 1.0 + AMP_JITTER * np.random.randn()
        add_gaussian(buf, centre - int(0.020 * fs), -0.10 * g, 0.008, fs)   # Q
        add_gaussian(buf, centre, +1.00 * g, 0.010, fs)                    # R
        add_gaussian(buf, centre + int(0.025 * fs), -0.30 * g, 0.010, fs)   # S
        add_gaussian(buf, centre - int(0.160 * fs), +0.12 * g, 0.012, fs)   # P
        add_gaussian(buf, centre + int(0.300 * fs), +0.20 * g, 0.045, fs)   # T
        peaks.append(centre)
        t_acc += rr / 1000.0
    return buf[GUARD:], np.array(peaks) - GUARD


# RR intervals in ms, indexed by the time of the beat they start.
_rr = []
_t = 0.0
while _t < CONFIG["duration"]:
    _rr.append(RR_NOMINAL_MS
               + 0.5 * RSA_AMP_MS * np.sin(2 * np.pi * RESP_HZ * _t)
               + BEAT_NOISE_SD_MS * np.random.randn())
    _t += _rr[-1] / 1000.0
RR_MS = np.array(_rr)
CLEAN, TRUE_PEAKS = build_ecg(RR_MS, FS, N)

print(f"Nominal heart rate        : {CONFIG['hr_nominal_bpm']:.1f} bpm "
      f"(RR = {RR_NOMINAL_MS:.1f} ms)")
print(f"Beat intervals generated  : {RR_MS.size} "
      f"(last R at {TRUE_PEAKS[-1] / FS:.3f} s of {CONFIG['duration']:.1f} s)")
print(f"True mean RR              : {RR_MS.mean():.2f} ms -> "
      f"{60000.0 / RR_MS.mean():.3f} bpm")
print(f"True RR SDNN              : {RR_MS.std(ddof=1):.2f} ms")
_rmse = np.sqrt(np.mean(np.diff(RR_MS) ** 2))
print(f"True RMSSD                : {_rmse:.2f} ms")
print(f"RSA model                 : {RESP_HZ * 60:.0f} breaths/min, "
      f"{RSA_AMP_MS:.0f} ms peak-to-peak, beat noise "
      f"sigma = {BEAT_NOISE_SD_MS:.0f} ms")
amp_true = float(np.abs(CLEAN[TRUE_PEAKS]).mean())
print(f"Mean |R-peak| amplitude   : {amp_true:.4f}")

# Noise: baseline wander + muscle + mains and its second harmonic.
baseline = 0.30 * np.sin(2 * np.pi * 0.20 * T)
muscle = 0.10 * np.random.randn(N)
mains = 0.15 * np.sin(2 * np.pi * 60.0 * T) + 0.05 * np.sin(2 * np.pi * 120.0 * T)
NOISE = baseline + muscle + mains
RAW = CLEAN + NOISE


def snr_db(clean, noisy, reference):
    """Record-wide SNR of ``noisy`` against ``clean``, in dB, with the error
    defined as ``noisy - reference`` so a residual bias counts as error."""
    return 10.0 * np.log10(np.var(clean) / np.var(noisy - reference))


def clinical_snr_db(clean, peaks, noise):
    """The conventional clinical definition: R-peak amplitude over noise RMS.

    The variance ratio above punishes a sparse signal, because an ECG spends
    most of its samples near zero, so the two numbers answer different
    questions and both are worth reporting.
    """
    return 20.0 * np.log10(np.abs(clean[peaks]).mean() / np.sqrt(np.mean(noise ** 2)))


snr_in = snr_db(CLEAN, RAW, CLEAN)
print(f"\nAdditive noise budget")
print(f"  baseline wander  rms {np.sqrt(np.mean(baseline**2)):.4f} @ 0.20 Hz")
print(f"  muscle (white)   rms {np.sqrt(np.mean(muscle**2)):.4f} (band-limited "
      f"in real EMG; see Discussion)")
print(f"  mains + 2nd harm rms {np.sqrt(np.mean(mains**2)):.4f} @ 60/120 Hz")
print(f"  total noise      rms {np.sqrt(np.mean(NOISE**2)):.4f}")
print(f"  variance SNR     {snr_in:+.2f} dB")
print(f"  clinical SNR     {clinical_snr_db(CLEAN, TRUE_PEAKS, NOISE):+.2f} dB "
      f"(R peak over noise rms)")

# ==========================================================================
# Stage 2 — band-pass: 0.5 Hz high-pass then 45 Hz low-pass, both causal
# ==========================================================================
theme.banner("Stage 2: Butterworth band-pass (causal, zero-phase compensated)")

B_HP, A_HP = butter(CONFIG["order"], CONFIG["cutoff_low"] / NYQUIST, btype="high")
B_LP, A_LP = butter(CONFIG["order"], CONFIG["cutoff_high"] / NYQUIST, btype="low")
ECG_HP = lfilter(B_HP, A_HP, RAW)
ECG_FP = lfilter(B_LP, A_LP, ECG_HP)

# Cascade response, measured rather than assumed.
CAS_NUM = np.convolve(B_HP, B_LP)
CAS_DEN = np.convolve(A_HP, A_LP)
_, h_cas = freqz(CAS_NUM, CAS_DEN, worN=4096, fs=FS)
f_resp = np.linspace(0, FS / 2, h_cas.size)
gain_db = theme.mag_db(np.abs(h_cas))


def _cross(f, g, level_db, rising, after_hz):
    """Interpolated frequency where ``g`` crosses ``level_db``.

    ``theme.transition_width`` is a low-pass helper: on a band-pass the
    response already sits below the level at DC, so its first "crossing" is at
    index 0 and it returns nan.
    """
    i = max(1, int(np.searchsorted(f, after_hz)))
    while i < g.size - 1:
        a, b = g[i], g[i + 1]
        if rising and a < level_db <= b:
            frac = (level_db - a) / (b - a)
            return float(f[i] + frac * (f[i + 1] - f[i]))
        if (not rising) and a >= level_db > b:
            frac = (a - level_db) / (a - b)
            return float(f[i] + frac * (f[i + 1] - f[i]))
        i += 1
    return float("nan")


EDGES = {}
for lvl in (-3.0, -40.0):
    lo = _cross(f_resp, gain_db, lvl, True, 0.0)
    hi = _cross(f_resp, gain_db, lvl, False, lo if np.isfinite(lo) else 0.0)
    EDGES[lvl] = (lo, hi)
lo3, hi3 = EDGES[-3.0]
lo40, hi40 = EDGES[-40.0]
w_3 = hi3 - lo3
w_40 = hi40 - lo40
print(f"High-pass  order {CONFIG['order']}, cutoff {CONFIG['cutoff_low']} Hz "
      f"(Butterworth -3 dB)")
print(f"Low-pass   order {CONFIG['order']}, cutoff {CONFIG['cutoff_high']} Hz")
print(f"Measured -3 dB edges   : {lo3:.2f} .. {hi3:.2f} Hz "
      f"(nominal {CONFIG['cutoff_low']:.2f} .. {CONFIG['cutoff_high']:.2f})")
print(f"Measured -40 dB edges  : {lo40:.2f} .. {hi40:.2f} Hz")
print(f"Transition width -3 dB  : {w_3:.2f} Hz")
print(f"Transition width -40 dB : {w_40:.2f} Hz  "
      f"({w_40 / w_3:.1f}x the -3 dB width for order {2 * CONFIG['order']})")
print(f"Passband flatness       : "
      f"{np.max(np.abs(gain_db[(f_resp > 2.0) & (f_resp < 40.0)])):.2f} dB "
      f"peak deviation over 2-40 Hz")

# Group delay at the QRS band edges and centroid, on the same cascade.
GD_F = [5.0, 15.0, 40.0]
_, gd = group_delay((CAS_NUM, CAS_DEN), w=GD_F, fs=FS)
DELAY = int(round(float(gd[1])))
GD_SPREAD = float(np.max(gd) - np.min(gd))
print(f"Group delay in the QRS band:")
for fq, g in zip(GD_F, gd):
    print(f"  at {fq:4.0f} Hz : {float(g):6.2f} samples "
          f"({1000.0 * float(g) / FS:5.1f} ms)")
print(f"Spread across 5-40 Hz    : {GD_SPREAD:.2f} samples "
      f"({1000.0 * GD_SPREAD / FS:.1f} ms) of residual QRS mistiming")
print(f"Compensated with a constant shift of {DELAY} samples "
      f"({1000.0 * DELAY / FS:.1f} ms), matched at 15 Hz")

# Everything downstream is compared against a delay-compensated reference, so
# that the reported SNR is not polluted by a fixed time offset.
CLEAN_A = np.concatenate([np.zeros(DELAY), CLEAN])[:N]
PEAKS_A = TRUE_PEAKS + DELAY
ECG_ALIGNED = np.concatenate([np.zeros(DELAY), ECG_FP])[:N]

# The nominal R-lobe centre is not exactly where the composite QRS reaches its
# maximum, because the Q and S lobes pull it. So the reference R peak is the
# local maximum of |clean| around each nominal centre, and every R-peak
# amplitude and detection-error number is measured against that.
HALF = 8
PEAK_REF = np.array([int(np.argmax(np.abs(CLEAN_A[max(0, c - HALF):c + HALF + 1])))
                     + max(0, c - HALF) for c in PEAKS_A])
PEAK_OFFSET = PEAK_REF - PEAKS_A


def r_peak_amp(x, peaks):
    """Mean |x| at the local maximum around each reference R peak."""
    return float(np.mean([np.max(np.abs(x[max(0, p - HALF):p + HALF + 1]))
                          for p in peaks]))


amp_true = r_peak_amp(CLEAN_A, PEAK_REF)

snr_fp = snr_db(CLEAN_A, ECG_ALIGNED, CLEAN_A)
amp_fp = r_peak_amp(ECG_ALIGNED, PEAK_REF)
print(f"SNR after band-pass       : {snr_fp:+.2f} dB  "
      f"({snr_fp - snr_in:+.2f} dB)")
print(f"Mean |R peak| clean/bp   : {amp_true:.4f} / {amp_fp:.4f} mV "
      f"({20 * np.log10(amp_fp / amp_true):+.2f} dB)")

# ==========================================================================
# Stage 3 — wavelet denoising by universal soft thresholding
# ==========================================================================
theme.banner("Stage 3: wavelet soft thresholding (universal threshold)")

COEFFS = pywt.wavedec(ECG_ALIGNED, CONFIG["wavelet"], level=CONFIG["level"])
# sigma estimated from the finest detail band (Donoho's robust MAD rule for
# an orthonormal wavelet: median|w| / 0.6745 is a consistent estimate of the
# noise sigma of the *unit-variance* detail coefficients).
SIGMA = np.median(np.abs(COEFFS[-1])) / 0.6745
THRESH = SIGMA * np.sqrt(2.0 * np.log(N))
DENOISED_C = [COEFFS[0]] + [pywt.threshold(c, THRESH, mode=CONFIG["threshold_mode"])
                            for c in COEFFS[1:]]
ECG_DN = pywt.waverec(DENOISED_C, CONFIG["wavelet"])[:N]

n_zeroed = int(sum(int(np.sum(np.abs(c) <= THRESH)) for c in COEFFS[1:]))
n_total = int(sum(c.size for c in COEFFS[1:]))
energy_in = float(sum(np.sum(c ** 2) for c in COEFFS[1:]))
energy_out = float(sum(np.sum(c ** 2) for c in DENOISED_C[1:]))
snr_dn = snr_db(CLEAN_A, ECG_DN, CLEAN_A)

amp_dn = r_peak_amp(ECG_DN, PEAK_REF)
print(f"Wavelet / level          : {CONFIG['wavelet']} / {CONFIG['level']}")
print(f"Noise sigma (MAD rule)   : {SIGMA:.4f}")
print(f"Universal threshold      : {THRESH:.4f}  (= sigma * sqrt(2 ln N), "
      f"ln N = {np.log(N):.3f})")
print(f"Coefficients thresholded : {n_zeroed} / {n_total} "
      f"({100.0 * n_zeroed / n_total:.1f} %)")
print(f"Detail energy removed    : {100.0 * (1 - energy_out / energy_in):.1f} %")
print(f"SNR after denoising      : {snr_dn:+.2f} dB  "
      f"({snr_dn - snr_fp:+.2f} dB)")
print(f"Mean |R peak| after denoise: {amp_dn:.4f} mV "
      f"({20 * np.log10(amp_dn / amp_true):+.2f} dB vs clean, "
      f"{20 * np.log10(amp_dn / amp_fp):+.2f} dB vs band-passed)")

# ==========================================================================
# Stage 4 — STFT at a QRS-compatible segment length, plotted in dB
# ==========================================================================
theme.banner("Stage 4: STFT")

NPERSEG = CONFIG["stft_window"]
NOVERLAP = CONFIG["stft_overlap"]
# boundary=None suppresses scipy's zero-padded edge extension, which would put
# a bright stripe at both ends of the spectrogram that is an artefact of the
# analysis window rather than of the signal.
F_STFT, T_STFT, ZXX = stft(ECG_DN, fs=FS, window=get_window("hann", NPERSEG),
                           nperseg=NPERSEG, noverlap=NOVERLAP, boundary=None)
MAG_DB = theme.mag_db(np.abs(ZXX))
DF = FS / NPERSEG
DT_HOP = (NPERSEG - NOVERLAP) / FS
DB_WIN = get_window("hann", NPERSEG)
ENBW = NPERSEG * np.sum(DB_WIN ** 2) / np.sum(DB_WIN) ** 2
enbw_hz = ENBW * DF

band = (F_STFT >= 5.0) & (F_STFT <= 25.0)
p_band = float(np.sum(np.abs(ZXX[band]) ** 2))
p_tot = float(np.sum(np.abs(ZXX) ** 2))
print(f"Window                   : hann, {NPERSEG} samples "
      f"({1000.0 * NPERSEG / FS:.1f} ms)")
print(f"Frequency resolution     : fs/nperseg = {DF:.2f} Hz")
print(f"Frame advance            : {1000.0 * DT_HOP:.1f} ms "
      f"(overlap {1000.0 * NOVERLAP / FS:.1f} ms = "
      f"{100.0 * NOVERLAP / NPERSEG:.0f} %)")
print(f"Time-frequency cell      : {DF:.2f} Hz x {1000.0 * DT_HOP:.1f} ms, "
      f"product {DF * DT_HOP:.3f} Hz s")
print(f"Hann ENBW                : {ENBW:.3f} bins = {enbw_hz:.2f} Hz")
print(f"Frames                   : {ZXX.shape[1]} (x {ZXX.shape[0]} bins)")
print(f"Fraction of STFT power in 5-25 Hz: {100.0 * p_band / p_tot:.1f} %")

# ==========================================================================
# Stage 5 — R-peak detection: adaptive threshold + refractory period
# ==========================================================================
theme.banner("Stage 5: R-peak detection")

ENV_WIN = int(round(0.060 * FS))            # 60 ms moving-average envelope
env = np.convolve(ECG_DN ** 2, np.ones(ENV_WIN) / ENV_WIN, mode="same")
# Adaptive threshold: a fraction of the running envelope maximum. A single
# *global* threshold is defensible only when every beat has the same amplitude
# and the noise level never changes, which is true of neither synthetic nor
# real ECG. An expanding maximum is sufficient here because the QRS envelope
# collapses within one RR interval, so a large beat cannot raise the threshold
# for more than one beat.
THR = CONFIG["peak_fraction"] * np.maximum.accumulate(env)
REFRACTORY = int(round(CONFIG["refractory_s"] * FS))

# Step 1: every upward threshold crossing is a *candidate*, not a peak. Taking
# the first crossing as the peak locates beats on the rising edge of the
# envelope, whose position depends on amplitude, and that alone scatters the
# RR intervals by tens of milliseconds.
cand = np.flatnonzero((env[1:-1] > THR[1:-1])
                      & (env[1:-1] >= env[:-2])
                      & (env[1:-1] > env[2:])) + 1

# Step 2: candidates closer than one refractory period are the same beat
# (a wide QRS, or a T wave riding above the threshold, produces several).
groups: list[list[int]] = []
for c in cand:
    if groups and c - groups[-1][-1] < REFRACTORY:
        groups[-1].append(int(c))
    else:
        groups.append([int(c)])

# Step 3: refine each group inside its own neighbourhood, bounded by the
# midpoints to its neighbours. The refinement maximises |x| rather than the
# smoothed envelope: the envelope maximum sits at the energy centroid of the
# whole QRS, which moves with amplitude, while the amplitude maximum sits on
# the R lobe and does not.
peaks = []
for gi, grp in enumerate(groups):
    lo = grp[0] - REFRACTORY
    hi = grp[-1] + REFRACTORY
    if gi > 0:
        lo = max(lo, (grp[0] + groups[gi - 1][-1]) // 2)
    if gi + 1 < len(groups):
        hi = min(hi, (grp[-1] + groups[gi + 1][0]) // 2)
    lo, hi = max(0, lo), min(N, hi)
    peaks.append(lo + int(np.argmax(np.abs(ECG_DN[lo:hi]))))
peaks = np.array(peaks, dtype=int)

RR_MS_MEAS = np.diff(peaks) / FS * 1000.0
HR_EST = 60000.0 / RR_MS_MEAS.mean() if RR_MS_MEAS.size else 0.0
SDNN = float(RR_MS_MEAS.std(ddof=1)) if RR_MS_MEAS.size > 1 else 0.0
RMSSD = float(np.sqrt(np.mean(np.diff(RR_MS_MEAS) ** 2))) if RR_MS_MEAS.size > 1 else 0.0
PNN50 = float(100.0 * np.mean(np.abs(np.diff(RR_MS_MEAS)) > 50.0)) if RR_MS_MEAS.size > 1 else 0.0
MIN_II = int(np.min(np.diff(peaks))) if peaks.size > 1 else 0
# Detection margin: how far the weakest accepted peak sits above the
# threshold that accepted it. A detector with no margin is not a detector.
MARGIN = float(np.min([env[p] / THR[p] for p in peaks])) if peaks.size else 0.0
err = peaks - PEAK_REF
RR_MS_REF = np.diff(PEAK_REF) / FS * 1000.0

print(f"Envelope                 : {ENV_WIN} samples "
      f"({1000.0 * ENV_WIN / FS:.0f} ms) moving average of x^2")
print(f"Threshold                : {CONFIG['peak_fraction']:.2f} x running "
      f"envelope maximum (expanding)")
print(f"Refractory period        : {CONFIG['refractory_s'] * 1000:.0f} ms "
      f"({REFRACTORY} samples)")
print(f"Beats detected           : {peaks.size}  (ground truth "
      f"{TRUE_PEAKS.size})")
print(f"Threshold candidates     : {cand.size} -> {len(groups)} groups "
      f"-> {peaks.size} peaks")
print(f"Detection error          : max |error| = {int(np.max(np.abs(err)))} "
      f"samples ({1000.0 * np.max(np.abs(err)) / FS:.1f} ms), "
      f"rms {np.sqrt(np.mean(err ** 2)):.2f} samples")
print(f"Weakest margin            : {MARGIN:.3f} x threshold")
print(f"Min inter-peak interval  : {MIN_II} samples = "
      f"{1000.0 * MIN_II / FS:.1f} ms (refractory {REFRACTORY})")
print(f"Mean RR                  : {RR_MS_MEAS.mean():.2f} ms")
print(f"SDNN                     : {SDNN:.2f} ms")
print(f"RMSSD                    : {RMSSD:.2f} ms")
print(f"pNN50                    : {PNN50:.1f} %")
print(f"RR range                 : {RR_MS_MEAS.min():.2f} - "
      f"{RR_MS_MEAS.max():.2f} ms")
print(f"Reference RR mean/SDNN   : {RR_MS_REF.mean():.2f} / "
      f"{RR_MS_REF.std(ddof=1):.2f} ms")
print(f"Measured RR mean/SDNN    : {RR_MS_MEAS.mean():.2f} / {SDNN:.2f} ms")
print(f"Heart rate               : {HR_EST:.2f} bpm "
      f"(ground truth {60000.0 / RR_MS.mean():.2f} bpm, "
      f"error {HR_EST - 60000.0 / RR_MS.mean():+.2f} bpm)")

# ==========================================================================
# Stage 6 — figure
# ==========================================================================
theme.banner("Figure: assets/fig06_pipeline.png")

fig = plt.figure(figsize=(14.0, 12.4))
gs = fig.add_gridspec(4, 2, height_ratios=[1.0, 1.0, 0.85, 0.85])

# (a) raw against denoised
ax = fig.add_subplot(gs[0, 0])
sl = slice(0, int(3.0 * FS))
ax.plot(T[sl], RAW[sl], color=theme.C_NOISE, lw=0.9, label="raw")
ax.plot(T[sl], ECG_DN[sl], color=theme.C_MEASURED, lw=1.2, label="denoised")
ax.axhline(0, color=theme.C_AXIS, lw=0.6)
ax.set_xlim(T[0], T[sl.stop - 1])
ax.set_xlabel("Time (s)")
ax.set_ylabel("Amplitude (mV)")
ax.set_title(f"(a) Stages 1-3: record SNR {snr_in:+.1f} -> {snr_dn:+.1f} dB")
ax.legend(loc="upper right", fontsize=9)
theme.style_axes(ax)
theme.panel_label(ax, "a")

# (b) one beat, denoised against ground truth
ax = fig.add_subplot(gs[0, 1])
c = PEAK_REF[3]
w = int(0.30 * FS)
b0, b1 = max(0, c - w), min(N, c + w)
ax.plot(T[b0:b1], ECG_DN[b0:b1], color=theme.C_MEASURED, lw=1.4,
        label="denoised")
ax.plot(T[b0:b1], CLEAN_A[b0:b1], color=theme.C_TRUTH, lw=1.8, ls="--",
        label="ground truth")
det = peaks[3]
ax.scatter(T[det], ECG_DN[det], s=40, color=theme.C_ERROR, zorder=5,
           label="detected R peak")
ax.axvline(T[det], color=theme.C_ERROR, ls=":", lw=1.1)
ax.axvline(T[PEAK_REF[3]], color=theme.C_TRUTH, ls=":", lw=1.1)
theme.annotate_peak(ax, T[det], ECG_DN[det],
                    f"detector is {1000.0 * (det - PEAK_REF[3]) / FS:+.1f} ms\n"
                    f"from the reference",
                    dx=0.035, dy=-0.30, color=theme.C_ERROR, fontsize=8.5)
ax.set_xlim(T[b0], T[b1 - 1])
ax.set_xlabel("Time (s)")
ax.set_ylabel("Amplitude (mV)")
ax.set_title("(b) One beat: constant-delay compensation is not exact")
ax.legend(loc="upper right", fontsize=9)
theme.style_axes(ax)
theme.panel_label(ax, "b")

# (c) STFT in dB
ax = fig.add_subplot(gs[1, :])
sel = F_STFT <= 50.0
pcm = ax.pcolormesh(T_STFT, F_STFT[sel], MAG_DB[sel], shading="gouraud",
                    cmap=theme.CMAP, vmin=-40.0, vmax=0.0)
ax.axhline(5.0, color=theme.C_TRUTH, lw=1.0, ls="--")
ax.axhline(25.0, color=theme.C_TRUTH, lw=1.0, ls="--")
ax.text(0.995, 25.0, " 5-25 Hz QRS band", transform=ax.get_yaxis_transform(),
        ha="right", va="bottom", fontsize=8.5, color=theme.C_TRUTH)
ax.set_xlabel("Time (s)")
ax.set_ylabel("Frequency (Hz)")
ax.set_title(f"(c) STFT |X| in dB, {NPERSEG}-sample Hann "
             f"({1000.0 * NPERSEG / FS:.0f} ms), dF = {DF:.2f} Hz")
fig.colorbar(pcm, ax=ax, label="|X| (dB, re 1)")
theme.panel_label(ax, "c")

# (d) cA4 — the 5 Hz ECG envelope
ax = fig.add_subplot(gs[2, 0])
cA4, cD4, cD3, cD2, cD1 = pywt.wavedec(ECG_DN, CONFIG["wavelet"], level=4)
ax.plot(np.abs(cA4), color=theme.C_MEASURED, lw=0.7,
        label="|cA4| (approx, 5 Hz envelope)")
ax.set_xlabel("Coefficient index")
ax.set_ylabel("Magnitude (mV)")
ax.set_title("(d) cA4: the beat train survives denoising")
ax.legend(loc="upper right", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "d")

# (e) cD4 — noise detail, on its own axis
ax = fig.add_subplot(gs[2, 1])
ax.plot(np.abs(cD4), color=theme.C_ERROR, lw=0.7, label="|cD4| (detail, 10-20 Hz)")
ax.set_xlabel("Coefficient index")
ax.set_ylabel("Magnitude (mV)")
ax.set_title("(e) cD4: the noise detail, plotted alone")
ax.legend(loc="upper right", fontsize=8.5)
theme.style_axes(ax)
theme.panel_label(ax, "e")

# (f) RR series with the SDNN band, overlaid on the generated RR intervals
ax = fig.add_subplot(gs[3, :])
RR_MS_TRUE = np.diff(TRUE_PEAKS) / FS * 1000.0
beat_no = np.arange(1, RR_MS_MEAS.size + 1)
mu = RR_MS_MEAS.mean()
ax.plot(beat_no, RR_MS_MEAS, "o", color=theme.C_MEASURED, ms=5,
        label="measured RR (detector)")
ax.plot(beat_no[:RR_MS_TRUE.size], RR_MS_TRUE, "x", color=theme.C_TRUTH, ms=7,
        mew=1.6, label="generated RR (simulation)")
ax.axhline(mu, color=theme.C_REFERENCE, ls="--", lw=1.3,
           label=f"measured mean = {mu:.1f} ms")
ax.fill_between(beat_no, mu - SDNN, mu + SDNN, color=theme.C_TRUTH, alpha=0.15,
                label=f"mean $\\pm$ SDNN = {SDNN:.1f} ms")
ax.set_xlabel("Beat number")
ax.set_ylabel("RR interval (ms)")
ax.set_title(f"(f) Heart rate variability: SDNN = {SDNN:.1f} ms, "
             f"RMSSD = {RMSSD:.1f} ms, pNN50 = {PNN50:.0f} % "
             f"({HR_EST:.1f} bpm)")
ax.legend(loc="lower right", fontsize=9, ncol=2)
theme.style_axes(ax)
theme.panel_label(ax, "f")

fig.suptitle("End-to-end ECG pipeline: simulation - band-pass - wavelet "
             "denoising - STFT - R-peak detection", fontsize=13.5, y=1.035)
p1 = theme.save(fig, "fig06_pipeline.png")
print(f"Saved: {p1}")

# ==========================================================================
# Stage 7 — report
# ==========================================================================
theme.banner("Stage 7: pipeline_report.json")

report = {
    "pipeline_summary": {
        "task": "ECG signal analysis pipeline (synthetic, MIT-BIH rate)",
        "config": CONFIG,
    },
    "stages": [
        {"stage": "data_generation", "samples": N, "sampling_rate_hz": FS,
         "beats_ground_truth": int(TRUE_PEAKS.size)},
        {"stage": "band_pass", "order": CONFIG["order"],
         "highpass_cutoff_hz": CONFIG["cutoff_low"],
         "lowpass_cutoff_hz": CONFIG["cutoff_high"],
         "group_delay_samples_at_15hz": DELAY,
         "bandwidth_3db_hz": round(float(w_3), 3),
         "bandwidth_40db_hz": round(float(w_40), 3)},
        {"stage": "wavelet_denoising", "wavelet": CONFIG["wavelet"],
         "level": CONFIG["level"], "threshold_mode": CONFIG["threshold_mode"],
         "noise_sigma": round(float(SIGMA), 6),
         "threshold": round(float(THRESH), 6),
         "coefficients_thresholded": n_zeroed},
        {"stage": "stft_analysis", "window": "hann", "nperseg": NPERSEG,
         "noverlap": NOVERLAP, "df_hz": round(float(DF), 4),
         "frame_advance_ms": round(1000.0 * DT_HOP, 2),
         "enbw_hz": round(float(enbw_hz), 3)},
        {"stage": "r_peak_detection", "envelope_ms": 1000.0 * ENV_WIN / FS,
         "peak_fraction": CONFIG["peak_fraction"],
         "refractory_ms": 1000.0 * CONFIG["refractory_s"],
         "beats_detected": int(peaks.size),
         "max_detection_error_samples": int(np.max(np.abs(err)))},
    ],
    "results": {
        "snr_input_db": round(float(snr_in), 3),
        "snr_after_bandpass_db": round(float(snr_fp), 3),
        "snr_after_denoising_db": round(float(snr_dn), 3),
        "heart_rate_bpm": round(float(HR_EST), 3),
        "heart_rate_ground_truth_bpm": round(float(60000.0 / RR_MS.mean()), 3),
        "num_beats_detected": int(peaks.size),
        "num_beats_ground_truth": int(TRUE_PEAKS.size),
        "rr_ms": {"mean": round(float(mu), 3), "sdnn": round(SDNN, 3),
                  "rmssd": round(RMSSD, 3), "pnn50_percent": round(PNN50, 2),
                  "min": round(float(RR_MS_MEAS.min()), 3),
                  "max": round(float(RR_MS_MEAS.max()), 3)},
        "r_peak_amplitude_dn": round(amp_dn, 5),
    },
    "run_metadata": {
        "run_timestamp": os.environ.get("SP_PIPELINE_RUN_STAMP"),
        "note": ("Excluded from results_digest on purpose: the wall-clock "
                 "stamp is the only non-deterministic field. Set "
                 "SP_PIPELINE_RUN_STAMP to record one."),
    },
}

# Reproducibility is checked by comparing this digest, not by diffing files.
_digest_payload = json.dumps(
    {"config": report["pipeline_summary"]["config"], "results": report["results"]},
    sort_keys=True, separators=(",", ":"))
report["results_digest"] = hashlib.sha256(_digest_payload.encode()).hexdigest()

out_json = os.path.join(theme.REPO_ROOT, "pipeline_report.json")
with open(out_json, "w") as fh:
    json.dump(report, fh, indent=2)

print(f"Saved: {out_json}")
print(f"  digest (sha256 of config+results, first 16 hex): "
      f"{report['results_digest'][:16]}")
print(f"  run_timestamp: {report['run_metadata']['run_timestamp']} "
      f"(null = omitted, so the report is byte-identical across runs)")
print("Article 06 figures generated successfully.")
