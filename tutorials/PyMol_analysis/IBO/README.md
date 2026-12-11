# Intrinsic bond orbitals (IBOs): curly arrows from orbitals

![IBOs along the IRC of the SN2 reaction Cl- + CH3Br -> ClCH3 + Br-](IBO_SN2_IRC.png)

*The two IBOs that change along the IRC of the S<sub>N</sub>2 reaction Cl<sup>−</sup> + CH<sub>3</sub>Br.*

## Theory

Canonical MOs are delocalised over the whole molecule (see [MOs](../MOs/README.md)), so they don't look like the bonds and lone pairs chemists draw. **Intrinsic bond orbitals** (Knizia, *J. Chem. Theory Comput.* 2013, **9**, 4834) are a unitary rotation of the occupied MOs. They describe exactly the same wavefunction and energy, but each IBO is as localised as possible on few atoms, using intrinsic atomic orbitals (IAOs) as the atomic reference. The result is one orbital per bond and per lone pair: the Lewis structure, computed rather than assumed.

Following IBOs **along a reaction path** turns curly arrows into something you can compute (Knizia & Klein, *Angew. Chem. Int. Ed.* 2015, **54**, 5518). Most IBOs barely change between frames. The few that change a lot are the electrons that move, and how they change shows where they go. For this S<sub>N</sub>2 reaction there are two:

1. the Cl<sup>−</sup> lone pair pointing at carbon slides onto carbon and becomes the C–Cl σ bond (first arrow);
2. the C–Br σ bond slides onto bromine and becomes a Br<sup>−</sup> lone pair (second arrow).

![Curly-arrow mechanism of the SN2 reaction](SN2_mechanism.png)

*The same two arrows drawn by hand, coloured like the IBOs they correspond to.*

At the TS (middle) both are shared three-centre-like orbitals, with the CH<sub>3</sub> group planar between Cl and Br.

## 1. Calculations on CSF3

**(a) Identify TS and run IRC**:

```
! r2SCAN-3c OptTS Freq IRC CPCM(water)
%geom
  Calc_Hess true
end
%irc
  MaxIter 100
end

* xyzfile -1 1 SN2_TS_init.xyz
```

```bash
orca_rungen -i SN2_TS.inp -c 1 -p serial -s
```

**(b) IBO single points on a few IRC frames.** Pick frames from the path: both ends, the TS and some in between, more where the bonds change fastest. Put each in its own folder on CSF3 (`IRC/f00`, `IRC/f01`, ...), in reaction order. Each frame is a single point with `%loc` ([`frames/SN2_f00.inp`](frames/SN2_f00.inp)):

```
! r2SCAN-3c CPCM(water)
%loc
  LocMet IAOIBO
end

* xyzfile -1 1 SN2_f00.xyz
```

```bash
orca_rungen -i SN2_f00.inp -c 1 -p serial -s     # repeat for f01 ... f06
```

**(c) Find the IBOs that move.** Each output lists the IBOs under `LOCALIZED MOLECULAR ORBITAL COMPOSITIONS` (ORCA atom numbers start at 0: 0 = Cl, 1 = C, 2 = Br):

```
f00 (reactant)   MO 16:   0Cl -   0.984742                       <- Cl lone pair, slightly towards C
                 MO 27:   2Br -   0.643980  and   1C  -   0.354953  <- C-Br bond
f03 (TS)         MO 26:   1C  -   0.131812  and   0Cl -   0.862973
                 MO 27:   2Br -   0.840689  and   1C  -   0.158560
f06 (product)    MO 27:   1C  -   0.337334  and   0Cl -   0.661798  <- new C-Cl bond
                 MO 24:   2Br -   0.992423                       <- Br lone pair
```

**The same orbital can have a different number in each frame**, so look up its number frame by frame. Here the Cl orbital is MO 16, 16, 18, 26, 27, 27, 27, and the Br orbital is MO 27, 27, 27, 27, 24, 24, 24 (f00 → f06). Check doubtful ones by looking at the cubes.

**(d) Make the cubes** from each frame's `.loc` file:

```bash
cd f00 && m_rungen -i SN2_f00.loc --ibo 16,27 -p serial -c 1 -s
cd ../f03 && m_rungen -i SN2_f03.loc --ibo 26,27 -p serial -c 1 -s   # etc.
```

This writes `SN2_f00_ibo_16.cub`, `SN2_f00_ibo_27.cub`, ... For open-shell systems, `b27` is β IBO 27.

## 2. Figure in PyMOL

Copy each frame's cubes and xyz into one folder, keeping the names `m_rungen` gave them:

```
frames/SN2_f00.xyz   frames/SN2_f00_ibo_16.cub   frames/SN2_f00_ibo_27.cub
frames/SN2_f01.xyz   frames/SN2_f01_ibo_16.cub   frames/SN2_f01_ibo_27.cub
...
```

Then give `IBO` the Cl orbital's number in each frame (f00 → f06), joined by `+`:

```
run ~/bin/PyMol/ibo_plugin.py
IBO 16+16+18+26+27+27+27, frames, 0.05
bns ibo_mol, grey85
```

Each job in `frames` is one frame, in name order, and the n-th number picks that frame's cube. The frames load as states of one object, with each `SN2_f0N.xyz` as `ibo_mol`. Step through them with the movie controls (or `frame 4`) and watch the orbital move. The orbital phase is arbitrary, so `IBO` always draws the larger lobe in the first colour. For a single structure, `IBO 27` finds `<job>_ibo_27.cub` in the current folder.

`IBO` replaces its objects on every call. To show two orbitals together, rename the first set before the second call. [`IBO_SN2.pml`](IBO_SN2.pml) does this and renders the frames above:

```
IBO 16+16+18+26+27+27+27, frames, 0.05, red, blue
set_name ibo_pos, CCl_pos
set_name ibo_neg, CCl_neg
set_name ibo_map, CCl_map
IBO 27+27+27+27+24+24+24, frames, 0.05, orange, marine
```

PyMOL takes the bonds from the first frame only. That is why the `.pml` removes the C–Cl/C–Br bonds and draws them as per-frame dashed distances instead.
