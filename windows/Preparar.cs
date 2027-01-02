// Preparar Onda: pasa la ISO de Onda a una USB desde Windows, sin terminal.
// Se compila con el .NET que ya trae Windows 10 y 11, asi que no hay que instalar nada.
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.IO;
using System.Linq;
using System.Management;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Windows.Forms;
using Microsoft.Win32.SafeHandles;

[assembly: AssemblyTitle("Preparar Onda")]
[assembly: AssemblyProduct("Onda")]
[assembly: AssemblyCompany("Tomás Torres")]
[assembly: AssemblyVersion("1.2.0.0")]

class Aviso : Exception { public Aviso(string t) : base(t) { } }
// Faltan pedazos, pero los que sí están se pueden ir revisando: así se sabe de una vez cuáles hay que bajar
class Faltan : Aviso { public readonly List<Imagen> Hay; public Faltan(string t, List<Imagen> hay) : base(t) { Hay = hay; } }

// Varios archivos leídos como si fueran uno solo, sin juntarlos en el disco: así no hacen falta otros 7 GB libres.
class Trozos : Stream
{
    readonly List<Imagen> l; readonly long total; long pos; FileStream f; int cual = -1; long ini;
    public Trozos(List<Imagen> partes) { l = partes; total = l.Sum(p => p.Largo); }
    public override int Read(byte[] b, int desde, int n)
    {
        if (pos >= total || n == 0) return 0;
        if (cual < 0 || pos < ini || pos >= ini + l[cual].Largo)
        {
            if (f != null) f.Dispose(); cual = 0; ini = 0; while (pos >= ini + l[cual].Largo) ini += l[cual++].Largo;
            f = new FileStream(l[cual].Ruta, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 16, FileOptions.SequentialScan);
        }
        f.Position = l[cual].Desde + pos - ini; int k = f.Read(b, desde, (int)Math.Min(n, ini + l[cual].Largo - pos)); pos += k; return k;
    }
    public override long Seek(long d, SeekOrigin o) { pos = d + (o == SeekOrigin.Current ? pos : o == SeekOrigin.End ? total : 0); return pos; }
    public override long Position { get { return pos; } set { pos = value; } }
    public override long Length { get { return total; } }
    public override bool CanRead { get { return true; } }
    public override bool CanSeek { get { return true; } }
    public override bool CanWrite { get { return false; } }
    public override void Flush() { }
    public override void SetLength(long n) { throw new NotSupportedException(); }
    public override void Write(byte[] b, int d, int n) { throw new NotSupportedException(); }
    protected override void Dispose(bool si) { if (si && f != null) f.Dispose(); base.Dispose(si); }
}

// La imagen: un .iso suelto, el .zip tal como lo baja GitHub (guardado sin comprimir), que se lee por dentro sin copiarlo,
// o los pedazos «onda-0.20-parte-03-de-15.zip», que se buscan solos en la carpeta del que se eligió.
class Imagen
{
    public string Ruta, Nombre, Huella, Entera; public int Cual; public long Desde, Largo; public List<Imagen> Partes;
    static readonly Regex Pedazo = new Regex(@"^(.+)-parte-(\d+)-de-(\d+)[^\\/]*\.zip$", RegexOptions.IgnoreCase);   // lo de antes de .zip puede traer « (1)» si se bajó dos veces
    public static bool EsPedazo(string ruta) { return Pedazo.IsMatch(Path.GetFileName(ruta)); }
    public Stream Flujo() { return Partes != null ? (Stream)new Trozos(Partes) : new FileStream(Ruta, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 16, FileOptions.SequentialScan); }
    // Si la suma no da, dice todos los pedazos que hay que repetir, no solo el primero: bajar uno puede tomar una hora.
    public void Comprueba(string suma, Func<bool> sigue, Action<double> va = null)
    {
        if (Huella == null || Huella == suma) return;
        if (Partes != null) { var malos = Danados(Partes, sigue, va ?? (p => { })); if (malos.Count > 0) throw new Aviso(Repite(malos) + " No se tocó nada."); }
        throw new Aviso("La descarga llegó dañada. Vuelve a bajarla. No se tocó nada.");
    }
    public static List<int> Danados(List<Imagen> partes, Func<bool> sigue, Action<double> va)
    {
        var malos = new List<int>(); double total = Math.Max(1, partes.Sum(p => p.Largo)), van = 0;
        foreach (var x in partes)
        {
            bool bien; try { using (var f = x.Flujo()) bien = x.Huella == null || x.Huella == Trabajo.Suma(f, x.Desde, x.Largo, p => va((van + p * x.Largo) / total), sigue); } catch (IOException) { bien = false; }   // un disco que no lo deja leer también es motivo para repetirlo
            if (!bien) malos.Add(x.Cual); van += x.Largo;
        }
        return malos;
    }
    public static string Repite(List<int> l) { return l.Count == 1 ? "El pedazo " + l[0] + " llegó dañado. Bórralo y baja solo ese otra vez." : "Los pedazos " + Lista(l) + " llegaron dañados. Bórralos y baja solo esos otra vez."; }
    static string Lista(List<int> l) { return l.Count == 1 ? l[0].ToString() : string.Join(", ", l.Take(l.Count - 1)) + " y " + l[l.Count - 1]; }
    static Imagen Junta(string ruta)
    {
        var m = Pedazo.Match(Path.GetFileName(ruta)); int de = int.Parse(m.Groups[3].Value); if (de < 1 || de > 99) throw new Aviso("Ese archivo no es de Onda.");
        var r = new Imagen { Ruta = ruta, Partes = new List<Imagen>() }; var faltan = new List<int>(); var malos = new List<int>();
        var hay = Directory.GetFiles(Path.GetDirectoryName(Path.GetFullPath(ruta)), "*.zip").Select(x => new { x, k = Pedazo.Match(Path.GetFileName(x)) }).Where(x => x.k.Success && x.k.Groups[1].Value.Equals(m.Groups[1].Value, StringComparison.OrdinalIgnoreCase) && int.Parse(x.k.Groups[3].Value) == de).ToList();
        for (int i = 1; i <= de; i++)
        {
            Imagen p = null; var estos = hay.Where(x => int.Parse(x.k.Groups[2].Value) == i).Select(x => x.x).OrderByDescending(File.GetLastWriteTime).ToList();
            foreach (var x in estos) try { var q = new Imagen { Ruta = x }; using (var f = new FileStream(x, FileMode.Open, FileAccess.Read, FileShare.Read)) q.DeZip(f); p = q; break; } catch (Aviso) { } catch (IOException) { }
            if (p != null) { p.Cual = i; r.Partes.Add(p); } else (estos.Count > 0 ? malos : faltan).Add(i);
        }
        if (malos.Count > 0) throw new Faltan((malos.Count == 1 ? "El pedazo " + malos[0] + " quedó a medias. Bórralo y bájalo" : "Los pedazos " + Lista(malos) + " quedaron a medias. Bórralos y bájalos") + " otra vez." + (faltan.Count > 0 ? " También " + (faltan.Count == 1 ? "falta el " : "faltan ") + Lista(faltan) + "." : ""), r.Partes);
        if (faltan.Count > 0) throw new Faltan((faltan.Count == 1 ? "Falta el pedazo " + faltan[0] + ". Ponlo" : "Faltan los pedazos " + Lista(faltan) + ". Ponlos") + " en la misma carpeta y toca Buscar otra vez.", r.Partes);
        r.Largo = r.Partes.Sum(p => p.Largo); r.Huella = r.Partes.Select(p => p.Entera).FirstOrDefault(h => h != null); r.Nombre = m.Groups[1].Value + ".iso"; return r;
    }
    public static Imagen Abre(string ruta)
    {
        var r = EsPedazo(ruta) ? Junta(ruta) : new Imagen { Ruta = ruta, Nombre = Path.GetFileName(ruta) };
        using (var f = r.Flujo())
        {
            if (r.Partes != null) { } else if (ruta.EndsWith(".zip", StringComparison.OrdinalIgnoreCase)) r.DeZip((FileStream)f); else r.Largo = f.Length;
            var m = new byte[6]; f.Seek(r.Desde + 32768, SeekOrigin.Begin);
            if (r.Largo < 40000 || f.Read(m, 0, 6) != 6 || Encoding.ASCII.GetString(m, 1, 5) != "CD001") throw new Aviso("Ese archivo no es la imagen de Onda, o la descarga quedó a medias.");
            f.Seek(r.Desde + 510, SeekOrigin.Begin); if (f.ReadByte() != 0x55 || f.ReadByte() != 0xAA) throw new Aviso("Esa imagen no sirve para una USB.");
        }
        if (r.Largo % 512 != 0) throw new Aviso("La imagen está incompleta. Vuelve a descargarla.");
        return r;
    }
    void DeZip(FileStream f)
    {
        // El indice del zip esta al final. Con archivos de mas de 4 GB los tamaños van en el campo zip64.
        int n = (int)Math.Min(66000, f.Length); var b = new byte[n]; f.Seek(-n, SeekOrigin.End); Lee(f, b);
        int p = n - 22; while (p >= 0 && BitConverter.ToUInt32(b, p) != 0x06054b50) p--;
        if (p < 0) throw new Aviso("El archivo quedó a medias. Vuelve a descargarlo.");
        long cuantos = BitConverter.ToUInt16(b, p + 10), donde = BitConverter.ToUInt32(b, p + 16);
        if ((donde == 0xffffffff || cuantos == 0xffff) && p >= 20 && BitConverter.ToUInt32(b, p - 20) == 0x07064b50)
        { var z = new byte[56]; f.Seek((long)BitConverter.ToUInt64(b, p - 12), SeekOrigin.Begin); Lee(f, z); cuantos = (long)BitConverter.ToUInt64(z, 32); donde = (long)BitConverter.ToUInt64(z, 48); }
        if (cuantos > 50) throw new Aviso("Ese zip no es el de Onda.");
        for (long i = 0; i < cuantos; i++)
        {
            var c = new byte[46]; f.Seek(donde, SeekOrigin.Begin); Lee(f, c); if (BitConverter.ToUInt32(c, 0) != 0x02014b50) throw new Aviso("Ese zip está dañado.");
            int ln = BitConverter.ToUInt16(c, 28), le = BitConverter.ToUInt16(c, 30), lc = BitConverter.ToUInt16(c, 32); var nom = new byte[ln]; Lee(f, nom); var ex = new byte[le]; Lee(f, ex);
            string nombre = Encoding.UTF8.GetString(nom); long pesa = BitConverter.ToUInt32(c, 24), guardado = BitConverter.ToUInt32(c, 20), cab = BitConverter.ToUInt32(c, 42);
            for (int q = 0; q + 4 <= le;) { int id = BitConverter.ToUInt16(ex, q), t = BitConverter.ToUInt16(ex, q + 2), k = q + 4;
                if (id == 1) { if (pesa == 0xffffffff) { pesa = BitConverter.ToInt64(ex, k); k += 8; } if (guardado == 0xffffffff) { guardado = BitConverter.ToInt64(ex, k); k += 8; } if (cab == 0xffffffff) cab = BitConverter.ToInt64(ex, k); }
                q += 4 + t; }
            var h = new byte[30]; f.Seek(cab, SeekOrigin.Begin); Lee(f, h); long ini = cab + 30 + BitConverter.ToUInt16(h, 26) + BitConverter.ToUInt16(h, 28);
            if (nombre.EndsWith(".iso", StringComparison.OrdinalIgnoreCase) || nombre.EndsWith(".parte", StringComparison.OrdinalIgnoreCase))
            { if (BitConverter.ToUInt16(c, 10) != 0) throw new Aviso("Descomprime primero el zip y elige el archivo .iso."); Nombre = Path.GetFileName(nombre); Desde = ini; Largo = pesa; if (ini + pesa > f.Length) throw new Aviso("La descarga quedó a medias."); }
            else if (nombre.EndsWith(".sha256", StringComparison.OrdinalIgnoreCase) && BitConverter.ToUInt16(c, 10) == 0 && pesa >= 64 && pesa < 1000) { var s = new byte[64]; f.Seek(ini, SeekOrigin.Begin); Lee(f, s); string h64 = Encoding.ASCII.GetString(s).ToLowerInvariant(); if (nombre.EndsWith(".iso.sha256", StringComparison.OrdinalIgnoreCase)) { Entera = h64; if (Huella == null) Huella = h64; } else Huella = h64; }
            donde += 46 + ln + le + lc;
        }
        if (Largo == 0) throw new Aviso("Dentro de ese zip no está la imagen de Onda.");
    }
    static void Lee(Stream f, byte[] b) { int n = 0, k; while (n < b.Length && (k = f.Read(b, n, b.Length - n)) > 0) n += k; if (n < b.Length) throw new Aviso("El archivo quedó a medias. Vuelve a descargarlo."); }
}

