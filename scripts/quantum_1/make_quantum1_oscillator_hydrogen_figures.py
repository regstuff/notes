#!/usr/bin/env python3
"""Draw six figures (Figures 9 to 14) for 'Quantum Theory 1 - Quantum Physics'.

The figures illustrate the harmonic oscillator, angular momentum, and hydrogen-atom
sections of `quantum_1_quantum_physics.md`: harmonic oscillator energy levels and
eigenstates beside the n = 20 quantum-to-classical probability density, coherent
back-and-forth sloshing of an equal superposition of the first two oscillator states,
polar probability shapes of the spherical harmonics and real p_x, p_y orbitals, the
hydrogen radial effective potential with its centrifugal barrier, hydrogen radial
probability densities for n = 1, 2, 3 beside the ground-state volume versus shell
density, and the to-scale hydrogen energy level diagram with Lyman and Balmer
emission wavelengths.

Style (palette, DejaVu Sans with Computer Modern mathtext, 220 dpi, width <= 11 in,
text >= 9 pt) matches `scripts/quantum_1/make_quantum1_figures.py`.
No figure numbers are drawn inside the PNGs.

Every number quoted in a label or caption is computed here and printed to stdout.

Usage:
    /home/ubuntu/.claude/skills/lecture-notes/.venv/bin/python -I \
        scripts/quantum_1/make_quantum1_oscillator_hydrogen_figures.py <output_dir>
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
import numpy as np

# ---------------------------------------------------------------------------
# Palette and typography (matched to make_quantum1_figures.py)
# ---------------------------------------------------------------------------
NAVY = "#1e3a8a"
BLUE = "#2563eb"
BLUE_MID = "#93c5fd"
BLUE_LIGHT = "#dbeafe"
BLUE_PALE = "#eff6ff"
TEAL = "#0f766e"
TEAL_LIGHT = "#ccfbf1"
AMBER = "#d97706"
AMBER_LIGHT = "#fef3c7"
RED = "#dc2626"
RED_MID = "#fecaca"
RED_LIGHT = "#fee2e2"
SLATE = "#64748b"
GREY_LINE = "#cbd5e1"
GREY_WALL = "#f1f5f9"
GREY_BG = "#f8fafc"
TEXT = "#0f172a"

DPI = 220
MAX_WIDTH_IN = 11.0

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "font.family": "DejaVu Sans",
    "font.size": 10.0,
    "axes.titlesize": 10.5,
    "axes.labelsize": 10.0,
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "mathtext.fontset": "cm",
    "axes.edgecolor": GREY_LINE,
    "axes.labelcolor": TEXT,
    "xtick.color": TEXT,
    "ytick.color": TEXT,
    "text.color": TEXT,
    "svg.hashsalt": "quantum1",
})

PNG_META = {"Software": None}


def save_fig(fig: plt.Figure, out_dir: Path, filename: str) -> Path:
    """Save at 220 dpi with a tight box; enforce text >= 9 pt and width <= 11 in."""
    for txt_obj in fig.findobj(matplotlib.text.Text):
        if txt_obj.get_visible() and txt_obj.get_text().strip():
            fs = float(txt_obj.get_fontsize())
            if fs < 9.0 - 1e-6:
                raise AssertionError(
                    f"{filename}: text {txt_obj.get_text()!r} has fontsize {fs:.2f} pt < 9.0 pt"
                )
            if "\u2014" in txt_obj.get_text():
                raise AssertionError(f"{filename}: em dash in text {txt_obj.get_text()!r}")
    out_path = out_dir / filename
    fig.savefig(
        out_path,
        dpi=DPI,
        bbox_inches="tight",
        pad_inches=0.10,
        facecolor="white",
        metadata=PNG_META,
    )
    plt.close(fig)
    with out_path.open("rb") as fh:
        head = fh.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise AssertionError(f"Invalid PNG header in {out_path}")
    w_px = int.from_bytes(head[16:20], "big")
    h_px = int.from_bytes(head[20:24], "big")
    if w_px / DPI > MAX_WIDTH_IN + 1e-6:
        raise AssertionError(f"{filename} width {w_px / DPI:.2f} in exceeds {MAX_WIDTH_IN} in")
    print(f"  [saved] {out_path.name} ({w_px}x{h_px} px = {w_px / DPI:.2f}x{h_px / DPI:.2f} in)")
    return out_path


def arrow(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    color: str = NAVY,
    lw: float = 1.8,
    ms: float = 13.0,
    z: int = 6,
    ls: str = "-",
    style: str = "-|>",
    shrink: float = 0.0,
) -> FancyArrowPatch:
    """Draw a straight 2D arrow from p0 to p1 in data coordinates."""
    a = FancyArrowPatch(
        tuple(p0),
        tuple(p1),
        arrowstyle=style,
        mutation_scale=ms,
        color=color,
        lw=lw,
        zorder=z,
        linestyle=ls,
        shrinkA=shrink,
        shrinkB=shrink,
    )
    ax.add_patch(a)
    return a


def clean_axes(ax: plt.Axes) -> None:
    """Hide ticks and spines for pure geometric diagrams."""
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


def label_box(
    ax: plt.Axes,
    x: float,
    y: float,
    s: str,
    color: str = TEXT,
    fc: str = "white",
    ec: str = GREY_LINE,
    fs: float = 9.5,
    ha: str = "center",
    va: str = "center",
    z: int = 8,
) -> matplotlib.text.Text:
    """Draw a rounded text callout box."""
    return ax.text(
        x,
        y,
        s,
        color=color,
        fontsize=fs,
        ha=ha,
        va=va,
        zorder=z,
        bbox=dict(boxstyle="round,pad=0.25", fc=fc, ec=ec, lw=0.8),
    )


def style_plot_axes(ax: plt.Axes) -> None:
    """Apply clean top/right spine removal and subtle tick styling."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(SLATE)
    ax.spines["bottom"].set_color(SLATE)
    ax.spines["left"].set_linewidth(0.9)
    ax.spines["bottom"].set_linewidth(0.9)
    ax.tick_params(colors=TEXT, labelsize=9.5)


def simpson_weights(x_grid: np.ndarray) -> np.ndarray:
    """Composite Simpson quadrature weights on a uniform grid with odd length."""
    n = len(x_grid)
    if n % 2 == 0:
        raise ValueError("Composite Simpson rule requires an odd number of grid points")
    dx = float(x_grid[1] - x_grid[0])
    w = np.ones(n, dtype=float)
    w[1:-1:2] = 4.0
    w[2:-2:2] = 2.0
    return w * (dx / 3.0)


# ---------------------------------------------------------------------------
# Harmonic oscillator eigenfunctions via stable three-term recurrence
# ---------------------------------------------------------------------------
def oscillator_phi_table(n_max: int, u_arr: np.ndarray) -> np.ndarray:
    """Compute normalized harmonic-oscillator eigenstates phi_0..phi_{n_max}(u)."""
    u = np.asarray(u_arr, dtype=float)
    phis = np.empty((n_max + 1, u.size), dtype=float)
    phis[0] = (math.pi ** -0.25) * np.exp(-0.5 * u * u)
    if n_max >= 1:
        phis[1] = math.sqrt(2.0) * u * phis[0]
    for k in range(1, n_max):
        phis[k + 1] = (
            math.sqrt(2.0 / (k + 1.0)) * u * phis[k]
            - math.sqrt(k / (k + 1.0)) * phis[k - 1]
        )
    return phis


def hermite_physicist_explicit(n: int, u: np.ndarray) -> np.ndarray:
    """Explicit physicists' Hermite polynomials H_n(u) for n = 0..4."""
    if n == 0:
        return np.ones_like(u)
    if n == 1:
        return 2.0 * u
    if n == 2:
        return 4.0 * u ** 2 - 2.0
    if n == 3:
        return 8.0 * u ** 3 - 12.0 * u
    if n == 4:
        return 16.0 * u ** 4 - 48.0 * u ** 2 + 12.0
    raise ValueError(f"Explicit H_n only defined for n <= 4, got n={n}")


def find_interior_roots_on_grid(x_even: np.ndarray, y_even: np.ndarray) -> list[float]:
    """Locate strict sign-change roots on an even-length grid avoiding x = 0."""
    prod = y_even[:-1] * y_even[1:]
    idxs = np.flatnonzero(prod < 0.0)
    roots: list[float] = []
    for i in idxs:
        x0, x1 = float(x_even[i]), float(x_even[i + 1])
        y0, y1 = float(y_even[i]), float(y_even[i + 1])
        roots.append(x0 - y0 * (x1 - x0) / (y1 - y0))
    return roots


