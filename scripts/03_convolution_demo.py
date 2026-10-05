#!/usr/bin/env python3
"""Article 03: Filtering & Convolution.
Generates: assets/fig03_convolution.png
"""
import os
import numpy as np
from scipy.signal import butter, lfilter, freqz
import matplotlib.pyplot as plt

np.random.seed(42)
os.makedirs('assets', exist_ok=True)

# Parameters
N = 1024
fs = 1000.0
dt = 1.0 / fs
t = np.arange(N) * dt
freq = 5.0

# Generate noisy signal
clean = np.sin(2 * np.pi * freq * t)
noise = 0.5 * np.random.randn(N)
sig = clean + noise

# Design 4th-order Butterworth low-pass filter
cutoff = 20.0
nyquist = 0.5 * fs
norm_cutoff = cutoff / nyquist
b, a = butter(N=4, Wn=norm_cutoff, btype='low')

# Apply filter
filtered = lfilter(b, a, sig)

# Plot results
fig, axes = plt.subplots(2, 2, figsize=(12, 6))

axes[0, 0].plot(t, sig, alpha=0.7, label='Noisy')
axes[0, 0].plot(t, clean, 'k--', label='Clean')
axes[0, 0].set_xlabel('Time (s)')
axes[0, 0].set_ylabel('Amplitude')
axes[0, 0].set_title('Time Domain: Noisy vs Clean')
axes[0, 0].legend()
axes[0, 0].grid(True)

axes[0, 1].plot(t, filtered, label='Filtered (IIR)')
axes[0, 1].plot(t, clean, 'k--', alpha=0.7, label='Clean')
axes[0, 1].set_xlabel('Time (s)')
axes[0, 1].set_title('Time Domain: Filtered vs Clean')
axes[0, 1].legend()
axes[0, 1].grid(True)

# Frequency response of filter
w, h = freqz(b, a, worN=8000)
axes[1, 0].plot(0.5 * fs * w / np.pi, 20 * np.log10(np.abs(h)))
axes[1, 0].axvline(cutoff, color='r', linestyle='--', label=f'Cutoff {cutoff} Hz')
axes[1, 0].set_xlim(0, 100)
axes[1, 0].set_xlabel('Frequency (Hz)')
axes[1, 0].set_ylabel('Magnitude (dB)')
axes[1, 0].set_title('Filter Frequency Response')
axes[1, 0].legend()
axes[1, 0].grid(True)

# Spectra comparison
freqs = np.fft.rfftfreq(N, d=dt)
sig_fft = np.abs(np.fft.rfft(sig))
filt_fft = np.abs(np.fft.rfft(filtered))
axes[1, 1].semilogy(freqs, sig_fft, alpha=0.7, label='Noisy')
axes[1, 1].semilogy(freqs, filt_fft, label='Filtered')
axes[1, 1].set_xlim(0, 100)
axes[1, 1].set_xlabel('Frequency (Hz)')
axes[1, 1].set_ylabel('Magnitude')
axes[1, 1].set_title('Spectrum Before/After Filtering')
axes[1, 1].legend()
axes[1, 1].grid(True)

plt.tight_layout()
out = os.path.join('assets', 'fig03_convolution.png')
plt.savefig(out, dpi=150)
print(f"Saved: {out}")
plt.close(fig)

print("Article 03 figures generated successfully.")
