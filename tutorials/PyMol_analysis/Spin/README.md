# Spin density

![Spin density of the trimethylsilyl radical](SPIN_SiMe3.png)

*Spin density of the trimethylsilyl radical, mostly on silicon.*

## Theory

For an open-shell molecule, the **spin density** is the difference between the α and β electron densities,

```math
\rho_s(\mathbf{r}) = \rho_\alpha(\mathbf{r}) - \rho_\beta(\mathbf{r})
```

It shows where the unpaired electron(s) are, which is usually where a radical reacts (abstraction, addition, coupling). Positive regions (α excess) follow the singly occupied orbital. Small negative regions (β excess) come from **spin polarisation**: the unpaired α electron slightly unpairs neighbouring bonds, leaving a little β density next to it. ρ<sub>s</sub> integrates to N<sub>α</sub> − N<sub>β</sub> (1 for this doublet). The Mulliken and Löwdin atomic spin populations in the ORCA output share it out between the atoms (by basis functions, not by regions of space), so they also sum to 1 here.

Check ⟨S²⟩ in the ORCA output first: for a doublet it should be close to 0.75. A much larger value means spin contamination, and the spin density is less reliable.

Unlike carbon radicals such as ·CH<sub>3</sub>, which are planar, silyl radicals are pyramidal. The figure shows this: the spin density looks like a lone pair on Si rather than a p orbital.

## 1. Calculations on CSF3

**Optimise** the radical ([`SiMe3.inp`](SiMe3.inp), structure [`SiMe3_init.xyz`](SiMe3_init.xyz)). Multiplicity 2 makes ORCA run unrestricted (UKS):

```
! r2SCAN-3c Opt Freq

* xyzfile 0 2 SiMe3_init.xyz
```

```bash
orca_rungen -i SiMe3.inp -c 1 -p serial -s
```

**Make the spin density cube:**

```bash
m_rungen -i SiMe3.gbw --spin -p serial -c 1 -s
```

This writes `spindensity.cub`. The Mulliken and Löwdin atomic spin populations are already in `SiMe3.out` (`MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS`).

## 2. Figure in PyMOL

```
load SiMe3.xyz, mol
bns mol, grey85
run ~/bin/PyMol/spin_plugin.py
SPIN spindensity.cub, 0.005
```

`SPIN cube, level, pos, neg`: lower the level (e.g. 0.002) to see the small spin-polarisation regions, or raise it to show only the main lobe. [`SPIN_SiMe3.pml`](SPIN_SiMe3.pml) renders the figure above.