# ---------------------------------------------------------------------------
# Figure 9: Harmonic oscillator levels/eigenstates and n = 20 density
# ---------------------------------------------------------------------------
def make_fig9_oscillator_eigenstates(out_dir: Path) -> None:
    print("\n=== Figure 9: Harmonic oscillator eigenstates and n = 20 density ===")
    u_quad = np.linspace(-14.0, 14.0, 28001)
    w_quad = simpson_weights(u_quad)
    phis_quad = oscillator_phi_table(20, u_quad)

    # Check recurrence against notes' closed Hermite formula for n <= 4
    print("  Check against notes' H_n formula phi_n(u) = (2^n n!)^(-1/2) pi^(-1/4) H_n(u) e^(-u^2/2):")
    for n in range(5):
        h_n = hermite_physicist_explicit(n, u_quad)
        pref = ((2.0 ** n * math.factorial(n)) ** -0.5) * (math.pi ** -0.25)
        phi_herm = pref * h_n * np.exp(-0.5 * u_quad ** 2)
        max_diff = float(np.max(np.abs(phis_quad[n] - phi_herm)))
        if max_diff > 1e-14:
            raise AssertionError(f"Recurrence vs Hermite mismatch at n={n}: {max_diff}")
        print(f"    n = {n}: max |phi_rec - phi_Hermite| = {max_diff:.3e}")

    # Normalization integrals and node counts on an even-count grid (avoids u = 0 grid point)
    u_root_grid = np.linspace(-8.0, 8.0, 64000)
    phis_root = oscillator_phi_table(20, u_root_grid)

    nodes_by_n: dict[int, list[float]] = {}
    for n in [0, 1, 2, 3, 4, 20]:
        norm_n = float(np.sum(w_quad * (phis_quad[n] ** 2)))
        if abs(norm_n - 1.0) > 1e-12:
            raise AssertionError(f"Oscillator norm failed for n={n}: {norm_n}")
        tp = math.sqrt(2.0 * n + 1.0)
        mask_tp = np.abs(u_root_grid) < tp
        roots_n = find_interior_roots_on_grid(u_root_grid[mask_tp], phis_root[n, mask_tp])
        if len(roots_n) != n:
            raise AssertionError(f"Expected {n} nodes for phi_{n}, found {len(roots_n)}")
        nodes_by_n[n] = roots_n
        p_forbid = float(np.sum(w_quad[np.abs(u_quad) > tp] * (phis_quad[n, np.abs(u_quad) > tp] ** 2)))
        if n <= 4:
            roots_str = ", ".join(f"{r:+.4f}" for r in roots_n) if roots_n else "none"
            print(
                f"  n = {n}: E_{n}/(hbar*omega) = {n + 0.5:.1f}, turning points u = +-{tp:.6f}, "
                f"int |phi_{n}|^2 du = {norm_n:.12f}, nodes = {len(roots_n)} ({roots_str}), "
                f"tunneling P(|u| > tp) = {100.0 * p_forbid:.2f}%"
            )
        else:
            print(
                f"  n = {n}: E_{n}/(hbar*omega) = {n + 0.5:.1f}, turning points u = +-sqrt(41) = +-{tp:.6f}, "
                f"int |phi_{n}|^2 du = {norm_n:.12f}, nodes = {len(roots_n)}, "
                f"tunneling P(|u| > tp) = {100.0 * p_forbid:.2f}%"
            )

    tp20 = math.sqrt(41.0)
    pcl_0 = 1.0 / (math.pi * tp20)
    idx_pk20 = int(np.argmax(phis_quad[20] ** 2))
    print(
        f"  n = 20 classical density at u = 0: P_cl(0) = 1/(pi*sqrt(41)) = {pcl_0:.6f}; "
        f"outermost quantum peak |phi_20|^2 = {float(phis_quad[20, idx_pk20] ** 2):.6f} "
        f"at |u| = {abs(float(u_quad[idx_pk20])):.4f}"
    )

    fig, (ax_a, ax_b) = plt.subplots(
        1, 2, figsize=(10.5, 4.9), gridspec_kw={"width_ratios": [1.06, 1.0], "wspace": 0.27}
    )

    # Panel (a): Potential V/(hbar*omega) = u^2/2, levels n = 0..4, and scaled phi_n(u)
    style_plot_axes(ax_a)
    ax_a.set_title(r"(a) Energy levels and eigenstates $\phi_n(u)$", fontsize=10.5, pad=6)

    u_a = np.linspace(-4.45, 4.45, 1801)
    phis_a = oscillator_phi_table(4, u_a)
    u_pot = np.linspace(-3.34, 3.34, 600)
    ax_a.plot(u_pot, 0.5 * u_pot ** 2, color=SLATE, lw=1.7, alpha=0.72, zorder=2)
    ax_a.text(
        0.78,
        0.13,
        r"$V / (\hbar\omega) = u^2 / 2$",
        color=SLATE,
        fontsize=9.3,
        ha="left",
        va="center",
    )

    scale_phi = 0.48
    print(f"  Panel (a) vertical display scale for phi_n(u): {scale_phi:.2f} hbar*omega per unit phi")

    for n in range(5):
        en = n + 0.5
        tp = math.sqrt(2.0 * n + 1.0)
        is_even = (n % 2 == 0)
        col_curve = NAVY if is_even else TEAL
        col_fill = BLUE_LIGHT if is_even else TEAL_LIGHT
        parity_word = "even" if is_even else "odd"

        ax_a.plot([-4.45, 4.45], [en, en], color=GREY_LINE, lw=0.95, ls="--", zorder=1)
        y_curve = en + scale_phi * phis_a[n]
        ax_a.fill_between(u_a, en, y_curve, color=col_fill, alpha=0.55, zorder=3)
        ax_a.plot(u_a, y_curve, color=col_curve, lw=2.05, zorder=5)

        # Nodes as open circles on baseline and classical turning points as solid red dots
        if nodes_by_n[n]:
            ax_a.scatter(
                nodes_by_n[n],
                [en] * len(nodes_by_n[n]),
                s=22,
                facecolor="white",
                edgecolor=col_curve,
                lw=1.35,
                zorder=6,
            )
        ax_a.scatter([-tp, tp], [en, en], s=30, color=RED, zorder=7)

        ax_a.text(
            4.52,
            en,
            rf"$n = {n}$ ({parity_word})",
            color=col_curve,
            fontsize=9.2,
            ha="left",
            va="center",
        )

    # Turning point callout on n = 4 level
    tp4 = 3.0
    ax_a.text(
        2.95,
        5.26,
        r"Turning points $\pm\sqrt{2n+1}$",
        color=RED,
        fontsize=9.2,
        ha="right",
        va="center",
    )
    arrow(ax_a, (2.68, 5.14), (tp4 - 0.03, 4.58), color=RED, lw=1.1, ms=9, z=7)

    ax_a.set_xlim(-4.60, 6.25)
    ax_a.set_ylim(-0.08, 5.55)
    ax_a.set_xticks([-4, -2, 0, 2, 4])
    ax_a.set_yticks([0.0, 0.5, 1.5, 2.5, 3.5, 4.5])
    ax_a.set_yticklabels([r"$0$", r"$1/2$", r"$3/2$", r"$5/2$", r"$7/2$", r"$9/2$"])
    ax_a.set_xlabel(r"Position $u = x / L_0$")
    ax_a.set_ylabel(r"Energy $E / (\hbar\omega)$")

    # Panel (b): |phi_20(u)|^2 versus classical density P_cl(u)
    style_plot_axes(ax_b)
    ax_b.set_title(r"(b) High-energy density ($n = 20$) vs classical limit", fontsize=10.5, pad=6)

    u_b = np.linspace(-8.2, 8.2, 3201)
    phi20_b = oscillator_phi_table(20, u_b)[20]
    rho20_b = phi20_b ** 2

    m_allow = np.abs(u_b) <= tp20
    m_left = u_b <= -tp20
    m_right = u_b >= tp20
    ax_b.fill_between(u_b[m_allow], 0.0, rho20_b[m_allow], color=TEAL_LIGHT, alpha=0.80, zorder=2)
    ax_b.fill_between(u_b[m_left], 0.0, rho20_b[m_left], color=AMBER_LIGHT, alpha=0.90, zorder=2)
    ax_b.fill_between(u_b[m_right], 0.0, rho20_b[m_right], color=AMBER_LIGHT, alpha=0.90, zorder=2)
    ax_b.axhline(0.0, color=GREY_LINE, lw=0.9, zorder=1)

    ax_b.axvline(-tp20, color=RED, lw=1.15, ls=":", zorder=3)
    ax_b.axvline(tp20, color=RED, lw=1.15, ls=":", zorder=3)
    ax_b.scatter([-tp20, tp20], [0.0, 0.0], s=28, color=RED, zorder=6)

    ax_b.plot(
        u_b,
        rho20_b,
        color=TEAL,
        lw=1.45,
        zorder=4,
        label=r"Quantum $\vert{}\phi_{20}(u)\vert{}^2$",
    )

    # Clip classical density near turning points so its integrable divergence stays inside frame
    pcl_cap = 0.255
    u_cl_max = math.sqrt(41.0 - 1.0 / ((math.pi * pcl_cap) ** 2))
    u_cl = np.linspace(-u_cl_max, u_cl_max, 900)
    p_cl = 1.0 / (math.pi * np.sqrt(41.0 - u_cl ** 2))
    ax_b.plot(
        u_cl,
        p_cl,
        color=NAVY,
        lw=1.9,
        ls="--",
        zorder=5,
        label=r"Classical $P_{\mathrm{cl}}(u)$",
    )

    label_box(
        ax_b,
        0.0,
        0.212,
        rf"Turning points $u = \pm\sqrt{{41}} \approx \pm {tp20:.2f}$",
        color=RED,
        fc="white",
        ec=RED_MID,
        fs=9.2,
        ha="center",
        va="center",
    )
    arrow(ax_b, (-4.35, 0.212), (-tp20 + 0.10, 0.212), color=RED, lw=1.05, ms=8.5, z=6)
    arrow(ax_b, (4.35, 0.212), (tp20 - 0.10, 0.212), color=RED, lw=1.05, ms=8.5, z=6)

    ax_b.set_xlim(-8.2, 8.2)
    ax_b.set_ylim(-0.008, 0.308)
    ax_b.set_xticks([-8, -6, -4, -2, 0, 2, 4, 6, 8])
    ax_b.set_xlabel(r"Position $u = x / L_0$")
    ax_b.set_ylabel(r"Probability density $\vert{}\phi_{20}(u)\vert{}^2$")
    ax_b.legend(
        loc="upper center",
        bbox_to_anchor=(0.50, 0.99),
        ncol=2,
        frameon=True,
        facecolor="white",
        edgecolor=GREY_LINE,
        fontsize=9.0,
        columnspacing=1.0,
    )

    save_fig(fig, out_dir, "quantum1_oscillator_eigenstates.png")


