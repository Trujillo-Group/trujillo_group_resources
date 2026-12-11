# IGMH: which atoms interact between fragments

![IGMH of the pyridine···ICF3 halogen bond](IGMH_pyridine_ICF3.png)

*IGMH surface between pyridine and ICF<sub>3</sub>. The blue disc between N and I is the halogen bond.*

## Theory

The independent gradient model based on Hirshfeld partition (IGMH; Lu & Chen, *J. Comput. Chem.* 2022, **43**, 539) finds where two fragments interact. It splits the molecular density into fragment densities (Hirshfeld partition) and compares two gradients at every point:

- |∇ρ|, the gradient of the real density, where fragment gradients pointing in opposite directions cancel;
- |∇ρ|<sup>IGM</sup>, the same sum with every fragment gradient taken as positive, so nothing cancels.

Their difference, **δg<sup>inter</sup>**, is non-zero only where the fragments' densities overlap and cancel, i.e. where they interact. An isosurface of δg<sup>inter</sup> therefore shows *only* the inter-fragment interactions, unlike [NCI](../NCI/README.md), which shows every weak region including those inside each molecule. As in NCI, the surface is coloured by sign(λ<sub>2</sub>)ρ: blue for attractive (H-bonds, halogen bonds), green for weak vdW, red for steric repulsion.

Integrating δg<sup>inter</sup> by atom gives **atom δg indices** and **atom-pair δg indices**, which say how much each atom (or pair) contributes. Here the N4–I12 pair carries 0.139 a.u. (49 % of the total), and the next pairs, the ortho carbons with I12 (C3–I12 0.042, C5–I12 0.041), are much weaker. On the ICF<sub>3</sub> side, 98.5 % of the interaction is on iodine: a textbook halogen bond along the C–I axis, where the [ESP](../ESP/README.md) σ-hole is.

## 1. Calculations on CSF3

**Optimise** ([`pyridine_ICF3.inp`](pyridine_ICF3.inp), structure [`pyridine_ICF3_init.xyz`](pyridine_ICF3_init.xyz)):

```
! r2SCAN-3c TightOpt Freq

* xyzfile 0 1 pyridine_ICF3_init.xyz
```

```bash
orca_rungen -i pyridine_ICF3.inp -c 1 -p serial -s
```

Weak complexes have a flat surface. A first `Opt` run here gave one small imaginary frequency (−22 cm<sup>−1</sup>, pyridine tilting). Displacing the structure along that mode and re-optimising with `TightOpt` removed it. Always check the frequencies before analysing.

**Run IGMH** with the two fragments as atom lists separated by `/` (atoms 1–11 pyridine, 12–16 ICF<sub>3</sub>, numbered as in the xyz):

```bash
m_rungen -i pyridine_ICF3.gbw --igmh 1-11/12-16 -p serial -c 1 -s
```

This writes:
- `sl2r.cub`: sign(λ<sub>2</sub>)ρ, used for the colours.
- `dg_inter.cub`: δg<sup>inter</sup>, used for the isosurface.
- `atmdg.txt`: atom and atom-pair δg indices.

More than two fragments also work (`--igmh 1-5,9/6-8/10-20`).

## 2. Figure in PyMOL

```
load pyridine_ICF3.xyz, mol
bns mol, grey85
run ~/bin/PyMol/igmh_plugin.py
IGMH sl2r.cub, dg_inter.cub, 0.005, -0.05, 0.05, vik
```

`IGMH sl2r, dg_inter, isovalue, vmin, vmax, cmap` draws the δg<sup>inter</sup> = `isovalue` surface, coloured by sign(λ<sub>2</sub>)ρ from `vmin` to `vmax` (the colour bar). The atom-pair δg indices above (N4–I12 0.139 a.u.) are a different quantity, read from `atmdg.txt`; they are not on the colour bar. [`IGMH_pyridine_ICF3.pml`](IGMH_pyridine_ICF3.pml) renders the figure above.
