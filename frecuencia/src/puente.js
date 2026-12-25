// Une la pagina de Frecuencia con la PC. No le da a la pagina ningun poder: solo avisar, contar y contestar.
const { contextBridge, ipcRenderer } = require('electron');
if (location.protocol === 'file:') contextBridge.exposeInMainWorld('pc', { reintenta: () => ipcRenderer.send('pc:reintenta') });
else if (location.origin === 'https://frecuencia.org') {
  const oye = canal => f => { ipcRenderer.on(canal, (e, d) => f(d)); };
  contextBridge.executeInMainWorld({ func: enPagina, args: [{
    aviso: d => ipcRenderer.send('pc:aviso', d), cuenta: n => ipcRenderer.send('pc:cuenta', n), llamada: d => ipcRenderer.send('pc:llamada', d),
    alAbrir: oye('pc:abre'), alVer: oye('pc:vista'), alContestar: oye('pc:llamada'),
  }] });
}
// Corre dentro de la pagina, antes que su codigo
function enPagina(pc) {
  // La PC no tiene el push de los navegadores. Sin esto la web intentaria activarlo y mostraria un error; los avisos van por la conexion en vivo.
  try { delete window.PushManager; } catch { /* no estaba */ }
  // El numero de mensajes sin leer, tal como lo calcula Frecuencia
  try { Object.defineProperty(Navigator.prototype, 'setAppBadge', { configurable: true, value: async n => pc.cuenta(Number(n) || 0) }); Object.defineProperty(Navigator.prototype, 'clearAppBadge', { configurable: true, value: async () => pc.cuenta(0) }); } catch { /* sin contador */ }
  // Escondida al lado del reloj tiene que contar como «no la estoy viendo»: si no, marcaria como leido lo que nadie leyo
  let vista = true;
  Object.defineProperty(Document.prototype, 'hidden', { configurable: true, get: () => !vista }); Object.defineProperty(Document.prototype, 'visibilityState', { configurable: true, get: () => vista ? 'visible' : 'hidden' });
  pc.alVer(v => { if (v === vista) return; vista = v; document.dispatchEvent(new Event('visibilitychange', { bubbles: true })); });

  const yo = () => { try { for (let i = 0; i < localStorage.length; i++) { const v = localStorage.getItem(localStorage.key(i)); if (!v || !v.includes('refresh_token')) continue; const s = JSON.parse(v), u = (s?.currentSession || s)?.user?.id; if (u) return u; } } catch { /* sin sesion */ } return ''; };
  // Chats silenciados: la misma consulta que hace la app del celular, con la sesion que la pagina ya usa, y se recuerda un minuto
  const mudos = new Map(); let base = '', llaves = null; const real = window.fetch;
  window.fetch = function (que, como) {
    try { const u = String(que?.url || que), i = u.indexOf('/rest/v1/'); if (i > 0) { const h = new Headers(como?.headers || que?.headers); if (h.get('apikey') && h.get('authorization')) { base = u.slice(0, i); llaves = { apikey: h.get('apikey'), authorization: h.get('authorization') }; } if (u.includes('/chat_marcas') && como?.method && como.method !== 'GET') mudos.clear(); } } catch { /* no era para nosotros */ }
    return real.apply(this, arguments);
  };
  const mudo = async (sala, u) => {
    const m = mudos.get(sala); if (m && Date.now() - m.en < 60000) return m.si; let si = false;
    try { if (llaves && u) { const r = await real(`${base}/rest/v1/chat_marcas?select=silenciado_hasta&user_id=eq.${encodeURIComponent(u)}&room_id=eq.${encodeURIComponent(sala)}`, { headers: llaves }); const f = r.ok ? await r.json() : []; si = !!(f[0]?.silenciado_hasta && new Date(f[0].silenciado_hasta) > new Date()); } } catch { /* ante la duda, se avisa */ }
    mudos.set(sala, { si, en: Date.now() }); return si;
  };
  const QUE = { image: '📷 Foto', video: '🎥 Video', audio: '🎤 Mensaje de voz', file: '📄 Archivo', document: '📄 Archivo', gif: 'GIF', sticker: 'Sticker' }; const vistos = new Set();
  const llego = async m => {
    if (!m?.room_id || !m.id || vistos.has(m.id) || ['temporal', 'traduccion'].includes(m.type)) return; vistos.add(m.id); if (vistos.size > 500) vistos.delete(vistos.values().next().value);
    const u = yo(); if ((u && m.sender_id === u) || await mudo(m.room_id, u)) return;
    // Lo cifrado no se muestra fuera de la ventana
    const texto = !m.type || m.type === 'text' ? (m.encrypted ? 'Te mandó un mensaje' : String(m.content || 'Te mandó un mensaje')) : QUE[m.type] || 'Te mandó un mensaje';
    pc.aviso({ titulo: m.sender_name || 'Frecuencia', cuerpo: texto.slice(0, 240), sala: m.room_id });
  };
  document.addEventListener('frecuencia:mensaje-en-otra-sala', e => llego(e.detail)); document.addEventListener('frecuencia:mensaje-nuevo', e => llego(e.detail?.mensaje));
  document.addEventListener('frecuencia:notificacion', e => pc.aviso({ titulo: String(e.detail?.titulo || 'Frecuencia'), cuerpo: String(e.detail?.cuerpo || ''), ir: 'avisos' }));
  document.addEventListener('frecuencia:llamada-entrante', e => {
    const d = e.detail || {}, capa = document.getElementById('incomingCallOverlay'); pc.llamada({ nombre: String(d.fromName || 'Alguien'), video: !!d.video, grupo: !!d.grupo });
    if (capa) { const o = new MutationObserver(() => { if (!capa.classList.contains('on')) { o.disconnect(); pc.llamada(null); } }); o.observe(capa, { attributes: true, attributeFilter: ['class'] }); }
  });
  pc.alContestar(que => document.getElementById(que === 'responder' ? 'incomingAcceptBtn' : 'incomingRejectBtn')?.click());
  // Abrir el chat del aviso con la misma puerta que usan las notificaciones de la web
  pc.alAbrir(d => navigator.serviceWorker?.dispatchEvent(new MessageEvent('message', { data: { tipo: 'abrir-sala', ...(d.sala ? { sala: String(d.sala) } : { ir: String(d.ir || '') }) } })));
}
