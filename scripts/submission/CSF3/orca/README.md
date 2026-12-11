# ORCA submission scripts for CSF3/4

# ================================

This python script can be use as-is on CSF3 for creating and submitting ORCA jobs. Place the script in the same directory as your ORCA input file and run it from there, or place it in a directory that is in your PATH variable (e.g your `bin` in your csf3 home directory). Running the `orca_rungen` script will create a submission script named `run.sh`. This script can be submitted to the slurm workload manager on CSF3/4.
The settings regarding the CSF configuration and ORCA version/additional software can be passed as arguments to the script. You can run the script in an interactive mode by running it with the `-inter`/`--interactive` flag. The submission script will apply the settings to the ORCA input file and submit the job to the respective queue, depending on the chosen configuration.

#### Available options:

```bash
$ orca_rungen -h
  -h, --help            show this help message and exit
  -i INPUT, --input INPUT
                        Input file name
  -n NODES, --nodes NODES
                        Number of nodes. multicore=1, multinode>1, serial=0;
                        default=1
  -cpg CORES_PER_GROUP, --cores_per_group CORES_PER_GROUP
                        Number of cores per group
  -p PARTITION, --partition PARTITION
                        Partition to run calculation on; default multicore, or
                        gpuA with -o7gpu
  -c CORES, --cores CORES
                        Number of cores; default 20, or 12 with -o7gpu
  -t TIME, --time TIME  Wall time, SLURM format (e.g. 2-0, 1-12:00:00);
                        default=4-0
  -nbo, --nbo           Request NBO module; needed only if nbo analysis is
                        requested in input file
  --gxtb                Add private g-xTB 2.0.1 module loads to run.sh
  -o5, --orca5          Request Orca 5 module; default is Orca6
  -o7, --orca7          Request Orca 7.0.0-avx2 module
  -o7gpu, --orca7gpu    Request 1 GPU and the Orca 7.0.0-cuda12 module
                        (implies -o7)
  -inter, --interactive
                        Run script interactively
  -s, --submit          Submit job after creating runscript
```

## CSF3

The configuration for CSF3 outlined on the respective [documentation page](https://ri.itservices.manchester.ac.uk/csf3/overview/configuration/). If you want to run calculations in parallel, you can request up to 168 cores per node in the `multicore` queue or 40 cores per node in the `multicore_small` queue. This script only creates scripts assuming the use of the amd nodes. If you want to use other nodes consult the [CSF3 documentation](https://ri.itservices.manchester.ac.uk/csf3/overview/configuration/) for the respective settings.
The memory settings are adjusted automatically based on the chosen queue. The amd nodes have 8GB per core. If your job requires more memory, the [high memory queue](https://ri.itservices.manchester.ac.uk/csf3/batch-slurm/high-memory-jobs-slurm/) can be accessed by submitting your job to the `himem` in the orca input file.

## ORCA 7 and GPUs

`-o7` loads ORCA 7.0.0 (`apps/binapps/orca/7.0.0-avx2`, AVX2-vectorised build). `-o7gpu` loads the CUDA 12 build (`apps/binapps/orca/7.0.0-cuda12`) and requests one GPU (`#SBATCH -G 1`) on the `gpuA` partition (A100); use `-p gpuL` for an L40S. CSF3 allows at most 12 cores per GPU, so `-o7gpu` defaults to 12 cores and refuses more. Not all ORCA methods and solvers run on the GPU; check the [ORCA 7.0.0 release notes](https://orcaforum.kofo.mpg.de/forum/index.php?board=112) if something fails.

## Example usage

```bash
$ orca_rungen -i test.inp -c 20 -o5 -nbo
```

This script will create a submission script for an ORCA job with the input file `test.inp`, requesting 20 cores, the ORCA5 version, and the NBO package.

```bash
$ orca_rungen -i test.inp -c 20 -cpg 4 -s
```

This script will create a submission script for an ORCA6 job with the input file `test.inp`, requesting 20 cores, four cores per group, and will automatically submit the job to the queue after the changes have been made to the input file.
You can also run the scripts in interactive mode by running them with the `-inter`/`--interactive` flag. This will prompt you for the necessary information.

```bash
$ orca_rungen -i test.inp -o7gpu -cpg 4 -s
```

This script will create and submit an ORCA 7 GPU job with the input file `test.inp`, using one A100 GPU, 12 cores and four cores per group.
