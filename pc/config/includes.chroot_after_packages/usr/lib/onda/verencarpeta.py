#!/usr/bin/python3
"""«Ver en la carpeta» de Chrome, Firefox y las demas apps (org.freedesktop.FileManager1): abre Archivos con eso marcado."""
import subprocess, urllib.parse
import dbus, dbus.service
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib


def rutas(l): return [urllib.parse.unquote(u.path) for x in l if (u := urllib.parse.urlparse(str(x))).scheme == "file"][:200]
def abre(*a): subprocess.Popen(["onda-archivos", *a], stdin=subprocess.DEVNULL, start_new_session=True); GLib.timeout_add_seconds(20, cierra.quit)


class S(dbus.service.Object):
    @dbus.service.method("org.freedesktop.FileManager1", in_signature="ass")
    def ShowItems(self, l, s):
        if r := rutas(l): abre("elige", *r)
    @dbus.service.method("org.freedesktop.FileManager1", in_signature="ass")
    def ShowFolders(self, l, s):
        for r in rutas(l)[:8]: abre(r)
    @dbus.service.method("org.freedesktop.FileManager1", in_signature="ass")
    def ShowItemProperties(self, l, s): self.ShowItems(l, s)


DBusGMainLoop(set_as_default=True); cierra = GLib.MainLoop()
b = dbus.SessionBus(); n = dbus.service.BusName("org.freedesktop.FileManager1", b, do_not_queue=True); S(b, "/org/freedesktop/FileManager1")
cierra.run()