// Una PC que solo tiene NVIDIA no muestra bien Onda con Secure Boot prendido: Linux no carga ese driver hasta que la placa lo acepte.
static class Grafica
{
    public static bool Seguro() { try { using (var k = Microsoft.Win32.Registry.LocalMachine.OpenSubKey(@"SYSTEM\CurrentControlSet\Control\SecureBoot\State")) return k != null && Convert.ToInt32(k.GetValue("UEFISecureBootEnabled", 0)) == 1; } catch (Exception) { return false; } }
    public static bool SoloNvidia()
    {
        try
        {
            bool nv = false, otra = false;
            using (var b = new ManagementObjectSearcher("SELECT PNPDeviceID FROM Win32_VideoController")) foreach (ManagementObject o in b.Get()) { string s = Convert.ToString(o["PNPDeviceID"]).ToUpperInvariant(); if (s.Contains("VEN_10DE")) nv = true; else if (s.Contains("VEN_1002") || s.Contains("VEN_8086")) otra = true; }
            return nv && !otra;
        }
        catch (Exception) { return false; }
    }
    public static string Modelo() { try { using (var b = new ManagementObjectSearcher("SELECT Manufacturer, Model FROM Win32_ComputerSystem")) foreach (ManagementObject o in b.Get()) return Convert.ToString(o["Model"]).Split('_')[0].Trim(); } catch (Exception) { } return "Tu PC"; }
}
class Usb
{
    public uint Numero; public string Nombre, Id; public long Pesa; public ManagementObject Cual;
    public bool Grande { get { return Pesa > 270000000000L; } }
    public override string ToString() { return Nombre + "   " + (Pesa / 1000000000.0).ToString("0") + " GB" + (Grande ? "   (¿disco externo?)" : ""); }
    // Solo lo que va por USB o es tarjeta. El disco de Windows no aparece nunca en la lista.
    public static List<Usb> Todas()
    {
        var l = new List<Usb>(); bool prueba = Environment.GetEnvironmentVariable("ONDA_PRUEBA") == "disco-virtual";
        using (var s = new ManagementObjectSearcher(@"root\Microsoft\Windows\Storage", "SELECT * FROM MSFT_Disk"))
            foreach (ManagementObject d in s.Get())
            {
                int bus = Convert.ToInt32(d["BusType"]); bool sirve = bus == 7 || bus == 12 || bus == 13 || (prueba && bus == 15);
                if (!sirve || Convert.ToBoolean(d["IsBoot"]) || Convert.ToBoolean(d["IsSystem"])) continue;
                long t = Convert.ToInt64(d["Size"]); if (t < 1000000 || t > 2200000000000L) continue;
                l.Add(new Usb { Numero = Convert.ToUInt32(d["Number"]), Nombre = Convert.ToString(d["FriendlyName"]).Trim(), Id = Convert.ToString(d["UniqueId"]) + "|" + d["SerialNumber"], Pesa = t, Cual = d });
            }
        return l.OrderBy(u => u.Pesa).ToList();
    }
}

