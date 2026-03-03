#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

KEY_PATH="${ANSIBLE_SSH_KEY:-$HOME/.ssh/id_ed25519_epitech_tnsa810}"

# Always start an isolated temporary SSH agent (never touches your existing one)
eval "$(ssh-agent -s)" > /dev/null

cleanup() {
  ssh-agent -k > /dev/null 2>&1
}
trap cleanup EXIT

ssh-add "$KEY_PATH"

echo "Running playbook..."
ansible-playbook site.yml \
    --extra-vars "@secrets.yml" \
    --ask-vault-pass
