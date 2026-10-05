"""Shared visual theme and DSP helpers for the whole signal-processing series.

Every demo script imports `apply_theme()` so that all 29 figures share one
typography scale, one grid weight, one savefig policy, and one colour language.
Without this module each script falls back to matplotlib defaults, which is how
the first version of this series ended up with 12 mutually inconsistent looks.

Colour semantics are fixed series-wide:

    measured   blue    the signal / data actually computed
    estimate   orange  a model output or reconstruction
    truth      green   a known reference value the result is judged against
    reference  dark    analytical reference (analytic curve, ideal response)
    error      red     residual or error signal
    noise      grey    noise or nuisance content

Colours carry the same meaning in all twelve articles.
"""

from __future__ import annotations

import os

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------
# Resolve the repository root from this file so scripts work from any CWD.
# scripts/theme.py -> scripts/ -> repo root
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_DIR = os.path.join(REPO_ROOT, "assets")

# --------------------------------------------------------------------------
# Colour palette
# --------------------------------------------------------------------------
C_MEASURED = "#2b6cb0"    # blue   — the data under study
C_ESTIMATE = "#dd6b20"    # orange — model output / reconstruction
C_TRUTH = "#2f855a"       # green  — known ground truth
C_REFERENCE = "#1a202c"   # near-black — analytic reference
C_ERROR = "#c53030"       # red    — residual / error
C_NOISE = "#a0aec0"       # grey   — noise
C_GRID = "#e2e8f0"
C_AXIS = "#4a5568"

# Perceptually-ordered sequence for categorical series (blue first so the
# most important curve gets the strongest colour).
CATEGORICAL = [
    "#2b6cb0", "#dd6b20", "#2f855a", "#805ad5", "#b7791f", "#e53e3e",
]

# Single perceptual map for all 2-D magnitude data (spectrograms, PSD heatmaps).
# One map for the whole series so a reader carries colour intuition between
# articles. 'viridis' is perceptually uniform and colourblind-safe.
CMAP = "viridis"


def apply_theme() -> None:
    """Install the series-wide matplotlib style. Call once per script."""
    mpl.rcParams.update({
        # Typography: DejaVu Sans ships with matplotlib, so this needs no
        # system font lookup and renders identically on every machine.
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans"],
        "font.size": 10.5,
        "axes.titlesize": 11.5,
        "axes.titleweight": "semibold",
        "axes.labelsize": 10.5,
        "axes.labelcolor": C_AXIS,
        "axes.edgecolor": C_AXIS,
        "axes.linewidth": 0.9,
        "axes.facecolor": "white",
        "axes.prop_cycle": mpl.cycler(color=CATEGORICAL),

        # Grid: subtle, below the data in visual weight.
        "grid.color": C_GRID,
        "grid.linewidth": 0.7,
        "grid.alpha": 1.0,

        # Ticks
        "xtick.color": C_AXIS,
        "ytick.color": C_AXIS,
        "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5,
        "xtick.direction": "out",
        "ytick.direction": "out",

        # Legend: frameless, outside the data area where possible.
        "legend.frameon": True,
        "legend.framealpha": 0.92,
        "legend.facecolor": "white",
        "legend.edgecolor": C_GRID,
        "legend.fontsize": 9,
        "legend.borderpad": 0.5,

        # Output policy. bbox_inches='tight' prevents legend/annotation
        # cropping; constrained_layout prevents panel overlap. Both were
        # previously handled ad hoc and inconsistently.
        "figure.dpi": 110,
        "savefig.dpi": 200,
        "savefig.bbox": "tight",
        "savefig.facecolor": "white",
        "figure.constrained_layout.use": True,
        "figure.facecolor": "white",

        # 2-D data
        "image.cmap": CMAP,

        "lines.linewidth": 1.6,
        "lines.markersize": 4.5,
    })


def panel_label(ax, label: str) -> None:
    """Bold '(a)'-style panel marker in the upper-left of an axes."""
    ax.text(0.012, 0.975, label, transform=ax.transAxes,
            fontsize=11, fontweight="bold", color=C_REFERENCE,
            va="top", ha="left")


