.pragma library
// Que modelo le toca a cada aparato, segun lo que dice el Bluetooth y su nombre. Vacio: no hay uno parecido.
function cual(icono, nombre) {
    const i = icono || "", n = (nombre || "").toLowerCase()
    if (/buds|pods|earbud|tws|in-ear|freebuds|galaxy ?bud/.test(n)) return "botones"
    if (/speaker|parlante|altavoz|boom|flip|charge|soundcore|bocina/.test(n) || i === "audio-card" || i === "audio-speakers") return "parlante"
    if (/^audio/.test(i)) return "audifonos"
    if (/gaming/.test(i) || /controller|gamepad|dualsense|joy-con/.test(n)) return "control"
    if (/keyboard/.test(i)) return "teclado"
    if (/mouse/.test(i)) return "raton"
    if (i === "phone") return "celular"
    return ""
}
