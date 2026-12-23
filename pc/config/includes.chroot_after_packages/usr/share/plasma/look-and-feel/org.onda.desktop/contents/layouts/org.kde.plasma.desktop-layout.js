// Barra flotante abajo con las apps, y una línea fina arriba con reloj y estado.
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
}
var b = new Panel;
b.location = "bottom"; b.height = 60; b.floating = true; b.alignment = "center"; b.opacity = "translucent"; b.lengthMode = "fit"; b.hiding = "dodgewindows";
var m = b.addWidget("org.kde.plasma.kickoff");
m.currentConfigGroup = ["General"]; m.writeConfig("icon", "onda-menu"); m.writeConfig("favoritesDisplay", 0); m.writeConfig("applicationsDisplay", 0); m.writeConfig("alphaSort", true);
m.writeConfig("primaryActions", 3);
m.currentConfigGroup = ["Shortcuts"]; m.writeConfig("global", "Alt+F1");
var t = b.addWidget("org.kde.plasma.icontasks");
t.currentConfigGroup = ["General"];
t.writeConfig("launchers", ["applications:onda-frecuencia.desktop", "applications:google-chrome.desktop", "applications:onda-whatsapp.desktop", "applications:com.anthropic.Claude.desktop", "applications:org.kde.discover.desktop", "applications:org.kde.dolphin.desktop", "applications:steam.desktop", "applications:com.microsoft.VSCode.desktop", "applications:org.kde.konsole.desktop", "applications:systemsettings.desktop"].join(","));
t.writeConfig("iconSpacing", 2);
b.addWidget("org.kde.plasma.trash");
var a = new Panel;
a.location = "top"; a.height = 34; a.floating = true; a.lengthMode = "fill"; a.opacity = "translucent";
a.addWidget("org.kde.plasma.appmenu"); a.addWidget("org.kde.plasma.panelspacer");

a.addWidget("org.kde.plasma.systemtray"); a.addWidget("org.kde.plasma.digitalclock");
