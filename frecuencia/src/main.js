// Frecuencia para la PC. La pantalla es la misma de frecuencia.org, asi que cada version nueva llega sola;
// lo de alrededor (avisos, llamadas, reloj, arranque) lo pone el sistema.
const { app, BrowserWindow, Tray, Menu, Notification, ipcMain, shell, session, nativeImage, desktopCapturer, screen, dialog } = require('electron');
const path = require('path'), fs = require('fs');
const CASA = 'https://frecuencia.org', WIN = process.platform === 'win32';
const icono = n => path.join(__dirname, '..', 'iconos', n);
let ventana, bandeja, timbre, saliendo = false, avisos = new Set(), sinLeer = 0;

if (!app.requestSingleInstanceLock()) app.quit();
app.setAppUserModelId('org.frecuencia.escritorio');
// El llavero de KDE puede dejar el arranque esperando casi un minuto, y aqui no guarda nada: la sesion de Frecuencia vive en la pagina, igual que en el navegador
if (process.platform === 'linux') app.commandLine.appendSwitch('password-store', 'basic');

// Ajustes propios de la PC. Se escribe a un lado y se cambia de nombre, para que un corte de luz no deje el archivo a medias.
const ARCHIVO = () => path.join(app.getPath('userData'), 'pc.json');
let ajustes = { ancho: 1180, alto: 780, maxima: false, avisos: true, yaExplico: false };
const lee = () => { try { ajustes = { ...ajustes, ...JSON.parse(fs.readFileSync(ARCHIVO(), 'utf8')) }; } catch { /* la primera vez no existe */ } };
const guarda = () => { try { fs.writeFileSync(ARCHIVO() + '.n', JSON.stringify(ajustes)); fs.renameSync(ARCHIVO() + '.n', ARCHIVO()); } catch (e) { console.error('No pude guardar los ajustes:', e.message); } };

const deCasa = u => { try { return new URL(u).origin === CASA; } catch { return false; } };
const afuera = u => { try { if (['https:', 'http:', 'mailto:', 'tel:'].includes(new URL(u).protocol)) shell.openExternal(u); } catch { /* direccion rota */ } };
const aLaVista = () => !!ventana && ventana.isVisible() && !ventana.isMinimized();

// ---- Arranque con la PC
const autoLinux = () => path.join(app.getPath('appData'), 'autostart', 'frecuencia.desktop');
const programa = () => process.env.APPIMAGE || process.execPath;
const arrancaSola = () => WIN ? app.getLoginItemSettings({ args: ['--oculta'] }).openAtLogin : fs.existsSync(autoLinux());
function ponArranque(si) {
  if (WIN) return app.setLoginItemSettings({ openAtLogin: si, args: ['--oculta'] });
  try {
    if (!si) return fs.rmSync(autoLinux(), { force: true });
    fs.mkdirSync(path.dirname(autoLinux()), { recursive: true });
    fs.writeFileSync(autoLinux(), `[Desktop Entry]\nType=Application\nName=Frecuencia\nIcon=frecuencia\nExec="${programa()}" --ozone-platform=x11 --oculta\nX-GNOME-Autostart-enabled=true\n`);
  } catch (e) { dialog.showErrorBox('Frecuencia', 'No pude cambiar el arranque: ' + e.message); }
}

