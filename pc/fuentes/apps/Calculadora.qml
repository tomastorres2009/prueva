import QtQuick
// Calculadora. Lo que da el resultado se convierte al lado: pesos, dolares, medidas.
Ventana { id: app
    nombre: "Calculadora"; prefijo: "Q"; lado: false; buscador: ""; width: 820; height: 620
    property string cuenta: ""; property string error: ""; property bool recien: false; property var pasado: []; property var tasas: null; property string sinTasas: ""
    readonly property var va: evalua(cuenta); readonly property bool hay: va !== null && isFinite(va)
    property real vale: 0; onVaChanged: if (va !== null && isFinite(va)) vale = va; else if (!cuenta) vale = 0
    Component.onCompleted: { try { pasado = JSON.parse(sis.lee("ondarc", "Calculadora", "pasado", "[]")) } catch (e) { pasado = [] } sis.corre("/usr/bin/python3 -I /usr/lib/onda/monedas.py", t => { try { const d = JSON.parse(t); if (d.t) tasas = d; else sinTasas = d.error } catch (e) { sinTasas = "No pude leer las tasas" } }); if (paginaInicial) pon(paginaInicial) }
    Connections { target: puerta; function onPide(p) { if (p) app.pon(p) } }
    function pon(t) { cuenta = t.replace(/\*/g, "×").replace(/\//g, "÷").replace(/-/g, "−").replace(/[^0-9,.+−×÷^()%√π]/g, ""); error = ""; recien = false }
    // 12 cifras: esconde el polvo de la coma flotante (0,1 + 0,2)
    function dice(n, cifras) { if (!isFinite(n)) return "No se puede"; n = Number(n.toPrecision(cifras || 12)); const a = Math.abs(n); if (a !== 0 && (a >= 1e15 || a < 1e-9)) return n.toExponential(6).replace(/\.?0+e/, "e").replace(".", ",").replace("e+", " × 10^").replace("e-", " × 10^−"); const p = String(a < 1e-6 && a ? n.toFixed(15).replace(/0+$/, "") : n).split("."); return p[0].replace("-", "−").replace(/\B(?=(\d{3})+(?!\d))/g, ".") + (p[1] ? "," + p[1] : "") }
    // Lo mismo que dice(), pero para seguir calculando con el
    function crudo(n) { n = Number(n.toPrecision(15)); const a = Math.abs(n); return String(a && (a < 1e-6 || a >= 1e21) ? n.toFixed(20).replace(/\.?0+$/, "") : n).replace(".", ",").replace("-", "−") }
    // Lector propio: nunca se ejecuta lo escrito. null si a la cuenta le falta algo.
    function evalua(t) {
        t = t.replace(/\./g, "").replace(/[+−×÷^(√]+$/, ""); if (!t) return null
        const f = t.match(/\d+(?:,\d*)?|,\d+|[+−×÷^()%√π]/g); if (!f || f.join("") !== t) return null
        let i = 0; const mal = {}
        function suma() { let a = pega(); while (f[i] === "+" || f[i] === "−") { const o = f[i++]; const b = pega(); const c = b.por ? a.v * b.v : b.v; a = { v: o === "+" ? a.v + c : a.v - c } } return a }
        function pega() { let a = signo(); while (f[i] === "×" || f[i] === "÷" || f[i] === "(" || f[i] === "√" || f[i] === "π") { const o = f[i] === "×" || f[i] === "÷" ? f[i++] : "×"; const b = signo(); a = { v: o === "×" ? a.v * b.v : a.v / b.v } } return a }
        function signo() { if (f[i] === "−") { i++; const a = signo(); return { v: -a.v, por: a.por } } if (f[i] === "+") { i++; return signo() } return eleva() }
        function eleva() { let a = uno(); if (f[i] === "^") { i++; const b = signo(); a = { v: Math.pow(a.v, b.v) } } return a }
        function uno() { let a; const x = f[i++]; if (x === undefined) throw mal; if (x === "(") { a = { v: suma().v }; if (f[i] === ")") i++; else if (f[i] !== undefined) throw mal } else if (x === "√") a = { v: Math.sqrt(uno().v) }; else if (x === "π") a = { v: Math.PI }; else if (/\d/.test(x)) a = { v: Number(x.replace(",", ".")) }; else throw mal; while (f[i] === "%") { i++; a = { v: a.v / 100, por: true } } return a }
        try { const r = suma(); return i < f.length ? null : r.v } catch (e) { return null } }
    function toca(c) { error = ""; const u = cuenta.slice(-1), op = /[+−×÷^]/
        if (c === "=") return igual(); if (c === "C") { cuenta = ""; recien = false; return } if (c === "⌫") { cuenta = recien ? "" : cuenta.slice(0, -1); recien = false; return }
        if (c === "()") { const a = (cuenta.match(/\(/g) || []).length, b = (cuenta.match(/\)/g) || []).length; c = a > b && /[\d,)%π]/.test(u) ? ")" : "(" }
        if (recien) { recien = false; if (/[\d,(√π]/.test(c)) cuenta = "" }
        if (/[+×÷^]/.test(c) && (!cuenta || u === "(")) return; if (c === "%" && !/[\d)%π]/.test(u)) return
        if (op.test(c) && op.test(cuenta.slice(-1)) && !(c === "−" && /[×÷^]/.test(u))) { cuenta = cuenta.replace(/[+−×÷^]+$/, "") + c; return }
        if (c === ",") { const n = cuenta.match(/[\d,]*$/)[0]; if (n.indexOf(",") >= 0) return; if (!n) c = "0," } if (cuenta.length < 90) cuenta += c }
    function igual() { if (!cuenta || recien) return; const v = va; if (v === null) { error = "A esa cuenta le falta algo"; return } if (!isFinite(v)) { error = /÷0(?![,\d])/.test(cuenta) ? "No se puede dividir entre cero" : "Eso no da un número"; return }
        pasado = [{ c: cuenta, v: v }].concat(pasado.filter(x => x.c !== cuenta)).slice(0, 40); guarda(); cuenta = crudo(v); recien = true }
    function guarda() { sis.pon("ondarc", "Calculadora", "pasado", JSON.stringify(pasado)) }
    // Los miles se ponen solo al mostrar
    function linda(t) { return t.replace(/\d+(?:,\d*)?/g, n => { const p = n.split(","); return p[0].replace(/\B(?=(\d{3})+(?!\d))/g, ".") + (p.length > 1 ? "," + p[1] : "") }).replace(/([+×÷])/g, " $1 ").replace(/([\d)%π])−/g, "$1 − ") }
}