static class Trabajo
{
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)] static extern SafeFileHandle CreateFile(string n, uint a, uint s, IntPtr p, uint c, uint f, IntPtr t);
    [DllImport("kernel32.dll", SetLastError = true)] static extern bool DeviceIoControl(SafeFileHandle h, uint c, IntPtr i, uint il, IntPtr o, uint ol, out uint r, IntPtr v);
    [DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint e);
    const int B = 4 << 20;

    // dice(paso, parte de 0 a 1)
    public static void Haz(Imagen im, Usb usb, Action<string, double> dice, Func<bool> sigue)
    {
        if (usb.Pesa < im.Largo) throw new Aviso("La USB es muy chica: hacen falta " + Math.Ceiling(im.Largo / 1e9) + " GB.");
        SetThreadExecutionState(0x80000001);   // que la PC no se duerma a la mitad
        try
        {
            string suma;
            using (var f = im.Flujo())
            {
                dice("Revisando la descarga", 0); suma = Suma(f, im.Desde, im.Largo, p => dice("Revisando la descarga", p), sigue);
                im.Comprueba(suma, sigue, p => dice("Buscando qué pedazo se dañó", p));
                // Entre elegir y empezar pudieron cambiar la USB: se busca de nuevo y tiene que ser la misma.
                var ahora = Usb.Todas().FirstOrDefault(u => u.Numero == usb.Numero && u.Id == usb.Id && u.Pesa == usb.Pesa);
                if (ahora == null) throw new Aviso("Ya no veo esa USB. Conéctala otra vez.");
                dice("Preparando la USB", 0);
                try { ahora.Cual.InvokeMethod("Clear", new object[] { true, true, false, false }); } catch (ManagementException) { }   // si ya estaba vacia, contesta con error
                Thread.Sleep(1500);
                using (var d = Disco(usb.Numero, true))
                {
                    var b = new byte[B]; var cero = new byte[B]; int n0 = 0; long hecho = 0; f.Seek(im.Desde, SeekOrigin.Begin);
                    while (hecho < im.Largo)
                    {
                        if (!sigue()) throw new Aviso("Se detuvo. La USB quedó vacía; puedes volver a empezar.");
                        int n = Llena(f, b, (int)Math.Min(B, im.Largo - hecho));
                        // El primer pedazo va de ultimo: con el, Windows reconoce las particiones y se mete a mirar.
                        if (hecho == 0) { Array.Copy(b, cero, n); n0 = n; d.Seek(n, SeekOrigin.Begin); } else d.Write(b, 0, n);
                        hecho += n; dice("Pasando Onda a la USB", (double)hecho / im.Largo);
                    }
                    d.Flush(); d.Seek(0, SeekOrigin.Begin); d.Write(cero, 0, n0); d.Flush();
                }
            }
            dice("Comprobando la USB", 0);
            using (var d = Disco(usb.Numero, false)) if (Suma(d, 0, im.Largo, p => dice("Comprobando la USB", p), sigue) != suma) throw new Aviso("Lo que quedó en la USB no es igual a la imagen. Suele ser una USB gastada: prueba con otra.");
        }
        finally { SetThreadExecutionState(0x80000000); }
    }
    static FileStream Disco(uint n, bool escribe) { return Abre(@"\\.\PhysicalDrive" + n, escribe); }
    public static FileStream Abre(string n, bool escribe)
    {
        // Sin memoria intermedia al leer: asi la comprobacion lee la USB de verdad.
        for (int i = 0; ; i++)
        {
            var h = CreateFile(n, escribe ? 0xC0000000 : 0x80000000, 3, IntPtr.Zero, 3, escribe ? 0x80000000 : 0x20000000, IntPtr.Zero);
            if (!h.IsInvalid) return new FileStream(h, escribe ? FileAccess.ReadWrite : FileAccess.Read, 1);
            if (i == 8) throw new Aviso("Windows no me deja usarlo (" + new Win32Exception(Marshal.GetLastWin32Error()).Message + "). Cierra lo que la esté usando.");
            Thread.Sleep(700);
        }
    }
    public static int Llena(Stream f, byte[] b, int n) { int t = 0, k; while (t < n && (k = f.Read(b, t, n - t)) > 0) t += k; if (t < n) throw new Aviso("El archivo se cortó."); return t; }
    public static string Suma(Stream f, long desde, long largo, Action<double> va, Func<bool> sigue)
    {
        using (var s = SHA256.Create())
        {
            var b = new byte[B]; long h = 0; f.Seek(desde, SeekOrigin.Begin);
            while (h < largo) { if (!sigue()) throw new Aviso("Se detuvo."); int n = Llena(f, b, (int)Math.Min(B, largo - h)); s.TransformBlock(b, 0, n, null, 0); h += n; va((double)h / largo); }
            s.TransformFinalBlock(b, 0, 0); return BitConverter.ToString(s.Hash).Replace("-", "").ToLowerInvariant();
        }
    }
}

class Boton : Control
{
    public bool Fuerte; bool sobre, abajo;
    public Boton() { SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.SupportsTransparentBackColor | ControlStyles.Selectable, true); BackColor = Color.Transparent; Cursor = Cursors.Hand; TabStop = true; AccessibleRole = AccessibleRole.PushButton; }
    protected override void OnMouseEnter(EventArgs e) { sobre = true; Invalidate(); } protected override void OnMouseLeave(EventArgs e) { sobre = abajo = false; Invalidate(); }
    protected override void OnMouseDown(MouseEventArgs e) { abajo = true; Focus(); Invalidate(); } protected override void OnMouseUp(MouseEventArgs e) { abajo = false; Invalidate(); }
    protected override void OnGotFocus(EventArgs e) { Invalidate(); } protected override void OnLostFocus(EventArgs e) { Invalidate(); } protected override void OnEnabledChanged(EventArgs e) { Invalidate(); } protected override void OnTextChanged(EventArgs e) { Invalidate(); }
    protected override void OnKeyDown(KeyEventArgs e) { if (e.KeyCode == Keys.Enter || e.KeyCode == Keys.Space) OnClick(EventArgs.Empty); }
    protected override void OnPaint(PaintEventArgs e)
    {
        var g = e.Graphics; g.SmoothingMode = SmoothingMode.AntiAlias; g.TextRenderingHint = System.Drawing.Text.TextRenderingHint.ClearTypeGridFit; var r = new RectangleF(1.5f, 1.5f, Width - 3, Height - 3); int a = Enabled ? 255 : 110;
        Color c = Fuerte ? (sobre ? Color.FromArgb(a, 240, 100, 78) : Color.FromArgb(a, 226, 80, 58)) : Color.FromArgb(Enabled ? (sobre ? 90 : 58) : 30, 255, 255, 255); if (abajo) c = ControlPaint.Dark(c, 0.02f);
        using (var p = Ventana.Redondo(r, r.Height / 2)) using (var b = new SolidBrush(c)) using (var l = new Pen(Color.FromArgb(Focused ? 230 : 90, 255, 255, 255), Focused ? 2 : 1)) { g.FillPath(b, p); g.DrawPath(l, p); }
        TextRenderer.DrawText(g, Text, Font, ClientRectangle, Color.FromArgb(Enabled ? 255 : 150, 255, 255, 255), TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter | TextFormatFlags.EndEllipsis);
    }
}

