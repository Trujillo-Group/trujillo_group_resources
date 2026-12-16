# Natural bond orbitals (NBO): donor → acceptor interactions

![n(O) to sigma*(O-H) donation in the water dimer](NBO_water_dimer.png)

*The n<sub>O</sub> → σ\*<sub>O–H</sub> donation behind the hydrogen bond in the water dimer.*

## Theory

NBO analysis turns the computed wavefunction into the Lewis structure that best matches it: one- and two-centre orbitals for core electrons (CR), lone pairs (LP) and bonds (BD), plus the empty antibonds (BD\*) and Rydberg orbitals (RY). The Lewis structure is never perfect. Electron density "leaks" from filled Lewis NBOs (donors) into empty non-Lewis NBOs (acceptors), and second-order perturbation theory gives each leak a stabilisation energy

```math
E(2) = q_i\,\frac{F(i,j)^2}{\varepsilon_j - \varepsilon_i}
```

where *q<sub>i</sub>* is the donor occupancy, *F(i,j)* the NBO Fock matrix element between the two orbitals, and ε<sub>j</sub> − ε<sub>i</sub> their energy gap. A large E(2) means a strong delocalisation: hyperconjugation, resonance, or, between molecules, charge transfer such as the n<sub>O</sub> → σ\*<sub>O–H</sub> of a hydrogen bond or the n<sub>N</sub> → σ\*<sub>C–I</sub> of a halogen bond.

E(2) values compare interactions *within* one calculation. They are not interaction energies, and they depend on the level of theory and basis set.

## 1. Calculations on CSF3

NBO is not a Multiwfn analysis, so there is no `m_rungen` step: ORCA calls NBO 7 itself.

**Optimise** ([`water_dimer.inp`](water_dimer.inp), structure [`water_dimer_init.xyz`](water_dimer_init.xyz)):

```bash
orca_rungen -i water_dimer.inp -c 1 -p serial -s
```

**NBO single point** on the optimised structure ORCA wrote (`water_dimer.xyz`), [`water_dimer_NBO.inp`](water_dimer_NBO.inp):

```
! r2SCAN-3c NBO
%nbo
  NBOKEYLIST = "$NBO NPA BNDIDX E2PERT PLOT $END"
end

* xyzfile 0 1 water_dimer.xyz
```

```bash
orca_rungen -i water_dimer_NBO.inp -c 1 -p serial -nbo -s
```

`-nbo` loads the NBO 7 module. `E2PERT` prints the E(2) table, `NPA` the natural charges, `BNDIDX` the Wiberg bond indices, and `PLOT` writes the orbital files `FILE.31`–`FILE.46` used for the lobes below. Check that the output contains `NBO analysis completed`: a failed NBO run can still end with `ORCA TERMINATED NORMALLY`.

The E(2) table (`SECOND ORDER PERTURBATION THEORY ANALYSIS`) in `water_dimer_NBO.out` contains the H-bond:

```
                                                          E(2) E(NL)-E(L) F(L,NL)
      Donor (L) NBO              Acceptor (NL) NBO      kcal/mol   a.u.    a.u.
 ===============================================================================
 ...
 from unit  2 to unit  1
    6. LP ( 2) O  4            11. BD*( 1) O  1- H  2      7.19    0.95   0.074
```

The numbers before each orbital (6 and 11) are the NBO numbers used for the lobes.

**NBO lobes (optional).** Multiwfn reads the PLOT files directly (`FILE.31` = basis, `FILE.37` = NBOs):

```bash
module load apps/binapps/multiwfn/2026.2.2
for n in 6 11; do
  printf "FILE.37\n5\n4\n$n\n2\n2\n0\nq\n" | Multiwfn FILE.31 -silent > /dev/null
  mv MOvalue.cub water_dimer_nbo_$n.cub
done
```

Run it as a short job (e.g. `sbatch -p serial -n 1 -t 30 --wrap "..."`) rather than on the login node. For open-shell molecules, β NBO *n* is orbital *n* + N<sub>basis</sub> in Multiwfn.

## 2. Figure in PyMOL

```
load water_dimer.xyz, mol
bns mol, grey85
run ~/bin/PyMol/nbo_plugin.py
NBO_E2 water_dimer_NBO.out, mol, , 5.0, 5
```

`NBO_E2 out, mol, atoms, cutoff, top` draws the `top` strongest interactions with E(2) ≥ `cutoff` kcal/mol as arrows from the donor to the acceptor (blue = lone-pair donor, orange = bond donor), labelled with E(2). Lone pairs on the same atom are summed, which is why the label reads 7.3 (LP1 0.09 + LP2 7.19). `atoms` keeps only interactions involving those atoms, e.g. `NBO_E2 water_dimer_NBO.out, mol, 2+4` for the H···O contact. For open-shell outputs add `alpha` or `beta` as the sixth argument.

To add the lobes:

```
load water_dimer_nbo_6.cub, nbo_6
isosurface n_pos, nbo_6, 0.06
isosurface n_neg, nbo_6, -0.06
color red, n_pos
color blue, n_neg
```

Do the same for `nbo_11`, or use `MOs nbo_6` for the default ±0.03 isosurfaces. [`NBO_water_dimer.pml`](NBO_water_dimer.pml) renders the figure above.