// ---- Ventana
function muestra() { if (!ventana) return abre(true); if (ventana.isMinimized()) ventana.restore(); ventana.show(); ventana.focus(); }
function abre(visible) {
  const area = screen.getPrimaryDisplay().workAreaSize;
  ventana = new BrowserWindow({
    width: Math.min(ajustes.ancho, area.width), height: Math.min(ajustes.alto, area.height), minWidth: 380, minHeight: 560, show: false, title: 'Frecuencia', icon: icono('icono.png'), backgroundColor: '#0B0E14', autoHideMenuBar: true,
    // Sin freno en segundo plano: si no, el sistema duerme la conexion y las llamadas llegan tarde
    webPreferences: { preload: path.join(__dirname, 'puente.js'), contextIsolation: true, sandbox: true, nodeIntegration: false, backgroundThrottling: false, spellcheck: true },
  });
  ventana.setMenuBarVisibility(false); if (ajustes.maxima) ventana.maximize();
  const w = ventana.webContents;
  if (visible) ventana.show();   // sin esperar a la pagina: en Linux la señal de «lista» puede no llegar nunca con la ventana escondida
  for (const e of ['resize', 'maximize', 'unmaximize']) ventana.on(e, () => { ajustes.maxima = ventana.isMaximized(); if (!ajustes.maxima && !ventana.isFullScreen()) [ajustes.ancho, ajustes.alto] = ventana.getSize(); });
  const cuenta = () => w.isDestroyed() || w.send('pc:vista', aLaVista());
  for (const e of ['show', 'hide', 'minimize', 'restore']) ventana.on(e, cuenta);
  ventana.on('focus', () => { ventana.flashFrame(false); for (const a of avisos) a.close(); avisos.clear(); });
  ventana.on('close', e => {
    guarda(); if (saliendo) return; e.preventDefault(); if (ventana.isFullScreen()) ventana.setFullScreen(false); ventana.hide();
    if (!ajustes.yaExplico) { ajustes.yaExplico = true; guarda(); avisa({ titulo: 'Frecuencia sigue abierta', cuerpo: 'Así te llegan los mensajes y las llamadas. Está al lado del reloj; desde ahí puedes salir.' }, true); }
  });
  ventana.on('page-title-updated', e => { e.preventDefault(); });
  w.on('did-finish-load', cuenta);

  // Solo frecuencia.org vive aqui adentro. Lo demas se abre en el navegador.
  const cuida = (e, u) => { if (deCasa(u) || u.startsWith('file:')) return; e.preventDefault(); if (/\/auth\/v1\/authorize/.test(u)) return dialog.showMessageBox(ventana, { type: 'info', title: 'Frecuencia', message: 'En la PC entra con tu usuario, número o correo y tu contraseña.', detail: 'Google y otros proveedores no permiten iniciar sesión dentro de una app de escritorio.' }); afuera(u); };
  w.on('will-navigate', (e, u) => cuida(e, u)); w.on('will-redirect', (e, u, igual, principal) => { if (principal) cuida(e, u); });
  w.setWindowOpenHandler(({ url }) => {
    if (url === '' || url === 'about:blank' || url.startsWith('blob:' + CASA)) return { action: 'allow', overrideBrowserWindowOptions: { show: false, autoHideMenuBar: true, icon: icono('icono.png'), backgroundColor: '#0B0E14', webPreferences: { preload: undefined, sandbox: true, contextIsolation: true, nodeIntegration: false } } };
    if (deCasa(url)) { w.loadURL(url); return { action: 'deny' }; }
    afuera(url); return { action: 'deny' };
  });
  // La web abre primero una ventana vacia y despues le dice a donde ir: si es un archivo se muestra, si es otra pagina va al navegador
  w.on('did-create-window', (hija, { url }) => {
    const tope = setTimeout(() => { if (!hija.isDestroyed() && !hija.isVisible()) hija.close(); }, 30000); hija.on('closed', () => clearTimeout(tope));
    const ve = (e, u) => { if (u.startsWith('blob:' + CASA)) return hija.show(); e?.preventDefault(); if (u !== 'about:blank') { afuera(u); setImmediate(() => hija.isDestroyed() || hija.close()); } };
    if (url.startsWith('blob:')) hija.show(); hija.webContents.on('will-navigate', ve); hija.webContents.setWindowOpenHandler(({ url }) => { afuera(url); return { action: 'deny' }; });
  });
  // Sin internet: pantalla propia, que vuelve a intentar sola
  w.on('did-fail-load', (e, codigo, dice, u, principal) => { if (principal && codigo !== -3 && !u.startsWith('file:')) w.loadFile(path.join(__dirname, 'sin-internet.html')); });
  w.on('render-process-gone', (e, d) => { if (d.reason !== 'clean-exit') setTimeout(() => w.isDestroyed() || w.loadURL(CASA + '/'), 1200); });
  w.on('before-input-event', (e, t) => { if (t.type !== 'keyDown') return; const c = t.control || t.meta; if (t.key === 'F11') { ventana.setFullScreen(!ventana.isFullScreen()); e.preventDefault(); } else if (t.key === 'F5' || (c && t.key.toLowerCase() === 'r')) { w.loadURL(CASA + '/'); e.preventDefault(); } else if (c && t.key.toLowerCase() === 'q') sal(); });
  w.on('context-menu', (e, p) => {
    const m = [...p.dictionarySuggestions.map(s => ({ label: s, click: () => w.replaceMisspelling(s) }))]; if (m.length) m.push({ type: 'separator' });
    if (p.isEditable) m.push({ label: 'Cortar', role: 'cut', enabled: p.editFlags.canCut }, { label: 'Copiar', role: 'copy', enabled: p.editFlags.canCopy }, { label: 'Pegar', role: 'paste', enabled: p.editFlags.canPaste }, { label: 'Seleccionar todo', role: 'selectAll' });
    else if (p.selectionText.trim()) m.push({ label: 'Copiar', role: 'copy' }); if (p.linkURL && !deCasa(p.linkURL)) m.push({ label: 'Abrir en el navegador', click: () => afuera(p.linkURL) });
    if (m.length) Menu.buildFromTemplate(m).popup({ window: ventana });
  });
  w.loadURL(CASA + '/');
}
function sal() { saliendo = true; guarda(); app.quit(); }