// La barra para repartir el disco entre Windows y Onda
class Barra : Control
{
    public int Tope = 1, Paso = 5, Minimo = 60; int v; bool lleva; public event EventHandler Cambia;
    // 0 es «solo probar»; de ahi salta al minimo que Onda necesita para instalarse
    public int Valor { get { return v; } set { int n = value < Minimo / 2 ? 0 : Math.Max(Minimo, value / Paso * Paso); if (n > Tope) n = Tope < Minimo ? 0 : Tope / Paso * Paso; if (n == v) return; v = n; Invalidate(); AccessibilityNotifyClients(AccessibleEvents.ValueChange, -1); if (Cambia != null) Cambia(this, EventArgs.Empty); } }
    public Barra() { SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.SupportsTransparentBackColor | ControlStyles.Selectable, true); BackColor = Color.Transparent; Cursor = Cursors.Hand; TabStop = true; AccessibleRole = AccessibleRole.Slider; AccessibleName = "Espacio para Onda"; }
    void Lleva(int x) { Valor = (int)((long)(x - Height / 2) * Tope / Math.Max(1, Width - Height)); }
    protected override void OnMouseDown(MouseEventArgs e) { Focus(); lleva = true; Lleva(e.X); } protected override void OnMouseMove(MouseEventArgs e) { if (lleva) Lleva(e.X); } protected override void OnMouseUp(MouseEventArgs e) { lleva = false; }
    protected override bool IsInputKey(Keys k) { return k == Keys.Left || k == Keys.Right || base.IsInputKey(k); }
    protected override void OnKeyDown(KeyEventArgs e) { if (e.KeyCode == Keys.Right) Valor = v == 0 ? Minimo : v + Paso; if (e.KeyCode == Keys.Left) Valor = v <= Minimo ? 0 : v - Paso; }
    protected override void OnGotFocus(EventArgs e) { Invalidate(); } protected override void OnLostFocus(EventArgs e) { Invalidate(); }
    protected override void OnPaint(PaintEventArgs e)
    {
        var g = e.Graphics; g.SmoothingMode = SmoothingMode.AntiAlias; float k = Height / 2f, x = k + (Width - Height) * (float)v / Math.Max(1, Tope), h = Height * .3f; var r = new RectangleF(k - h / 2, k - h / 2, Width - Height + h, h);
        using (var p = Ventana.Redondo(r, h / 2)) using (var b = new SolidBrush(Color.FromArgb(70, 255, 255, 255))) g.FillPath(b, p);
        if (x - k > 1) using (var p = Ventana.Redondo(new RectangleF(r.X, r.Y, x - k + h, h), h / 2)) using (var b = new SolidBrush(Color.FromArgb(255, 122, 92))) g.FillPath(b, p);
        g.FillEllipse(Brushes.White, x - k * .78f, k * .22f, k * 1.56f, k * 1.56f); if (Focused) using (var l = new Pen(Color.FromArgb(255, 122, 92), 2)) g.DrawEllipse(l, x - k * .78f, k * .22f, k * 1.56f, k * 1.56f);
    }
}

