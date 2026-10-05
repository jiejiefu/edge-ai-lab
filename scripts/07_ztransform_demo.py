#!/usr/bin/env python3
"""Article 07: Z-Transform & Digital System Analysis.
Generates: assets/fig07_polezero.png, assets/fig07_freqz.png, assets/fig07_impulse.png
"""
import os
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import tf2zpk, freqz, lfilter

os.makedirs('assets', exist_ok=True)

# System 1: Stable second-order low-pass filter
b1 = [0.1, 0.2, 0.1]
a1 = [1.0, -1.2, 0.5]
z1, p1, k1 = tf2zpk(b1, a1)
print(f"System 1 (stable): Poles={p1}, Stable={all(np.abs(p1) < 1)}")

# System 2: Unstable system
b2 = [1.0, -0.5]
a2 = [1.0, -1.5, 0.7]
z2, p2, k2 = tf2zpk(b2, a2)
print(f"System 2 (unstable): Poles={p2}, Stable={all(np.abs(p2) < 1)}")

# Figure 1: Pole-zero plots
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
for ax, z, p, title in [(axes[0], z1, p1, 'System 1 (Stable)'), (axes[1], z2, p2, 'System 2 (Unstable)')]:
    theta = np.linspace(0, 2*np.pi, 200)
    ax.plot(np.cos(theta), np.sin(theta), 'k--', alpha=0.3, label='Unit circle')
    ax.plot(np.real(z), np.imag(z), 'o', markersize=10, fillstyle='none', markeredgecolor='blue', markeredgewidth=2, label='Zeros')
    ax.plot(np.real(p), np.imag(p), 'x', markersize=10, markeredgewidth=2, color='red', label='Poles')
    ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel('Real'); ax.set_ylabel('Imaginary'); ax.set_title(title)
    ax.axhline(0, color='gray', linewidth=0.5); ax.axvline(0, color='gray', linewidth=0.5)
    ax.set_aspect('equal'); ax.legend(fontsize=9); ax.grid(True, alpha=0.3)
plt.tight_layout()
out1 = os.path.join('assets', 'fig07_polezero.png')
plt.savefig(out1, dpi=150); plt.close(fig)
print(f"Saved: {out1}")

# Figure 2: Frequency response
w, h = freqz(b1, a1, worN=1024)
freq_hz = w / np.pi * 500
fig2, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6))
ax1.plot(freq_hz, 20 * np.log10(np.abs(h))); ax1.set_xlim(0, 500)
ax1.set_xlabel('Frequency (Hz)'); ax1.set_ylabel('Magnitude (dB)'); ax1.set_title('Frequency Response — Magnitude'); ax1.grid(True, alpha=0.3)
ax2.plot(freq_hz, np.angle(h) * 180 / np.pi); ax2.set_xlim(0, 500)
ax2.set_xlabel('Frequency (Hz)'); ax2.set_ylabel('Phase (degrees)'); ax2.set_title('Frequency Response — Phase'); ax2.grid(True, alpha=0.3)
plt.tight_layout()
out2 = os.path.join('assets', 'fig07_freqz.png')
plt.savefig(out2, dpi=150); plt.close(fig2)
print(f"Saved: {out2}")

# Figure 3: Impulse response
N_imp = 50
impulse = np.zeros(N_imp); impulse[0] = 1.0
h1_resp = lfilter(b1, a1, impulse)
h2_resp = lfilter(b2, a2, impulse)
fig3, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 5))
n = np.arange(N_imp)
ax1.stem(n, h1_resp, linefmt='b-', markerfmt='bo', basefmt='k-')
ax1.set_xlabel('Sample n'); ax1.set_ylabel('Amplitude'); ax1.set_title('Impulse Response — Stable System'); ax1.grid(True, alpha=0.3)
ax2.stem(n, h2_resp, linefmt='r-', markerfmt='ro', basefmt='k-')
ax2.set_xlabel('Sample n'); ax2.set_ylabel('Amplitude'); ax2.set_title('Impulse Response — Unstable System'); ax2.grid(True, alpha=0.3)
plt.tight_layout()
out3 = os.path.join('assets', 'fig07_impulse.png')
plt.savefig(out3, dpi=150); plt.close(fig3)
print(f"Saved: {out3}")
print("Article 07 figures generated successfully.")
