#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

KEY_PATH="${ANSIBLE_SSH_KEY:-$HOME/.ssh/id_ed25519_epitech_tnsa810}"

# Always start an isolated temporary SSH agent
eval "$(ssh-agent -s)" > /dev/null

cleanup() {
  ssh-agent -k > /dev/null 2>&1
}
trap cleanup EXIT

ssh-add "$KEY_PATH"

# Collections (pfsensible.core, pfrest.pfsense, ansible.posix, …) — voir requirements.yml
# Galaxy ne lit ce fichier qu’ici ; le playbook ne l’installe pas tout seul.
ansible-galaxy collection install -r requirements.yml

# Galaxy n’installe pas les paquets Python : pfrest.* fait des requêtes HTTP avec « requests »
# (même interprète qu’ansible-playbook quand les tâches sont en delegate_to: localhost).
if [[ -n "${ANSIBLE_CONTROLLER_PYTHON:-}" ]]; then
  CTRL_PY="$ANSIBLE_CONTROLLER_PYTHON"
else
  _ANSIPLAY="$(command -v ansible-playbook 2>/dev/null || true)"
  CTRL_PY="python3"
  if [[ -n "$_ANSIPLAY" && -r "$_ANSIPLAY" ]]; then
    IFS= read -r _shebang < "$_ANSIPLAY" || true
    if [[ "$_shebang" == '#!'* ]]; then
      _rest="${_shebang#\#!}"
      _rest="${_rest#/usr/bin/env }"
      read -r CTRL_PY _ <<< "${_rest}" || true
      [[ -z "$CTRL_PY" ]] && CTRL_PY="python3"
      if [[ "$CTRL_PY" != *[Pp]ython* ]]; then
        CTRL_PY="python3"
      fi
    fi
  fi
fi
if ! "$CTRL_PY" -c "import requests" 2>/dev/null; then
  echo "Contrôleur Ansible : pip install -r requirements-controller.txt (${CTRL_PY})…"
  if ! "$CTRL_PY" -m pip install --user -r "${SCRIPT_DIR}/requirements-controller.txt" 2>/dev/null; then
    "$CTRL_PY" -m pip install -r "${SCRIPT_DIR}/requirements-controller.txt"
  fi
fi
if ! "$CTRL_PY" -c "import requests" 2>/dev/null; then
  echo "Manque le module Python « requests » pour pfrest. Ex. : export ANSIBLE_CONTROLLER_PYTHON=/chemin/venv/bin/python puis pip install requests" >&2
  exit 1
fi

# Use first arg as playbook, default to site.yml
PLAYBOOK="${1:-site.yml}"
shift || true

echo "Running playbook: $PLAYBOOK"
ansible-playbook -i inventory/hosts.yml "$PLAYBOOK" --ask-vault-pass "$@"

