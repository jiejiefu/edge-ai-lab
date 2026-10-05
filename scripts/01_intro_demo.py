#!/usr/bin/env python3
"""Article 01: Signal Processing Intro — Time domain to frequency domain.
Generates: assets/fig01_intro_overview.png, assets/fig01_windowing.png
"""
import os
import numpy as np
from scipy.fft import fft, fftfreq
from scipy.signal import get_window
import matplotlib.pyplot as plt

np.random.seed(42)

# Ensure output directory exists
os.makedirs('assets', exist_ok=True)

# ============================================================
# Parameters
# ============================================================
fs = 1000.0          # Sampling frequency (Hz) - well above Nyquist
T = 1.0 / fs
N = 2048
t = np.arange(N) * T
freqs_fft = fftfreq(N, T)[:N//2]  # Positive frequencies only

# ============================================================
# Generate synthetic signal
# ============================================================
f1, f2 = 5.0, 50.0
clean = np.sin(2 * np.pi * f1 * t) + 0.5 * np.sin(2 * np.pi * f2 * t)
noise = 0.25 * np.random.randn(N)
sig = clean + noise

print(f"Signal length: {N} samples at fs={fs} Hz")
print(f"Frequency components: {f1} Hz, {f2} Hz")
print(f"Nyquist frequency: {fs/2} Hz")

# ============================================================
# FFT spectrum
# ============================================================
X = fft(sig)
mag = 2.0 / N * np.abs(X[:N//2])

# ============================================================
# Aliasing demonstration (undersampled version)
# ============================================================
fs_low = 60.0       # Below Nyquist for 50 Hz component!
T_low = 1.0 / fs_low
N_low = int(N * fs_low / fs)
t_low = np.arange(N_low) * T_low
sig_low = np.sin(2 * np.pi * f1 * t_low) + 0.5 * np.sin(2 * np.pi * f2 * t_low)

X_low = fft(sig_low)
freqs_low = fftfreq(N_low, T_low)[:N_low//2]
mag_low = 2.0 / N_low * np.abs(X_low[:N_low//2])

# ============================================================
# Multi-panel visualization
# ============================================================
fig, axes = plt.subplots(2, 2, figsize=(12, 7))

# Panel A: Time-domain signal
axes[0, 0].plot(t[:500], sig[:500], label='Noisy signal')
axes[0, 0].plot(t[:500], clean[:500], 'k--', alpha=0.7, label='Clean components')
axes[0, 0].set_xlabel('Time (s)')
axes[0, 0].set_ylabel('Amplitude')
axes[0, 0].set_title('(a) Time Domain')
axes[0, 0].legend(fontsize=8)
axes[0, 0].grid(True, alpha=0.3)

# Panel B: Full spectrum
axes[0, 1].plot(freqs_fft, mag)
axes[0, 1].set_xlim(0, 100)
axes[0, 1].set_xlabel('Frequency (Hz)')
axes[0, 1].set_ylabel('Magnitude')
axes[0, 1].set_title('(b) Frequency Spectrum (fs = 1000 Hz)')
axes[0, 1].grid(True, alpha=0.3)

# Panel C: Zoomed spectrum around peaks
axes[1, 0].plot(freqs_fft, mag)
axes[1, 0].set_xlim(0, 60)
axes[1, 0].set_xlabel('Frequency (Hz)')
axes[1, 0].set_ylabel('Magnitude')
axes[1, 0].set_title('(c) Zoomed Spectrum (0-60 Hz)')
axes[1, 0].grid(True, alpha=0.3)
# Annotate peaks
for peak_freq in [f1, f2]:
    idx = np.argmin(np.abs(freqs_fft - peak_freq))
    axes[1, 0].axvline(peak_freq, color='r', linestyle='--', alpha=0.5)
    axes[1, 0].annotate(f'{peak_freq:.0f} Hz',
                        xy=(peak_freq, mag[idx]),
                        xytext=(peak_freq + 5, mag[idx] * 0.8),
                        arrowprops=dict(arrowstyle='->', color='r'))

# Panel D: Aliasing demonstration
axes[1, 1].plot(freqs_low, mag_low)
axes[1, 1].set_xlim(0, fs_low / 2)
axes[1, 1].set_xlabel('Frequency (Hz)')
axes[1, 1].set_ylabel('Magnitude')
axes[1, 1].set_title(f'(d) Aliasing (fs = {fs_low:.0f} Hz < 2 x 50 Hz)')
axes[1, 1].grid(True, alpha=0.3)
# Mark where 50 Hz gets aliased to
alias_freq = abs(50 - round(50 / fs_low) * fs_low)
axes[1, 1].axvline(alias_freq, color='orange', linestyle=':', linewidth=2,
                   label=f'Aliased 50 Hz -> {alias_freq:.0f} Hz')
axes[1, 1].legend(fontsize=8)

plt.tight_layout()
out_path = os.path.join('assets', 'fig01_intro_overview.png')
plt.savefig(out_path, dpi=150)
print(f"Saved: {out_path}")
plt.close(fig)

# ============================================================
# Window comparison (brief teaser — full analysis in Article 2)
# ============================================================
fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

for ax, wname in zip([ax1, ax2], ['boxcar', 'hann']):
    w = get_window(wname, N)
    Xw = fft(sig * w)
    mag_w = 2.0 / N * np.abs(Xw[:N//2])
    ax.plot(freqs_fft, mag_w)
    ax.set_xlim(0, 100)
    ax.set_xlabel('Frequency (Hz)')
    ax.set_ylabel('Magnitude')
    ax.set_title(f'Window: {wname.capitalize()}')
    ax.grid(True, alpha=0.3)

plt.tight_layout()
out_path2 = os.path.join('assets', 'fig01_windowing.png')
plt.savefig(out_path2, dpi=150)
print(f"Saved: {out_path2}")
plt.close(fig2)

print("Article 01 figures generated successfully.")