# ---------------------------------------------------------------------------
# Figure 10: Coherent sloshing of (phi_0 + phi_1)/sqrt(2)
# ---------------------------------------------------------------------------
def make_fig10_oscillator_sloshing(out_dir: Path) -> None:
    print("\n=== Figure 10: Oscillator superposition sloshing ===")
    u_quad = np.linspace(-10.0, 10.0, 20001)
    w_quad = simpson_weights(u_quad)
    phis = oscillator_phi_table(1, u_quad)
    phi0, phi1 = phis[0], phis[1]

    taus = np.linspace(0.0, 4.0 * math.pi, 801)
    psi_ut = (
        phi0[:, None] * np.exp(-0.5j * taus[None, :])
        + phi1[:, None] * np.exp(-1.5j * taus[None, :])
    ) / math.sqrt(2.0)
    rho_ut = np.abs(psi_ut) ** 2
    rho_formula = 0.5 * (
        phi0[:, None] ** 2
        + phi1[:, None] ** 2
        + 2.0 * (phi0 * phi1)[:, None] * np.cos(taus[None, :])
    )
    formula_err = float(np.max(np.abs(rho_ut - rho_formula)))
    if formula_err > 1e-14:
        raise AssertionError(f"Superposition density formula mismatch: {formula_err}")

    norms_t = w_quad @ rho_ut
    if float(np.max(np.abs(norms_t - 1.0))) > 1e-12:
        raise AssertionError("Superposition normalization drifted")

    u_mean_num = (w_quad * u_quad) @ rho_ut
    u_mean_ana = np.cos(taus) / math.sqrt(2.0)
    mean_err = float(np.max(np.abs(u_mean_num - u_mean_ana)))
    if mean_err > 1e-12:
        raise AssertionError(f"<u(t)> numerical vs analytic error {mean_err}")

    amp_num = float(np.max(u_mean_num))
    amp_ana = 1.0 / math.sqrt(2.0)
    print(
        f"  Computed <u(t)> amplitude = {amp_num:.6f}, exact 1/sqrt(2) = {amp_ana:.6f} "
        f"(max error over [0, 4*pi] = {mean_err:.3e})"
    )

    snap_phases = [0.0, 0.5 * math.pi, math.pi, 1.5 * math.pi]
    snap_plain = ["omega*t = 0", "omega*t = pi/2", "omega*t = pi", "omega*t = 3*pi/2"]
    snap_labels = [
        r"$\omega t = 0$",
        r"$\omega t = \pi/2$",
        r"$\omega t = \pi$",
        r"$\omega t = 3\pi/2$",
    ]
    u_plot_mask = (u_quad >= -3.6) & (u_quad <= 3.6)
    u_plot = u_quad[u_plot_mask]

    snaps = []
    for ph, plain_lbl, lbl in zip(snap_phases, snap_plain, snap_labels):
        rho_s = 0.5 * (phi0 ** 2 + phi1 ** 2 + 2.0 * phi0 * phi1 * math.cos(ph))
        um_s = float(np.sum(w_quad * u_quad * rho_s))
        pk_idx = int(np.argmax(rho_s))
        print(
            f"  Snapshot {plain_lbl}: <u> = {um_s:+.6f}, peak |Psi|^2 = {rho_s[pk_idx]:.6f} "
            f"at u = {u_quad[pk_idx]:+.4f}"
        )
        snaps.append((ph, lbl, rho_s[u_plot_mask], um_s))

    fig = plt.figure(figsize=(10.5, 4.9))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.12], wspace=0.28)

    # Panel (a): Four stacked strips for omega*t = 0, pi/2, pi, 3*pi/2
    gs_a = gs[0, 0].subgridspec(4, 1, hspace=0.22)
    strip_colors = [
        (NAVY, BLUE_LIGHT),
        (BLUE, BLUE_PALE),
        (TEAL, TEAL_LIGHT),
        (BLUE, BLUE_PALE),
    ]
    strip_notes = [
        ("rightmost", -3.42, "left"),
        ("moving left", -3.42, "left"),
        ("leftmost", 3.42, "right"),
        ("moving right", -3.42, "left"),
    ]

    for idx, ((ph, lbl, rho_p, um_s), (c_line, c_fill), (motion_txt, tx, tha)) in enumerate(
        zip(snaps, strip_colors, strip_notes)
    ):
        ax_s = fig.add_subplot(gs_a[idx, 0])
        style_plot_axes(ax_s)
        if idx == 0:
            ax_s.set_title(r"(a) Probability density $\vert{}\Psi(u, t)\vert{}^2$", fontsize=10.5, pad=6)

        ax_s.axvline(0.0, color=GREY_LINE, lw=0.9, zorder=1)
        ax_s.fill_between(u_plot, 0.0, rho_p, color=c_fill, zorder=2)
        ax_s.plot(u_plot, rho_p, color=c_line, lw=1.9, zorder=4)

        rho_at_mean = float(np.interp(um_s, u_plot, rho_p))
        ax_s.plot([um_s, um_s], [0.0, rho_at_mean], color=RED, lw=1.35, ls="--", zorder=5)
        ax_s.scatter([um_s], [rho_at_mean], s=34, color=RED, zorder=6)

        ax_s.text(tx, 0.67, f"{lbl} ({motion_txt})", color=TEXT, fontsize=9.2, ha=tha, va="top")
        mean_lbl = rf"$\langle u\rangle = {um_s:+.2f}$" if abs(um_s) > 1e-6 else r"$\langle u\rangle = 0$"
        mx = 3.42 if tha == "left" else -3.42
        mha = "right" if tha == "left" else "left"
        ax_s.text(mx, 0.67, mean_lbl, color=RED, fontsize=9.1, ha=mha, va="top")

        ax_s.set_xlim(-3.6, 3.6)
        ax_s.set_ylim(0.0, 0.76)
        ax_s.set_yticks([0.0, 0.35, 0.70])
        if idx < 3:
            ax_s.tick_params(labelbottom=False)
        else:
            ax_s.set_xlabel(r"Position $u = x / L_0$")
        if idx == 1:
            ax_s.set_ylabel(r"Density $\vert{}\Psi\vert{}^2$")

    # Panel (b): Numerical <u(t)> over two periods [0, 4*pi]
    ax_b = fig.add_subplot(gs[0, 1])
    style_plot_axes(ax_b)
    ax_b.set_title(r"(b) Mean position $\langle u\rangle(t)$ over two periods", fontsize=10.5, pad=6)

    ax_b.axhline(0.0, color=GREY_LINE, lw=1.0, zorder=1)
    ax_b.axhline(amp_num, color=TEAL, lw=1.1, ls="--", alpha=0.8, zorder=2)
    ax_b.axhline(-amp_num, color=TEAL, lw=1.1, ls="--", alpha=0.8, zorder=2)

    ax_b.plot(
        taus,
        u_mean_num,
        color=NAVY,
        lw=2.3,
        zorder=4,
        label=r"$\langle u\rangle(t) = \cos(\omega t)/\sqrt{2}$",
    )

    # Mark the four times of Panel (a)
    snap_ums = [s[3] for s in snaps]
    ax_b.scatter(snap_phases, snap_ums, s=50, color=RED, zorder=6, label="Snapshots in (a)")

    pt_offsets = [
        (0.20, 0.08, "left", "bottom", r"$\omega t = 0$"),
        (0.22, 0.10, "left", "bottom", r"$\pi/2$"),
        (0.00, 0.11, "center", "bottom", r"$\pi$"),
        (0.20, -0.10, "left", "top", r"$3\pi/2$"),
    ]
    for ph, um, (dx, dy, ha, va, p_txt) in zip(snap_phases, snap_ums, pt_offsets):
        ax_b.text(ph + dx, um + dy, p_txt, color=RED, fontsize=9.3, ha=ha, va=va)

    ax_b.text(
        2.0 * math.pi,
        amp_num + 0.045,
        rf"$+1/\sqrt{{2}} \approx +{amp_num:.2f}$",
        color=TEAL,
        fontsize=9.2,
        ha="center",
        va="bottom",
    )
    ax_b.text(
        0.05,
        -amp_num - 0.045,
        rf"$-1/\sqrt{{2}} \approx -{amp_num:.2f}$",
        color=TEAL,
        fontsize=9.2,
        ha="left",
        va="top",
    )

    # Period indicator between 2*pi and 4*pi
    y_per = -1.03
    arrow(ax_b, (2.0 * math.pi, y_per), (4.0 * math.pi, y_per), color=SLATE, lw=1.3, ms=10, style="<|-|>", z=5)
    ax_b.plot([2.0 * math.pi, 2.0 * math.pi], [-0.96, -1.10], color=SLATE, lw=1.0, zorder=4)
    ax_b.plot([4.0 * math.pi, 4.0 * math.pi], [-0.96, -1.10], color=SLATE, lw=1.0, zorder=4)
    ax_b.text(
        3.0 * math.pi,
        y_per + 0.045,
        r"Period $\Delta(\omega t) = 2\pi$",
        color=SLATE,
        fontsize=9.1,
        ha="center",
        va="bottom",
    )

    ax_b.set_xlim(-0.45, 4.0 * math.pi + 0.45)
    ax_b.set_ylim(-1.20, 1.24)
    ax_b.set_xticks([0.0, 0.5 * math.pi, math.pi, 1.5 * math.pi, 2.0 * math.pi, 3.0 * math.pi, 4.0 * math.pi])
    ax_b.set_xticklabels([r"$0$", r"$\pi/2$", r"$\pi$", r"$3\pi/2$", r"$2\pi$", r"$3\pi$", r"$4\pi$"])
    ax_b.set_xlabel(r"Phase $\omega t$ ($\omega = (E_1 - E_0)/\hbar$)")
    ax_b.set_ylabel(r"Mean position $\langle u\rangle = \langle x\rangle / L_0$")
    ax_b.legend(
        loc="upper right",
        frameon=True,
        facecolor="white",
        edgecolor=GREY_LINE,
        fontsize=9.0,
    )

    save_fig(fig, out_dir, "quantum1_oscillator_sloshing.png")


