// Mi Doble para computadora (Windows y Linux).
//
// Es el mismo motor que la app de Android (motor/src/movil.js: WhatsApp, la IA,
// el panel) corriendo con el Node que trae Electron, y una ventana que muestra
// el panel. Nada de terminal: se instala y se abre como cualquier programa.
//
//  - El motor escucha SOLO en 127.0.0.1, en un puerto libre, con una clave al
//    azar que se guarda en la carpeta de datos del usuario. La ventana entra con
//    esa clave; nadie más en la red ve el panel.
//  - Cerrar la ventana la esconde al lado del reloj: Mi Doble sigue contestando.
//    Para cerrarla del todo: «Salir» en el ícono de la bandeja.
//  - Los avisos del panel (te necesitan, borradores, agenda…) salen como
//    notificaciones de la computadora, igual que en el teléfono.
"use strict";
const { app, BrowserWindow, Tray, Menu, Notification, shell, nativeImage, dialog } = require("electron");
const { spawn } = require("node:child_process");
const crypto = require("node:crypto");
const fs = require("node:fs");
const http = require("node:http");
const net = require("node:net");
const path = require("node:path");

const NOMBRE = "Mi Doble";
const OCULTO = process.argv.includes("--oculto");
const DATOS = path.join(app.getPath("userData"), "datos");
const REGISTRO = path.join(app.getPath("userData"), "registro.log");
const MOTOR = app.isPackaged ? path.join(process.resourcesPath, "motor") : path.join(__dirname, "..", "motor");
const ICONOS = app.isPackaged ? path.join(process.resourcesPath, "iconos") : path.join(__dirname, "..", "iconos");

let ventana = null;
let bandeja = null;
let motor = null;
let puerto = 0;
let clave = "";
let saliendo = false;
let avisoBandejaMostrado = false;
let reinicios = [];
let relojAvisos = null;
let ultimoAviso = -1;

if (!app.requestSingleInstanceLock()) {
  app.quit();
} else {
  app.on("second-instance", () => mostrar());
  app.whenReady().then(arrancar).catch((err) => fallar("No se pudo abrir Mi Doble", err));
}

// ---------------------------------------------------------------- utilidades
function anotar(texto) {
  try {
    if (fs.existsSync(REGISTRO) && fs.statSync(REGISTRO).size > 5 * 2 ** 20) fs.renameSync(REGISTRO, REGISTRO + ".1");
    fs.appendFileSync(REGISTRO, `[${new Date().toISOString()}] ${texto}\n`);
  } catch {
    // Sin registro no se frena nada.
  }
}
function fallar(titulo, err) {
  anotar(`${titulo}: ${err?.stack ?? err}`);
  if (app.isReady()) dialog.showErrorBox(titulo, `${err?.message ?? err}\n\nEl detalle quedó en:\n${REGISTRO}`);
}
/** La clave del panel: al azar la primera vez, después siempre la misma (solo la lee este usuario). */
function claveDelPanel() {
  const ruta = path.join(DATOS, "clave-computadora.txt");
  try {
    const guardada = fs.readFileSync(ruta, "utf8").trim();
    if (/^[A-Za-z0-9_-]{20,}$/.test(guardada)) return guardada;
  } catch {
    // Primera vez.
  }
  const nueva = crypto.randomBytes(18).toString("base64url");
  fs.writeFileSync(ruta, nueva, { mode: 0o600 });
  return nueva;
}
/** Un puerto libre en 127.0.0.1 (prueba primero el de siempre, para que no cambie sin motivo). */
function puertoLibre(preferido) {
  const probar = (p) => new Promise((ok) => {
    const s = net.createServer();
    s.once("error", () => ok(0));
    s.listen(p, "127.0.0.1", () => { const real = s.address().port; s.close(() => ok(real)); });
  });
  return probar(preferido).then((p) => p || probar(0));
}
function pedir(ruta, ms = 3000) {
  return new Promise((ok, no) => {
    const r = http.get({ host: "127.0.0.1", port: puerto, path: ruta, headers: { "x-clave": clave }, timeout: ms }, (res) => {
      let cuerpo = "";
      res.setEncoding("utf8");
      res.on("data", (c) => { cuerpo += c; if (cuerpo.length > 2e6) r.destroy(); });
      res.on("end", () => ok({ estado: res.statusCode, cuerpo }));
    });
    r.on("timeout", () => r.destroy(new Error("tardó demasiado")));
    r.on("error", no);
  });
}
async function esperarMotor(ms = 90000) {
  const hasta = Date.now() + ms;
  while (Date.now() < hasta) {
    if (!motor) throw new Error("El motor se cerró al arrancar.");
    try {
      if ((await pedir("/", 1500)).estado === 200) return;
    } catch {
      // Todavía no escucha.
    }
    await new Promise((r) => setTimeout(r, 400));
  }
  throw new Error("El motor no arrancó a tiempo.");
}
/** ffmpeg y ffprobe (stickers con audio, videos): vienen dentro del instalador. */
function binario(paquete) {
  try {
    let ruta = require(paquete);
    if (typeof ruta === "object") ruta = ruta.path;
    return ruta ? ruta.replace("app.asar", "app.asar.unpacked") : "";
  } catch {
    return "";
  }
}