// ---- Avisos
function avisa(d, siempre) {
  if ((!ajustes.avisos && !siempre) || !Notification.isSupported()) return;
  const n = new Notification({ title: String(d.titulo || 'Frecuencia').slice(0, 80), body: String(d.cuerpo || '').slice(0, 240), icon: icono('icono.png'), urgency: 'normal' });
  avisos.add(n); n.on('close', () => avisos.delete(n)); n.on('click', () => { avisos.delete(n); muestra(); if (d.sala || d.ir) ventana.webContents.send('pc:abre', { sala: d.sala, ir: d.ir }); }); n.show();
  if (ventana && !ventana.isFocused() && ventana.isVisible()) ventana.flashFrame(true);
}
function cuentaNueva(n) {
  sinLeer = Math.max(0, Math.min(9999, Math.trunc(Number(n)) || 0)); const punto = sinLeer > 0;
  bandeja?.setImage(icono(punto ? 'bandeja-punto.png' : 'bandeja.png')); bandeja?.setToolTip(punto ? `Frecuencia: ${sinLeer} sin leer` : 'Frecuencia');
  if (WIN) ventana?.setOverlayIcon(punto ? nativeImage.createFromPath(icono(`n${Math.min(sinLeer, 10)}.png`)) : null, punto ? `${sinLeer} sin leer` : ''); else app.setBadgeCount(sinLeer);
}

// ---- Llamada entrante: una tarjeta propia encima de todo, igual en Windows y en Linux
function suena(d) {
  cuelgaTimbre(); if (ventana?.isFocused()) return; const a = screen.getDisplayNearestPoint(screen.getCursorScreenPoint()).workArea, an = 360, al = 176;
  timbre = new BrowserWindow({ width: an, height: al, x: a.x + a.width - an - 18, y: a.y + a.height - al - 18, frame: false, resizable: false, minimizable: false, maximizable: false, fullscreenable: false, skipTaskbar: true, show: false, title: 'Llamada de Frecuencia', backgroundColor: '#0B0E14', webPreferences: { preload: path.join(__dirname, 'timbre-puente.js'), sandbox: true, contextIsolation: true, backgroundThrottling: false } });
  timbre.setAlwaysOnTop(true, 'screen-saver'); timbre.setVisibleOnAllWorkspaces(true, { visibleOnFullScreen: true }); timbre.loadFile(path.join(__dirname, 'timbre.html'), { query: { nombre: String(d.nombre || 'Alguien').slice(0, 60), video: d.video ? '1' : '', grupo: d.grupo ? '1' : '' } });
  const esta = timbre; esta.webContents.once('did-finish-load', () => { if (!esta.isDestroyed()) { esta.showInactive(); esta.moveTop(); } }); esta.on('closed', () => { if (timbre === esta) timbre = null; }); ventana?.flashFrame(true);
}
function cuelgaTimbre() { if (timbre && !timbre.isDestroyed()) timbre.close(); timbre = null; }