# ---------------------------------------------------------------------------
# Spherical harmonics in the notes' convention (Ferrers P_l^m + explicit (-1)^m)
# ---------------------------------------------------------------------------
def assoc_legendre_unphased(l: int, m: int, cos_th: np.ndarray, sin_th: np.ndarray) -> np.ndarray:
    """Ferrers P_l^m(cos theta) = (1 - x^2)^(m/2) d^m/dx^m P_l(x) for 0 <= m <= l <= 2."""
    if l == 0 and m == 0:
        return np.ones_like(cos_th)
    if l == 1 and m == 0:
        return cos_th
    if l == 1 and m == 1:
        return sin_th
    if l == 2 and m == 0:
        return 0.5 * (3.0 * cos_th ** 2 - 1.0)
    if l == 2 and m == 1:
        return 3.0 * sin_th * cos_th
    if l == 2 and m == 2:
        return 3.0 * sin_th ** 2
    raise ValueError(f"Unsupported (l, m) = ({l}, {m})")


def spherical_harmonic_notes(
    l: int, m: int, theta: np.ndarray, phi: np.ndarray
) -> np.ndarray:
    """Evaluate Y_{lm}(theta, phi) using the notes' definition for l <= 2."""
    if abs(m) > l or l < 0:
        raise ValueError(f"Invalid (l, m) = ({l}, {m})")
    if m < 0:
        y_pos = spherical_harmonic_notes(l, -m, theta, phi)
        return ((-1) ** abs(m)) * np.conj(y_pos)
    norm = math.sqrt(
        ((2 * l + 1) / (4.0 * math.pi))
        * (math.factorial(l - m) / math.factorial(l + m))
    )
    plm = assoc_legendre_unphased(l, m, np.cos(theta), np.sin(theta))
    return norm * ((-1) ** m) * np.exp(1j * m * phi) * plm


# ---------------------------------------------------------------------------
# Figure 11: Spherical harmonics |Y_{lm}|^2 and real orbitals p_x, p_y
# ---------------------------------------------------------------------------
def make_fig11_spherical_harmonics(out_dir: Path) -> None:
    print("\n=== Figure 11: Spherical harmonics and real p_x, p_y orbitals ===")
    th_q = np.linspace(0.0, math.pi, 4801)
    ph_q = np.linspace(0.0, 2.0 * math.pi, 121)
    w_th = simpson_weights(th_q)
    w_ph = simpson_weights(ph_q)
    th_2d, ph_2d = np.meshgrid(th_q, ph_q, indexing="ij")
    d_omega_weights = (w_th * np.sin(th_q))[:, None] * w_ph[None, :]

    print("  Solid-angle normalization checks int |Y_{lm}|^2 dOmega:")
    for l in range(3):
        for m in range(l + 1):
            y_pos = spherical_harmonic_notes(l, m, th_2d, ph_2d)
            norm_val = float(np.sum(d_omega_weights * (np.abs(y_pos) ** 2)))
            if abs(norm_val - 1.0) > 1e-12:
                raise AssertionError(f"Y_{{{l},{m}}} normalization failed: {norm_val}")
            max_sq = float(np.max(np.abs(y_pos) ** 2))
            if m > 0:
                y_neg = spherical_harmonic_notes(l, -m, th_2d, ph_2d)
                sym_err = float(np.max(np.abs(np.abs(y_neg) - np.abs(y_pos))))
                if sym_err > 1e-15:
                    raise AssertionError(f"|Y_{{l,-m}}| != |Y_{{lm}}| for ({l},{m})")
            print(
                f"    (l={l}, m={m}): int |Y_{{{l}{m}}}|^2 dOmega = {norm_val:.12f}, "
                f"max |Y_{{{l}{m}}}|^2 = {max_sq:.6f}"
            )

    # Check p_x = (Y_{1,-1} - Y_{11}) / sqrt(2) and p_y = i*(Y_{1,-1} + Y_{11}) / sqrt(2)
    y11 = spherical_harmonic_notes(1, 1, th_2d, ph_2d)
    y1m1 = spherical_harmonic_notes(1, -1, th_2d, ph_2d)
    px_combo = (y1m1 - y11) / math.sqrt(2.0)
    py_combo = 1j * (y1m1 + y11) / math.sqrt(2.0)
    px_exact = math.sqrt(3.0 / (4.0 * math.pi)) * np.sin(th_2d) * np.cos(ph_2d)
    py_exact = math.sqrt(3.0 / (4.0 * math.pi)) * np.sin(th_2d) * np.sin(ph_2d)
    px_err = float(np.max(np.abs(px_combo - px_exact)))
    py_err = float(np.max(np.abs(py_combo - py_exact)))
    if px_err > 1e-14 or py_err > 1e-14:
        raise AssertionError(f"Real orbital check failed: px_err={px_err}, py_err={py_err}")
    px_norm = float(np.sum(d_omega_weights * (np.abs(px_exact) ** 2)))
    py_norm = float(np.sum(d_omega_weights * (np.abs(py_exact) ** 2)))
    print(f"  Check p_x = (Y_{{1,-1}} - Y_{{11}})/sqrt(2): max error = {px_err:.3e}, int |p_x|^2 dOmega = {px_norm:.12f}")
    print(f"  Check p_y = i*(Y_{{1,-1}} + Y_{{11}})/sqrt(2): max error = {py_err:.3e}, int |p_y|^2 dOmega = {py_norm:.12f}")
    print(
        f"  Equatorial cut (theta = pi/2): |Y_{{1,+-1}}|^2 = 3/(8*pi) = {3.0/(8.0*math.pi):.6f}, "
        f"max |p_x|^2 = max |p_y|^2 = 3/(4*pi) = {3.0/(4.0*math.pi):.6f}"
    )

    fig = plt.figure(figsize=(10.6, 5.5))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.36, 1.0], wspace=0.22)

    # Panel (a): Triangle of 6 small polar plots in the xz-plane (rows l=0..2, cols m=0..l)
    ax_a_frame = fig.add_subplot(gs[0, 0])
    ax_a_frame.patch.set_visible(False)
    clean_axes(ax_a_frame)
    ax_a_frame.set_title(
        r"(a) Polar plots of $\vert{}Y_{lm}(\theta, \phi)\vert{}^2$ in the $xz$-plane ($z$ up)",
        fontsize=10.5,
        pad=8,
    )

    gs_a = gs[0, 0].subgridspec(3, 3, hspace=0.14, wspace=0.08)
    ang = np.linspace(0.0, 2.0 * math.pi, 721)
    th_slice = np.where(ang <= math.pi, ang, 2.0 * math.pi - ang)
    ph_slice = np.where(ang <= math.pi, 0.0, math.pi)
    r00 = 1.0 / (4.0 * math.pi)
    circ_th = np.linspace(0.0, 2.0 * math.pi, 240)

    peak_frac_labels = {
        (0, 0): r"$1/(4\pi)$",
        (1, 0): r"$3/(4\pi)$",
        (1, 1): r"$3/(8\pi)$",
        (2, 0): r"$5/(4\pi)$",
        (2, 1): r"$15/(32\pi)$",
        (2, 2): r"$15/(32\pi)$",
    }

    for l in range(3):
        for m in range(l + 1):
            ax_c = fig.add_subplot(gs_a[l, m])
            ax_c.set_aspect("equal")
            clean_axes(ax_c)

            r_vals = np.abs(spherical_harmonic_notes(l, m, th_slice, ph_slice)) ** 2
            x_c = r_vals * np.sin(ang)
            z_c = r_vals * np.cos(ang)
            r_max = float(np.max(r_vals))

            # Subtle x and z axes with small upward arrow on +z
            ax_len = 1.13 * r_max
            ax_c.plot([-ax_len, ax_len], [0.0, 0.0], color=GREY_LINE, lw=0.85, zorder=1)
            ax_c.plot([0.0, 0.0], [-ax_len, 0.96 * ax_len], color=GREY_LINE, lw=0.85, zorder=1)
            arrow(ax_c, (0.0, 0.85 * ax_len), (0.0, 1.16 * r_max), color=SLATE, lw=0.9, ms=7.5, z=2)

            if l >= 1:
                ax_c.plot(
                    r00 * np.cos(circ_th),
                    r00 * np.sin(circ_th),
                    color=SLATE,
                    lw=0.9,
                    ls="--",
                    alpha=0.72,
                    zorder=2,
                )

            ax_c.fill(x_c, z_c, color=BLUE_LIGHT, alpha=0.80, zorder=3)
            ax_c.plot(x_c, z_c, color=NAVY, lw=1.85, zorder=4)

            ax_c.text(
                0.0,
                1.52 * r_max,
                rf"$l = {l},\; m = {m}$",
                color=NAVY,
                fontsize=9.4,
                ha="center",
                va="top",
            )
            ax_c.text(
                0.0,
                -1.46 * r_max,
                rf"max {peak_frac_labels[(l, m)]}",
                color=SLATE,
                fontsize=9.0,
                ha="center",
                va="bottom",
            )

            ax_c.set_xlim(-1.55 * r_max, 1.55 * r_max)
            ax_c.set_ylim(-1.52 * r_max, 1.58 * r_max)

    # Legend / orientation note in the strictly empty top-right cells (row 0, cols 1..2)
    ax_note = fig.add_subplot(gs_a[0, 1:3])
    ax_note.patch.set_visible(False)
    clean_axes(ax_note)
    ax_note.set_xlim(0.0, 1.0)
    ax_note.set_ylim(0.0, 1.0)
    label_box(
        ax_note,
        0.52,
        0.46,
        "Vertical $xz$-slice ($z$ up):\n"
        "spin curve about $z$ for 3D shape\n"
        "$\\vert{}Y_{l,-m}\\vert{}^2 = \\vert{}Y_{lm}\\vert{}^2$\n"
        "Dashed circle ($l \\geq 1$): $\\vert{}Y_{00}\\vert{}^2 = 1/(4\\pi)$",
        color=TEXT,
        fc=GREY_BG,
        ec=GREY_LINE,
        fs=9.0,
        ha="center",
        va="center",
    )

    # Panel (b): Equatorial cut (theta = pi/2, xy-plane) comparing |Y_{1,+-1}|^2 with |p_x|^2, |p_y|^2
    ax_b = fig.add_subplot(gs[0, 1])
    ax_b.set_aspect("equal")
    style_plot_axes(ax_b)
    ax_b.set_title(r"(b) Equatorial cut ($\theta = \pi/2$, $xy$-plane)", fontsize=10.5, pad=8)

    phi_eq = np.linspace(0.0, 2.0 * math.pi, 721)
    th_eq = np.full_like(phi_eq, 0.5 * math.pi)
    r_y11 = np.abs(spherical_harmonic_notes(1, 1, th_eq, phi_eq)) ** 2
    r_px = (3.0 / (4.0 * math.pi)) * (np.cos(phi_eq) ** 2)
    r_py = (3.0 / (4.0 * math.pi)) * (np.sin(phi_eq) ** 2)

    ax_b.axhline(0.0, color=GREY_LINE, lw=0.9, zorder=1)
    ax_b.axvline(0.0, color=GREY_LINE, lw=0.9, zorder=1)

    ax_b.fill(r_px * np.cos(phi_eq), r_px * np.sin(phi_eq), color=BLUE_LIGHT, alpha=0.52, zorder=2)
    ax_b.plot(
        r_px * np.cos(phi_eq),
        r_px * np.sin(phi_eq),
        color=NAVY,
        lw=2.2,
        zorder=4,
        label=r"$\vert{}p_x\vert{}^2 = \frac{3}{4\pi}\cos^2\phi$",
    )

    ax_b.fill(r_py * np.cos(phi_eq), r_py * np.sin(phi_eq), color=TEAL_LIGHT, alpha=0.52, zorder=2)
    ax_b.plot(
        r_py * np.cos(phi_eq),
        r_py * np.sin(phi_eq),
        color=TEAL,
        lw=2.2,
        zorder=4,
        label=r"$\vert{}p_y\vert{}^2 = \frac{3}{4\pi}\sin^2\phi$",
    )

    ax_b.plot(
        r_y11 * np.cos(phi_eq),
        r_y11 * np.sin(phi_eq),
        color=AMBER,
        lw=2.3,
        ls="--",
        zorder=6,
        label=r"$\vert{}Y_{1,\pm 1}\vert{}^2 = \frac{3}{8\pi}$",
    )

    r_circ = 3.0 / (8.0 * math.pi)
    ax_b.text(
        0.175,
        0.0,
        r"$\vert{}p_x\vert{}^2$",
        color=NAVY,
        fontsize=9.6,
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.82),
        zorder=7,
    )
    ax_b.text(
        0.0,
        -0.175,
        r"$\vert{}p_y\vert{}^2$",
        color=TEAL,
        fontsize=9.6,
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.82),
        zorder=7,
    )
    ax_b.text(
        -0.122,
        -0.145,
        rf"$\vert{{}}Y_{{1,\pm 1}}\vert{{}}^2 \approx {r_circ:.2f}$",
        color=AMBER,
        fontsize=9.3,
        ha="right",
        va="top",
    )
    ang_ptr = math.radians(-135.0)
    arrow(
        ax_b,
        (-0.124, -0.138),
        (r_circ * math.cos(ang_ptr) - 0.004, r_circ * math.sin(ang_ptr) - 0.004),
        color=AMBER,
        lw=1.1,
        ms=8.5,
        z=7,
    )

    ax_b.set_xlim(-0.32, 0.30)
    ax_b.set_ylim(-0.28, 0.395)
    ax_b.set_xticks([-0.2, -0.1, 0.0, 0.1, 0.2])
    ax_b.set_yticks([-0.2, -0.1, 0.0, 0.1, 0.2])
    ax_b.set_xlabel(r"$x$-component ($\vert{}\cdot\vert{}^2 \cos\phi$, peak $3/4\pi \approx 0.24$)")
    ax_b.set_ylabel(r"$y$-component ($\vert{}\cdot\vert{}^2 \sin\phi$)")
    ax_b.legend(
        loc="upper left",
        frameon=True,
        facecolor="white",
        edgecolor=GREY_LINE,
        fontsize=9.0,
    )

    save_fig(fig, out_dir, "quantum1_spherical_harmonics.png")


