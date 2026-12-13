#!/bin/sh
# Builds a byte-reproducible release archive of the TORUS package folder.
# usage: make_release.sh PACKAGE_DIR OUT_DIR VERSION
set -e
SRC=$(cd "$1" && pwd); OUT=$(mkdir -p "$2" && cd "$2" && pwd); V=$3
NAME=torus-reproduction-$V
STAGE=$(mktemp -d)
mkdir "$STAGE/$NAME"
cd "$SRC"
tar --exclude=./venv --exclude=./reproduce_out --exclude=./biomodels_cache_ebi_full --exclude='__pycache__' -cf - . | (cd "$STAGE/$NAME" && tar -xf -)
cd "$STAGE/$NAME"
find . -type d -exec chmod 755 {} +
find . -type f -exec chmod 644 {} +
chmod 755 reproduce.sh
sha256sum -c SHA256SUMS.txt > /dev/null
cd "$STAGE"
tar --sort=name --mtime='2026-12-11 00:00:00Z' --owner=0 --group=0 --numeric-owner --format=gnu -cf - "$NAME" | gzip -n -9 > "$OUT/$NAME.tar.gz"
cd "$OUT" && sha256sum "$NAME.tar.gz" > "$NAME.tar.gz.sha256"
rm -rf "$STAGE"
cat "$OUT/$NAME.tar.gz.sha256"
