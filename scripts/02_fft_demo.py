#!/usr/bin/env python3
"""Article 02: FFT & Frequency Domain Analysis.
Generates: assets/fig02_window_comparison.png, assets/fig02_zero_padding.png, assets/fig02_resolution.png
"""
import os
import numpy as np
from scipy.fft import fft, fftfreq
from scipy.signal import get_window
import matplotlib.pyplot as plt

np.random.seed(42)
os.makedirs('assets', exist_ok=True)

# ============================================================
# Parameters
# ============================================================
fs = 1000.0
N = 2048
T = 1.0 / fs
t = np.arange(N) * T
freqs = fftfreq(N, T)[:N//2]

# Signal 1: same as Article 1 (two well-separated frequencies)
f1, f2 = 5.0, 50.0
sig1 = (np.sin(2 * np.pi * f1 * t) + 0.5 * np.sin(2 * np.pi * f2 * t) +
        0.25 * np.random.randn(N))

# Signal 2: closely-spaced frequencies (resolution challenge)
f3, f4 = 100.0, 102.0
t2 = np.arange(2048) * T
sig2 = np.sin(2 * np.pi * f3 * t2) + np.sin(2 * np.pi * f4 * t2)

# ============================================================
# Part 1: Window comparison
# ============================================================
windows = [
    ('Rectangular', get_window('boxcar', N)),
    ('Hanning', get_window('hann', N)),
    ('Hamming', get_window('hamming', N)),
    ('Blackman', get_window('blackman', N)),
]

fig1, axes1 = plt.subplots(4, 1, figsize=(10, 10))

for i, (wname, w) in enumerate(windows):
    Xw = fft(sig1 * w)
    mag = 2.0 / N * np.abs(Xw[:N//2])
    axes1[i].plot(freqs, mag)
    axes1[i].set_xlim(0, 100)
    axes1[i].set_xlabel('Frequency (Hz)')
    axes1[i].set_ylabel('Magnitude')
    axes1[i].set_title(f'{wname} Window')
    axes1[i].grid(True, alpha=0.3)
    if wname == 'Rectangular':
        axes1[i].annotate('High side-lobes (leakage)',
                          xy=(48, 0.3), fontsize=9, color='red')

plt.tight_layout()
out1 = os.path.join('assets', 'fig02_window_comparison.png')
plt.savefig(out1, dpi=150)
print(f"Saved: {out1}")
plt.close(fig1)

# ============================================================
# Part 2: Zero-padding effect
# ============================================================
N_pad = 8192  # 4x zero-padding
freqs_pad = fftfreq(N_pad, T)[:N_pad//2]

X_nopad = fft(sig1)
mag_nopad = 2.0 / N * np.abs(X_nopad[:N//2])

X_pad = fft(sig1, n=N_pad)
mag_pad = 2.0 / N * np.abs(X_pad[:N_pad//2])

fig2, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6))

ax1.plot(freqs, mag_nopad)
ax1.set_xlim(45, 55)
ax1.set_xlabel('Frequency (Hz)')
ax1.set_ylabel('Magnitude')
ax1.set_title('Without Zero-Padding (N = 2048)')
ax1.grid(True, alpha=0.3)

ax2.plot(freqs_pad, mag_pad)
ax2.set_xlim(45, 55)
ax2.set_xlabel('Frequency (Hz)')
ax2.set_ylabel('Magnitude')
ax2.set_title('With 4x Zero-Padding (N = 8192)')
ax2.grid(True, alpha=0.3)

plt.tight_layout()
out2 = os.path.join('assets', 'fig02_zero_padding.png')
plt.savefig(out2, dpi=150)
print(f"Saved: {out2}")
plt.close(fig2)

# ============================================================
# Part 3: Frequency resolution limit
# ============================================================
X2 = fft(sig2)
mag2 = 2.0 / 2048 * np.abs(X2[:2048//2])
freqs2 = fftfreq(2048, T)[:2048//2]

fig3, ax3 = plt.subplots(figsize=(10, 4))
ax3.plot(freqs2, mag2)
ax3.set_xlim(95, 107)
ax3.set_xlabel('Frequency (Hz)')
ax3.set_ylabel('Magnitude')
ax3.set_title(f'Frequency Resolution: fs/N = {fs/2048:.3f} Hz (100 vs 102 Hz)')
ax3.axvline(100, color='r', linestyle=':', alpha=0.5, label='100 Hz')
ax3.axvline(102, color='g', linestyle=':', alpha=0.5, label='102 Hz')
ax3.legend()
ax3.grid(True, alpha=0.3)
plt.tight_layout()
out3 = os.path.join('assets', 'fig02_resolution.png')
plt.savefig(out3, dpi=150)
print(f"Saved: {out3}")
plt.close(fig3)

# ============================================================
# Part 4: Parseval verification
# ============================================================
E_time = np.sum(sig1 ** 2)
E_freq = np.sum(np.abs(X_nopad) ** 2) / N
print(f"Energy in time domain: {E_time:.6f}")
print(f"Energy in frequency domain (DFT): {E_freq:.6f}")
print(f"Ratio (should be 1): {E_time / E_freq:.6f}")

print("Article 02 figures generated successfully.")
