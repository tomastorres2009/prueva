// Prueba Mi Doble de computadora de verdad: abre el programa instalado, espera el
// panel, revisa que todo lo nuevo de la 42 esté, que los avisos salgan como
// notificaciones, que la X la esconda y que «Salir» apague el motor.
// Uso: node prueba/prueba.js [programa instalado]
const { _electron } = require("playwright-core");
const fs = require("fs"), os = require("os"), path = require("path"), http = require("http");
const F = path.join(__dirname, "..", "fotos"); fs.mkdirSync(F, { recursive: true });
let mal = 0;
const di = (n, si, mas = "") => { console.log((si ? "BIEN  " : "MAL   ") + n + (mas ? "  " + mas : "")); if (!si) mal++; };
const espera = (ms) => new Promise((r) => setTimeout(r, ms));
const hasta = async (f, ms = 8000) => { const t = Date.now(); let r; while (Date.now() - t < ms) { try { r = await f(); } catch { r = null; } if (r) return r; await espera(250); } return r; };
const pedir = (puerto, ruta, clave, cuerpo) => new Promise((ok, no) => {
  const r = http.request({ host: "127.0.0.1", port: puerto, path: ruta, method: cuerpo ? "POST" : "GET", headers: { "x-clave": clave, "content-type": "application/json" }, timeout: 5000 }, (res) => { let d = ""; res.on("data", (c) => (d += c)); res.on("end", () => ok({ estado: res.statusCode, json: (() => { try { return JSON.parse(d); } catch { return null; } })() })); });
  r.on("error", no); r.on("timeout", () => r.destroy(new Error("tiempo")));
  r.end(cuerpo ? JSON.stringify(cuerpo) : undefined);
});
(async () => {
  const datos = fs.mkdtempSync(path.join(os.tmpdir(), "midoble-"));
  const exe = process.argv[2];
  const abre = () => _electron.launch({ executablePath: exe || require("electron"), args: [...(exe ? [] : [path.join(__dirname, "..")]), `--user-data-dir=${datos}`], timeout: 60000 });
  const a = await abre();
  await a.evaluate(({ Notification, shell }) => { globalThis.av = []; globalThis.fuera = []; Notification.prototype.show = function () { globalThis.av.push(this.title + "|" + this.body); }; Notification.isSupported = () => true; shell.openExternal = async (u) => { globalThis.fuera.push(u); }; });
  const v = await a.firstWindow();
  const errores = []; v.on("pageerror", (e) => errores.push(e.message));
  di("abre con la pantalla de carga", /cargando\.html$/.test(v.url()) || /127\.0\.0\.1/.test(v.url()), v.url());
  const enPanel = await hasta(() => /^http:\/\/127\.0\.0\.1:\d+\//.test(v.url()), 90000);
  di("arranca el motor y muestra el panel", !!enPanel, v.url());
  await v.waitForSelector("#app, #entrada", { state: "attached", timeout: 30000 }).catch(() => {});
  await espera(4000);
  const puerto = Number(new URL(v.url()).port);
  di("el fragmento con la clave se borra de la barra", !v.url().includes("clave="), v.url());
  const clave = fs.readFileSync(path.join(datos, "datos", "clave-computadora.txt"), "utf8").trim();
  di("la clave queda guardada en la carpeta del usuario", clave.length >= 20);
  const e = await pedir(puerto, "/api/estado", clave);
  di("el panel responde con la clave", e.estado === 200 && e.json?.terminos?.vigente === 5, JSON.stringify(e.json?.terminos));
  di("y sin la clave, no", (await pedir(puerto, "/api/estado", "otra")).estado === 401);
  {
    // Desde la red (la IP de la placa, no 127.0.0.1) no tiene que contestar.
    const ip = Object.values(os.networkInterfaces()).flat().find((x) => x && x.family === "IPv4" && !x.internal)?.address;
    const cierra = !ip || await new Promise((ok) => { const s = require("net").connect({ host: ip, port: puerto }, () => { s.destroy(); ok(false); }); s.on("error", () => ok(true)); s.setTimeout(3000, () => { s.destroy(); ok(true); }); });
    di("escucha solo en esta computadora (127.0.0.1)", cierra, ip || "sin red");
  }
  { const t = await v.evaluate(() => [typeof require, typeof process].join()); di("la página no tiene poderes de sistema", t === "undefined,undefined", t); }
  await v.screenshot({ path: path.join(F, "1-panel.png") });
  // Lo nuevo de la 42
  await v.evaluate(() => document.getElementById("vistaTerminos")?.setAttribute("hidden", ""));
  di("tiene la pestaña «Más»", await v.evaluate(() => !!document.getElementById("tabMas")));
  await v.evaluate(() => document.getElementById("app")?.removeAttribute("hidden"));
  await v.evaluate(() => { try { ir("mas"); } catch {} });
  await espera(800);
  await v.screenshot({ path: path.join(F, "2-mas.png") });
  di("tiene los estados (43)", await v.evaluate(() => !!document.getElementById("bloqueEstados") && !!document.getElementById("visorEstados")));
  di("agenda, programados, a todos e inventario", await v.evaluate(() => ["bloqueAgenda", "bloqueProgramados", "bloqueATodos", "bloqueInventario"].every((id) => document.getElementById(id))));
  // Un aviso del motor sale como notificación de la computadora.
  const crear = await pedir(puerto, "/api/agenda", clave, { accion: "crear", titulo: "Prueba de aviso", inicio: Date.now() + 10 * 6e4, avisarMin: 60 });
  di("se anota en la agenda", crear.estado === 200, String(crear.estado));
  const av = await hasta(async () => (await a.evaluate(() => globalThis.av)).find((x) => x.includes("Prueba de aviso")), 60000);
  di("el recordatorio llega como notificación", !!av, av || JSON.stringify(await a.evaluate(() => globalThis.av)));
  // Enlaces de afuera
  await v.evaluate(() => window.open("https://frecuencia.org", "_blank"));
  di("los enlaces de afuera van al navegador", await hasta(async () => (await a.evaluate(() => globalThis.fuera)).includes("https://frecuencia.org/") || (await a.evaluate(() => globalThis.fuera)).includes("https://frecuencia.org")));
  await v.evaluate(() => { location.href = "https://example.org/"; }).catch(() => {});
  await espera(1200);
  di("no se deja sacar del panel", v.url().startsWith(`http://127.0.0.1:${puerto}/`), v.url());
  // La X la esconde
  await a.evaluate(({ BrowserWindow }) => BrowserWindow.getAllWindows()[0].close());
  await espera(800);
  di("la X la esconde y sigue funcionando", !(await a.evaluate(({ BrowserWindow }) => BrowserWindow.getAllWindows()[0].isVisible())) && (await pedir(puerto, "/api/estado", clave)).estado === 200);
  di("y avisa que sigue al lado del reloj", (await a.evaluate(() => globalThis.av)).some((x) => x.startsWith("Mi Doble sigue funcionando")));
  di("sin errores en el panel", !errores.length, errores.slice(0, 3).join(" / "));
  // Salir apaga el motor
  await a.evaluate(({ app }) => app.quit()).catch(() => {});
  await espera(5000);
  di("«Salir» apaga el motor", await pedir(puerto, "/api/estado", clave).then(() => false, () => true));
  const reg = fs.readFileSync(path.join(datos, "registro.log"), "utf8");
  di("la clave nunca queda en el registro", !reg.includes(clave));
  console.log(reg.split("\n").slice(-15).join("\n"));
  console.log(mal ? `\n${mal} fallas` : "\nTODO BIEN");
  process.exit(mal ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
