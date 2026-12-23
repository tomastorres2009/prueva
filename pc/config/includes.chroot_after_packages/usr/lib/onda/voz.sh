#!/bin/sh
# Trae la voz de Esparki (motor sherpa-onnx y modelos) a una raiz: voz.sh RAIZ
# La usan el gancho de la ISO y el banco. Las huellas quedan fijas: si un archivo cambia, no entra.
set -e
R=${1:-/}; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; G=https://github.com/k2-fsa/sherpa-onnx/releases/download
trae() { curl -fsSL --retry 4 --retry-delay 3 -o "$T/$1" "$2"; [ -z "$3" ] || echo "$3  $T/$1" | sha256sum -c --quiet; }
trae oido.tar.bz2 "$G/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8.tar.bz2" a2bc508667e1016024d4a335627c1f3d866a0b9e70a2279fed299b18e756e3d1
trae piper.tar.bz2 "$G/tts-models/vits-piper-es_MX-claude-high.tar.bz2" ec33fb689c248fe64810aab564cba97babf0f506672cfd404928d46e751a4721
trae silero_vad.onnx "$G/asr-models/silero_vad.onnx" 9e2449e1087496d8d4caba907f23e0bd3f78d91fa552479bb9c23ac09cbb1fd6
M="$R/usr/share/onda/voz"; L="$R/usr/lib/onda/voz"; rm -rf "$M" "$L"; mkdir -p "$M/oido" "$M/piper" "$L"
tar -xjf "$T/oido.tar.bz2" -C "$M/oido" --strip-components=1 --wildcards '*.int8.onnx' '*tokens.txt' '*README.md'
tar -xjf "$T/piper.tar.bz2" -C "$M/piper" --strip-components=1
cp "$T/silero_vad.onnx" "$M/"
# Se queda en la 1.13: la 2 ya no trae la conversion de letras a sonidos que necesita la voz.
# El motor viene como paquete de Python: se abre en su propia carpeta para no mezclarlo con el de Debian.
cat > "$T/req.txt" <<'X'
sherpa-onnx==1.13.8 --hash=sha256:0e5d870fb0648befb94e260c11de4cf4b293b2a90a63e3a6a2869be698927bc4
sherpa-onnx-core==1.13.8 --hash=sha256:4da90acf435373d7b2ba9cc0be806e7e274d28f63f5780880b5dea6721626e36
X
python3 -m pip install --quiet --break-system-packages --no-deps --only-binary=:all: --require-hashes --platform manylinux2014_x86_64 --platform manylinux_2_17_x86_64 --python-version 3.13 --implementation cp --abi cp313 --abi none --target "$L" -r "$T/req.txt"
rm -rf "$L/bin"; chmod -R a+rX "$M" "$L"
