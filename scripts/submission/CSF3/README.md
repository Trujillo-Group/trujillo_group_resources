# General Info

The scripts are written in python or bash and can be run on CSF3 directly or from your local machine. The scripts need to be stored in `~/bin` and made executable by running `chmod u+x foo`. The script can be invoked from any directory by calling its name and specifying the name of the input file and the number of cores required for the calculation. A help message is displayed when the script is called without any arguments. The queue manager on **CSF3** is SLURM.

## Scripts

**orca/orca_rungen** - ORCA 6.1.1 (`-o5` for ORCA 5.0.4, `-o7` for ORCA 7.0.0, `-o7gpu` for ORCA 7.0.0 on a GPU), NBO7 (`-nbo`), g-xTB (`--gxtb`)

**multiwfn/m_rungen** - Multiwfn (Use for MEP, NCI, QTAIM, IGMH, Spin Density, IBO, MOs)

**gaussian/gaussian_rungen** - Gaussian16 (default) or Gaussian09 (`-g 09`), NBO7 (g16 only)

**ensemble_analyser/enan_rungen** - ensemble_analyzer (conformer ensemble refinement with ORCA)

**crest/sub_crest** - CREST GFN2 conformer search (`-ch` charge, `-u` unpaired electrons, `-solv` ALPB solvent or `none`, `-e` energy window, `-E` conda env with crest, default `crest_env`)

**xtb/sub_xtb** - xTB 6.6.0 GFN2 geometry optimisation (`-ch` charge, `-u` unpaired electrons, `-solv` ALPB solvent or `none`)

All scripts take `-c` cores, `-t` wall time in SLURM format (e.g. `2-0`) and `-s` to submit; without `-s` they only write `run.sh`.


## g-xTB as a private module

g-xTB is not installed centrally on CSF3. `orca_rungen --gxtb` and `enan_rungen -G` load it as a private module named `g-xTB/2.0.1`, so each user needs to set it up once in their own `$HOME`. The release is a statically linked binary, so there is nothing to compile.

**1. Download and unpack the Linux release**

```bash
INST_DIR=$HOME/software/g-xTB/2.0.1
mkdir -p $INST_DIR && cd $INST_DIR
wget https://github.com/grimme-lab/g-xtb/releases/download/v2.0.1/xtb-6.7.1-gxtb-140526-linux-x86_64.tar.xz
wget https://github.com/grimme-lab/g-xtb/releases/download/v2.0.1/xtb-6.7.1-gxtb-140526-linux-x86_64.tar.xz.sha256
sha256sum -c xtb-6.7.1-gxtb-140526-linux-x86_64.tar.xz.sha256
tar xvf xtb-6.7.1-gxtb-140526-linux-x86_64.tar.xz
rm xtb-6.7.1-gxtb-140526-linux-x86_64.tar.xz*
ls    # xtb-6.7.1
```

**2. Write the modulefile**

The file name is the version, so this creates the module `g-xTB/2.0.1`. `APPDIR` must point at the `xtb-6.7.1` folder from step 1.

```bash
mkdir -p ~/privatemodules/g-xTB
cat << 'EOF' > ~/privatemodules/g-xTB/2.0.1
#%Module1.0
##
## g-xTB Modulefile
##

# Statically linked, so no compiler or MPI modules are needed.

set APPVER  2.0.1
set APPNAME g-xTB

module-whatis "Semiempirical Extended Tight-Binding Program Package $APPNAME $APPVER"

set USER_HOME $env(HOME)
set APPDIR    $USER_HOME/software/$APPNAME/$APPVER/xtb-6.7.1

prepend-path XTBPATH         $APPDIR/share/xtb
prepend-path PATH            $APPDIR/bin
prepend-path MANPATH         $APPDIR/share/man
prepend-path PKG_CONFIG_PATH $APPDIR/lib/pkgconfig

# Only allow one xtb / g-xTB module at a time
conflict xtb
conflict g-xTB
EOF
```

**3. Load and check it**

```bash
module load use.own
module load g-xTB/2.0.1
which xtb          # ~/software/g-xTB/2.0.1/xtb-6.7.1/bin/xtb
xtb --version      # xtb version 6.7.1
```

For a new g-xTB release, repeat steps 1 and 2 with the new version number in the folder and modulefile names.


## Example

`orca_rungen -i test.inp -c 20 -s`

This will create a `run.sh` file in the current directory and will submit the calculation specified in `test.inp` to the `multicore` queue and allocates 20 cores.