// Solo se escucha a nuestras propias ventanas
const mio = e => ventana && e.sender === ventana.webContents && deCasa(e.senderFrame?.url || '');
ipcMain.on('pc:aviso', (e, d) => { if (mio(e) && d && !(aLaVista() && ventana.isFocused())) avisa(d); });
ipcMain.on('pc:cuenta', (e, n) => { if (mio(e)) cuentaNueva(n); });
ipcMain.on('pc:llamada', (e, d) => { if (mio(e)) d ? suena(d) : cuelgaTimbre(); });
ipcMain.on('pc:reintenta', e => { if (ventana && e.sender === ventana.webContents) ventana.loadURL(CASA + '/'); });
ipcMain.on('timbre:toca', (e, que) => { if (!timbre || e.sender !== timbre.webContents) return; cuelgaTimbre(); if (que === 'responder') muestra(); if (que === 'responder' || que === 'rechazar') ventana?.webContents.send('pc:llamada', que); });

// ---- Compartir pantalla: se elige cual, nunca se comparte sin preguntar
function eligePantalla(fuentes) {
  return new Promise(listo => {
    const v = new BrowserWindow({ parent: ventana, modal: true, width: 760, height: 560, resizable: false, minimizable: false, autoHideMenuBar: true, title: 'Compartir pantalla', backgroundColor: '#0B0E14', webPreferences: { preload: path.join(__dirname, 'timbre-puente.js'), sandbox: true, contextIsolation: true } });
    let elegida = null; const oye = (e, id) => { if (e.sender === v.webContents) { elegida = fuentes.find(f => f.id === id) || null; v.close(); } }; ipcMain.on('pantalla:elige', oye);
    v.on('closed', () => { ipcMain.off('pantalla:elige', oye); listo(elegida); }); v.webContents.once('did-finish-load', () => v.webContents.send('pantalla:hay', fuentes.map(f => ({ id: f.id, nombre: f.name, foto: f.thumbnail.toDataURL() })))); v.loadFile(path.join(__dirname, 'pantalla.html'));
  });
}
function permisos() {
  const s = session.defaultSession, si = new Set(['media', 'notifications', 'fullscreen', 'clipboard-sanitized-write', 'clipboard-read', 'speaker-selection', 'screen-wake-lock', 'geolocation', 'display-capture', 'pointerLock']);
  s.setPermissionRequestHandler((w, p, ok, d) => ok(w === ventana?.webContents && deCasa(d.requestingUrl || w.getURL()) && si.has(p)));
  s.setPermissionCheckHandler((w, p, origen) => deCasa(origen) && si.has(p));
  s.setDisplayMediaRequestHandler(async (r, da) => { try { const f = await desktopCapturer.getSources({ types: ['screen', 'window'], thumbnailSize: { width: 320, height: 200 } }); const x = f.length === 1 ? f[0] : f.length ? await eligePantalla(f) : null; da(x ? { video: x } : {}); } catch { da({}); } });
  s.setSpellCheckerLanguages(['es']);
}
function pinta() {
  bandeja.setContextMenu(Menu.buildFromTemplate([
    { label: 'Abrir Frecuencia', click: muestra }, { type: 'separator' },
    { label: 'Mostrar avisos', type: 'checkbox', checked: ajustes.avisos, click: i => { ajustes.avisos = i.checked; guarda(); } },
    { label: 'Abrir al prender la PC', type: 'checkbox', checked: arrancaSola(), click: i => { ponArranque(i.checked); setTimeout(pinta, 200); } },
    { type: 'separator' }, { label: 'Salir', click: sal }]));
}
app.on('second-instance', muestra); app.on('before-quit', () => { saliendo = true; }); app.on('window-all-closed', () => { if (saliendo) app.quit(); });
app.whenReady().then(() => {
  lee(); Menu.setApplicationMenu(null); permisos();
  try { bandeja = new Tray(icono('bandeja.png')); bandeja.setToolTip('Frecuencia'); bandeja.on('click', () => aLaVista() && ventana.isFocused() ? ventana.hide() : muestra()); pinta(); } catch (e) { console.error('Sin lugar al lado del reloj:', e.message); }
  abre(!process.argv.includes('--oculta'));
});
