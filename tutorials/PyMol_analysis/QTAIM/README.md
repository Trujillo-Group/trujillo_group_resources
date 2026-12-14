# QTAIM: critical points of the electron density

![QTAIM critical points of salicylaldehyde](QTAIM_salicylaldehyde.png)

*Bond (orange) and ring (yellow) critical points of salicylaldehyde. The dashed line is the intramolecular hydrogen bond.*

## Theory

The Quantum Theory of Atoms in Molecules (QTAIM, Bader) describes bonding through the topology of the electron density ρ(**r**). **Critical points** (CPs), where ∇ρ = 0, are classified by the signs of the three curvatures (eigenvalues of the Hessian of ρ) as (rank, signature):

| CP | Curvatures | What it is | Plugin colour |
| --- | --- | --- | --- |
| (3,−3) NCP | 3 negative | maximum: a nucleus | purple |
| (3,−1) BCP | 2 negative, 1 positive | saddle on the path between two bonded atoms | orange |
| (3,+1) RCP | 1 negative, 2 positive | saddle inside a ring | yellow |
| (3,+3) CCP | 3 positive | minimum inside a cage | green |

For an isolated molecule, the numbers must satisfy the **Poincaré–Hopf relation** *N*<sub>NCP</sub> − *N*<sub>BCP</sub> + *N*<sub>RCP</sub> − *N*<sub>CCP</sub> = 1. If they do not, some CPs were missed. Here, 15 − 16 + 2 − 0 = 1.

The properties at a BCP characterise the interaction:

| At the BCP | Shared (covalent) | Closed shell (H-bond, halogen bond, vdW) |
| --- | --- | --- |
| ρ | large, ≳ 0.2 a.u. | small, ≈ 0.002–0.05 a.u. |
| ∇²ρ | negative (density concentrated) | positive (density depleted) |
| H = G + V | negative | positive for weak contacts; negative for strong H-bonds (partly covalent) |

The salicylaldehyde H-bond BCP (H11···O8) has ρ = 0.046, ∇²ρ = +0.127 and H = −0.005 a.u.: a closed-shell interaction, strong enough to have some covalent character. Be careful over-interpreting single BCPs. Bond paths can appear (or vanish) between atoms without a clear attraction, so use QTAIM together with [NCI](../NCI/README.md) or [NBO](../NBO/README.md).

## 1. Calculations on CSF3

**Optimise** ([`salicylaldehyde.inp`](salicylaldehyde.inp), structure [`salicylaldehyde_init.xyz`](salicylaldehyde_init.xyz)). Start from the H-bonded rotamer (OH pointing at the C=O). SMILES-to-3D tools often give the other one.

```bash
orca_rungen -i salicylaldehyde.inp -c 1 -p serial -s
```

**Find the CPs:**

```bash
m_rungen -i salicylaldehyde.gbw --qtaim -p serial -c 1 -s
```

Multiwfn searches for CPs from the nuclei, from atom-pair midpoints, and from three- and four-atom centres. It then traces the bond paths and writes all CP properties to `CPprop.txt`. `QTAIM` in PyMOL prints the number of each CP type (`[QTAIM] ncp=15  bcp=16  rcp=2  ccp=0`), so you can check Poincaré–Hopf there. `CPprop.txt` lists every CP with its type, connected atoms (for BCPs), ρ, ∇²ρ, G, V, H, ellipticity, and more.

## 2. Figure in PyMOL

```
load salicylaldehyde.xyz, mol
bns mol, grey85
run ~/bin/PyMol/qtaim_plugin.py
QTAIM CPprop.txt, mol, bcp+rcp, rho
```

`QTAIM cpfile, mol, types, label, size, split`:
- `types` picks the CP types to show: `ncp`, `bcp`, `rcp`, `ccp`, joined by `+`. `ncbcp` shows only the BCPs between atoms that are not covalently bonded (H-bonds and other contacts).
- `split=1` puts each BCP in its own subgroup (e.g. `qtaim_B31_H11_O8`: the H-bond BCP), so you can hide single BCPs. It is on by default for `types=ncbcp`.
- `label` picks the BCP value to print: `rho`, `lap`, `H`, `V`, `G`, `ellip` or `none`.
- BCPs between atoms that are not covalently bonded get a dashed atom–BCP–atom line. This is a straight line, not the true curved bond path.
- The labelled value is also stored as the CP's b-factor, so `spectrum b, okabe-blue_white_okabe-orange, qtaim_bcp` colours the BCPs by it. `spectrum` splits the palette at `_`, which is why the colours in `colours.py` use `-` in their names.

[`QTAIM_salicylaldehyde.pml`](QTAIM_salicylaldehyde.pml) renders the figure above.

