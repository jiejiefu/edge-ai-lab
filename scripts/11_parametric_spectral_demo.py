#!/usr/bin/env python3
"""Article 11: Parametric Spectral Estimation — AR, MA, ARMA.
Generates: assets/fig11_short_data.png, assets/fig11_ar_process.png, assets/fig11_order_selection.png
"""
import os
import numpy as np
from scipy.signal import welch
import matplotlib.pyplot as plt

os.makedirs('assets', exist_ok=True)
np.random.seed(42)


def yule_walker(x, p):
    """Solve Yule-Walker equations via autocorrelation method."""
    N = len(x)
    # Biased autocorrelation estimate
    r = np.correlate(x, x, mode='full')[N-1:] / N
    # Build Toeplitz matrix
    R = np.array([[r[abs(i-j)] for j in range(p)] for i in range(p)])
    rhs = -r[1:p+1]
    a = np.linalg.solve(R, rhs)
    # Prediction error variance
    variance = r[0] + np.dot(a, r[1:p+1])
    return np.concatenate([[1.0], a]), variance

# ============================================================
# Signal 1: Two closely spaced sinusoids in noise (short data)
# ============================================================
fs = 1000.0
N_short = 64
t_short = np.arange(N_short) / fs
sig_short = np.sin(2 * np.pi * 100 * t_short) + np.sin(2 * np.pi * 110 * t_short)
sig_short += 0.5 * np.random.randn(N_short)

# ============================================================
# Signal 2: AR(2) process
# ============================================================
N_ar = 512
w = np.random.randn(N_ar)
ar_sig = np.zeros(N_ar)
ar_sig[0] = w[0]
ar_sig[1] = 1.5 * ar_sig[0] - 0.7 * ar_sig[0] + w[1]
for n in range(2, N_ar):
    ar_sig[n] = 1.5 * ar_sig[n-1] - 0.7 * ar_sig[n-2] + w[n]

# ============================================================
# AR spectral estimation function
# ============================================================
def ar_psd(x, p, fs, nfft=1024):
    """Estimate PSD using AR(p) model via Yule-Walker."""
    a, variance = yule_walker(x, p)
    # PSD from AR coefficients
    w = np.linspace(0, np.pi, nfft)
    A = np.zeros(nfft, dtype=complex)
    for k in range(len(a)):
        A += a[k] * np.exp(-1j * k * w)
    psd = variance / (np.abs(A) ** 2 + 1e-12)
    freqs = w / np.pi * fs / 2
    return freqs, psd

# ============================================================
# Figure 1: Short data — AR vs Welch resolution
# ============================================================
fig, ax = plt.subplots(figsize=(10, 5))

# Welch (poor resolution with short data)
f_w, P_w = welch(sig_short, fs=fs, nperseg=32)
ax.plot(f_w, 10 * np.log10(P_w + 1e-12), label='Welch (nperseg=32)', alpha=0.7)

# AR with different orders
for p_order in [6, 10, 16]:
    f_ar, P_ar = ar_psd(sig_short, p_order, fs)
    ax.plot(f_ar, 10 * np.log10(P_ar + 1e-12), label=f'AR({p_order})', alpha=0.7)

ax.axvline(100, color='r', linestyle='--', alpha=0.3, label='100 Hz')
ax.axvline(110, color='g', linestyle='--', alpha=0.3, label='110 Hz')
ax.set_xlim(50, 160)
ax.set_xlabel('Frequency (Hz)')
ax.set_ylabel('PSD (dB/Hz)')
ax.set_title(f'Short Data (N={N_short}): AR vs Welch Frequency Resolution')
ax.legend(fontsize=9)
ax.grid(True, alpha=0.3)
plt.tight_layout()
out1 = os.path.join('assets', 'fig11_short_data.png')
plt.savefig(out1, dpi=150); plt.close(fig); print(f"Saved: {out1}")

# ============================================================
# Figure 2: AR(2) process — estimated vs theoretical PSD
# ============================================================
fig2, ax2 = plt.subplots(figsize=(10, 5))

# Theoretical PSD for AR(2): a1=1.5, a2=-0.7
a_true = [1.0, -1.5, 0.7]
w_th = np.linspace(0, np.pi, 1024)
A_th = np.zeros(1024, dtype=complex)
for k in range(3):
    A_th += a_true[k] * np.exp(-1j * k * w_th)
P_th = 1.0 / (np.abs(A_th) ** 2 + 1e-12)
f_th = w_th / np.pi * fs / 2
ax2.plot(f_th, 10 * np.log10(P_th + 1e-12), 'k-', linewidth=2, label='Theoretical PSD')

# Estimated AR PSD
for p_est in [2, 4, 8]:
    f_est, P_est = ar_psd(ar_sig, p_est, fs)
    ax2.plot(f_est, 10 * np.log10(P_est + 1e-12), '--', label=f'AR({p_est}) estimated', alpha=0.7)

ax2.set_xlim(0, 500)
ax2.set_xlabel('Frequency (Hz)')
ax2.set_ylabel('PSD (dB/Hz)')
ax2.set_title('AR(2) Process: Estimated vs Theoretical PSD')
ax2.legend(fontsize=9)
ax2.grid(True, alpha=0.3)
plt.tight_layout()
out2 = os.path.join('assets', 'fig11_ar_process.png')
plt.savefig(out2, dpi=150); plt.close(fig2); print(f"Saved: {out2}")

# ============================================================
# Figure 3: Model order selection
# ============================================================
fig3, ax3 = plt.subplots(figsize=(10, 5))
for p_order in [4, 8, 16, 32]:
    f_ar, P_ar = ar_psd(sig_short, p_order, fs)
    ax3.plot(f_ar, 10 * np.log10(P_ar + 1e-12), label=f'AR({p_order})', alpha=0.7)

ax3.axvline(100, color='r', linestyle='--', alpha=0.3)
ax3.axvline(110, color='g', linestyle='--', alpha=0.3)
ax3.set_xlim(50, 160)
ax3.set_xlabel('Frequency (Hz)')
ax3.set_ylabel('PSD (dB/Hz)')
ax3.set_title('AR Model Order Selection: Bias-Variance Tradeoff')
ax3.legend()
ax3.grid(True, alpha=0.3)
plt.tight_layout()
out3 = os.path.join('assets', 'fig11_order_selection.png')
plt.savefig(out3, dpi=150); plt.close(fig3); print(f"Saved: {out3}")

print("Article 11 figures generated successfully.")