# ---------------------------------------------------------------------------
# Figure 12: Hydrogen effective potential V_eff(r) / Ry
# ---------------------------------------------------------------------------
def make_fig12_hydrogen_effective_potential(out_dir: Path) -> None:
    print("\n=== Figure 12: Hydrogen effective potential ===")
    for n in (1, 2, 3):
        print(f"  Bound level E_{n} / Ry = -1/{n}^2 = {-1.0 / (n ** 2):.6f}")
    for l in (1, 2):
        r_min = float(l * (l + 1))
        v_min = -2.0 / r_min + (l * (l + 1)) / (r_min ** 2)
        print(f"  l = {l}: V_eff minimum at r / a_0 = {r_min:.4f}, V_min / Ry = {v_min:.6f}")

    # Turning points for n = 2 (E_2 / Ry = -1/4) with l = 1 (-2/r + 2/r^2 = -1/4 => r^2 - 8r + 8 = 0)
    disc = math.sqrt(64.0 - 32.0)
    r_tp_inner = 0.5 * (8.0 - disc)
    r_tp_outer = 0.5 * (8.0 + disc)
    v_chk_in = -2.0 / r_tp_inner + 2.0 / (r_tp_inner ** 2)
    v_chk_out = -2.0 / r_tp_outer + 2.0 / (r_tp_outer ** 2)
    if abs(v_chk_in + 0.25) > 1e-14 or abs(v_chk_out + 0.25) > 1e-14:
        raise AssertionError("Turning-point check failed for n=2, l=1")
    print(
        f"  n = 2, l = 1 turning points r / a_0 = 4 +- 2*sqrt(2): "
        f"r_- / a_0 = {r_tp_inner:.6f}, r_+ / a_0 = {r_tp_outer:.6f}"
    )

    fig, ax = plt.subplots(figsize=(8.8, 5.1))
    style_plot_axes(ax)

    r_grid = np.linspace(0.35, 25.0, 2500)
    v_l0 = -2.0 / r_grid
    v_l1 = -2.0 / r_grid + 2.0 / (r_grid ** 2)
    v_l2 = -2.0 / r_grid + 6.0 / (r_grid ** 2)

    e2 = -0.25
    # Shade classically allowed pocket for n = 2, l = 1 (between r_- and r_+)
    r_allow = np.linspace(r_tp_inner, r_tp_outer, 500)
    v_l1_allow = -2.0 / r_allow + 2.0 / (r_allow ** 2)
    ax.fill_between(r_allow, v_l1_allow, e2, color=TEAL_LIGHT, alpha=0.80, zorder=2)

    # Mark classically forbidden outer region for n = 2, l = 1 (r > r_+ out to infinity)
    r_forbid = np.linspace(r_tp_outer, 25.0, 500)
    v_l1_forbid = -2.0 / r_forbid + 2.0 / (r_forbid ** 2)
    ax.fill_between(r_forbid, e2, v_l1_forbid, color=AMBER_LIGHT, alpha=0.72, zorder=2)

    ax.axhline(0.0, color=GREY_LINE, lw=1.1, zorder=2)

    # Energy levels E_1, E_2, E_3
    ax.axhline(-1.0, color=SLATE, lw=1.25, ls="--", zorder=3)
    ax.plot([0.0, r_tp_inner], [e2, e2], color=AMBER, lw=1.4, ls=":", zorder=3)
    ax.plot([r_tp_inner, r_tp_outer], [e2, e2], color=TEAL, lw=2.2, zorder=5)
    ax.plot([r_tp_outer, 25.0], [e2, e2], color=AMBER, lw=1.6, ls="--", zorder=4)
    ax.axhline(-1.0 / 9.0, color=SLATE, lw=1.25, ls="--", zorder=3)

    # Effective potential curves for l = 0, 1, 2
    ax.plot(r_grid, v_l0, color=BLUE, lw=2.0, ls="--", zorder=4, label=r"$l = 0$: $-2a_0/r$ (pure Coulomb)")
    ax.plot(r_grid, v_l1, color=NAVY, lw=2.4, zorder=6, label=r"$l = 1$: $-2a_0/r + 2(a_0/r)^2$")
    ax.plot(r_grid, v_l2, color=TEAL, lw=2.1, zorder=5, label=r"$l = 2$: $-2a_0/r + 6(a_0/r)^2$")

    # Turning-point markers for n = 2, l = 1
    ax.scatter([r_tp_inner, r_tp_outer], [e2, e2], s=46, color=RED, zorder=8)

    # Labels for levels E_1, E_2, E_3
    ax.text(24.6, -1.03, r"$E_1 = -\mathrm{Ry}$ ($n = 1$)", color=SLATE, fontsize=9.4, ha="right", va="top")
    ax.text(24.6, -0.285, r"$E_2 = -\mathrm{Ry}/4$ ($n = 2$)", color=TEXT, fontsize=9.4, ha="right", va="top")
    ax.text(9.8, -1.0 / 9.0 + 0.018, r"$E_3 = -\mathrm{Ry}/9$ ($n = 3$)", color=SLATE, fontsize=9.4, ha="center", va="bottom")

    # Centrifugal barrier callout
    label_box(
        ax,
        3.55,
        0.44,
        "Centrifugal barrier\n$+l(l+1)(a_0/r)^2$",
        color=NAVY,
        fc="white",
        ec=GREY_LINE,
        fs=9.4,
        ha="left",
        va="center",
    )
    arrow(ax, (3.48, 0.44), (1.02, 0.34), color=NAVY, lw=1.15, ms=9.5, z=7)
    arrow(ax, (3.48, 0.41), (2.22, 0.32), color=TEAL, lw=1.15, ms=9.5, z=7)

    # Allowed and forbidden annotations for n = 2, l = 1
    label_box(
        ax,
        6.50,
        -0.75,
        f"Classically allowed ($n = 2,\\; l = 1$)\n"
        f"${r_tp_inner:.2f} \\leq r/a_0 \\leq {r_tp_outer:.2f}$ ($4 \\pm 2\\sqrt{{2}}$)",
        color=TEAL,
        fc="white",
        ec=TEAL,
        fs=9.2,
        ha="center",
        va="center",
    )
    arrow(ax, (4.70, -0.63), (2.95, -0.35), color=TEAL, lw=1.15, ms=9.5, z=7)

    ax.text(
        15.2,
        -0.46,
        f"Classically forbidden for $n = 2,\\; l = 1$\n($r/a_0 > {r_tp_outer:.2f}$, extends to $r \\to \\infty$)",
        color=AMBER,
        fontsize=9.3,
        ha="center",
        va="top",
    )
    arrow(ax, (13.8, -0.44), (11.5, -0.22), color=AMBER, lw=1.15, ms=9.5, z=7)
    arrow(ax, (19.6, -0.205), (24.5, -0.205), color=AMBER, lw=1.3, ms=10.0, z=7)

    ax.set_xlim(0.0, 25.0)
    ax.set_ylim(-1.20, 0.60)
    ax.set_xlabel(r"Radius $r / a_0$")
    ax.set_ylabel(r"Energy / $\mathrm{Ry}$")
    ax.legend(
        loc="upper right",
        frameon=True,
        facecolor="white",
        edgecolor=GREY_LINE,
        fontsize=9.2,
    )

    save_fig(fig, out_dir, "quantum1_hydrogen_effective_potential.png")


