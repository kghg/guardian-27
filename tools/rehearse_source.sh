#!/usr/bin/env bash
# Internal reproducibility rehearsal only. Never publish this snapshot.
set -euo pipefail
umask 077
cd "$(git rev-parse --show-toplevel)"
test -z "$(git status --porcelain --untracked-files=no)" || { echo 'Use a clean commit' >&2; exit 1; }
rev=$(git rev-parse --verify HEAD)
python3 -BS maintenance/check_paths.py
python3 -BS maintenance/check_repository.py
out=$(mktemp -d)
trap 'rm -rf -- "$out"' EXIT
for pass in a b; do
    git -c tar.umask=0022 archive --format=tar --prefix=guardian/ "$rev" > "$out/$pass.tar"
done
cmp "$out/a.tar" "$out/b.tar"
cd "$out"
sha256sum a.tar > SHA256SUMS
sha256sum -c SHA256SUMS
mkdir unpack
tar -xf a.tar -C unpack
cd unpack/guardian
for file in LICENSE NOTICE THIRD_PARTY_LICENSES sbom/THIRD_PARTY_NOTICES.md sbom/sbom.cdx.json; do
    test -s "$file"
done
bash tools/smoke_rules_install.sh "$(command -v python3.13)"
printf 'Internal tracked-source rehearsal only, no release approval. Commit %s\n' "$rev"
cat "$out/SHA256SUMS"
