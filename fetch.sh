#!/bin/bash
# Fetches one game's source at the pinned commit and applies our changes.
# Usage: fetch.sh oot|tooie   (into ./src-oot or ./src-tooie, which must not exist)
set -e
here=$(cd "$(dirname "$0")" && pwd); . "$here/sources.env"
case $1 in
  oot) repo=$OOT_REPO; commit=$OOT_COMMIT ;;
  tooie) repo=$TOOIE_REPO; commit=$TOOIE_COMMIT ;;
  *) echo "usage: fetch.sh oot|tooie"; exit 1 ;;
esac
git init -q "$here/src-$1"; cd "$here/src-$1"
git config core.autocrlf false
git fetch -q --depth 1 "$repo" "$commit"; git checkout -q FETCH_HEAD
[ -n "$NO_SUBMODULES" ] || git submodule update -q --init --recursive --depth 1
git apply --whitespace=nowarn "$here/patches/$1.patch"
if [ "$1" = oot ] && [ -z "$NO_SUBMODULES" ]; then
  git -C libultraship apply --whitespace=nowarn "$here/patches/oot-libultraship.patch"
fi
echo "$1 ready"
