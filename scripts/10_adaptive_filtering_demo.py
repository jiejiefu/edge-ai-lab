#!/usr/bin/env python3
"""Article 10: Adaptive Filtering — LMS, NLMS, RLS.
Generates: assets/fig10_convergence.png, assets/fig10_coefficients.png, assets/fig10_stepsize.png
"""
import os
import numpy as np
import matplotlib.pyplot as plt

os.makedirs('assets', exist_ok=True)
np.random.seed(42)

# ============================================================
# Unknown system (5th-order FIR)
# ============================================================
M = 5
w_true = np.array([0.3, 0.5, 1.0, 0.5, 0.3])

# Input: white noise
N = 2000
x = np.random.randn(N)

# Desired signal: output of unknown system + noise
d = np.convolve(x, w_true, mode='full')[:N]
d += 0.01 * np.random.randn(N)  # Measurement noise

# ============================================================
# LMS Algorithm
# ============================================================
def lms(x, d, M, mu):
    w = np.zeros(M)
    e = np.zeros(len(x))
    mse = np.zeros(len(x))
    for n in range(M - 1, len(x)):
        xn = x[n-M+1:n+1][::-1]
        y = np.dot(w, xn)
        e[n] = d[n] - y
        w += mu * e[n] * xn
        mse[n] = e[n] ** 2
    return w, e, mse

# ============================================================
# NLMS Algorithm
# ============================================================
def nlms(x, d, M, mu, eps=1e-6):
    w = np.zeros(M)
    e = np.zeros(len(x))
    mse = np.zeros(len(x))
    for n in range(M - 1, len(x)):
        xn = x[n-M+1:n+1][::-1]
        y = np.dot(w, xn)
        e[n] = d[n] - y
        w += (mu / (np.dot(xn, xn) + eps)) * e[n] * xn
        mse[n] = e[n] ** 2
    return w, e, mse

# ============================================================
# RLS Algorithm
# ============================================================
def rls(x, d, M, lam=0.99, delta=1.0):
    w = np.zeros(M)
    P = delta * np.eye(M)
    e = np.zeros(len(x))
    mse = np.zeros(len(x))
    for n in range(M - 1, len(x)):
        xn = x[n-M+1:n+1][::-1]
        y = np.dot(w, xn)
        e[n] = d[n] - y
        Px = P @ xn
        k = Px / (lam + xn @ Px)
        w += k * e[n]
        P = (P - np.outer(k, xn @ P)) / lam
        mse[n] = e[n] ** 2
    return w, e, mse

# ============================================================
# Figure 1: Convergence comparison
# ============================================================
w_lms, _, mse_lms = lms(x, d, M, mu=0.01)
w_nlms, _, mse_nlms = nlms(x, d, M, mu=0.5)
w_rls, _, mse_rls = rls(x, d, M, lam=0.99)

fig, ax = plt.subplots(figsize=(10, 5))
n = np.arange(N)
ax.semilogy(n, mse_lms, label='LMS (μ=0.01)', alpha=0.7)
ax.semilogy(n, mse_nlms, label='NLMS (μ=0.5)', alpha=0.7)
ax.semilogy(n, mse_rls, label='RLS (λ=0.99)', alpha=0.7)
ax.set_xlabel('Sample n')
ax.set_ylabel('MSE')
ax.set_title('Convergence Comparison: LMS vs NLMS vs RLS')
ax.legend()
ax.grid(True, alpha=0.3)
plt.tight_layout()
out1 = os.path.join('assets', 'fig10_convergence.png')
plt.savefig(out1, dpi=150); plt.close(fig); print(f"Saved: {out1}")

# ============================================================
# Figure 2: Coefficient estimation accuracy
# ============================================================
fig2, ax2 = plt.subplots(figsize=(8, 4))
idx = np.arange(M)
ax2.plot(idx, w_true, 'ko-', markersize=8, label='True coefficients', linewidth=2)
ax2.plot(idx, w_lms, 'b^--', label='LMS', markersize=6)
ax2.plot(idx, w_nlms, 'gs--', label='NLMS', markersize=6)
ax2.plot(idx, w_rls, 'rx--', label='RLS', markersize=6)
ax2.set_xlabel('Coefficient index')
ax2.set_ylabel('Value')
ax2.set_title('Final Coefficient Estimates vs True Values')
ax2.legend()
ax2.grid(True, alpha=0.3)
plt.tight_layout()
out2 = os.path.join('assets', 'fig10_coefficients.png')
plt.savefig(out2, dpi=150); plt.close(fig2); print(f"Saved: {out2}")

# ============================================================
# Figure 3: LMS step size effect
# ============================================================
fig3, ax3 = plt.subplots(figsize=(10, 5))
for mu_val in [0.001, 0.005, 0.01, 0.03, 0.05]:
    _, _, mse = lms(x, d, M, mu=mu_val)
    ax3.semilogy(n, mse, label=f'μ={mu_val}', alpha=0.7)
ax3.set_xlabel('Sample n')
ax3.set_ylabel('MSE')
ax3.set_title('LMS Convergence: Effect of Step Size μ')
ax3.legend()
ax3.grid(True, alpha=0.3)
plt.tight_layout()
out3 = os.path.join('assets', 'fig10_stepsize.png')
plt.savefig(out3, dpi=150); plt.close(fig3); print(f"Saved: {out3}")

print(f"True coefficients: {w_true}")
print(f"LMS final:  {w_lms}")
print(f"NLMS final: {w_nlms}")
print(f"RLS final:  {w_rls}")
print("Article 10 figures generated successfully.")
