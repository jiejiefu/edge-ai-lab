#!/usr/bin/env python3
"""Article 09: FIR Filter Design Methods.
Generates: assets/fig09_window_method.png, assets/fig09_pm_vs_window.png, assets/fig09_impulse.png
"""
import os
import numpy as np
from scipy.signal import firwin, remez, freqz
import matplotlib.pyplot as plt

os.makedirs('assets', exist_ok=True)
np.random.seed(42)

# ============================================================
# Filter specifications
# ============================================================
fs = 1000.0
cutoff = 100.0       # Cutoff frequency (Hz)
transition = 20.0    # Transition bandwidth (Hz)
nyquist = fs / 2

# Estimate order for Hamming window: M ≈ 3.3 / (transition_width_normalized)
M_win = int(np.ceil(3.3 * fs / transition))
if M_win % 2 == 0:
    M_win += 1  # Ensure odd for Type I linear phase

# ============================================================
# Figure 1: Window method — different windows
# ============================================================
windows = ['hamming', 'hann', 'blackman']
fig1, axes = plt.subplots(2, 1, figsize=(10, 7))

for wname in windows:
    h = firwin(M_win, cutoff, window=wname, fs=fs)
    w, H = freqz(h, worN=2048, fs=fs)
    axes[0].plot(w, 20 * np.log10(np.abs(H) + 1e-12), label=wname.capitalize())

axes[0].axvline(cutoff, color='k', linestyle='--', alpha=0.3, label='Cutoff')
axes[0].axhline(-3, color='r', linestyle=':', alpha=0.5, label='-3 dB')
axes[0].axhline(-40, color='g', linestyle=':', alpha=0.5, label='-40 dB')
axes[0].set_xlim(0, 200)
axes[0].set_ylim(-80, 5)
axes[0].set_ylabel('Magnitude (dB)')
axes[0].set_title(f'Window Method FIR Low-Pass (M={M_win})')
axes[0].legend(fontsize=9)
axes[0].grid(True, alpha=0.3)

# Phase response
h_ham = firwin(M_win, cutoff, window='hamming', fs=fs)
w, H = freqz(h_ham, worN=2048, fs=fs)
axes[1].plot(w, np.unwrap(np.angle(H)) * 180 / np.pi)
axes[1].set_xlim(0, 200)
axes[1].set_xlabel('Frequency (Hz)')
axes[1].set_ylabel('Phase (degrees)')
axes[1].set_title('Phase Response (linear phase)')
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
out1 = os.path.join('assets', 'fig09_window_method.png')
plt.savefig(out1, dpi=150); plt.close(fig1); print(f"Saved: {out1}")

# ============================================================
# Figure 2: Parks-McClellan vs Window method
# ============================================================
bands = [0, cutoff - transition/2, cutoff + transition/2, nyquist]
desired = [1, 0]
weights = [1, 10]  # Heavier weight on stopband
M_pm = M_win  # Same order for fair comparison

h_pm = remez(M_pm + 1, bands, desired, weight=weights, fs=fs)

fig2, ax = plt.subplots(figsize=(10, 5))

w_pm, H_pm = freqz(h_pm, worN=2048, fs=fs)
ax.plot(w_pm, 20 * np.log10(np.abs(H_pm) + 1e-12), label=f'Parks-McClellan (M={M_pm})', linewidth=2)

w_w, H_w = freqz(h_ham, worN=2048, fs=fs)
ax.plot(w_w, 20 * np.log10(np.abs(H_w) + 1e-12), label=f'Hamming Window (M={M_win})', linewidth=1.5, linestyle='--')

ax.axvline(cutoff, color='k', linestyle='--', alpha=0.3)
ax.axhline(-40, color='g', linestyle=':', alpha=0.5)
ax.set_xlim(0, 200)
ax.set_ylim(-80, 5)
ax.set_xlabel('Frequency (Hz)')
ax.set_ylabel('Magnitude (dB)')
ax.set_title('Parks-McClellan vs Window Method — Same Order Comparison')
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)

plt.tight_layout()
out2 = os.path.join('assets', 'fig09_pm_vs_window.png')
plt.savefig(out2, dpi=150); plt.close(fig2); print(f"Saved: {out2}")

# ============================================================
# Figure 3: Impulse responses
# ============================================================
fig3, ax3 = plt.subplots(figsize=(10, 4))
n_ham = np.arange(len(h_ham))
n_pm = np.arange(len(h_pm))
ax3.stem(n_ham, h_ham, linefmt='b-', markerfmt='bo', basefmt='k-', label=f'Hamming (M={M_win})')
ax3.stem(n_pm, h_pm, linefmt='r--', markerfmt='rx', basefmt='k-', label=f'Parks-McClellan (M={len(h_pm)-1})')
ax3.set_xlabel('Sample n')
ax3.set_ylabel('Coefficient')
ax3.set_title('FIR Filter Impulse Responses (symmetric = linear phase)')
ax3.legend()
ax3.grid(True, alpha=0.3)
plt.tight_layout()
out3 = os.path.join('assets', 'fig09_impulse.png')
plt.savefig(out3, dpi=150); plt.close(fig3); print(f"Saved: {out3}")

print("Article 09 figures generated successfully.")