def style_axes(ax, *, grid: str = "y") -> None:
    """Apply the standard axis treatment.

    ``grid`` selects which gridlines to draw: 'y' for spectra and time series
    where horizontal references matter, 'both' for 2-D imagery, 'none' for
    diagrams such as pole-zero plots.
    """
    if grid == "y":
        ax.grid(True, axis="y", zorder=0)
        ax.grid(False, axis="x")
    elif grid == "both":
        ax.grid(True, zorder=0)
    elif grid == "x":
        ax.grid(True, axis="x", zorder=0)
        ax.grid(False, axis="y")
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def annotate_peak(ax, x, y, text, *, dx=0.0, dy=0.0, color=None, fontsize=9.5):
    """Arrow annotation pointing at a spectral peak or feature."""
    color = color or C_ERROR
    ax.annotate(
        text, xy=(x, y), xytext=(x + dx, y + dy),
        fontsize=fontsize, color=color,
        ha="left", va="center",
        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.2,
                        shrinkA=0, shrinkB=3),
    )


def mark_truth_line(ax, value, label, *, color=None, xmax=None):
    """Horizontal dashed reference line for a known ground-truth value.

    Use this whenever a figure makes a quantitative claim, so the reader can
    see the claim checked rather than asserted.
    """
    color = color or C_TRUTH
    line = ax.axhline(value, color=color, linestyle="--", linewidth=1.3,
                      alpha=0.9, zorder=1, label=label)
    if xmax is not None:
        ax.text(0.985 * (ax.get_xlim()[1] - ax.get_xlim()[0]) + ax.get_xlim()[0],
                value, f"  {label}", transform=ax.get_yaxis_transform(),
                va="bottom", ha="left", fontsize=8.5, color=color)
    return line


# --------------------------------------------------------------------------
# DSP helpers
# --------------------------------------------------------------------------
def single_sided_mag(x, fs=1.0):
    """Single-sided amplitude spectrum of a real signal.

    Returns ``(freqs, amplitude)`` where ``amplitude`` is the physical
    amplitude of each sinusoid, so a tone of amplitude A reads as A on the
    y-axis. This is the ``2/N`` convention with the DC and Nyquist bins
    halved so they are not double-counted.

    Every spectrum in the series goes through this function, which is what
    makes magnitudes comparable across articles.
    """
    x = np.asarray(x, dtype=float)
    N = x.size
    X = np.fft.rfft(x)
    amp = (2.0 / N) * np.abs(X)
    if N % 2 == 0:                      # halve the Nyquist bin
        amp[-1] *= 0.5
    amp[0] *= 0.5                       # DC is not a sinusoid
    return np.fft.rfftfreq(N, d=1.0 / fs), amp


def psd_db(p, floor_db=-120.0):
    """Power spectral density in dB, floored so log10 never sees zero."""
    return 10.0 * np.log10(np.maximum(np.asarray(p, dtype=float), 1e-12))


def mag_db(mag, floor_db=-120.0):
    """Magnitude spectrum in dB (20 log10), floored."""
    return 20.0 * np.log10(np.maximum(np.asarray(mag, dtype=float), 1e-12))


def default_windows():
    """The four windows the series compares, in a fixed order.

    Names are SciPy's, so 'hann' and 'hamming' stay distinct.
    """
    return ["boxcar", "hann", "hamming", "blackman"]


def band_edges(f, gain_db, bands):
    """Largest dB excursion from flat 0 dB inside each (lo, hi) band."""
    out = []
    for lo, hi in bands:
        m = (f >= lo) & (f <= hi)
        out.append(np.max(np.abs(gain_db[m] - np.median(gain_db[m]))))
    return np.array(out)


def ripple_peak_to_peak(f, gain_db, band):
    """Peak-to-peak ripple (dB) of a response inside a passband edge."""
    lo, hi = band
    m = (f >= lo) & (f <= hi)
    return float(np.max(gain_db[m]) - np.min(gain_db[m])) if m.any() else np.nan


def transition_width(f, gain_db, level_db=-6.0):
    """Transition width (Hz) measured between the two level crossings."""
    below = gain_db <= level_db
    if not below.any():
        return np.nan
    i = int(np.argmax(below))
    if i == 0:
        return np.nan
    f0, f1 = f[i - 1], f[i]
    g0, g1 = gain_db[i - 1], gain_db[i]
    if g1 == g0:
        return float(f1 - f0)
    return float(f1 - f0 + (g0 - level_db) * (f1 - f0) / (g0 - g1))


def save(fig, filename, *, close=True) -> str:
    """Save a figure into the repository's assets/ directory."""
    os.makedirs(ASSET_DIR, exist_ok=True)
    path = os.path.join(ASSET_DIR, filename)
    fig.savefig(path)
    if close:
        plt.close(fig)
    return path


def banner(text: str) -> None:
    """Print a section banner matching the figure-generation flow."""
    print(f"\n{'=' * 68}\n{text}\n{'=' * 68}")