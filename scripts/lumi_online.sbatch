#!/bin/bash
#SBATCH --job-name=gama-assurance-online
#SBATCH --account=project_465003886
#SBATCH --partition=dev-g
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --gpus-per-node=1
#SBATCH --time=00:20:00
#SBATCH --output=/project/project_465003886/gama/assurance/lumi_online_%j.out
set -e
module use /appl/local/laifs/modules
module load lumi-aif-singularity-bindings
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 MIOPEN_FIND_MODE=FAST
SIF=/appl/local/laifs/containers/lumi-multitorch-latest.sif
export BASE_DIR=/project/project_465003886/gama/assurance
export OUTDIR=/project/project_465003886/gama/assurance/online_${SLURM_JOB_ID}
export MANDATE=/project/project_465003886/gama/assurance/lumi_online_mandate.json
export RELEASE_PUB=/project/project_465003886/gama/assurance/release_ed25519.pub.pem
srun singularity run "$SIF" python3 /project/project_465003886/gama/assurance/lumi_online_assurance.py
echo GAMA_ASSURANCE_ONLINE_DONE
