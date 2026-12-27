#!/usr/bin/env bash
set -euo pipefail

# Linux x86-64 verification is pending until the first successful runner job.
if [[ "$(uname -s)-$(uname -m)" != Linux-x86_64 ]]; then
  echo "Expected Linux x86-64" >&2
  exit 2
fi

mise trust mise.toml
mise trust toolchains/linux-x86_64/mise.toml
./lab install
./lab doctor
./lab quickcheck
