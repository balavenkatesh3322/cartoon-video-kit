# source this before working:  source env.sh   (everything stays inside this folder)
R="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PATH="$R/apps/blender-5.3.0-linux-x64:$R/.venv/bin:$PATH"
export PLAYWRIGHT_BROWSERS_PATH="$R/apps/ms-playwright"
export HF_HOME="$R/apps/hf"
export HF_HUB_OFFLINE=1          # never download models: everything runs from apps/hf
export TRANSFORMERS_OFFLINE=1
export PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1
