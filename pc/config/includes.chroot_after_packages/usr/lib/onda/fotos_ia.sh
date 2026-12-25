#!/bin/sh
# Trae lo que usan Galería y Cámara para quitar fondos, borrar cosas y escanear, todo dentro de la PC: fotos_ia.sh RAIZ
# Las huellas quedan fijas: si un archivo cambia, no entra. Si ya esta, no hace nada.
set -eu
R=${1:-/}; R=${R%/}; L="$R/usr/lib/onda/fotos"; M="$R/usr/share/onda/fotos"; H=silueta-ort1.32.0-cv5.1.0
[ "$(cat "$M/hecho" 2>/dev/null)" != "$H" ] || exit 0
T=$(mktemp -d); trap 'rm -r "${T:?}"' EXIT; mkdir -p "$L" "$M" "$T/l"
curl -fsSL --retry 4 --retry-delay 3 -o "$T/s.onnx" https://github.com/danielgatis/rembg/releases/download/v0.0.0/silueta.onnx
echo "75da6c8d2f8096ec743d071951be73b4a8bc7b3e51d9a6625d63644f90ffeedb  $T/s.onnx" | sha256sum -c --quiet; mv "$T/s.onnx" "$M/silueta.onnx"
cat > "$T/req.txt" <<'X'
onnxruntime==1.32.0 --hash=sha256:02ea12a28c069ea8510093d95a7f6ff8126bfd9fc5c0d3381c03b80fb2b424ba
opencv-python-headless==5.1.0.95 --hash=sha256:7d387d4a64abe0c737440d38b5a90822f9bbcc10c8ce06a35904d6ecf7a2fb30
X
python3 -m pip install --quiet --break-system-packages --no-deps --only-binary=:all: --require-hashes --platform manylinux_2_28_x86_64 --python-version 3.13 --implementation cp --abi cp313 --abi abi3 --target "$T/l" -r "$T/req.txt"
cp -r "$T/l/." "$L/"; chmod -R a+rX "$L" "$M"; echo "$H" > "$M/hecho"
