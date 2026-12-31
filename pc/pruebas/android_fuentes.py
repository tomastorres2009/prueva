"""De donde sale lo que acelera Android con NVIDIA (github.com/Shiro836/waydroid-nvidia, MIT): pesos y huellas para dejarlas fijas en Onda, y su propia comprobacion.
Solo baja, cuenta y compara. No instala nada."""
import hashlib, subprocess, tempfile, urllib.request
V = "v0.3.0"; B = f"https://github.com/Shiro836/waydroid-nvidia/releases/download/{V}/"
def baja(u, a):
    h = hashlib.sha256(); n = 0
    with urllib.request.urlopen(u, timeout=120) as r, open(a, "wb") as f:
        while b := r.read(1 << 20): f.write(b); h.update(b); n += len(b)
    return h.hexdigest(), n
with tempfile.TemporaryDirectory(dir="/mnt/t") as t:
    baja(B + "SHA256SUMS", t + "/SHA256SUMS"); dicho = {l.split()[1].lstrip("*./"): l.split()[0] for l in open(t + "/SHA256SUMS") if l.strip()}; mal = 0
    for n in dicho:
        if n.endswith((".tar.zst", ".zip", ".json")): s, p = baja(B + n, f"{t}/{n}"); ok = s == dicho[n]; mal += not ok; print("BIEN" if ok else "MAL ", n, p, s, flush=True)
    s, p = baja(f"https://github.com/Shiro836/waydroid-nvidia/archive/refs/tags/{V}.tar.gz", f"{t}/waydroid-nvidia-{V}.tar.gz"); print("fuente", p, s)
    print(subprocess.run(f"cd {t}; gzip -dc waydroid-nvidia-{V}.tar.gz 2>/dev/null | git get-tar-commit-id; unzip -l waydroid-nvidia-vendor*.zip | tail -5; tar --zstd -tvf waydroid-nvidia-native*.zst | tail -15; du -sh .", shell=True, capture_output=True, text=True).stdout)
raise SystemExit(1 if mal else 0)
