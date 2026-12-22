# Source this first. Large files live on scratch; the repo holds code and results only.
export ESCI_REPO="${ESCI_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
export ESCI_WORK="${ESCI_WORK:-$ESCI_REPO/work}"
export UV_CACHE_DIR="$ESCI_WORK/tools/uv-cache" UV_PYTHON_INSTALL_DIR="$ESCI_WORK/tools/python"
export UV_PROJECT_ENVIRONMENT="$ESCI_WORK/venv" UV_PYTHON_PREFERENCE=only-managed
export PATH="$ESCI_WORK/venv/bin:$ESCI_WORK/tools/uv-x86_64-unknown-linux-gnu:$ESCI_WORK/tools/bin:$PATH"
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false PYTHONUNBUFFERED=1
# Cluster modules put their own packages on PYTHONPATH, which would shadow the lockfile.
unset PYTHONPATH PIP_CONFIG_FILE
export USE_HUB_KERNELS=NO HF_HUB_DISABLE_PROGRESS_BARS=1 TRANSFORMERS_VERBOSITY=error
# A job snapshot takes priority over the editable install.
if [ -n "${ESCI_SNAPSHOT:-}" ]; then export PYTHONPATH="$ESCI_SNAPSHOT/src:$ESCI_SNAPSHOT/packages/ranking-eval/src"; fi
