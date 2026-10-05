#!/usr/bin/env python3
"""Article 04: STFT & Time-Frequency Analysis.
Generates: assets/fig04_spectrogram.png, assets/fig04_window_compare.png
"""
import os
import numpy as np
from scipy.signal import stft, get_window
import matplotlib.pyplot as plt

os.makedirs('assets', exist_ok=True)

# Parameters
fs = 1000.0
N = 1024
T = 1.0 / fs
t = np.arange(N) * T

# Generate frequency-hopping signal
hop1 = np.sin(2 * np.pi * 40 * t[:N//2])
hop2 = np.sin(2 * np.pi * 120 * t[N//2:])
sig = np.concatenate([hop1, hop2])

# STFT with three different window lengths for comparison
window_lengths = [128, 256, 512]
fig, axes = plt.subplots(3, 1, figsize=(10, 8))

for i, nperseg in enumerate(window_lengths):
    f, t_stft, Zxx = stft(
        sig, fs=fs,
        window=get_window('hann', nperseg),
        nperseg=nperseg,
        noverlap=nperseg // 2
    )
    freq_limit = 200
    f_idx = np.where(f <= freq_limit)[0]
    
    pcm = axes[i].pcolormesh(
        t_stft, f[f_idx], np.abs(Zxx[f_idx, :]),
        shading='gouraud', cmap='viridis'
    )
    axes[i].set_ylabel('Frequency [Hz]')
    axes[i].set_title(f'Window Length = {nperseg} samples')
    axes[i].grid(True, alpha=0.3)
    fig.colorbar(pcm, ax=axes[i], label='Magnitude')

axes[-1].set_xlabel('Time [sec]')
plt.tight_layout()
out1 = os.path.join('assets', 'fig04_spectrogram.png')
plt.savefig(out1, dpi=150)
print(f"Saved: {out1}")
plt.close(fig)

# Compare Hanning vs Rectangular window
fig2, axes2 = plt.subplots(2, 1, figsize=(10, 5))

for idx, (win_name, win_func) in enumerate([('Hanning', 'hann'), ('Rectangular', 'boxcar')]):
    f, t_stft, Zxx = stft(
        sig, fs=fs,
        window=get_window(win_func, 256),
        nperseg=256,
        noverlap=128
    )
    f_idx = np.where(f <= 200)[0]
    pcm = axes2[idx].pcolormesh(
        t_stft, f[f_idx], np.abs(Zxx[f_idx, :]),
        shading='gouraud', cmap='inferno'
    )
    axes2[idx].set_ylabel('Frequency [Hz]')
    axes2[idx].set_title(f'{win_name} Window')
    fig2.colorbar(pcm, ax=axes2[idx], label='Magnitude')

axes2[-1].set_xlabel('Time [sec]')
plt.tight_layout()
out2 = os.path.join('assets', 'fig04_window_compare.png')
plt.savefig(out2, dpi=150)
print(f"Saved: {out2}")
plt.close(fig2)

print("Article 04 figures generated successfully.")
