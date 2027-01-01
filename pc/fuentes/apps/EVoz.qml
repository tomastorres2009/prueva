import QtQuick
Hoja { id: h
    property var v: ({ l: [], cual: "onda" }); property string baja: ""; property real va: 0; property string error: ""
    function voces(a) { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/voces.py"].concat(a), t => { try { const r = JSON.parse(t); if (r.l) h.v = r; h.error = r.error || "" } catch (e) { } }) } Component.onCompleted: voces(["lista"])
    Connections { target: sis; function onLinea(id, t) { if (id !== "voz") return; let r = {}; try { r = JSON.parse(t) } catch (e) { } if (r.va !== undefined) h.va = r.va; if (r.error) h.error = r.error; if (r.l) h.v = r } function onTermino(id, c) { if (id === "voz") h.baja = "" } }
    izquierda: [ Tarjeta { titulo: "Cómo la llamas"
        Fila { dice: "Atajo"; valor: "Windows + Espacio" }
        Fila { dice: "Dictar en cualquier parte"; valor: "Windows + Mayús + H" }
        FilaSi { dice: "Decir «Oye Esparki»"; abajo: "El micrófono queda atento. Nada sale de tu PC"; puesto: app.estado.llamado; onCambia: v => app.opcion("llamado", v) } },
      Tarjeta { titulo: "Su voz"
        Repeater { model: h.v.l; Fila { required property var modelData; required property int index; linea: index > 0; dice: modelData.nombre; abajo: h.baja === modelData.id ? "Bajando " + Math.round(h.va * 100) + " %" : modelData.dice
            Row { spacing: 6; Boton { visible: modelData.esta; dice: "Oír"; onToque: h.voces(["prueba", modelData.id]) } Boton { fuerte: !modelData.esta; enabled: h.baja === "" && h.v.cual !== modelData.id; dice: h.v.cual === modelData.id ? "En uso" : modelData.esta ? "Usar" : h.baja === modelData.id ? "…" : "Bajar"; onToque: { if (modelData.esta) h.voces(["pon", modelData.id]); else { h.baja = modelData.id; h.va = 0; h.error = ""; sis.sigue("voz", ["/usr/bin/python3", "-I", "/usr/lib/onda/voces.py", "baja", modelData.id]) } } } } } }
        Letra { visible: h.error !== ""; font.pixelSize: 13; color: "#ffd0c8"; text: h.error } },
      Tarjeta { titulo: "Cómo responde"
        FilaSi { dice: "Trabajar por debajo"; abajo: "Solo aparece si necesita permiso"; puesto: app.estado.debajo === true; onCambia: v => app.opcion("debajo", v) }
        FilaSi { dice: "Charla seguida"; abajo: "Tras responder te sigue oyendo unos segundos"; puesto: app.estado.seguida !== false; enabled: app.estado.habla; onCambia: v => app.opcion("seguida", v) }
        FilaSi { dice: "Responder hablando"; abajo: "Cuando le hablas. A lo escrito contesta escrito"; puesto: app.estado.habla; onCambia: v => app.opcion("habla", v) }
        Fila { dice: "Velocidad"; Deslizador { dice: "Velocidad"; width: 170; valor: (app.estado.ritmo - 0.7) / 0.8; onSuelta: v => app.opcion("ritmo", Math.round((0.7 + v * 0.8) * 20) / 20) } } } ]
    derecha: [ Tarjeta { titulo: "Privacidad"
        Fila { dice: "Tu voz"; valor: app.estado.voz ? "Se entiende en tu PC" : "Voz sin instalar" }
        Fila { dice: "Grabaciones"; valor: "No se guardan" }
        Fila { dice: "Lo que va al modelo"; valor: app.cerebro ? "El texto, a " + app.cerebro : "Nada" }
        Fila { dice: "Borrar la conversación"; flecha: true; onToque: app.dile("Olvida", [], () => app.refresca(true)) } },
      Tarjeta { titulo: "Con qué está hecho"
        Fila { dice: "Oído"; valor: "NVIDIA Parakeet, CC BY 4.0" }
        Fila { dice: "Su nombre"; valor: "Google Speech Embedding, Apache 2.0" }
        Fila { dice: "Voz"; valor: "Piper" }
        Fila { dice: "Motor"; valor: "sherpa-onnx" } } ]
}