// ---------------------------------------------------------------- el motor
function lanzarMotor() {
  const env = {
    ...process.env,
    ELECTRON_RUN_AS_NODE: "1",
    DIR_DATOS: DATOS,
    PUERTO: String(puerto),
    ANFITRION: "127.0.0.1",
    PANEL_CLAVE: clave,
    STICKERS_TEMP: path.join(app.getPath("temp"), "mi-doble-stickers")
  };
  const ffmpeg = binario("ffmpeg-static");
  const ffprobe = binario("ffprobe-static");
  if (ffmpeg) env.FFMPEG_PATH = ffmpeg;
  if (ffprobe) env.FFPROBE_PATH = ffprobe;
  // La clave no se anota nunca en el registro.
  anotar(`Arranca el motor en el puerto ${puerto} (ffmpeg: ${ffmpeg ? "sí" : "no"})`);
  const hijo = spawn(process.execPath, [path.join(MOTOR, "src", "movil.js")], { cwd: MOTOR, env, stdio: ["ignore", "pipe", "pipe", "ipc"], windowsHide: true });
  const limpiar = (t) => String(t).split(clave).join("•••");
  hijo.stdout.on("data", (d) => anotar(limpiar(d).trimEnd()));
  hijo.stderr.on("data", (d) => anotar(limpiar(d).trimEnd()));
  hijo.on("exit", (codigo, senal) => {
    anotar(`El motor terminó (código ${codigo}, señal ${senal})`);
    if (motor === hijo) motor = null;
    if (saliendo) return;
    // Se cayó: se levanta solo, pero si se cae 5 veces en un minuto algo anda mal.
    reinicios = reinicios.filter((t) => Date.now() - t < 60000);
    reinicios.push(Date.now());
    if (reinicios.length > 5) {
      fallar("Mi Doble se cerró varias veces", new Error("El motor se cerró 5 veces en un minuto."));
      return;
    }
    setTimeout(() => {
      if (saliendo) return;
      motor = lanzarMotor();
      esperarMotor().then(() => ventana?.reload()).catch((err) => anotar(`No volvió: ${err.message}`));
    }, 3000);
  });
  return hijo;
}
function apagarMotor() {
  return new Promise((ok) => {
    const hijo = motor;
    if (!hijo) return ok();
    const corte = setTimeout(() => { try { hijo.kill(); } catch {} ok(); }, 4000);
    hijo.once("exit", () => { clearTimeout(corte); ok(); });
    // Le pide que guarde todo y se cierre (en Windows matarlo de una perdería lo último).
    try {
      hijo.send("apagar");
    } catch {
      try { hijo.kill(); } catch {}
    }
  });
}

// ---------------------------------------------------------------- ventana y bandeja
const base = () => `http://127.0.0.1:${puerto}`;
function crearVentana() {
  ventana = new BrowserWindow({
    width: 1120,
    height: 820,
    minWidth: 380,
    minHeight: 560,
    show: false,
    title: NOMBRE,
    icon: path.join(ICONOS, "icono.png"),
    backgroundColor: "#1C2230",
    autoHideMenuBar: true,
    webPreferences: { contextIsolation: true, sandbox: true, nodeIntegration: false, spellcheck: false }
  });
  ventana.removeMenu();
  // El panel es lo único que se abre acá; los enlaces de afuera van al navegador.
  ventana.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https:\/\//.test(url)) shell.openExternal(url);
    return { action: "deny" };
  });
  ventana.webContents.on("will-navigate", (ev, url) => {
    if (url.startsWith(base() + "/")) return;
    ev.preventDefault();
    if (/^https:\/\//.test(url)) shell.openExternal(url);
  });
  ventana.webContents.on("will-attach-webview", (ev) => ev.preventDefault());
  ventana.webContents.session.setPermissionRequestHandler((_wc, permiso, responder) => responder(permiso === "clipboard-sanitized-write" || permiso === "notifications"));
  ventana.on("page-title-updated", (ev) => { ev.preventDefault(); ventana.setTitle(NOMBRE); });
  ventana.on("close", (ev) => {
    if (saliendo) return;
    ev.preventDefault();
    ventana.hide();
    if (!avisoBandejaMostrado && Notification.isSupported()) {
      avisoBandejaMostrado = true;
      new Notification({ title: "Mi Doble sigue funcionando", body: "Está al lado del reloj y sigue contestando. Para cerrarla del todo: clic derecho en el ícono, «Salir».", icon: path.join(ICONOS, "icono.png") }).show();
    }
  });
  ventana.once("ready-to-show", () => { if (!OCULTO) ventana.show(); });
  ventana.loadFile(path.join(__dirname, "cargando.html"));
}
/** Muestra la ventana; `chat` abre ese chat (el panel lo lee del fragmento, sin recargar). */
function mostrar(chat = "") {
  if (!ventana) return;
  if (chat && puerto) ventana.loadURL(`${base()}/#clave=${encodeURIComponent(clave)}&chat=${encodeURIComponent(chat)}`);
  if (ventana.isMinimized()) ventana.restore();
  ventana.show();
  ventana.focus();
}
function crearBandeja() {
  try {
    const img = nativeImage.createFromPath(path.join(ICONOS, process.platform === "win32" ? "bandeja.png" : "bandeja@2x.png"));
    bandeja = new Tray(img.isEmpty() ? nativeImage.createFromPath(path.join(ICONOS, "icono.png")).resize({ width: 32 }) : img);
    bandeja.setToolTip(NOMBRE);
    bandeja.on("click", () => mostrar());
    pintarMenu();
  } catch (err) {
    anotar(`Sin ícono en la bandeja: ${err.message}`);
  }
}
function pintarMenu() {
  if (!bandeja) return;
  bandeja.setContextMenu(Menu.buildFromTemplate([
    { label: "Abrir Mi Doble", click: () => mostrar() },
    { type: "separator" },
    { label: "Abrir con la computadora", type: "checkbox", checked: arrancaSola(), click: (item) => { ponerArranque(item.checked); pintarMenu(); } },
    { label: "Ver el registro", click: () => shell.openPath(REGISTRO) },
    { type: "separator" },
    { label: "Salir (deja de contestar)", click: () => salir() }
  ]));
}

