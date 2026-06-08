#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

KEY_PATH="${ANSIBLE_SSH_KEY:-$HOME/.ssh/id_ed25519_epitech_tnsa810}"

USE_SSH_AGENT=true
args_count=$#
for (( i=0; i<args_count; i++ )); do
  arg="$1"
  shift
  if [ "$arg" = "--no-ssh-agent" ]; then
    USE_SSH_AGENT=false
  else
    set -- "$@" "$arg"
  fi
done

if [ "$USE_SSH_AGENT" = true ]; then
  # Always start an isolated temporary SSH agent
  eval "$(ssh-agent -s)" > /dev/null

  cleanup() {
    ssh-agent -k > /dev/null 2>&1
  }
  trap cleanup EXIT

  ssh-add "$KEY_PATH"
fi

echo "Running playbook"
ansible-playbook site.yml --ask-vault-pass "$@"

