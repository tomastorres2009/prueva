const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('pc', { toca: q => ipcRenderer.send('timbre:toca', q), elige: id => ipcRenderer.send('pantalla:elige', id), alHaber: f => ipcRenderer.on('pantalla:hay', (e, d) => f(d)) });
