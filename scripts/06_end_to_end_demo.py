#!/usr/bin/env python3
"""Article 06: End-to-End ECG Analysis Pipeline.
Generates: assets/fig06_pipeline.png, pipeline_report.json
"""
import os
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import butter, lfilter, stft, get_window
import pywt
import json
from datetime import datetime

np.random.seed(42)
os.makedirs('assets', exist_ok=True)

# Configuration
config = {
    'fs': 360.0,
    'duration': 10.0,
    'cutoff_low': 0.5,
    'cutoff_high': 45.0,
    'wavelet': 'db6',
    'level': 6,
    'threshold_mode': 'soft',
    'stft_window': 128,
    'stft_overlap': 64,
}

fs = config['fs']
dt = 1.0 / fs
N = int(config['duration'] * fs)
t = np.arange(N) * dt

# Stage 1: Generate synthetic ECG
hr = 72
beat_interval = fs / (hr / 60.0)
ecg = np.zeros(N)
for i in range(int(config['duration'] * hr / 60)):
    center = int(i * beat_interval)
    if center + 30 < N and center - 10 >= 0:
        ecg[center:center+30] = np.exp(-((np.arange(30) - 8) ** 2) / 4) * 1.2
        ecg[center-10:center+20] += np.exp(-((np.arange(30) - 2) ** 2) / 8) * -0.3

baseline = 0.3 * np.sin(2 * np.pi * 0.2 * t)
muscle = 0.1 * np.random.randn(N)
plc = 0.15 * np.sin(2 * np.pi * 60 * t)
raw = ecg + baseline + muscle + plc

# Stage 2: Preprocessing
nyquist = 0.5 * fs
b_hp, a_hp = butter(4, config['cutoff_low'] / nyquist, btype='high')
ecg_hp = lfilter(b_hp, a_hp, raw)
b_lp, a_lp = butter(4, config['cutoff_high'] / nyquist, btype='low')
ecg_filtered = lfilter(b_lp, a_lp, ecg_hp)

# Stage 3: Wavelet denoising
coeffs = pywt.wavedec(ecg_filtered, config['wavelet'], level=config['level'])
sigma = np.median(np.abs(coeffs[-1])) / 0.6745
threshold = sigma * np.sqrt(2 * np.log(N))
denoised_coeffs = [coeffs[0]] + [
    pywt.threshold(c, threshold, mode=config['threshold_mode'])
    for c in coeffs[1:]
]
ecg_denoised = pywt.waverec(denoised_coeffs, config['wavelet'])[:N]

# Stage 4: STFT
nperseg = config['stft_window']
f_stft, t_stft, Zxx = stft(
    ecg_denoised, fs=fs,
    window=get_window('hann', nperseg),
    nperseg=nperseg,
    noverlap=config['stft_overlap']
)

# Stage 5: Heart rate estimation
signal_power = ecg_denoised ** 2
peak_threshold = 0.6 * np.max(signal_power)
peaks = []
for i in range(1, N - 1):
    if signal_power[i] > peak_threshold and \
       signal_power[i] > signal_power[i-1] and \
       signal_power[i] > signal_power[i+1]:
        peaks.append(i)

rr_intervals = np.diff(peaks) / fs * 1000
hr_estimate = 60000 / np.mean(rr_intervals) if len(rr_intervals) > 0 else 0

# Stage 6: Visualization
fig = plt.figure(figsize=(14, 10))

ax1 = fig.add_subplot(3, 2, 1)
idx_3s = int(3 * fs)
ax1.plot(t[:idx_3s], raw[:idx_3s], alpha=0.5, label='Raw')
ax1.plot(t[:idx_3s], ecg_denoised[:idx_3s], label='Denoised')
ax1.set_xlabel('Time (s)')
ax1.set_ylabel('Amplitude')
ax1.set_title('Stage 1-3: Preprocessing & Denoising')
ax1.legend()
ax1.grid(True)

ax2 = fig.add_subplot(3, 2, 2)
beat_start = int(1.0 * fs)
beat_end = beat_start + int(1.0 * fs)
ax2.plot(t[beat_start:beat_end], ecg_denoised[beat_start:beat_end], 'b-')
ax2.plot(t[beat_start:beat_end], ecg[beat_start:beat_end], 'r--', alpha=0.7, label='Ground Truth')
ax2.set_xlabel('Time (s)')
ax2.set_ylabel('Amplitude')
ax2.set_title('Stage 3: Single Beat Detail')
ax2.legend()
ax2.grid(True)

ax3 = fig.add_subplot(3, 2, (3, 4))
f_lim = np.where(f_stft <= 50)[0]
pcm = ax3.pcolormesh(t_stft, f_stft[f_lim], np.abs(Zxx[f_lim, :]),
                      shading='gouraud', cmap='inferno')
ax3.set_xlabel('Time (s)')
ax3.set_ylabel('Frequency (Hz)')
ax3.set_title('Stage 4: STFT Spectrogram')
fig.colorbar(pcm, ax=ax3, label='Magnitude')

ax4 = fig.add_subplot(3, 2, 5)
cA4, cD4, cD3, cD2, cD1 = pywt.wavedec(ecg_denoised, config['wavelet'], level=4)
ax4.plot(np.abs(cD4), label='cD4 (detail, level 4)')
ax4.plot(np.abs(cA4), label='cA4 (approx, level 4)')
ax4.set_xlabel('Coefficient Index')
ax4.set_ylabel('Magnitude')
ax4.set_title('Stage 3: DWT Detail & Approximation Coefficients')
ax4.legend()
ax4.grid(True)

ax5 = fig.add_subplot(3, 2, 6)
ax5.plot(rr_intervals, 'o-', markersize=3)
ax5.axhline(np.mean(rr_intervals), color='r', linestyle='--',
            label=f'Mean RR = {np.mean(rr_intervals):.0f} ms')
ax5.set_xlabel('Beat Number')
ax5.set_ylabel('RR Interval (ms)')
ax5.set_title('Stage 5: Heart Rate Variability')
ax5.legend()
ax5.grid(True)

plt.tight_layout()
out = os.path.join('assets', 'fig06_pipeline.png')
plt.savefig(out, dpi=150)
print(f"Saved: {out}")
plt.close(fig)

# Stage 7: Generate Summary Report
report = {
    'pipeline_summary': {
        'task': 'ECG Signal Analysis Pipeline',
        'date': datetime.now().isoformat(),
        'config': config
    },
    'stages': [
        {'stage': 'data_loading', 'samples': N, 'sampling_rate_hz': fs},
        {'stage': 'preprocessing', 'highpass_cutoff_hz': config['cutoff_low'], 'lowpass_cutoff_hz': config['cutoff_high']},
        {'stage': 'wavelet_denoising', 'wavelet': config['wavelet'], 'level': config['level']},
        {'stage': 'stft_analysis', 'window_length': nperseg},
        {'stage': 'heart_rate_estimation', 'num_peaks_detected': len(peaks), 'mean_hr_bpm': float(hr_estimate)},
    ],
    'results': {
        'estimated_heart_rate_bpm': float(hr_estimate),
        'num_beats_detected': len(peaks),
    }
}

with open('pipeline_report.json', 'w') as f:
    json.dump(report, f, indent=2)

print("Pipeline complete. Report saved to pipeline_report.json")
print(f"Estimated heart rate: {hr_estimate:.1f} BPM")
print(f"Beats detected: {len(peaks)}")
print("Article 06 figures generated successfully.")
