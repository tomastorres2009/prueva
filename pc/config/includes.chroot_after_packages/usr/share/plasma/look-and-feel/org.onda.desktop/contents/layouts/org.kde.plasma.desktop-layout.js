// Una sola barra abajo, como en Windows: el tiempo a la izquierda; aplicaciones al centro; internet, sonido, batería y hora a la derecha.
// Arriba queda solo la isla.
var d = desktopsForActivity(currentActivity());
for (var i = 0; i < d.length; i++) {
    d[i].wallpaperPlugin = "org.kde.image";
    d[i].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d[i].writeConfig("Image", "file:///usr/share/wallpapers/Onda-Atardecer");
    // Fondo en video. La foto de arriba queda elegida por si alguien vuelve al fondo fijo.
    var v = "luisbocanegra.smart.video.wallpaper.reborn";
    d[i].wallpaperPlugin = v;
    d[i].currentConfigGroup = ["Wallpaper", v, "General"];
    d[i].writeConfig("VideoUrls", JSON.stringify([{ filename: "file:///usr/share/wallpapers/Onda-Videos/atardecer.mp4", enabled: true, duration: 0, customDuration: 0, playbackRate: 0, alternativePlaybackRate: 0, loop: true }]));
    d[i].writeConfig("BatteryPausesVideo", true);
    d[i].writeConfig("PauseBatteryLevel", 100);
    // Los iconos van a la derecha para dejarle el lado izquierdo a las tarjetas.
    d[i].currentConfigGroup = ["General"];
    d[i].writeConfig("arrangement", 1); d[i].writeConfig("alignment", 1);
    var w = d[i].addWidget("org.onda.equipo", 36, 78, 250, 344);
    // En la primera sesion Plasma no guarda donde quedo: sin esto, al segundo encendido se va a la esquina.
    // Va con el tamaño de la pantalla: la clave general la vacia Plasma al terminar este guion.
    var g = screenGeometry(Math.max(0, d[i].screen));
    d[i].currentConfigGroup = []; d[i].writeConfig("ItemGeometries-" + Math.round(g.width) + "x" + Math.round(g.height), "Applet-" + w.id + ":36,78,250,344,0;");
}
var b = new Panel;
b.location = "bottom"; b.height = 64; b.floating = true; b.opacity = "translucent"; b.lengthMode = "fill"; b.hiding = "none";
b.addWidget("org.onda.clima");
b.addWidget("org.kde.plasma.panelspacer");
var m = b.addWidget("org.onda.cajon");
m.currentConfigGroup = ["Shortcuts"]; m.writeConfig("global", "Alt+F1");
var t = b.addWidget("org.kde.plasma.icontasks");
t.currentConfigGroup = ["General"];
t.writeConfig("launchers", ["applications:onda-frecuencia.desktop", "applications:google-chrome.desktop", "applications:onda-whatsapp.desktop", "applications:com.anthropic.Claude.desktop", "applications:onda-tienda.desktop", "applications:onda-archivos.desktop", "applications:steam.desktop", "applications:com.microsoft.VSCode.desktop", "applications:org.kde.konsole.desktop", "applications:onda-ajustes.desktop"]
    // Los que no vienen puestos no dejan un hueco: se fijan solos al instalarlos
    .filter(function (x) { var n = x.replace("applications:", "").replace(".desktop", ""); return applicationExists(n); }).join(","));
t.writeConfig("iconSpacing", 1);
b.addWidget("org.kde.plasma.panelspacer");
b.addWidget("org.kde.plasma.systemtray");
b.addWidget("org.onda.estado");
b.addWidget("org.onda.hora");
