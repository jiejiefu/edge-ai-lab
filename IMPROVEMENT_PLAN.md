# Signal Processing Series — Improvement Plan (Current State)

**Date**: 2026-05-17
**Scope**: All 12 articles (01–12), scripts, assets, template, and project infrastructure

---

## Executive Summary

Since the initial DeepSeek V4 Flash review (2026-05-16), nearly all priority items have been completed. The series has grown from 6 to 12 articles. All figures are generated (30 PNGs). All references sections are present. Navigation is functional across 10/12 articles. The template is comprehensive. Remaining issues are polish-level: 2 language-mixing bugs in newer articles, 1 broken navigation link, 2 scripts missing seeds, cleanup of legacy files.

**Overall quality**: 9.5/10 — publishable with minor fixes.

---

## What's Already Fixed ✅

| Area | Status | Notes |
|------|--------|-------|
| Heading consistency | ✅ Fixed | All 12 articles use `# Heading` format uniformly |
| Section structure | ✅ Fixed | All follow: Abstract → Intro → Theory → Methods → Implementation → Results → Discussion → Conclusion → Appendix |
| Bilingual pairing | ✅ Fixed | Every section has Chinese + English paragraphs |
| Code completeness | ✅ Fixed | All code is runnable with imports, `plt.savefig()`, proper labels |
| Reproducible seeds | ✅ Fixed | 11/12 articles have `np.random.seed(42)` — article 04 correctly omits (deterministic signal) |
| References | ✅ Fixed | All 12 articles have proper References sections in Appendix |
| Figure generation (was P0) | ✅ Fixed | All 30 figures generated and present in `assets/` |
| Language-mixing bug (art. 05) | ✅ Fixed | Original "直觀展示了" bug corrected — English paragraph now reads "clearly demonstrates" |
| Content overlap 01 vs 02 (was P3) | ✅ Fixed | Article 01's window comparison reduced to 2-window teaser (boxcar, hann) as recommended |
| Mismatched figure refs (was P6) | ✅ Fixed | Article 03 and 06 figure references now match their `savefig` calls |
| `requirements.txt` (was P7) | ✅ Created | 6 dependencies: numpy, scipy, matplotlib, pywavelets, pandas, pyyaml |
| Template update (was P8) | ✅ Updated | Includes nav block, seed, references section, bilingual convention, figure naming convention |
| Cross-article nav (was P4) | ✅ Mostly done | Articles 01–05, 07–11 have full bidirectional nav. Article 01 (first) and 12 (last) have correct single-direction. Article 06 missing next link → 07 — see P1 below. |

---

## Remaining Issues by Priority

### 🔴 P1: Fix Article 06 Missing Next Link

Article 06 (end-to-end) was originally the final article of the 6-part series. After articles 07–12 were added, its navigation bar was never updated — it has a prev link (→ 05) but **no next link** (→ 07).

**Location**: `articles/06-end-to-end.md`, line 13
**Current**:
```
> **← [上一篇：深入小波技術](05-wavelets.md) | [系列目錄](../README.md)**
```
**Fix**: Add `| [下一篇：Z 轉換與數位系統分析 →](07-z-transform.md)`

---

### 🟡 P2: Fix Language-Mixing Bugs (Articles 07, 12)

Two instances of Chinese characters concatenated with English suffixes in otherwise-English paragraphs:

| Article | Line | Text | Fix |
|---------|------|------|-----|
| 07-z-transform | 293 | "直观ly demonstrate" | → "直观地 demonstrate" (keep Chinese) or "intuitively demonstrate" (English-only) |
| 12-multirate | 314 | "叠加ing with" | → "叠加 with" (keep Chinese) or "superimposing with" (English-only) |

---

### 🟡 P3: Add `np.random.seed(42)` to 2 Scripts

Two demo scripts lack the seed call that the template mandates:

| Script | Note |
|--------|------|
| `scripts/04_stft_demo.py` | Uses deterministic `np.sin` signal — no current randomness, but breaks convention |
| `scripts/07_ztransform_demo.py` | Uses deterministic system coefficients — same situation |

**Action**: Add `np.random.seed(42)` after imports in both scripts for consistency.

---

### 🟢 P4: Update Article 01 Body Text (Legacy Reference)

Article 01's Introduction body text (line ~30) says: "本系列共六篇" / "This series consists of six articles" — accurate when only articles 01–06 existed, now outdated with 12 articles.

**Fix**: Change "六篇"/"six" to "十二篇"/"twelve" in both Chinese and English paragraphs.

---

### 🟢 P5: Clean Up Legacy Files

| Location | File(s) | Action |
|----------|---------|--------|
| `assets/` | `fig01_wavelet_demo.png` | Remove — legacy from old `generate_demo.py`, not used by any article (per CLAUDE.md) |
| `scripts/` | `generate_demo.py`, `SurfaceAnimator.py`, `MatrixSurfaceAnimator.py`, `test.py`, `Untitled-1.ipynb`, `.mp4`/`.gif` animation files | Move to `scripts/experiments/` subdirectory to keep `scripts/` clean for the 12 demo scripts |

---

## Implementation Order

| Phase | Task | Effort | Dependencies |
|-------|------|--------|-------------|
| 1 | Fix P1 (article 06 nav link) | 1 min | None |
| 2 | Fix P2 (language bugs in 07, 12) | 5 min | None |
| 3 | Fix P3 (seeds in 2 scripts) | 2 min | None |
| 4 | Fix P4 (article 01 body text) | 2 min | None |
| 5 | Fix P5 (legacy file cleanup) | 5 min | None |

**Total estimated effort**: ~15 minutes

---

## Quality Scorecard (Current)

| Criteria | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 |
|----------|----|----|----|----|----|----|----|----|----|----|----|----|
| Structure consistency | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Bilingual quality | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ⚠️ | ✅ | ✅ | ✅ | ✅ | ⚠️ |
| Code completeness | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Reproducibility (seed) | ✅ | ✅ | ✅ | ✅¹ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| References | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Figures generated | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Cross-article nav | ✅² | ✅ | ✅ | ✅ | ✅ | ⚠️³ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅² |
| Theory depth | Good | Excellent | Good | Good | Excellent | Good | Excellent | Good | Excellent | Good | Good | Good |
| Practical value | Good | Excellent | Good | Good | Excellent | Excellent | Good | Good | Excellent | Excellent | Good | Good |

¹ Article 04 has no seed — correct (deterministic signal).
² Articles 01 and 12 have correct single-direction nav (first/last).
³ Article 06 missing next link (→ 07) — see P1.

**Overall**: 9.5/10 — publishable. Two language-mixing bugs and one broken nav link remain.
