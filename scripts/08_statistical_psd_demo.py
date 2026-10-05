#!/usr/bin/env python3
"""Article 08: Statistical Signal Processing & PSD Estimation."""
import os
import numpy as np
from scipy.signal import welch, periodogram
import matplotlib.pyplot as plt

os.makedirs('assets', exist_ok=True)
np.random.seed(42)

fs = 1000.0; N = 4096; t = np.arange(N) / fs
white = np.random.randn(N)
colored = np.zeros(N); colored[0] = np.random.randn()
for n in range(1, N): colored[n] = 0.9 * colored[n-1] + np.random.randn()
sig = np.sin(2*np.pi*50*t) + 0.5*np.sin(2*np.pi*120*t) + 0.3*np.random.randn(N)

# Figure 1: PSD comparison
fig, axes = plt.subplots(3, 1, figsize=(10, 9))
f_p, P_p = periodogram(white, fs=fs)
axes[0].plot(f_p, 10*np.log10(P_p+1e-12), alpha=0.7)
axes[0].set_ylabel('PSD (dB/Hz)'); axes[0].set_title('Periodogram (high variance)'); axes[0].grid(True, alpha=0.3)
f_w1, P_w1 = welch(white, fs=fs, nperseg=128)
axes[1].plot(f_w1, 10*np.log10(P_w1+1e-12), alpha=0.7)
axes[1].set_ylabel('PSD (dB/Hz)'); axes[1].set_title('Welch (nperseg=128)'); axes[1].grid(True, alpha=0.3)
f_w2, P_w2 = welch(white, fs=fs, nperseg=1024)
axes[2].plot(f_w2, 10*np.log10(P_w2+1e-12), alpha=0.7)
axes[2].set_xlabel('Frequency (Hz)'); axes[2].set_ylabel('PSD (dB/Hz)'); axes[2].set_title('Welch (nperseg=1024)'); axes[2].grid(True, alpha=0.3)
plt.tight_layout()
out1 = os.path.join('assets', 'fig08_psd_comparison.png')
plt.savefig(out1, dpi=150); plt.close(fig); print(f"Saved: {out1}")

# Figure 2: Colored noise
fig2, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6))
f_c, P_c = welch(colored, fs=fs, nperseg=512)
ax1.plot(f_c, 10*np.log10(P_c+1e-12)); ax1.set_xlim(0, 500)
ax1.set_ylabel('PSD (dB/Hz)'); ax1.set_title('AR(1) Colored Noise PSD'); ax1.grid(True, alpha=0.3)
max_lag = 100; acf = np.correlate(colored, colored, mode='full')[N-1:N-1+max_lag]; acf = acf/acf[0]
ax2.stem(np.arange(max_lag), acf, linefmt='b-', markerfmt='bo', basefmt='k-')
ax2.set_xlabel('Lag'); ax2.set_ylabel('Autocorrelation'); ax2.set_title('Autocorrelation (exponential decay)'); ax2.grid(True, alpha=0.3)
plt.tight_layout()
out2 = os.path.join('assets', 'fig08_colored_noise.png')
plt.savefig(out2, dpi=150); plt.close(fig2); print(f"Saved: {out2}")

# Figure 3: Sinewave PSD
f_s, P_s = welch(sig, fs=fs, nperseg=512)
fig3, ax3 = plt.subplots(figsize=(10, 4))
ax3.plot(f_s, 10*np.log10(P_s+1e-12)); ax3.set_xlim(0, 200)
ax3.set_xlabel('Frequency (Hz)'); ax3.set_ylabel('PSD (dB/Hz)')
ax3.set_title('Welch PSD: 50 Hz + 120 Hz in Noise')
ax3.axvline(50, color='r', linestyle='--', alpha=0.5, label='50 Hz')
ax3.axvline(120, color='g', linestyle='--', alpha=0.5, label='120 Hz')
ax3.legend(); ax3.grid(True, alpha=0.3)
plt.tight_layout()
out3 = os.path.join('assets', 'fig08_sinewave_psd.png')
plt.savefig(out3, dpi=150); plt.close(fig3); print(f"Saved: {out3}")
print("Article 08 figures generated successfully.")