class Ventana : Form
{
    bool sin; SinUsb disco; readonly Barra barra = new Barra(); readonly Boton bModo = new Boton(), bQuita = new Boton(), bLugar = new Boton();
    Imagen im; List<Usb> usbs = new List<Usb>(); string paso = ""; double parte, vista; volatile bool andando, corta; bool listo; float t;
    readonly Boton bIso = new Boton(), bHaz = new Boton { Fuerte = true }, bOtro = new Boton(); readonly ComboBox cual = new ComboBox(); readonly CheckBox si = new CheckBox();
    readonly System.Windows.Forms.Timer reloj = new System.Windows.Forms.Timer { Interval = 33 }, mira = new System.Windows.Forms.Timer { Interval = 2500 };
    string nota = ""; bool abri;   // abri: ya se reinicio para hacer lugar, y al salir hay que devolver la memoria virtual
    public static GraphicsPath Redondo(RectangleF r, float k) { var p = new GraphicsPath(); k = Math.Min(k, r.Height / 2); p.AddArc(r.X, r.Y, 2 * k, 2 * k, 180, 90); p.AddArc(r.Right - 2 * k, r.Y, 2 * k, 2 * k, 270, 90); p.AddArc(r.Right - 2 * k, r.Bottom - 2 * k, 2 * k, 2 * k, 0, 90); p.AddArc(r.X, r.Bottom - 2 * k, 2 * k, 2 * k, 90, 90); p.CloseFigure(); return p; }
    int E(int n) { return (int)Math.Round(n * DeviceDpi / 96.0); }
    public Ventana()
    {
        Text = "Preparar Onda"; AutoScaleMode = AutoScaleMode.None; FormBorderStyle = FormBorderStyle.FixedSingle; MaximizeBox = false; StartPosition = FormStartPosition.CenterScreen; DoubleBuffered = true; BackColor = Color.FromArgb(42, 24, 60); ForeColor = Color.White;
        ClientSize = new Size(E(680), E(520)); Font = new Font("Segoe UI", 10.5f);
        try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }
        Pon(bIso, 510, 142, 130, 38, "Buscar"); bIso.AccessibleName = "Buscar el archivo de Onda"; bIso.Click += (o, e) => Elige();
        cual.DropDownStyle = ComboBoxStyle.DropDownList; cual.FlatStyle = FlatStyle.Flat; cual.BackColor = Color.FromArgb(70, 46, 92); cual.ForeColor = Color.White; cual.SetBounds(E(104), E(250), E(536), E(34)); cual.AccessibleName = "Elegir la USB"; cual.SelectedIndexChanged += (o, e) => { si.Checked = false; Al(); }; Controls.Add(cual);
        si.SetBounds(E(104), E(326), E(536), E(46)); si.BackColor = Color.Transparent; si.CheckedChanged += (o, e) => Al(); Controls.Add(si);
        Pon(bHaz, 470, 452, 170, 44, "Crear la USB"); bHaz.Click += (o, e) => { if (listo) Reinicia(); else if (andando) corta = true; else if (sin && disco.Hecho) Reinicia(); else Empieza(); };
        Pon(bOtro, 326, 452, 130, 44, "Cerrar"); bOtro.Visible = false; bOtro.Click += (o, e) => Close();
        Pon(bModo, 40, 452, 190, 44, "No tengo USB"); bModo.Click += (o, e) => { sin = !sin; nota = ""; si.Checked = false; if (sin) MiraDisco(); Al(); };
        Pon(bQuita, 326, 452, 130, 44, "Quitar copia"); bQuita.Click += (o, e) => Quita();
        Pon(bLugar, 510, 246, 130, 38, "Hacer lugar"); bLugar.Click += (o, e) => HazLugar();
        barra.SetBounds(E(100), E(268), E(544), E(30)); barra.Cambia += (o, e) => { si.Checked = false; Al(); }; Controls.Add(barra);
        reloj.Tick += (o, e) => { t += 0.033f; vista += (parte - vista) * 0.16; if (andando || listo) Invalidate(new Rectangle(0, E(100), Width, E(340))); }; reloj.Start();
        mira.Tick += (o, e) => { if (!andando && !listo && !sin) Usbs(); }; mira.Start();
        Load += (o, e) => { abri = SinUsb.FaltaMemoria; if (abri) sin = true; Encuentra(); Usbs(); if (sin) { MiraDisco(); Al(); } }; FormClosed += (o, e) => { if (SinUsb.FaltaMemoria && disco != null && abri) SinUsb.DevuelveMemoria(); }; FormClosing += (o, e) => { if (andando) { e.Cancel = true; corta = MessageBox.Show(this, sin ? "Todavía estoy trabajando en el disco. ¿Lo detengo y dejo todo como estaba?" : "Todavía estoy trabajando en la USB. ¿Lo detengo?", Text, MessageBoxButtons.YesNo, MessageBoxIcon.Question) == DialogResult.Yes; } };
    }
    void Pon(Boton b, int x, int y, int w, int h, string s) { b.SetBounds(E(x), E(y), E(w), E(h)); b.Text = s; b.AccessibleName = s; Controls.Add(b); }
    // Si ya esta en Descargas o al lado del programa, no hay que buscar nada.
    void Encuentra()
    {
        try
        {
            Aviso falta = null; string des = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), "Downloads"); var ya = new HashSet<string>();
            var donde = new[] { Path.GetDirectoryName(Application.ExecutablePath), des, Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory) }.Where(Directory.Exists).Distinct().ToList(); donde.AddRange(donde.SelectMany(d => Directory.GetDirectories(d, "onda*")).ToList());
            foreach (var f in donde.SelectMany(d => Directory.GetFiles(d, "onda-*.*")).Where(x => x.EndsWith(".iso") || x.EndsWith(".zip")).OrderByDescending(File.GetLastWriteTime))
            {
                bool ped = Imagen.EsPedazo(f); if (ped && !ya.Add(Path.GetDirectoryName(f) + Regex.Replace(Path.GetFileName(f), "-parte-.*", ""))) continue;   // los 15 son la misma imagen: con mirar uno basta
                try { im = Imagen.Abre(f); break; } catch (Aviso e) { if (ped && falta == null) falta = e; } catch (IOException) { }
            }
            if (im == null && falta != null) Falta(falta);
        }
        catch (UnauthorizedAccessException) { }
        Al();
    }
    void Elige() { using (var d = new OpenFileDialog { Title = "Elige el archivo de Onda. Si son pedazos, elige cualquiera", Filter = "Onda (*.iso;*.zip)|*.iso;*.zip" }) if (d.ShowDialog(this) == DialogResult.OK) { vuelta++; try { im = Imagen.Abre(d.FileName); nota = ""; } catch (Aviso e) { im = null; Falta(e); } catch (IOException) { im = null; nota = "No pude abrir ese archivo."; } if (sin) MiraDisco(); Al(); } }
    // Mientras llegan los que faltan, revisa los que ya están: si otro vino dañado se sabe ahora y se bajan juntos.
    int vuelta;
    void Falta(Aviso e)
    {
        nota = e.Message; int mia = ++vuelta; var f = e as Faltan; if (f == null || f.Hay.Count == 0) return;
        string base_ = e.Message; int iba = -1; Action<string> pon = s => { try { BeginInvoke((Action)(() => { if (mia != vuelta || im != null || andando || listo) return; nota = base_ + " " + s; Invalidate(); })); } catch (InvalidOperationException) { } };
        new Thread(() =>
        {
            try
            {
                var malos = Imagen.Danados(f.Hay, () => mia == vuelta, p => { int k = (int)(p * 100); if (k != iba) { iba = k; pon("Mientras, reviso los otros: " + k + " %"); } });
                pon(malos.Count > 0 ? Imagen.Repite(malos) : f.Hay.Count == 1 ? "El otro está bien." : "Los otros " + f.Hay.Count + " están bien.");
            }
            catch (Aviso) { } catch (UnauthorizedAccessException) { }
        }) { IsBackground = true }.Start();
    }
    void Usbs()
    {
        List<Usb> l; try { l = Usb.Todas(); } catch (ManagementException) { return; }
        if (l.Select(u => u.Id + u.Numero).SequenceEqual(usbs.Select(u => u.Id + u.Numero))) return;
        string antes = cual.SelectedIndex >= 0 ? usbs[cual.SelectedIndex].Id : null; usbs = l; cual.Items.Clear(); foreach (var u in l) cual.Items.Add(u.ToString());
        int i = l.FindIndex(u => u.Id == antes); cual.SelectedIndex = i >= 0 ? i : l.Count == 1 && !l[0].Grande ? 0 : -1; if (i < 0) si.Checked = false; Al();
    }
    void MiraDisco()
    {
        Cursor = Cursors.WaitCursor; try { disco = SinUsb.Mira(im == null ? 5800000000L : im.Largo); } catch (Aviso e) { disco = new SinUsb { No = e.Message }; } catch (ManagementException) { disco = new SinUsb { No = "Windows no me dejó mirar el disco." }; } Cursor = Cursors.Default;
        // De entrada, la mitad de lo que cabe, sin pasar de 200 GB
        int cabe = (int)(Math.Max(0, disco.Cabe) >> 30); barra.Tope = Math.Max(1, cabe); barra.Valor = cabe < barra.Minimo ? 0 : Math.Min(200, Math.Max(barra.Minimo, cabe / 2));
    }
    // Hay espacio libre de sobra, pero Windows no lo suelta porque dejo archivos suyos al final del disco
    bool Atravesado { get { return sin && disco != null && !disco.Hecho && im != null && barra.Tope < barra.Minimo && (disco.Podria >> 30) >= barra.Minimo; } }
    void HazLugar()
    {
        if (MessageBox.Show(this, "Windows tiene espacio libre, pero dejó archivos suyos al final del disco y no lo suelta. Para arreglarlo voy a:\n\n1. Apagar la hibernación.\n2. Borrar los puntos de restauración viejos.\n3. Juntar los archivos de Windows. Puede tardar varios minutos.\n\nSi lo que estorba es la memoria virtual, te pido reiniciar una vez.\n\nTus archivos y programas no se tocan. ¿Sigo?", "Hacer lugar", MessageBoxButtons.OKCancel, MessageBoxIcon.Information) != DialogResult.OK) return;
        long largo = im.Largo, quiero = (long)Math.Max(barra.Minimo, (disco.Podria >> 30) * 9 / 10) << 30; andando = true; lugar = true; corta = false; nota = ""; parte = vista = 0; paso = "Empezando"; Al();
        new Thread(() =>
        {
            string mal = null; bool reinicia = false; try { reinicia = SinUsb.HazLugar(largo, quiero, (p, k) => { paso = p; parte = k; }, () => !corta); } catch (Aviso e) { mal = e.Message; } catch (Exception e) { mal = "Algo falló: " + e.Message; }
            BeginInvoke((Action)(() =>
            {
                andando = lugar = false; MiraDisco(); si.Checked = false; bool cabe = barra.Tope >= barra.Minimo; string x = cabe || reinicia ? "" : SinUsb.Estorba();
                nota = mal ?? (cabe ? "Listo, ya hay lugar. Elige cuánto darle a Onda." : reinicia ? "Falta reiniciar Windows una vez. Después abre este programa otra vez." : "Windows sigue sin soltar el espacio" + (x == "" ? "." : SinUsb.EsRestauracion(x) ? " por su copia de restauración." : " por este archivo: " + x)); Al();
                // Las copias de «Restaurar sistema» que quedan solo las borra Windows desde su ventana: se abre y se dice que tocar
                if (mal == null && !cabe && SinUsb.EsRestauracion(x) && MessageBox.Show(this, "Lo que estorba es la copia de «Restaurar sistema». Te abro la ventana de Windows que la borra:\n\n1. Elige tu disco C: y toca «Configurar».\n2. Toca «Eliminar» y después «Continuar».\n3. Vuelve aquí y toca «Hacer lugar» otra vez.\n\nTus archivos no se tocan. ¿La abro?", "Hacer lugar", MessageBoxButtons.YesNo, MessageBoxIcon.Information) == DialogResult.Yes) try { Process.Start(new ProcessStartInfo("SystemPropertiesProtection.exe") { UseShellExecute = true }); } catch (Exception) { }
                // Aunque ya quepa lo minimo, soltar la memoria virtual puede dejar mucho mas
                if (mal == null && reinicia && MessageBox.Show(this, (cabe ? "Ya hay lugar para Onda. Si reinicias Windows una vez, puede soltar todavía más." : "Falta un paso: reiniciar Windows para soltar su memoria virtual.") + "\n\nGuarda lo que tengas abierto. Al volver, este programa se abre solo: no abras nada más hasta terminar. La memoria virtual vuelve sola a como estaba.\n\n¿Reinicio ahora?", "Hacer lugar", MessageBoxButtons.YesNo, MessageBoxIcon.Question) == DialogResult.Yes) Process.Start(new ProcessStartInfo("shutdown", "/r /t 0") { UseShellExecute = false, CreateNoWindow = true });
            }));
        }) { IsBackground = true }.Start();
    }
    bool lugar;
    void AlSin()
    {
        bool hay = disco.Hecho, puede = disco.No == null && !hay && !andando && !listo; cual.Visible = false; bIso.Visible = !andando && !listo && !hay; barra.Visible = puede && barra.Tope >= barra.Minimo; si.Visible = puede; si.ForeColor = Color.White;
        si.Text = "Entiendo que se le quitan " + (barra.Valor + (SinUsb.Copia(im == null ? 5800000000L : im.Largo) >> 30) + 1) + " GB a Windows" + (disco.Cifrado ? ", y ya tengo guardada mi clave de recuperación de BitLocker" : ". Mis archivos no se borran");
        bHaz.Enabled = andando || listo || hay || (puede && im != null && si.Checked); bHaz.Text = listo || hay ? "Reiniciar en Onda" : andando ? "Detener" : "Preparar"; bHaz.Fuerte = !andando; bOtro.Visible = false; bQuita.Visible = (listo || hay) && !andando; bLugar.Visible = !andando && !listo && Atravesado; Invalidate();
    }
    void Quita()
    {
        if (MessageBox.Show(this, "Se borra la copia para arrancar sin USB y Windows recupera ese espacio.\n\nSi ya instalaste Onda, ella no se toca.", "Quitar copia", MessageBoxButtons.OKCancel, MessageBoxIcon.Question) != DialogResult.OK) return;
        Cursor = Cursors.WaitCursor; try { SinUsb.Quita(); nota = "Listo, se quitó la copia."; } catch (Aviso e) { nota = e.Message; } catch (ManagementException) { nota = "Windows no me dejó quitarla."; } listo = false; MiraDisco(); si.Checked = false; Al();
    }
    void Al()
    {
        bLugar.Visible = false; bModo.Visible = !andando && !listo; bModo.Text = sin ? "Tengo una USB" : "No tengo USB"; if (sin && disco != null) { AlSin(); return; } barra.Visible = bQuita.Visible = false;
        var u = cual.SelectedIndex >= 0 ? usbs[cual.SelectedIndex] : null; si.Visible = u != null && !andando && !listo; cual.Visible = usbs.Count > 0 && !andando && !listo; bIso.Visible = !andando && !listo;
        si.Text = u == null ? "" : "Entiendo que se borra todo lo que hay en " + u.Nombre + (u.Grande ? ". ¡Ojo! Parece un disco con archivos, no una USB" : ""); si.ForeColor = u != null && u.Grande ? Color.FromArgb(255, 200, 97) : Color.White;
        bHaz.Enabled = andando || listo || (im != null && u != null && si.Checked); bHaz.Text = listo ? "Reiniciar ahora" : andando ? "Detener" : "Crear la USB"; bHaz.Fuerte = !andando; bOtro.Visible = listo; Invalidate();
    }
    void Empieza()
    {
        if (sin && barra.Valor == 0 && MessageBox.Show(this, "Así Onda queda solo para probarla: no le aparta espacio y no la vas a poder instalar.\n\n" + (Atravesado ? "Para instalarla toca primero «Hacer lugar»." : "Para instalarla hay que tener más espacio libre en Windows.") + "\n\n¿Sigo solo para probar?", "Solo para probar", MessageBoxButtons.YesNo, MessageBoxIcon.Warning, MessageBoxDefaultButton.Button2) != DialogResult.Yes) return;
        var u = sin ? null : usbs[cual.SelectedIndex]; long gb = barra.Valor; vuelta++; andando = true; corta = false; nota = ""; parte = vista = 0; paso = "Empezando"; Al();
        new Thread(() =>
        {
            string mal = null;
            Action<string, double> dice = (p, k) => { if (p != paso) vista = 0; paso = p; parte = k; };
            try { if (sin) SinUsb.Pon(im, gb << 30, dice, () => !corta); else Trabajo.Haz(im, u, dice, () => !corta); }
            catch (Aviso e) { mal = e.Message; } catch (IOException) { mal = sin ? "Windows no pudo leer o copiar el archivo." : "Se perdió la conexión con la USB. Conéctala bien y vuelve a empezar."; } catch (UnauthorizedAccessException) { mal = "Windows no me dejó escribir."; } catch (ManagementException) { mal = sin ? "Windows no pudo preparar el disco." : "Windows no pudo preparar la USB."; } catch (Exception e) { mal = "Algo falló: " + e.Message; }
            BeginInvoke((Action)(() => { andando = false; listo = mal == null; nota = mal ?? ""; if (sin && listo && SinUsb.FaltaMemoria) SinUsb.DevuelveMemoria(); if (sin && !listo) { MiraDisco(); si.Checked = false; } Al(); if (listo) { Activate(); System.Media.SystemSounds.Asterisk.Play(); } }));
        }) { IsBackground = true }.Start();
    }
    void Reinicia()
    {
        if (Grafica.Seguro() && Grafica.SoloNvidia() && MessageBox.Show(this, Grafica.Modelo() + " solo tiene gráfica NVIDIA y Secure Boot está prendido. Así Onda abre, pero lenta y sin juegos hasta que lo arregles.\n\nTienes dos caminos:\n\n1. Instalar Onda y después tocar «Arreglar» en Bienvenida, Drivers y núcleo.\n2. Apagar Secure Boot en la BIOS antes de seguir. Primero guarda tu clave de recuperación de BitLocker: Windows te la puede pedir.\n\n¿Sigo ahora?", "Tu gráfica", MessageBoxButtons.YesNo, MessageBoxIcon.Information, MessageBoxDefaultButton.Button2) != DialogResult.Yes) return;
        if (sin)
        {
            if (MessageBox.Show(this, "Guarda lo que tengas abierto. La PC se reinicia y abre Onda una sola vez.\n\nPara volver a Windows, reinicia desde Onda. Si la pantalla se queda negra, mantén presionado el botón de encendido 10 segundos y prende otra vez: vuelve Windows.", "Reiniciar en Onda", MessageBoxButtons.OKCancel, MessageBoxIcon.Information) != DialogResult.OK) return;
            try { Placa.Proxima(); } catch (Aviso e) { nota = e.Message; listo = false; MiraDisco(); Al(); return; }
            Process.Start(new ProcessStartInfo("shutdown", "/r /t 0") { UseShellExecute = false, CreateNoWindow = true }); return;
        }
        if (MessageBox.Show(this, "Guarda lo que tengas abierto. Windows se reinicia y muestra un menú azul:\n\n1. Toca «Usar un dispositivo».\n2. Elige tu USB.\n\nOnda abre sin instalar nada ni tocar Windows.", "Reiniciar en Onda", MessageBoxButtons.OKCancel, MessageBoxIcon.Information) != DialogResult.OK) return;
        Process.Start(new ProcessStartInfo("shutdown", "/r /o /t 0") { UseShellExecute = false, CreateNoWindow = true });
    }
    void Letra(Graphics g, string s, float tam, FontStyle e, int x, int y, int w, int h, Color c, TextFormatFlags f = TextFormatFlags.Left) { using (var l = new Font("Segoe UI" + (e == FontStyle.Bold ? " Semibold" : ""), tam)) TextRenderer.DrawText(g, s, l, new Rectangle(E(x), E(y), E(w), E(h)), c, f | TextFormatFlags.WordBreak | TextFormatFlags.EndEllipsis); }
    protected override void OnPaint(PaintEventArgs e)
    {
        var g = e.Graphics; g.SmoothingMode = SmoothingMode.AntiAlias; var claro = Color.FromArgb(222, 208, 226);
        using (var b = new LinearGradientBrush(ClientRectangle, Color.FromArgb(74, 40, 104), Color.FromArgb(122, 48, 84), 62f)) g.FillRectangle(b, ClientRectangle);
        Letra(g, listo ? (sin ? "Onda está lista" : "Tu USB está lista") : sin ? "Onda sin USB" : "Preparar Onda", 20, FontStyle.Bold, 38, 26, 600, 44, Color.White); Letra(g, listo ? "Ya puedes probar Onda sin instalarla." : sin ? "Arranca Onda desde tu propio disco, al lado de Windows." : "Pasa Onda a una USB para probarla o instalarla.", 11, FontStyle.Regular, 40, 66, 600, 26, claro);
        if (andando || listo) { Anillo(g); return; }
        if (sin && disco != null) { PintaSin(g, claro); return; }
        Caja(g, 112, 98); Caja(g, 222, 160);
        Paso(g, 128, "1", im != null); Letra(g, im != null ? im.Nombre : "El archivo de Onda", 12, FontStyle.Bold, 104, 130, 390, 26, Color.White); Letra(g, im != null ? "Listo, " + (im.Largo / 1e9).ToString("0.0") + " GB" + (im.Partes != null ? " en " + im.Partes.Count + " pedazos" : "") + (im.Huella != null ? ". Se revisa antes de empezar" : "") : "Búscalo donde lo descargaste. Si son pedazos, elige cualquiera", 10, FontStyle.Regular, 104, 157, 390, 42, claro);
        Paso(g, 238, "2", cual.SelectedIndex >= 0 && si.Checked);
        if (usbs.Count == 0) { Letra(g, "Conecta una USB de 8 GB o más", 12, FontStyle.Bold, 104, 240, 520, 26, Color.White); Letra(g, "Aparece sola aquí. Usa una que puedas borrar.", 10, FontStyle.Regular, 104, 267, 520, 30, claro); }
        else Letra(g, "Se comprueba al terminar. Tus otros discos no se tocan.", 10, FontStyle.Regular, 104, 292, 520, 26, claro);
        Letra(g, nota != "" ? nota : "Antes de instalar, guarda una copia de tus archivos y tu clave de BitLocker.", 10, FontStyle.Regular, 40, 392, 600, 46, nota != "" ? Color.FromArgb(255, 200, 97) : claro);
    }
    void PintaSin(Graphics g, Color claro)
    {
        if (disco.Hecho) { Caja(g, 112, 150); Paso(g, 128, "1", true); Letra(g, "La copia ya está en tu disco", 12, FontStyle.Bold, 104, 130, 520, 26, Color.White); Letra(g, "Toca «Reiniciar en Onda» para abrirla una vez. Windows sigue siendo lo que prende siempre. Cuando no la necesites, toca «Quitar copia» y Windows recupera ese espacio.", 10, FontStyle.Regular, 104, 157, 520, 90, claro); }
        else
        {
            Caja(g, 112, 98); Caja(g, 222, 160); Paso(g, 128, "1", im != null); Letra(g, im != null ? im.Nombre : "El archivo de Onda", 12, FontStyle.Bold, 104, 130, 390, 26, Color.White); Letra(g, im != null ? "Listo, " + (im.Largo / 1e9).ToString("0.0") + " GB" + (im.Partes != null ? " en " + im.Partes.Count + " pedazos" : "") + (im.Huella != null ? ". Se revisa antes de empezar" : "") : "Búscalo donde lo descargaste. Si son pedazos, elige cualquiera", 10, FontStyle.Regular, 104, 157, 390, 42, claro);
            Paso(g, 238, "2", si.Checked && disco.No == null); if (disco.No != null) { Letra(g, "No se puede en este disco", 12, FontStyle.Bold, 104, 240, 520, 26, Color.White); Letra(g, disco.No, 10, FontStyle.Regular, 104, 267, 520, 60, Color.FromArgb(255, 200, 97)); }
            else { Letra(g, barra.Valor == 0 ? "Solo para probar, sin instalar" : barra.Valor + " GB para instalar Onda", 12, FontStyle.Bold, 104, 240, 520, 26, Color.White); Letra(g, Atravesado ? "Windows tiene " + (disco.Libre >> 30) + " GB libres pero no los suelta. Toca «Hacer lugar»." : barra.Tope < barra.Minimo && (disco.Podria >> 30) >= barra.Minimo ? "Windows tiene " + (disco.Libre >> 30) + " GB libres pero no los suelta. Elige primero el archivo de Onda." : barra.Tope < barra.Minimo ? "Windows tiene " + (disco.Libre >> 30) + " GB libres. Libera " + (barra.Minimo - (disco.Podria >> 30) + 1) + " GB más para instalarla." : "A Windows le quedan " + ((disco.Libre - SinUsb.Copia(im == null ? 5800000000L : im.Largo) >> 30) - barra.Valor) + " GB libres", 10, FontStyle.Regular, 104, 299, 520, 26, claro); }
        }
        Letra(g, nota != "" ? nota : disco.Cifrado ? "Tu disco tiene BitLocker. Busca tu clave de recuperación en aka.ms/myrecoverykey antes de seguir." : "Si no se completa, todo vuelve a como estaba. Aun así, guarda antes una copia de lo importante.", 10, FontStyle.Regular, 40, 392, 600, 46, nota != "" || disco.Cifrado ? Color.FromArgb(255, 200, 97) : claro);
    }
    void Caja(Graphics g, int y, int h) { using (var p = Redondo(new RectangleF(E(28), E(y), E(624), E(h)), E(20))) using (var b = new SolidBrush(Color.FromArgb(34, 255, 255, 255))) using (var l = new Pen(Color.FromArgb(60, 255, 255, 255))) { g.FillPath(b, p); g.DrawPath(l, p); } }
    void Paso(Graphics g, int y, string n, bool ya) { var r = new RectangleF(E(46), E(y), E(40), E(40)); using (var b = new SolidBrush(ya ? Color.FromArgb(47, 174, 125) : Color.FromArgb(70, 255, 255, 255))) g.FillEllipse(b, r); if (ya) Visto(g, r, 1); else Letra(g, n, 13, FontStyle.Bold, 46, y, 40, 40, Color.White, TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter); }
    void Visto(Graphics g, RectangleF r, float k) { using (var l = new Pen(Color.White, r.Width * 0.085f) { StartCap = LineCap.Round, EndCap = LineCap.Round, LineJoin = LineJoin.Round }) g.DrawLines(l, new[] { new PointF(r.X + r.Width * .29f, r.Y + r.Height * .52f), new PointF(r.X + r.Width * .44f, r.Y + r.Height * .67f), new PointF(r.X + r.Width * .72f, r.Y + r.Height * .36f) }); }
    void Anillo(Graphics g)
    {
        var r = new RectangleF(E(250), E(118), E(180), E(180));
        using (var a = new Pen(Color.FromArgb(48, 255, 255, 255), E(13))) g.DrawEllipse(a, r);
        if (listo) { using (var b = new SolidBrush(Color.FromArgb(47, 174, 125))) g.FillEllipse(b, r); Visto(g, r, 1); Letra(g, sin ? "Al reiniciar se abre Onda una sola vez. Adentro, prueba todo con calma: Windows sigue ahí y vuelve en el siguiente reinicio." : "Reinicia y elige la USB en el menú azul. Adentro, prueba todo con calma: Windows no se toca hasta que tú decidas instalar.", 11, FontStyle.Regular, 90, 330, 500, 90, Color.White, TextFormatFlags.HorizontalCenter); return; }
        using (var c = new Pen(Color.FromArgb(255, 122, 92), E(13)) { StartCap = LineCap.Round, EndCap = LineCap.Round }) g.DrawArc(c, r, -90, Math.Max(2f, (float)(360 * vista)));
        double an = t * 2.4; float ox = r.X + r.Width / 2 + (float)Math.Cos(an) * r.Width / 2, oy = r.Y + r.Height / 2 + (float)Math.Sin(an) * r.Height / 2; using (var b = new SolidBrush(Color.FromArgb(210, 255, 255, 255))) g.FillEllipse(b, ox - E(4), oy - E(4), E(8), E(8));
        Letra(g, (int)Math.Round(vista * 100) + " %", 24, FontStyle.Bold, 250, 118, 180, 180, Color.White, TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter);
        Letra(g, paso, 14, FontStyle.Bold, 90, 322, 500, 32, Color.White, TextFormatFlags.HorizontalCenter); Letra(g, lugar ? "Puede tardar varios minutos. No le quites el cargador." : sin ? "No apagues la PC ni le quites el cargador." : "No desconectes la USB. Puedes seguir usando la PC.", 10.5f, FontStyle.Regular, 90, 356, 500, 30, claroC, TextFormatFlags.HorizontalCenter);
    }
    static readonly Color claroC = Color.FromArgb(222, 208, 226);
    // Para revisar el diseño: dibuja cada momento en una foto.
    public void Fotos(string a)
    {
        ShowInTaskbar = false; Show(); Application.DoEvents(); mira.Stop(); Action<string> toma = n => { Al(); Refresh(); Application.DoEvents(); using (var b = new Bitmap(Width, Height)) { DrawToBitmap(b, new Rectangle(0, 0, Width, Height)); b.Save(Path.Combine(a, n + ".png")); } };
        usbs.Clear(); cual.Items.Clear(); im = null; nota = "Los pedazos 7 y 12 quedaron a medias. Bórralos y bájalos otra vez. También faltan 14 y 15."; toma("0-pedazos"); nota = "Falta el pedazo 14. Ponlo en la misma carpeta y toca Buscar otra vez. Los pedazos 11 y 15 llegaron dañados. Bórralos y baja solo esos otra vez."; toma("0-revisa");
        // Lo mismo, pero de verdad: tres pedazos chicos, uno dañado, revisados por detrás mientras la ventana sigue viva
        var tres = new List<Imagen>(); for (int i = 1; i <= 3; i++) { string x = Path.Combine(a, "pedazo" + i); File.WriteAllBytes(x, new byte[3000000]); var q = new Imagen { Ruta = x, Cual = i + 10, Largo = 3000000 }; using (var f = q.Flujo()) q.Huella = i == 2 ? "otra" : Trabajo.Suma(f, 0, q.Largo, p => { }, () => true); tres.Add(q); }
        Falta(new Faltan("Falta el pedazo 14. Ponlo en la misma carpeta y toca Buscar otra vez.", tres)); for (int i = 0; i < 60 && !nota.EndsWith("vez."); i++) { Thread.Sleep(50); Application.DoEvents(); } for (int i = 0; i < 10; i++) { Thread.Sleep(50); Application.DoEvents(); } toma("0-otros"); File.WriteAllText(Path.Combine(a, "otros.txt"), nota); foreach (var x in tres) File.Delete(x.Ruta); nota = ""; toma("1"); im = new Imagen { Nombre = "onda-0.8.iso", Largo = 5711104000, Huella = "x" }; usbs = new List<Usb> { new Usb { Nombre = "Kingston DataTraveler 3.0", Id = "a", Pesa = 31000000000 } }; cual.Items.Add(usbs[0].ToString()); cual.SelectedIndex = 0; si.Checked = true; toma("2");
        andando = true; paso = "Pasando Onda a la USB"; parte = vista = 0.46; toma("3"); andando = false; listo = true; toma("4"); listo = false;
        sin = true; disco = new SinUsb { Cabe = 330L << 30, Libre = 400L << 30 }; barra.Tope = 330; barra.Valor = 165; si.Checked = true; toma("5-sin-usb"); disco.Cifrado = true; toma("6-bitlocker"); disco.No = "No hay espacio: libera unos 12 GB en Windows y vuelve."; toma("7-no-cabe"); im = new Imagen { Nombre = "onda-0.20.iso", Largo = 7400000000, Huella = "x" }; disco = new SinUsb { Cabe = 20L << 30, Podria = 92L << 30, Libre = 126L << 30, Cifrado = true }; barra.Tope = 20; barra.Valor = 0; si.Checked = false; toma("7-atravesado"); andando = lugar = true; paso = "Juntando los archivos de Windows"; parte = vista = .3; toma("7-haciendo"); andando = lugar = false; disco = new SinUsb { Hecho = true }; toma("8-ya-esta"); andando = true; paso = "Copiando Onda al disco"; toma("9-copia"); andando = false; listo = true; toma("10-lista");
    }
}

