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

# Use first arg as playbook, default to site.yml
PLAYBOOK="${1:-site.yml}"
shift || true

echo "Running playbook: $PLAYBOOK"
ansible-playbook -i inventory/hosts.yml "$PLAYBOOK" --ask-vault-pass "$@"

