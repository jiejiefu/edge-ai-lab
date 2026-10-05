#!/usr/bin/env python3
"""Article 05: Advanced Wavelet Techniques — Denoising & Wavelet Packets.
Generates: assets/fig05_denoising.png, assets/fig05_wp.png
"""
import os
import numpy as np
import pywt
import matplotlib.pyplot as plt

np.random.seed(42)
os.makedirs('assets', exist_ok=True)

# Generate noisy signal
n = 2048
fs = 1000.0
t = np.arange(n) / fs
clean = np.sin(2 * np.pi * 5 * t)
noise = 0.3 * np.random.randn(n)
sig = clean + noise

# 1. Decomposition
wavelet = 'db4'
level = 5
coeffs = pywt.wavedec(sig, wavelet, level=level)

# 2. Thresholding (universal threshold)
sigma = np.median(np.abs(coeffs[-1])) / 0.6745
threshold = sigma * np.sqrt(2 * np.log(n))

# Hard thresholding
coeffs_hard = [coeffs[0]] + [pywt.threshold(c, threshold, mode='hard') for c in coeffs[1:]]
sig_hard = pywt.waverec(coeffs_hard, wavelet)

# Soft thresholding
coeffs_soft = [coeffs[0]] + [pywt.threshold(c, threshold, mode='soft') for c in coeffs[1:]]
sig_soft = pywt.waverec(coeffs_soft, wavelet)

# 3. Evaluation
mse_hard = np.mean((sig_hard[:n] - clean) ** 2)
mse_soft = np.mean((sig_soft[:n] - clean) ** 2)
snr_hard = 10 * np.log10(np.var(clean) / mse_hard)
snr_soft = 10 * np.log10(np.var(clean) / mse_soft)

print(f"Hard thresholding: MSE={mse_hard:.6f}, SNR={snr_hard:.2f} dB")
print(f"Soft thresholding: MSE={mse_soft:.6f}, SNR={snr_soft:.2f} dB")

# Plot results
fig, axes = plt.subplots(3, 1, figsize=(12, 8))

axes[0].plot(t, sig, alpha=0.7, label='Noisy')
axes[0].plot(t, clean, 'k--', label='Clean', linewidth=1)
axes[0].set_ylabel('Amplitude')
axes[0].set_title('Original Noisy Signal vs Clean')
axes[0].legend()
axes[0].grid(True)

axes[1].plot(t, sig_hard[:n], label=f'Hard (SNR={snr_hard:.1f} dB)')
axes[1].plot(t, clean, 'k--', label='Clean', alpha=0.7)
axes[1].set_ylabel('Amplitude')
axes[1].set_title(f'Hard Thresholding (db4, level={level})')
axes[1].legend()
axes[1].grid(True)

axes[2].plot(t, sig_soft[:n], label=f'Soft (SNR={snr_soft:.1f} dB)')
axes[2].plot(t, clean, 'k--', label='Clean', alpha=0.7)
axes[2].set_xlabel('Time (s)')
axes[2].set_ylabel('Amplitude')
axes[2].set_title(f'Soft Thresholding (db4, level={level})')
axes[2].legend()
axes[2].grid(True)

plt.tight_layout()
out1 = os.path.join('assets', 'fig05_denoising.png')
plt.savefig(out1, dpi=150)
print(f"Saved: {out1}")
plt.close(fig)

# Wavelet Packet example
wp = pywt.WaveletPacket(data=sig, wavelet='db4', mode='symmetric', maxlevel=3)
nodes = [node.path for node in wp.get_level(3, 'natural')]
energies = [np.sum(np.square(wp[node].data)) for node in nodes]

fig2, ax2 = plt.subplots(figsize=(10, 4))
ax2.bar(range(len(nodes)), energies, tick_label=nodes)
ax2.set_xlabel('Node (level 3)')
ax2.set_ylabel('Energy')
ax2.set_title('Wavelet Packet Energy Distribution (Level 3)')
ax2.grid(True, alpha=0.3)
plt.tight_layout()
out2 = os.path.join('assets', 'fig05_wp.png')
plt.savefig(out2, dpi=150)
print(f"Saved: {out2}")
plt.close(fig2)

print("Article 05 figures generated successfully.")
