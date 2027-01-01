import QtQuick
import org.kde.syntaxhighlighting
// Los colores del codigo. Va aparte: si faltara la pieza, el editor sigue sin colores.
SyntaxHighlighter { id: c
    property string archivo; readonly property bool sabe: definition && definition.name !== "None" && definition.name !== "Normal"
    definition: Repository.definitionForFileName(archivo); theme: Repository.theme(Application.styleHints.colorScheme === 1 ? "GitHub Light" : "GitHub Dark")
}