# ---------------------------------------------------------------------------
# Hydrogen radial solutions built from the notes' power-series recursion
# ---------------------------------------------------------------------------
def build_hydrogen_u_nl(
    n: int, l: int, s_quad: np.ndarray, w_quad: np.ndarray
) -> tuple[np.ndarray, float, np.ndarray]:
    """Construct normalized sqrt(a_0)*u_{nl}(r) from the notes' recursion (Z = 1).

    Returns (coeffs, norm_factor, u_quad_unitless) where u_quad_unitless = sqrt(a_0) u_{nl}.
    """
    n_rad = n - l - 1
    if n_rad < 0 or l < 0:
        raise ValueError(f"Invalid hydrogen quantum numbers (n={n}, l={l})")
    kappa = 1.0 / (2.0 * n)
    inv_kappa = 1.0 / kappa
    coeffs = [1.0]
    for k in range(n_rad + 1):
        ratio = (2.0 * (k + l + 1) - inv_kappa) / ((k + 1) * (k + 2 * l + 2))
        if k == n_rad:
            if abs(ratio) > 1e-14:
                raise AssertionError(f"Series failed to terminate at k=N={n_rad}: ratio={ratio}")
        else:
            coeffs.append(coeffs[-1] * ratio)

    c_arr = np.array(coeffs, dtype=float)
    rho = s_quad / float(n)
    # Evaluate polynomial W_{nl}(rho) = sum_{k=0}^N c_k rho^k
    w_poly = np.zeros_like(rho)
    for c_val in reversed(c_arr):
        w_poly = w_poly * rho + c_val
    u_raw = (rho ** (l + 1)) * w_poly * np.exp(-rho)
    norm_sq = float(np.sum(w_quad * (u_raw ** 2)))
    norm_factor = 1.0 / math.sqrt(norm_sq)
    return c_arr, norm_factor, norm_factor * u_raw


def eval_hydrogen_u_nl(
    n: int, l: int, coeffs: np.ndarray, norm_factor: float, s_arr: np.ndarray
) -> np.ndarray:
    """Evaluate normalized sqrt(a_0)*u_{nl}(s * a_0) at arbitrary s = r / a_0."""
    rho = np.asarray(s_arr, dtype=float) / float(n)
    w_poly = np.zeros_like(rho)
    for c_val in reversed(coeffs):
        w_poly = w_poly * rho + c_val
    return norm_factor * (rho ** (l + 1)) * w_poly * np.exp(-rho)


