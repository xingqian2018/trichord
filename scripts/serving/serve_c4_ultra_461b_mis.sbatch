#!/bin/bash
# Cosmos4 Ultra 461B (pre_exp031_101_lc iter 4352, "LC-1214") as an OpenAI-compatible endpoint on MIS-CDG: one GB300 node,
# vLLM 0.34 TP4, no dispatcher. Standalone: does not use pool_lib.sh.
#   image   Xuan Li's reasoner-vllm-oci-v0.34.0.sqsh (stock vLLM 0.34, arm64)
#   plugin  cosmos4_vllm from xuali/cosmos4_ultra_init_20261208 (registers both Cosmos4ForCausalLM and the VLM
#           Cosmos4ForConditionalGeneration this checkpoint names), copied into the job dir at start
#   flags   Rohit Nagpal's measured 1-node recipe (#cosmos-reasoner-data-recipe, 2026-12-15: BF16 weights, FP8 KV, prefix
#           caching, no expert parallel) with the context raised to 262144, Xuan Li's multimodal flags, and hermes tool
#           calls (the chat template emits <tool_call>{"name": ..., "arguments": ...}</tool_call>)
# Outputs in $RUN: base_url (http://<node>:<port>/v1, written once /v1/models answers, removed when the job ends) and
# api_key (bearer key, created on the first run, mode 600). Model name: /workspace/model.
# Thinking is on by default (C4U_THINKING=0 at submit time for instruct default); a request's own
# chat_template_kwargs.enable_thinking still overrides it.
# Submit on MIS:  mkdir -p <RUN> && sbatch serve_c4_ultra_461b_mis.sbatch   (or from n0: bash c4u_up.sh)
#SBATCH -A cosmos_base_training
#SBATCH -p batch_long
#SBATCH --wckey=p0
#SBATCH -N 1
#SBATCH --gpus-per-node=4
#SBATCH --exclusive
#SBATCH --mem=0
#SBATCH -t 2-00:00:00
#SBATCH -J c4u-xqx
#SBATCH -o /scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/run/c4u_serve/slurm-%j.log
set -euo pipefail
umask 077

RUN=/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/run/c4u_serve
STATE=$RUN/job-$SLURM_JOB_ID
IMAGE=/lustre/fsw/portfolios/cosmos/projects/cosmos_base_training/containers/reasoner-vllm-oci-v0.34.0.sqsh
PLUGIN=/lustre/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xuali/cosmos4_ultra_init_20261208/align_test/plugin/site
export C4U_MODEL=/lustre/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xuali/imaginaire4-output/cosmos_reason2/pre_exp031/pre_exp031_101_lc_cosmos4_ultra_long_context_256k_from031_101_sc_lr5e4/checkpoints/iter_000004352/safetensor_audio
test -s "$IMAGE"; test -s "$C4U_MODEL/config.json"; test -s "$PLUGIN/cosmos4_vllm/vlm.py"

mkdir -p "$STATE"
cp -r "$PLUGIN" "$STATE/plugin"
[[ -s "$RUN/api_key" ]] || python3 -c 'import secrets; print(secrets.token_urlsafe(32))' > "$RUN/api_key"
export VLLM_API_KEY=$(cat "$RUN/api_key")
[[ -n "$VLLM_API_KEY" ]]

export PYTHONPATH=$STATE/plugin VLLM_PLUGINS=cosmos4 HF_HUB_OFFLINE=1 OMP_NUM_THREADS=8
export XDG_CACHE_HOME=/tmp/c4u_cache_$SLURM_JOB_ID
export HF_HOME=$XDG_CACHE_HOME/hf VLLM_CACHE_ROOT=$XDG_CACHE_HOME/vllm FLASHINFER_WORKSPACE_BASE=$XDG_CACHE_HOME
export VLLM_RPC_BASE_PATH=$XDG_CACHE_HOME/ipc VLLM_ENGINE_READY_TIMEOUT_S=7200
export VLLM_MAX_MEDIA_REQUEST_DECODE_BYTES=17179869184 VLLM_MAX_AUDIO_CLIP_FILESIZE_MB=128
export VLLM_MAX_AUDIO_DECODE_DURATION_S=3600 VLLM_MAX_AUDIO_DECODE_BYTES=2147483648
export C4U_PORT=$((20000 + SLURM_JOB_ID % 20000))
URL=http://$(hostname -s):$C4U_PORT/v1
C4U_CHAT_KWARGS='{"enable_thinking": false}'
[[ "${C4U_THINKING:-1}" == 0 ]] || C4U_CHAT_KWARGS='{"enable_thinking": true}'
export C4U_CHAT_KWARGS

cleanup() {
    [[ "$(cat "$RUN/base_url" 2>/dev/null)" == "$URL" ]] && rm -f "$RUN/base_url"
    kill -TERM "${SERVER:-}" 2>/dev/null || true
}
trap cleanup EXIT

srun --nodes=1 --ntasks=1 --container-image="$IMAGE" --container-mounts=/lustre:/lustre,/scratch:/scratch \
     --no-container-mount-home --container-workdir=/tmp --export=ALL \
     bash -c 'mkdir -p "$VLLM_RPC_BASE_PATH"; exec vllm serve "$C4U_MODEL" --served-model-name /workspace/model \
         --host 0.0.0.0 --port "$C4U_PORT" --api-key "$VLLM_API_KEY" --trust-remote-code \
         --tensor-parallel-size 4 --dtype bfloat16 --kv-cache-dtype fp8 --enable-prefix-caching \
         --max-model-len 262144 --max-num-batched-tokens 16384 --gpu-memory-utilization 0.93 \
         --mm-encoder-tp-mode data --mm-processor-cache-gb 0 \
         --media-io-kwargs "{\"video\":{\"video_backend\":\"opencv\",\"num_frames\":-1,\"fps\":-1}}" \
         --default-chat-template-kwargs "$C4U_CHAT_KWARGS" \
         --reasoning-parser qwen3 --enable-auto-tool-choice --tool-call-parser hermes' \
     > "$STATE/server.log" 2>&1 &
SERVER=$!

for ((t = 0; t < 240; t++)); do
    kill -0 "$SERVER" 2>/dev/null || { echo "vLLM exited before ready, see $STATE/server.log"; exit 1; }
    if curl -fsS --max-time 5 -H "Authorization: Bearer $VLLM_API_KEY" "$URL/models" 2>/dev/null | grep -q /workspace/model; then
        echo "$URL" > "$RUN/base_url.tmp" && mv "$RUN/base_url.tmp" "$RUN/base_url"
        echo "READY $URL  (key: $RUN/api_key, model: /workspace/model)"
        break
    fi
    sleep 30
done
[[ -s "$RUN/base_url" ]] || { echo "not ready after 2 h, see $STATE/server.log"; exit 1; }
wait "$SERVER"
