#!/bin/sh
# Trae el traductor sin internet (motor CTranslate2 y modelos de Argos, español e inglés) a una raiz: traductor.sh RAIZ
# Las huellas quedan fijas: si un archivo cambia, no entra. Si ya esta, no hace nada.
set -e
R=${1:-/}; R=${R%/}; L="$R/usr/lib/onda/traductor"; M="$R/usr/share/onda/traductor"; H=es_en-en_es-1_0-4.9.5
[ "$(cat "$M/hecho" 2>/dev/null)" != "$H" ] || exit 0
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; rm -rf "$L" "$M"; mkdir -p "$L" "$M"
trae() { curl -fsSL --retry 4 --retry-delay 3 -o "$T/$1.zip" "https://argos-net.com/v1/translate-$1-1_0.argosmodel"; echo "$2  $T/$1.zip" | sha256sum -c --quiet; mkdir "$T/$1"
  python3 -I -c 'import sys, zipfile; z = zipfile.ZipFile(sys.argv[1]); [open(sys.argv[2] + "/" + n, "wb").write(z.read(next(x for x in z.namelist() if x.endswith("/" + p)))) for n, p in (("palabras.model", "sentencepiece.model"), ("model.bin", "model/model.bin"), ("shared_vocabulary.txt", "model/shared_vocabulary.txt"), ("README.md", "README.md"))]' "$T/$1.zip" "$T/$1"; mv "$T/$1" "$M/$1"; }
trae es_en 1b963aa0e0cb6e5ce874f0aa1a1949a19bc4d762e833532239a8834340f6b378
trae en_es d698d0ef87ad70d5d184b7fa6965905bf4368f09a2bb9ffb165a79bac96af0c4
cat > "$T/req.txt" <<'X'
ctranslate2==4.9.5 --hash=sha256:7188bb3fee9543912b04bcbd2c7bc09936d761c3a14560bd658f6f435b01a81d
sentencepiece==0.2.3 --hash=sha256:4d82f2a0f704f5d0cf027bc8cc5ad49e23c11a9cc0b5bd08ca51985917963bf5
X
python3 -m pip install --quiet --break-system-packages --no-deps --only-binary=:all: --require-hashes --platform manylinux_2_28_x86_64 --python-version 3.13 --implementation cp --abi cp313 --target "$L" -r "$T/req.txt"
rm -rf "$L/bin"; chmod -R a+rX "$L" "$M"; echo "$H" > "$M/hecho"