# ---------------------------------------------------------------------------
# Figure 13: Hydrogen radial probability densities and 1s comparison
# ---------------------------------------------------------------------------
def make_fig13_hydrogen_radial(out_dir: Path) -> None:
    print("\n=== Figure 13: Hydrogen radial probability densities ===")
    s_quad = np.linspace(0.0, 120.0, 96001)
    w_quad = simpson_weights(s_quad)

    orbitals = [
        (1, 0, "1s"),
        (2, 0, "2s"),
        (2, 1, "2p"),
        (3, 0, "3s"),
        (3, 1, "3p"),
        (3, 2, "3d"),
    ]
    built: dict[str, tuple[int, int, np.ndarray, float, list[float]]] = {}

    s_root_grid = np.linspace(1e-5, 40.0, 80000)
    for n, l, name in orbitals:
        coeffs, n_fac, u_q = build_hydrogen_u_nl(n, l, s_quad, w_quad)
        chk_norm = float(np.sum(w_quad * (u_q ** 2)))
        if abs(chk_norm - 1.0) > 1e-12:
            raise AssertionError(f"Normalization failed for {name}: {chk_norm}")
        u_roots_eval = eval_hydrogen_u_nl(n, l, coeffs, n_fac, s_root_grid)
        nodes = find_interior_roots_on_grid(s_root_grid, u_roots_eval)
        if len(nodes) != n - l - 1:
            raise AssertionError(f"Node count mismatch for {name}: got {len(nodes)}")
        built[name] = (n, l, coeffs, n_fac, nodes)
        nodes_str = ", ".join(f"{r:.6f}" for r in nodes) if nodes else "none"
        mean_r = float(np.sum(w_quad * s_quad * (u_q ** 2)))
        pk_orb_idx = int(np.argmax(u_q ** 2))
        print(
            f"  {name} (n={n}, l={l}, N={n-l-1}): W coeffs = {[round(float(c), 6) for c in coeffs]}, "
            f"int u^2 dr = {chk_norm:.12f}, radial nodes r/a_0 = [{nodes_str}], "
            f"main peak a_0*u^2 = {float(u_q[pk_orb_idx] ** 2):.6f} at r/a_0 = {float(s_quad[pk_orb_idx]):.3f}, "
            f"<r>/a_0 = {mean_r:.6f}"
        )

    # Check against textbook closed forms R_{20} and R_{21} (and R_{10})
    u10_rec = eval_hydrogen_u_nl(1, 0, built["1s"][2], built["1s"][3], s_quad)
    u20_rec = eval_hydrogen_u_nl(2, 0, built["2s"][2], built["2s"][3], s_quad)
    u21_rec = eval_hydrogen_u_nl(2, 1, built["2p"][2], built["2p"][3], s_quad)

    u10_closed = 2.0 * s_quad * np.exp(-s_quad)
    u20_closed = (1.0 / math.sqrt(2.0)) * s_quad * (1.0 - 0.5 * s_quad) * np.exp(-0.5 * s_quad)
    u21_closed = (1.0 / (2.0 * math.sqrt(6.0))) * (s_quad ** 2) * np.exp(-0.5 * s_quad)

    err_10 = float(np.max(np.abs(u10_rec - u10_closed)))
    err_20 = float(np.max(np.abs(u20_rec - u20_closed)))
    err_21 = float(np.max(np.abs(u21_rec - u21_closed)))
    if max(err_10, err_20, err_21) > 1e-11:
        raise AssertionError(f"Closed-form hydrogen radial check failed: {err_10}, {err_20}, {err_21}")
    print(f"  Closed-form check vs r*R_{{10}}: max |Delta(sqrt(a_0)*u_{{10}})| = {err_10:.3e}")
    print(f"  Closed-form check vs r*R_{{20}}: max |Delta(sqrt(a_0)*u_{{20}})| = {err_20:.3e}")
    print(f"  Closed-form check vs r*R_{{21}}: max |Delta(sqrt(a_0)*u_{{21}})| = {err_21:.3e}")

    # Numerical peak (via golden-section search) and mean of 1s radial shell density
    rho_1s_shell = u10_rec ** 2
    a_gs, b_gs = 0.2, 2.5
    inv_phi = (math.sqrt(5.0) - 1.0) / 2.0
    c_gs = b_gs - inv_phi * (b_gs - a_gs)
    d_gs = a_gs + inv_phi * (b_gs - a_gs)
    for _ in range(70):
        fc = float(eval_hydrogen_u_nl(1, 0, built["1s"][2], built["1s"][3], np.array([c_gs]))[0] ** 2)
        fd = float(eval_hydrogen_u_nl(1, 0, built["1s"][2], built["1s"][3], np.array([d_gs]))[0] ** 2)
        if fc > fd:
            b_gs, d_gs = d_gs, c_gs
            c_gs = b_gs - inv_phi * (b_gs - a_gs)
        else:
            a_gs, c_gs = c_gs, d_gs
            d_gs = a_gs + inv_phi * (b_gs - a_gs)
    s_peak_1s = 0.5 * (a_gs + b_gs)
    val_peak_1s = float(eval_hydrogen_u_nl(1, 0, built["1s"][2], built["1s"][3], np.array([s_peak_1s]))[0] ** 2)
    mean_r_1s = float(np.sum(w_quad * s_quad * rho_1s_shell))
    if abs(s_peak_1s - 1.0) > 1e-7 or abs(mean_r_1s - 1.5) > 1e-11:
        raise AssertionError(f"1s peak/mean check failed: peak={s_peak_1s}, mean={mean_r_1s}")
    print(
        f"  Ground state (1s) shell density numerical peak: r / a_0 = {s_peak_1s:.6f} "
        f"(value 4*e^-2 = {val_peak_1s:.6f}), numerical mean <r> / a_0 = {mean_r_1s:.6f}"
    )

    fig = plt.figure(figsize=(10.6, 5.2))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.22, 1.0], wspace=0.28)

    # Panel (a): Three stacked strips n = 1, 2, 3 on r / a_0 in [0, 25]
    gs_a = gs[0, 0].subgridspec(3, 1, hspace=0.20)
    s_plot = np.linspace(0.0, 25.0, 1500)

    strip_defs = [
        (1, [("1s", NAVY, "-", r"1s ($l = 0, N = 0$)")], 0.60, [0.0, 0.25, 0.50]),
        (
            2,
            [
                ("2s", NAVY, "-", r"2s ($l = 0, N = 1$)"),
                ("2p", TEAL, "-", r"2p ($l = 1, N = 0$)"),
            ],
            0.23,
            [0.0, 0.10, 0.20],
        ),
        (
            3,
            [
                ("3s", NAVY, "-", r"3s ($l = 0, N = 2$)"),
                ("3p", TEAL, "-", r"3p ($l = 1, N = 1$)"),
                ("3d", AMBER, "-", r"3d ($l = 2, N = 0$)"),
            ],
            0.128,
            [0.0, 0.05, 0.10],
        ),
    ]

    for idx, (n_val, specs, y_top, y_tks) in enumerate(strip_defs):
        ax_s = fig.add_subplot(gs_a[idx, 0])
        style_plot_axes(ax_s)
        if idx == 0:
            ax_s.set_title(r"(a) Radial densities $u_{nl}(r)^2$ (in $1/a_0$)", fontsize=10.5, pad=6)

        ax_s.axhline(0.0, color=GREY_LINE, lw=0.85, zorder=1)
        for name, col, ls_style, lbl in specs:
            _, l_val, coeffs, n_fac, nodes = built[name]
            rho_orb = eval_hydrogen_u_nl(n_val, l_val, coeffs, n_fac, s_plot) ** 2
            if n_val == 1:
                ax_s.fill_between(s_plot, 0.0, rho_orb, color=BLUE_LIGHT, alpha=0.55, zorder=2)
            ax_s.plot(s_plot, rho_orb, color=col, lw=2.0, ls=ls_style, zorder=4, label=lbl)
            if nodes:
                ax_s.scatter(
                    nodes,
                    [0.0] * len(nodes),
                    s=28,
                    facecolor="white",
                    edgecolor=col,
                    lw=1.5,
                    zorder=6,
                )

        ax_s.set_xlim(0.0, 25.0)
        ax_s.set_ylim(-0.04 * y_top, y_top)
        ax_s.set_yticks(y_tks)
        ax_s.legend(
            loc="upper right",
            frameon=True,
            facecolor="white",
            edgecolor=GREY_LINE,
            fontsize=9.0,
            handlelength=1.5,
            borderpad=0.28,
        )
        if idx < 2:
            ax_s.tick_params(labelbottom=False)
        else:
            ax_s.set_xlabel(r"Radius $r / a_0$")
        if idx == 1:
            ax_s.set_ylabel(r"$a_0\,u_{nl}(r)^2$")

    # Panel (b): Ground-state 3D density pi*a_0^3 |psi_{100}|^2 vs radial shell density a_0 * 4*pi*r^2 |psi_{100}|^2
    ax_b = fig.add_subplot(gs[0, 1])
    style_plot_axes(ax_b)
    ax_b.set_title(r"(b) Ground state (1s): 3D vs radial shell density", fontsize=10.5, pad=6)

    s_b = np.linspace(0.0, 5.2, 800)
    vol_1s = np.exp(-2.0 * s_b)
    shell_1s = 4.0 * (s_b ** 2) * np.exp(-2.0 * s_b)

    ax_b.axhline(0.0, color=GREY_LINE, lw=0.9, zorder=1)
    ax_b.fill_between(s_b, 0.0, shell_1s, color=TEAL_LIGHT, alpha=0.60, zorder=2)
    ax_b.plot(
        s_b,
        vol_1s,
        color=NAVY,
        lw=2.25,
        zorder=4,
        label=r"$\pi a_0^3\vert{}\psi_{100}\vert{}^2 = e^{-2r/a_0}$",
    )
    ax_b.plot(
        s_b,
        shell_1s,
        color=TEAL,
        lw=2.35,
        zorder=5,
        label=r"$a_0\cdot 4\pi r^2\vert{}\psi_{100}\vert{}^2 = 4(r/a_0)^2 e^{-2r/a_0}$",
    )

    # Mark maximum of 3D density at r = 0, peak of shell density at r = a_0, and mean <r> = 1.5 a_0
    ax_b.scatter([0.0], [1.0], s=42, color=NAVY, zorder=7)
    ax_b.text(0.16, 0.98, r"3D max at $r = 0$", color=NAVY, fontsize=9.3, ha="left", va="center")

    ax_b.plot([s_peak_1s, s_peak_1s], [0.0, val_peak_1s], color=TEAL, lw=1.25, ls=":", zorder=5)
    ax_b.scatter([s_peak_1s], [val_peak_1s], s=44, color=TEAL, zorder=7)
    ax_b.text(
        s_peak_1s + 0.08,
        val_peak_1s + 0.055,
        rf"Shell peak $r = {s_peak_1s:.1f}\,a_0$ ({val_peak_1s:.2f})",
        color=TEAL,
        fontsize=9.3,
        ha="left",
        va="bottom",
    )

    val_mean_1s = 4.0 * (mean_r_1s ** 2) * math.exp(-2.0 * mean_r_1s)
    ax_b.plot([mean_r_1s, mean_r_1s], [0.0, val_mean_1s], color=RED, lw=1.35, ls="--", zorder=6)
    ax_b.scatter([mean_r_1s], [val_mean_1s], s=44, color=RED, zorder=7)
    ax_b.text(
        mean_r_1s + 0.16,
        val_mean_1s - 0.02,
        rf"Mean $\langle r\rangle = {mean_r_1s:.1f}\,a_0$",
        color=RED,
        fontsize=9.3,
        ha="left",
        va="top",
    )

    ax_b.set_xlim(-0.14, 5.2)
    ax_b.set_ylim(-0.02, 1.08)
    ax_b.set_xticks([0, 1, 2, 3, 4, 5])
    ax_b.set_xlabel(r"Radius $r / a_0$")
    ax_b.set_ylabel("Scaled probability density")
    ax_b.legend(
        loc="upper right",
        bbox_to_anchor=(0.99, 0.84),
        frameon=True,
        facecolor="white",
        edgecolor=GREY_LINE,
        fontsize=9.0,
    )

    save_fig(fig, out_dir, "quantum1_hydrogen_radial.png")


