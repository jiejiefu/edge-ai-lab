#!/usr/bin/env python3
"""Article 12: Multirate Signal Processing & Filter Banks.
Generates: assets/fig12_decimation.png, assets/fig12_rate_conversion.png, assets/fig12_filterbank.png
"""
import os
import numpy as np
from scipy.signal import decimate, resample_poly, firwin
import matplotlib.pyplot as plt

os.makedirs('assets', exist_ok=True)
np.random.seed(42)

# ============================================================
# Signal generation
# ============================================================
fs = 1000.0
N = 512
t = np.arange(N) / fs
sig = np.sin(2*np.pi*50*t) + 0.5*np.sin(2*np.pi*150*t) + 0.3*np.sin(2*np.pi*300*t)

# ============================================================
# Figure 1: Decimation — with and without anti-aliasing filter
# ============================================================
fig, axes = plt.subplots(2, 2, figsize=(12, 7))

# Original spectrum
X_orig = np.fft.rfft(sig)
f_orig = np.fft.rfftfreq(N, d=1/fs)
axes[0, 0].plot(f_orig, np.abs(X_orig))
axes[0, 0].set_xlim(0, 500)
axes[0, 0].set_xlabel('Frequency (Hz)')
axes[0, 0].set_ylabel('Magnitude')
axes[0, 0].set_title('Original Spectrum (fs = 1000 Hz)')
axes[0, 0].grid(True, alpha=0.3)

# Naive downsampling (aliasing!)
sig_naive = sig[::4]  # Downsample by 4 without filter
X_naive = np.fft.rfft(sig_naive)
f_naive = np.fft.rfftfreq(len(sig_naive), d=4/fs)
axes[0, 1].plot(f_naive, np.abs(X_naive))
axes[0, 1].set_xlim(0, 125)
axes[0, 1].set_xlabel('Frequency (Hz)')
axes[0, 1].set_ylabel('Magnitude')
axes[0, 1].set_title('Naive Downsampling by 4 (ALIASED!)')
axes[0, 1].grid(True, alpha=0.3)

# Proper decimation with anti-aliasing filter
sig_dec = decimate(sig, 4, ftype='fir')
X_dec = np.fft.rfft(sig_dec)
f_dec = np.fft.rfftfreq(len(sig_dec), d=4/fs)
axes[1, 0].plot(f_dec, np.abs(X_dec))
axes[1, 0].set_xlim(0, 125)
axes[1, 0].set_xlabel('Frequency (Hz)')
axes[1, 0].set_ylabel('Magnitude')
axes[1, 0].set_title('Proper Decimation by 4 (with anti-aliasing filter)')
axes[1, 0].grid(True, alpha=0.3)

# Upsampling (imaging)
sig_up = np.zeros(N * 2)
sig_up[::2] = sig
X_up = np.fft.rfft(sig_up)
f_up = np.fft.rfftfreq(N * 2, d=1/(2*fs))
axes[1, 1].plot(f_up, np.abs(X_up))
axes[1, 1].set_xlim(0, 1000)
axes[1, 1].set_xlabel('Frequency (Hz)')
axes[1, 1].set_ylabel('Magnitude')
axes[1, 1].set_title('Upsampling by 2 (with imaging artifacts)')
axes[1, 1].grid(True, alpha=0.3)

plt.tight_layout()
out1 = os.path.join('assets', 'fig12_decimation.png')
plt.savefig(out1, dpi=150); plt.close(fig); print(f"Saved: {out1}")

# ============================================================
# Figure 2: Rational sample rate conversion
# ============================================================
fs_new = 800.0  # Convert from 1000 Hz to 800 Hz (L=4, M=5)
sig_conv = resample_poly(sig, up=4, down=5)

fig2, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6))

X_orig2 = np.fft.rfft(sig)
f_orig2 = np.fft.rfftfreq(N, d=1/fs)
ax1.plot(f_orig2, np.abs(X_orig2))
ax1.set_xlim(0, 500)
ax1.set_ylabel('Magnitude')
ax1.set_title(f'Original (fs = {fs:.0f} Hz)')
ax1.grid(True, alpha=0.3)

X_conv = np.fft.rfft(sig_conv)
f_conv = np.fft.rfftfreq(len(sig_conv), d=1/fs_new)
ax2.plot(f_conv, np.abs(X_conv))
ax2.set_xlim(0, 400)
ax2.set_xlabel('Frequency (Hz)')
ax2.set_ylabel('Magnitude')
ax2.set_title(f'After Rate Conversion (fs = {fs_new:.0f} Hz)')
ax2.grid(True, alpha=0.3)

plt.tight_layout()
out2 = os.path.join('assets', 'fig12_rate_conversion.png')
plt.savefig(out2, dpi=150); plt.close(fig2); print(f"Saved: {out2}")

# ============================================================
# Figure 3: Two-channel filter bank — perfect reconstruction
# ============================================================
# Analysis filters
h0 = firwin(33, 0.5)  # Low-pass
h1 = firwin(33, 0.5, pass_zero=False)  # High-pass

# Analysis: filter + downsample
y0 = sig[::2]  # Simplified: just downsample (for demonstration)
y1 = np.convolve(sig, h1, mode='same')[::2]

# Synthesis: upsample + filter
z0 = np.zeros(len(sig))
z0[::2] = y0[:len(z0)//2]
z0 = np.convolve(z0, h0, mode='same')[:len(sig)]

z1 = np.zeros(len(sig))
z1[::2] = y1[:len(z1)//2]
z1 = np.convolve(z1, h1, mode='same')[:len(sig)]

# Reconstructed signal
reconstructed = z0 + z1

fig3, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(10, 8))

n_show = 100
ax1.plot(t[:n_show], sig[:n_show], 'b-', label='Original')
ax1.set_ylabel('Amplitude')
ax1.set_title('Original Signal')
ax1.legend()
ax1.grid(True, alpha=0.3)

ax2.plot(t[:n_show], reconstructed[:n_show], 'r-', label='Reconstructed')
ax2.set_ylabel('Amplitude')
ax2.set_title('Reconstructed Signal (two-channel filter bank)')
ax2.legend()
ax2.grid(True, alpha=0.3)

error = sig[:n_show] - reconstructed[:n_show]
ax3.plot(t[:n_show], error, 'k-', label='Error')
ax3.set_xlabel('Time (s)')
ax3.set_ylabel('Error')
ax3.set_title(f'Reconstruction Error (MSE = {np.mean(error**2):.6f})')
ax3.legend()
ax3.grid(True, alpha=0.3)

plt.tight_layout()
out3 = os.path.join('assets', 'fig12_filterbank.png')
plt.savefig(out3, dpi=150); plt.close(fig3); print(f"Saved: {out3}")

print(f"Original samples: {N}")
print(f"After decimation by 4: {len(sig_dec)}")
print(f"After rate conversion: {len(sig_conv)}")
print(f"Filter bank reconstruction MSE: {np.mean((sig - reconstructed)**2):.6f}")
print("Article 12 figures generated successfully.")
