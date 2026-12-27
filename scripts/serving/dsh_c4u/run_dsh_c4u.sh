#!/usr/bin/env bash
# DSH web UI on our own C4 Ultra 461B endpoint (scripts/serving/serve_c4_ultra_461b_mis.sbatch).
# Video plugin, image budget shim and cosmos MCP ported from shijiew's cosmos-dsh.sh bundle.
# Usage: bash run_dsh_c4u.sh            (env: C4U_SSH_TARGET, DSH_WEB_PORT, C4U_VIDEO_LIGHT=1)
set -euo pipefail

here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
target=${C4U_SSH_TARGET:-mis}
run=/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/run/c4u_serve
web=${DSH_WEB_PORT:-3081}
export DSH_HOME="${XDG_STATE_HOME:-$HOME/.local/state}/c4u-dsh"
export DSH_TELEMETRY_DISABLED=1

for tool in node npm python3 ffmpeg ffprobe ssh; do
  command -v "$tool" >/dev/null || { echo "Missing $tool" >&2; exit 1; }
done
node -e 'const [a,b]=process.versions.node.split(".").map(Number); if(a<24||(a===24&&b<9)) throw Error("Node.js 24.9+ required")'
node -e 'const s=require("net").createServer();s.on("error",()=>{console.error("DSH web port in use, set DSH_WEB_PORT");process.exit(1)});s.listen(+process.argv[1],"127.0.0.1",()=>s.close())' "$web"

mkdir -p "$DSH_HOME/runtime" "$DSH_HOME/workspace" "$DSH_HOME/mcp"
chmod 700 "$DSH_HOME"
if ! cmp -s "$here/runtime/package-lock.json" "$DSH_HOME/runtime/package-lock.json" || [[ ! -x "$DSH_HOME/runtime/node_modules/.bin/dsh" ]]; then
  cp "$here/runtime/package.json" "$here/runtime/package-lock.json" "$DSH_HOME/runtime/"
  npm ci --prefix "$DSH_HOME/runtime" --no-audit --no-fund --prefer-offline
fi
node -e 'if(require(process.argv[1]).version!=="0.2.2-rc.5")throw Error("DSH version mismatch: video plugin needs 0.2.2-rc.5")' \
  "$DSH_HOME/runtime/node_modules/@deepseek-ai/dsh/package.json"
cp "$here/mcp/package.json" "$here/mcp/package-lock.json" "$DSH_HOME/mcp/"
if [[ ! -e "$DSH_HOME/mcp/node_modules/playwright-core/package.json" ]]; then
  npm ci --prefix "$DSH_HOME/mcp" --no-audit --no-fund --prefer-offline
fi
cp "$here/mcp/tools.py" "$here/mcp/mis.py" "$here/mcp/browser.cjs" "$DSH_HOME/mcp/"

tmp=$(mktemp -d "${TMPDIR:-/tmp}/c4u-dsh.XXXXXX")
sock="$tmp/ssh"
cleanup() {
  [[ -S "$sock" ]] && ssh -S "$sock" -O exit "$target" >/dev/null 2>&1 || true
  rm -rf "$tmp"
}
trap cleanup EXIT INT TERM

ssh -M -S "$sock" -fNT -o ForwardAgent=no -o ControlPersist=no -o ServerAliveInterval=15 \
  -o ServerAliveCountMax=3 -o ConnectTimeout=20 "$target"

remote=$(ssh -S "$sock" "$target" "cat $run/base_url 2>/dev/null; echo; cat $run/api_key")
upstream=$(sed -n 1p <<<"$remote")
export C4U_API_KEY=$(sed -n 2p <<<"$remote")
[[ "$upstream" =~ ^http://([A-Za-z0-9.-]+):([0-9]+)/v1$ ]] || {
  echo "No live endpoint ($run/base_url missing). Submit serve_c4_ultra_461b_mis.sbatch first." >&2; exit 1; }
host=${BASH_REMATCH[1]} rport=${BASH_REMATCH[2]}
export C4U_JOB=$(ssh -S "$sock" "$target" "squeue -h -u \$USER -n c4u-xqx -t R -o %i | head -1")

lport=$(node -e 'const s=require("net").createServer();s.listen(0,"127.0.0.1",()=>{console.log(s.address().port);s.close()})')
ssh -S "$sock" -O forward -L "127.0.0.1:$lport:$host:$rport" "$target" >/dev/null
export C4U_URL="http://127.0.0.1:$lport/v1"
node --input-type=module <<'JS'
const r=await fetch(process.env.C4U_URL+"/models",{headers:{authorization:"Bearer "+process.env.C4U_API_KEY},signal:AbortSignal.timeout(20000)}).catch(()=>null)
if(!r?.ok){console.error("C4U endpoint not answering through the tunnel");process.exit(1)}
const m=(await r.json()).data.find(x=>x.id==="/workspace/model")
if(!m){console.error("Endpoint does not serve /workspace/model");process.exit(1)}
console.log("Connected: C4 Ultra 461B, job "+process.env.C4U_JOB+", max_model_len "+m.max_model_len)
JS

export COSMOS_SSH_TARGET="$target" COSMOS_MIS_CONTROL="$sock"
j() { node -p 'JSON.stringify(process.argv[1])' "$1"; }
cat > "$tmp/profile.yml" <<YAML
- id: llm-pi-ai
  config:
    providers:
      c4u-mis:
        api: openai-completions
        baseURL: $C4U_URL
        apiKeyEnv: C4U_API_KEY
        compat:
          supportsDeveloperRole: false
          supportsReasoningEffort: false
          thinkingFormat: chat-template
          chatTemplateKwargs: {enable_thinking: true}
        models:
          - id: /workspace/model
            name: C4 Ultra 461B i4352 256K · job $C4U_JOB
            input: [text, image]
            contextWindow: 262144
            reasoningEfforts: {medium: medium}
- id: agent-default-model
  name: "@deepseek-ai/dsh-agent-default-model"
  config:
    provider: c4u-mis
    model: /workspace/model
    reasoningEffort: medium
- id: workspace-controller
  config:
    documentsDirectory: $(j "$DSH_HOME/workspace")
- id: mcp-manager
  config:
    servers:
      cosmos:
        enabled: true
        transport: stdio
        command: $(j "$(command -v python3)")
        args: ["-I","-B",$(j "$DSH_HOME/mcp/tools.py")]
        startupTimeoutMs: 15000
        toolCallTimeoutMs: 65000
- insert:
    - id: c4u-video
      name: $(j "$here/video/plugin.mjs")
YAML

cd "$DSH_HOME/workspace"
args=(web --patch "$tmp/profile.yml" --host 127.0.0.1 --port "$web")
[[ ${DSH_OPEN_BROWSER:-1} == 0 ]] && args+=(--no-open)
echo "Keep this terminal open. Ctrl+C disconnects."
node --import "$here/images.mjs" "$DSH_HOME/runtime/node_modules/.bin/dsh" "${args[@]}"
