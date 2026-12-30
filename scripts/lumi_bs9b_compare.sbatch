#!/bin/bash
#SBATCH --job-name=gama-assurance-bs9b
#SBATCH --account=project_465003886
#SBATCH --partition=dev-g
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --gpus-per-node=1
#SBATCH --time=00:20:00
#SBATCH --output=/project/project_465003886/gama/assurance/lumi_bs9b_%j.out
set -e
module use /appl/local/laifs/modules
module load lumi-aif-singularity-bindings
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 MIOPEN_FIND_MODE=FAST
SIF=/appl/local/laifs/containers/lumi-multitorch-latest.sif
export BASE_MODEL=/scratch/project_465003886/models/bs-9b-chat-v0
export OUT=lumi_toolloop_bs9b_compare.json
srun singularity run "$SIF" python3 /project/project_465003886/gama/assurance/lumi_bs9b_compare.py
echo GAMA_BS9B_COMPARE_DONE
