import org.kde.plasma.plasma5support as P5
P5.DataSource { property var listos: ({}); engine: "executable"
    onNewData: (s, d) => { const f = listos[s]; delete listos[s]; disconnectSource(s); if (f) f(d.stdout || "") }
    function corre(c, f) { if (f) listos[c] = f; connectSource(c) } }