static class Programa
{
    [DllImport("user32.dll")] static extern bool SetProcessDPIAware();
    [STAThread] static int Main(string[] a)
    {
        if (a.Length == 2 && a[0] == "--fotos") { Application.EnableVisualStyles(); new Ventana().Fotos(a[1]); return 0; }
        // Solo abre la imagen y la suma, sin escribir en ningun lado
        if (a.Length == 2 && a[0] == "--revisa")
        {
            try { var im = Imagen.Abre(a[1]); string s; using (var f = im.Flujo()) s = Trabajo.Suma(f, im.Desde, im.Largo, p => { }, () => true); im.Comprueba(s, () => true); File.AppendAllText("prueba.txt", "BIEN " + im.Nombre + " " + im.Largo + " " + s + (im.Huella == s ? " comprobada" : " sin suma") + "\r\n"); return 0; }
            catch (Faltan e) { var m = Imagen.Danados(e.Hay, () => true, p => { }); File.AppendAllText("prueba.txt", "NO: " + e.Message + " " + (m.Count > 0 ? Imagen.Repite(m) : "Los otros " + e.Hay.Count + " están bien.") + "\r\n"); return 3; }
            catch (Aviso e) { File.AppendAllText("prueba.txt", "NO: " + e.Message + "\r\n"); return 3; }
        }
        // Sin ventana, solo para la prueba automatica con un disco virtual.
        if (a.Length == 3 && a[0] == "--prueba")
        {
            try { var im = Imagen.Abre(a[1]); var u = Usb.Todas().FirstOrDefault(x => x.Numero.ToString() == a[2]); if (u == null) throw new Aviso("Ese disco no está en la lista"); string p = ""; Trabajo.Haz(im, u, (q, k) => { if (q != p) { p = q; File.AppendAllText("prueba.txt", q + "\r\n"); } }, () => true); File.AppendAllText("prueba.txt", "BIEN\r\n"); return 0; }
            catch (Aviso e) { File.AppendAllText("prueba.txt", "NO: " + e.Message + "\r\n"); return 3; }
        }
        // Lo mismo sin USB, sobre un disco virtual repartido como el de Windows
        if (a.Length >= 2 && a[0] == "--prueba-sin" && SinUsb.Prueba != null)
        {
            Action<string> anota = s => File.AppendAllText("prueba.txt", s + "\r\n");
            try
            {
                if (a[1] == "lugar") { var x = Imagen.Abre(a[2]); bool r = SinUsb.HazLugar(x.Largo, long.Parse(a[3]) << 30, (q, k) => anota(q), () => true); var y = SinUsb.Mira(x.Largo); anota("cabe " + (y.Cabe >> 30) + " podria " + (y.Podria >> 30) + " reinicia " + r + " estorba " + SinUsb.Estorba()); return 0; }
                if (a[1] == "quita") { SinUsb.Quita(); anota("BIEN quitada"); return 0; }
                var im = Imagen.Abre(a[1]); var m = SinUsb.Mira(im.Largo); anota("cabe " + (m.Cabe >> 30) + " GB, no=" + m.No + ", hecho=" + m.Hecho); string p = ""; bool corta = false; string donde = a.Length > 3 ? a[3] : null;
                SinUsb.Pon(im, long.Parse(a[2]) << 30, (q, k) => { if (q != p) { p = q; anota(q); } if (q == donde && k > 0.3) corta = true; }, () => !corta); File.WriteAllBytes("entrada.bin", SinUsb.Ultima); anota("BIEN"); return 0;
            }
            catch (Exception e) { anota("NO: " + (e is Aviso ? e.Message : e.ToString())); return 3; }
        }
        // Prueba de la lista de arranque en una PC de verdad con UEFI: agrega, pide y quita
        if (a.Length == 2 && a[0] == "--prueba-memoria") { int r = SinUsb.DaMemoria(a[1], 256L << 20, 512L << 20); File.WriteAllText("prueba.txt", r.ToString("x8")); return r == 0 ? 0 : 3; }
        if (a.Length == 1 && a[0] == "--prueba-placa")
        {
            try { File.AppendAllText("prueba.txt", "moderna " + Placa.Moderna + "\r\n"); if (!Placa.Moderna) return 0; Placa.Agrega(Placa.Entrada(5, 2048, 4096, Guid.NewGuid())); bool si = Placa.Lista(); Placa.Proxima(); Placa.Quita(); File.AppendAllText("prueba.txt", "agrega " + si + ", queda " + Placa.Lista() + "\r\n"); return si && !Placa.Lista() ? 0 : 3; }
            catch (Aviso e) { File.AppendAllText("prueba.txt", "NO: " + e.Message + "\r\n"); return 3; }
        }
        bool nueva; using (new Mutex(true, "PrepararOnda", out nueva)) { if (!nueva) return 0; SetProcessDPIAware(); Application.EnableVisualStyles(); Application.SetCompatibleTextRenderingDefault(false); Application.Run(new Ventana()); }
        return 0;
    }
}