# ---------------------------------------------------------------------------
# Figure 14: To-scale hydrogen energy level diagram and emission lines
# ---------------------------------------------------------------------------
def make_fig14_hydrogen_levels(out_dir: Path) -> None:
    print("\n=== Figure 14: Hydrogen energy levels and emission wavelengths ===")
    ry_ev = 13.6
    hc_ev_nm = 1239.84

    levels_ev: dict[int, float] = {}
    for n in range(1, 6):
        en = -ry_ev / (n ** 2)
        levels_ev[n] = en
        deg = n ** 2
        print(f"  n = {n}: E_{n} = {en:.6f} eV, orbital degeneracy n^2 = {deg} states (without spin)")

    transitions = [
        (2, 1, "Lyman alpha"),
        (3, 2, "Balmer H-alpha"),
        (4, 2, "Balmer H-beta"),
    ]
    wl_nm: dict[tuple[int, int], float] = {}
    for n_hi, n_lo, t_name in transitions:
        de_ev = ry_ev * (1.0 / (n_lo ** 2) - 1.0 / (n_hi ** 2))
        lam = hc_ev_nm / de_ev
        wl_nm[(n_hi, n_lo)] = lam
        print(
            f"  Transition {n_hi} -> {n_lo} ({t_name}): Delta E = {de_ev:.6f} eV, "
            f"lambda = {lam:.6f} nm (3 sig figs: {lam:.3g} nm)"
        )

    fig, (ax_l, ax_r) = plt.subplots(
        1,
        2,
        figsize=(10.3, 6.0),
        sharey=True,
        gridspec_kw={"width_ratios": [1.58, 1.0], "wspace": 0.12},
    )

    # Left axis: l = 0, 1, 2, 3 columns (s, p, d, f) + degeneracies at right of each level
    style_plot_axes(ax_l)
    ax_l.spines["bottom"].set_visible(False)
    ax_l.tick_params(axis="x", length=0, pad=6)
    ax_l.set_title("Orbital subshells and degeneracies (without spin)", fontsize=10.5, pad=8)

    # Ionization threshold E = 0
    ax_l.plot([-0.45, 3.45], [0.0, 0.0], color=SLATE, lw=1.35, ls="--", zorder=3)
    ax_l.text(3.58, 0.22, r"Ionization ($E = 0$)", color=SLATE, fontsize=9.4, ha="left", va="center")
    ax_l.plot([3.47, 3.55], [0.0, 0.18], color=SLATE, lw=0.8, zorder=3)

    # Gentle vertical label positions for closely spaced high-n degeneracy labels
    deg_label_y = {
        1: levels_ev[1],
        2: levels_ev[2],
        3: levels_ev[3] - 0.14,
        4: levels_ev[4] - 0.14,
        5: levels_ev[5] + 0.12,
    }

    bar_half = 0.30
    for n in range(1, 6):
        en = levels_ev[n]
        l_max_col = min(n - 1, 3)
        ax_l.plot([-0.38, 3.38], [en, en], color=GREY_LINE, lw=0.85, ls=":", zorder=1)
        for l_col in range(l_max_col + 1):
            ax_l.plot(
                [l_col - bar_half, l_col + bar_half],
                [en, en],
                color=NAVY,
                lw=3.1,
                solid_capstyle="round",
                zorder=5,
            )

        deg = n ** 2
        st_word = "state" if deg == 1 else "states"
        y_txt = deg_label_y[n]
        ax_l.text(
            3.58,
            y_txt,
            rf"$n = {n}$: {deg} {st_word} (${en:.2f}\;\mathrm{{eV}}$)",
            color=TEXT,
            fontsize=9.3,
            ha="left",
            va="center",
        )
        if abs(y_txt - en) > 0.02:
            ax_l.plot([3.40, 3.55], [en, y_txt], color=SLATE, lw=0.8, zorder=3)

    # Label low-n subshells near their well-separated bars (below n = 3 to leave n = 3..5 gap clear)
    for n_lbl, names_row, dy_sub, va_sub in [
        (1, ["1s"], 0.18, "bottom"),
        (2, ["2s", "2p"], 0.18, "bottom"),
        (3, ["3s", "3p", "3d"], -0.20, "top"),
    ]:
        for l_idx, sub_lbl in enumerate(names_row):
            ax_l.text(
                l_idx,
                levels_ev[n_lbl] + dy_sub,
                sub_lbl,
                color=NAVY,
                fontsize=9.1,
                ha="center",
                va=va_sub,
            )

    ax_l.set_xlim(-0.55, 6.25)
    ax_l.set_ylim(-14.35, 0.78)
    ax_l.set_xticks([0, 1, 2, 3])
    ax_l.set_xticklabels([r"$l = 0$ (s)", r"$l = 1$ (p)", r"$l = 2$ (d)", r"$l = 3$ (f)"])
    ax_l.set_yticks([-13.6, -10.0, -6.0, -3.4, -1.51, 0.0])
    ax_l.set_yticklabels([r"$-13.6$", r"$-10.0$", r"$-6.0$", r"$-3.40$", r"$-1.51$", r"$0$"])
    ax_l.set_ylabel(r"Energy $E$ ($\mathrm{eV}$)")

    # Far-right separate strip showing only the n levels and the three emission arrows
    # Note: do NOT call ax_r.set_yticks([]) because sharey=True shares the Y locator with ax_l
    ax_r.set_xticks([])
    ax_r.tick_params(axis="y", left=False, right=False, labelleft=False, labelright=False)
    for sp in ax_r.spines.values():
        sp.set_visible(False)
    ax_r.set_title(r"Emission transitions ($n \to n'$)", fontsize=10.5, pad=8)

    # Subtle background card for the separate strip
    ax_r.axvspan(0.02, 0.98, color=GREY_BG, zorder=0)
    ax_r.plot([0.08, 0.80], [0.0, 0.0], color=SLATE, lw=1.35, ls="--", zorder=2)
    ax_r.text(0.83, 0.16, r"$E = 0$", color=SLATE, fontsize=9.1, ha="left", va="center")

    right_lbl_y = {
        1: levels_ev[1],
        2: levels_ev[2],
        3: levels_ev[3] - 0.14,
        4: levels_ev[4] - 0.13,
        5: levels_ev[5] + 0.13,
    }
    for n in range(1, 6):
        en = levels_ev[n]
        ax_r.plot([0.08, 0.80], [en, en], color=SLATE, lw=1.45, zorder=3)
        yt = right_lbl_y[n]
        ax_r.text(0.83, yt, rf"$n = {n}$", color=TEXT, fontsize=9.2, ha="left", va="center")
        if abs(yt - en) > 0.02:
            ax_r.plot([0.805, 0.825], [en, yt], color=SLATE, lw=0.75, zorder=3)

    # Three downward emission arrows (between n levels only, no l columns)
    x_ly, x_ba, x_bb = 0.20, 0.48, 0.73
    lam_21 = wl_nm[(2, 1)]
    lam_32 = wl_nm[(3, 2)]
    lam_42 = wl_nm[(4, 2)]

    arrow(ax_r, (x_ly, levels_ev[2]), (x_ly, levels_ev[1]), color=NAVY, lw=2.2, ms=13, z=6)
    label_box(
        ax_r,
        x_ly + 0.04,
        -9.85,
        f"Lyman $\\alpha$ ($2 \\to 1$)\n${lam_21:.3g}\\;\\mathrm{{nm}}$",
        color=NAVY,
        fc="white",
        ec=NAVY,
        fs=9.2,
        ha="left",
        va="center",
    )

    arrow(ax_r, (x_ba, levels_ev[3]), (x_ba, levels_ev[2]), color=RED, lw=2.1, ms=12.5, z=6)
    label_box(
        ax_r,
        0.44,
        -4.95,
        f"Balmer ($3 \\to 2$)\n${lam_32:.3g}\\;\\mathrm{{nm}}$",
        color=RED,
        fc="white",
        ec=RED_MID,
        fs=9.2,
        ha="center",
        va="center",
    )
    ax_r.plot([0.46, x_ba], [-4.25, -2.55], color=RED, lw=1.05, ls=":", zorder=5)

    arrow(ax_r, (x_bb, levels_ev[4]), (x_bb, levels_ev[2]), color=TEAL, lw=2.1, ms=12.5, z=6)
    label_box(
        ax_r,
        0.64,
        -7.35,
        f"Balmer ($4 \\to 2$)\n${lam_42:.3g}\\;\\mathrm{{nm}}$",
        color=TEAL,
        fc="white",
        ec=TEAL,
        fs=9.2,
        ha="center",
        va="center",
    )
    ax_r.plot([0.71, x_bb], [-6.65, -2.25], color=TEAL, lw=1.05, ls=":", zorder=5)

    ax_r.set_xlim(0.0, 1.04)

    save_fig(fig, out_dir, "quantum1_hydrogen_levels.png")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {Path(sys.argv[0]).name} <output_dir>", file=sys.stderr)
        return 2
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)

    make_fig9_oscillator_eigenstates(out_dir)
    make_fig10_oscillator_sloshing(out_dir)
    make_fig11_spherical_harmonics(out_dir)
    make_fig12_hydrogen_effective_potential(out_dir)
    make_fig13_hydrogen_radial(out_dir)
    make_fig14_hydrogen_levels(out_dir)

    print("\nAll 6 Quantum 1 figures (Figures 9 to 14) generated successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