// ---------------------------------------------------------------- abrir con la computadora
// En Windows lo maneja el sistema; en Linux, un .desktop en ~/.config/autostart.
const AUTOSTART_LINUX = path.join(app.getPath("home"), ".config", "autostart", "mi-doble.desktop");
function arrancaSola() {
  if (process.platform === "linux") return fs.existsSync(AUTOSTART_LINUX);
  return app.getLoginItemSettings({ args: ["--oculto"] }).openAtLogin;
}
function ponerArranque(si) {
  try {
    if (process.platform === "linux") {
      if (!si) { fs.rmSync(AUTOSTART_LINUX, { force: true }); return; }
      const exe = process.env.APPIMAGE || process.execPath;
      fs.mkdirSync(path.dirname(AUTOSTART_LINUX), { recursive: true });
      fs.writeFileSync(AUTOSTART_LINUX, `[Desktop Entry]\nType=Application\nName=Mi Doble\nExec="${exe.replace(/"/g, '\\"')}" --oculto\nIcon=mi-doble\nX-GNOME-Autostart-enabled=true\nComment=Contesta tu WhatsApp como vos\n`);
      return;
    }
    app.setLoginItemSettings({ openAtLogin: si, args: ["--oculto"] });
  } catch (err) {
    anotar(`No se pudo cambiar el arranque: ${err.message}`);
  }
}

// ---------------------------------------------------------------- avisos → notificaciones
function revisarAvisos() {
  pedir(`/api/avisos?desde=${Math.max(0, ultimoAviso)}`).then(({ estado, cuerpo }) => {
    if (estado !== 200) return;
    const avisos = JSON.parse(cuerpo).avisos ?? [];
    // La primera vez solo se toma nota: lo viejo no se vuelve a avisar.
    if (ultimoAviso < 0) { ultimoAviso = avisos.reduce((m, a) => Math.max(m, a.id), 0); return; }
    for (const a of avisos.slice(-5)) {
      ultimoAviso = Math.max(ultimoAviso, a.id);
      if (!Notification.isSupported()) continue;
      const n = new Notification({ title: String(a.titulo ?? NOMBRE).slice(0, 120), body: String(a.texto ?? "").slice(0, 240), icon: path.join(ICONOS, "icono.png") });
      n.on("click", () => mostrar(a.chat && !String(a.chat).startsWith("frq:") ? String(a.chat) : ""));
      n.show();
    }
    if (avisos.length) ultimoAviso = Math.max(ultimoAviso, ...avisos.map((a) => a.id));
  }).catch(() => {
    // El motor se está reiniciando: se prueba en la próxima vuelta.
  }).finally(() => {
    relojAvisos = setTimeout(revisarAvisos, 5000);
  });
}

// ---------------------------------------------------------------- arranque y salida
async function arrancar() {
  app.setAppUserModelId("org.frecuencia.midoble");
  fs.mkdirSync(DATOS, { recursive: true });
  clave = claveDelPanel();
  crearVentana();
  crearBandeja();
  puerto = await puertoLibre(8791);
  motor = lanzarMotor();
  try {
    await esperarMotor();
  } catch (err) {
    fallar("Mi Doble no pudo arrancar", err);
    return;
  }
  ventana.loadURL(`${base()}/#clave=${encodeURIComponent(clave)}`);
  revisarAvisos();
}
async function salir() {
  if (saliendo) return;
  saliendo = true;
  clearTimeout(relojAvisos);
  await apagarMotor();
  bandeja?.destroy();
  app.exit(0);
}
app.on("before-quit", (ev) => {
  if (saliendo) return;
  ev.preventDefault();
  salir();
});
app.on("window-all-closed", () => {
  // Se queda en la bandeja.
});
