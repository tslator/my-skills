#!/usr/bin/env bash
# Serve a generated skills catalog over HTTP (see `install_skills.py catalog`).
#
# Usage:
#   scripts/serve.sh [-p PORT] [-d DIR]
#   scripts/serve.sh 4000 dist/py-catalog      # positional port/dir also work
#
# Defaults: port 4000, directory <repo>/dist/catalog.
# Consumers point their skills config at http://localhost:PORT/ (from inside a
# podman/docker container use host.containers.internal / host.docker.internal).
set -euo pipefail

repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
port=4000
dir="${repo_dir}/dist/catalog"

usage() {
    sed -n '2,10p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
    exit "${1:-0}"
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        -p|--port) port="$2"; shift 2 ;;
        -d|--dir|--directory) dir="$2"; shift 2 ;;
        -h|--help) usage ;;
        -*) echo "unknown option: $1" >&2; usage 1 ;;
        *)
            if [[ "$1" =~ ^[0-9]+$ ]]; then port="$1"; else dir="$1"; fi
            shift ;;
    esac
done

if [[ ! -d "$dir" ]]; then
    echo "error: catalog directory not found: $dir" >&2
    echo "hint: generate it first: python3 ${repo_dir}/scripts/install_skills.py catalog" >&2
    exit 1
fi
if [[ ! -f "${dir}/index.json" ]]; then
    echo "warning: ${dir}/index.json missing; is ${dir} a catalog directory?" >&2
fi

dir="$(cd "$dir" && pwd)"
echo "serving catalog at http://localhost:${port}/  (web root: ${dir})"
exec python3 -m http.server "$port" --directory "$dir"
