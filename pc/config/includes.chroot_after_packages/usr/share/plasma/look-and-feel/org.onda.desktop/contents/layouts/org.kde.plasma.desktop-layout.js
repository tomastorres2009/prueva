// Barra flotante abajo con las apps, y una línea fina arriba con reloj y estado.
var d = desktopsForActivity(currentActivity());
for (var i = 0; i < d.length; i++) {
    d[i].wallpaperPlugin = "org.kde.image";
    d[i].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d[i].writeConfig("Image", "file:///usr/share/wallpapers/Onda-Atardecer");
}
var b = new Panel;
b.location = "bottom"; b.height = 60; b.floating = true; b.alignment = "center"; b.lengthMode = "fit"; b.hiding = "dodgewindows";
var m = b.addWidget("org.kde.plasma.kickerdash");
m.currentConfigGroup = ["General"]; m.writeConfig("icon", "onda"); m.writeConfig("useCustomButtonImage", false); m.writeConfig("customButtonImage", "onda");
m.currentConfigGroup = ["Shortcuts"]; m.writeConfig("global", "Alt+F1");
var t = b.addWidget("org.kde.plasma.icontasks");
t.currentConfigGroup = ["General"];
t.writeConfig("launchers", ["applications:onda-frecuencia.desktop", "applications:google-chrome.desktop", "applications:onda-whatsapp.desktop", "applications:com.anthropic.Claude.desktop", "applications:org.kde.discover.desktop", "applications:org.kde.dolphin.desktop", "applications:steam.desktop", "applications:com.microsoft.VSCode.desktop", "applications:org.kde.konsole.desktop", "applications:systemsettings.desktop"].join(","));
t.writeConfig("iconSpacing", 2);
b.addWidget("org.kde.plasma.trash");
var a = new Panel;
a.location = "top"; a.height = 34; a.floating = true; a.lengthMode = "fill"; a.opacity = "translucent";
a.addWidget("org.kde.plasma.appmenu"); a.addWidget("org.kde.plasma.panelspacer");
a.addWidget("org.kde.plasma.mediacontroller"); a.addWidget("org.kde.plasma.panelspacer");
a.addWidget("org.kde.plasma.systemtray"); a.addWidget("org.kde.plasma.digitalclock");
