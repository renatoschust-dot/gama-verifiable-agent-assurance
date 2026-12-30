#!/bin/bash
#SBATCH --job-name=gama-assurance-repl
#SBATCH --account=project_465003886
#SBATCH --partition=dev-g
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --gpus-per-node=1
#SBATCH --time=00:20:00
#SBATCH --output=/project/project_465003886/gama/assurance/lumi_repl_%j.out
set -e
module use /appl/local/laifs/modules
module load lumi-aif-singularity-bindings
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 MIOPEN_FIND_MODE=FAST
SIF=/appl/local/laifs/containers/lumi-multitorch-latest.sif
export ADAPTER=base
export TASKS=/project/project_465003886/gama/assurance/tasks.jsonl
export TAG=base_calc_repl
srun singularity run "$SIF" python3 /project/project_465003886/gama/assurance/lumi_toolloop_calc.py
export TASKS=/project/project_465003886/gama/assurance/heldout_tasks.jsonl
export TAG=base_calc_heldout_repl
srun singularity run "$SIF" python3 /project/project_465003886/gama/assurance/lumi_toolloop_calc.py
echo GAMA_ASSURANCE_REPL_DONE
