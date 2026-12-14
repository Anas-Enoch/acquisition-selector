#!/bin/sh
# usage: make_archive.sh STAGE_PARENT NAME OUT_DIR   (byte-reproducible: sorted names, fixed mtime, numeric owner, gzip -n)
set -e
P=$1; N=$2; O=$3
cd "$P/$N"
find . -type d -exec chmod 755 {} +
find . -type f -exec chmod 644 {} +
chmod 755 reproduce.sh reconstruct.sh tools/make_release.sh
sha256sum -c --quiet SHA256SUMS.txt
cd "$P"
mkdir -p "$O"
tar --sort=name --mtime='2026-12-13 00:00:00Z' --owner=0 --group=0 --numeric-owner --format=gnu -cf - "$N" | gzip -n -9 > "$O/$N.tar.gz"
cd "$O" && sha256sum "$N.tar.gz" > "$N.tar.gz.sha256" && cat "$N.tar.gz.sha256" && ls -l "$N.tar.gz"
