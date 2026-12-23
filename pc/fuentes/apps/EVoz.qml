import QtQuick
Hoja {
    izquierda: [ Tarjeta { titulo: "Cómo la llamas"
        Fila { dice: "Atajo"; valor: "Windows + Espacio" }
        FilaSi { dice: "Decir «Oye Esparki»"; abajo: "El micrófono queda atento. Nada sale de tu PC"; puesto: app.estado.llamado; onCambia: v => app.opcion("llamado", v) } },
      Tarjeta { titulo: "Cómo responde"
        FilaSi { dice: "Trabajar por debajo"; abajo: "Solo aparece si necesita permiso"; puesto: app.estado.debajo === true; onCambia: v => app.opcion("debajo", v) }
        FilaSi { dice: "Responder hablando"; puesto: app.estado.habla; onCambia: v => app.opcion("habla", v) }
        Fila { dice: "Velocidad"; Deslizador { dice: "Velocidad"; width: 170; valor: (app.estado.ritmo - 0.7) / 0.8; onSuelta: v => app.opcion("ritmo", Math.round((0.7 + v * 0.8) * 20) / 20) } } } ]
    derecha: [ Tarjeta { titulo: "Privacidad"
        Fila { dice: "Tu voz"; valor: app.estado.voz ? "Se entiende en tu PC" : "Voz sin instalar" }
        Fila { dice: "Grabaciones"; valor: "No se guardan" }
        Fila { dice: "Lo que va al modelo"; valor: app.cerebro ? "El texto, a " + app.cerebro : "Nada" }
        Fila { dice: "Borrar la conversación"; flecha: true; onToque: app.dile("Olvida", [], () => app.refresca(true)) } },
      Tarjeta { titulo: "Con qué está hecho"
        Fila { dice: "Oído"; valor: "NVIDIA Parakeet, CC BY 4.0" }
        Fila { dice: "Voz"; valor: "Piper" }
        Fila { dice: "Motor"; valor: "sherpa-onnx" } } ]
}
