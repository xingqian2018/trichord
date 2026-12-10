#!/bin/bash
set -e
lustrepath=/lustre/fsw/portfolios/cosmos
playground=$HOME/Project/trichord/scripts/model_playground
HOST_JOB=${HOST_JOB:?set HOST_JOB to a running job to srun --overlap into}
NODES=${NODES:-1}
NTASKS=${NTASKS:-4}
CONCURRENCY=${CONCURRENCY:-32}
MAX_PER_PROC=${MAX_PER_PROC:-25000}
GATEWAY=${GATEWAY:-nvidia}
NAME=${NAME:-t2i_nb2p1_opus55_dense_v0}
OUTPUT=${OUTPUT:-s3://nv-00-10206-vfm/debug/xingqianx/t2i_data/$NAME}
LOG=$HOME/log/slurm/$NAME.$HOST_JOB.$(date +%Y%m%d_%H%M%S)
test -f $playground/script/run_t2i_generation_nb2p1_v0.py || { echo "code not synced: git pull in ~/Project/trichord first"; exit 1; }
mkdir -p $HOME/log/slurm
export PYTHONNOUSERSITE=1
echo "host job $HOST_JOB, ${NODES}x$NTASKS procs x $CONCURRENCY topics x $MAX_PER_PROC images, @$GATEWAY -> $OUTPUT"
setsid nohup srun -A cosmos_base_training --overlap --jobid=$HOST_JOB -N $NODES --ntasks-per-node=$NTASKS --cpus-per-task=4 --kill-on-bad-exit=0 \
    --container-image=$lustrepath/users/xingqianx/Container/run_poster_generation.sqsh \
    --container-mounts=$lustrepath:$lustrepath:rw,$HOME:$HOME:rw \
    --container-workdir=$playground \
    --container-env=HOME,SLURM_PROCID,SLURM_NTASKS,SLURM_JOB_ID,PYTHONNOUSERSITE \
    python3 script/run_t2i_generation_nb2p1_v0.py \
        --output $OUTPUT \
        --prompt_model opus-5.5@$GATEWAY \
        --image_model nano-banana-2.1@$GATEWAY \
        --num_concurrency $CONCURRENCY \
        --max_samples_per_process $MAX_PER_PROC \
    > $LOG.o 2> $LOG.e < /dev/null &
echo "srun pid $! log $LOG.e"
