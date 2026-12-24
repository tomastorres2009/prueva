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
using System.Threading;
using System.Windows.Forms;
using Microsoft.Win32.SafeHandles;

[assembly: AssemblyTitle("Preparar Onda")]
[assembly: AssemblyProduct("Onda")]
[assembly: AssemblyCompany("Tomás Torres")]
[assembly: AssemblyVersion("1.0.0.0")]

class Aviso : Exception { public Aviso(string t) : base(t) { } }

// La imagen: un .iso suelto, o el .zip tal como lo baja GitHub (guardado sin comprimir), que se lee por dentro sin copiarlo.
class Imagen
{
    public string Ruta, Nombre, Huella; public long Desde, Largo;
    public static Imagen Abre(string ruta)
    {
        var r = new Imagen { Ruta = ruta, Nombre = Path.GetFileName(ruta) };
        using (var f = new FileStream(ruta, FileMode.Open, FileAccess.Read, FileShare.Read))
        {
            if (ruta.EndsWith(".zip", StringComparison.OrdinalIgnoreCase)) r.DeZip(f); else r.Largo = f.Length;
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
            if (nombre.EndsWith(".iso", StringComparison.OrdinalIgnoreCase))
            { if (BitConverter.ToUInt16(c, 10) != 0) throw new Aviso("Descomprime primero el zip y elige el archivo .iso."); Nombre = Path.GetFileName(nombre); Desde = ini; Largo = pesa; if (ini + pesa > f.Length) throw new Aviso("La descarga quedó a medias."); }
            else if (nombre.EndsWith(".sha256", StringComparison.OrdinalIgnoreCase) && BitConverter.ToUInt16(c, 10) == 0 && pesa >= 64 && pesa < 1000) { var s = new byte[64]; f.Seek(ini, SeekOrigin.Begin); Lee(f, s); Huella = Encoding.ASCII.GetString(s).ToLowerInvariant(); }
            donde += 46 + ln + le + lc;
        }
        if (Largo == 0) throw new Aviso("Dentro de ese zip no está la imagen de Onda.");
    }
    static void Lee(Stream f, byte[] b) { int n = 0, k; while (n < b.Length && (k = f.Read(b, n, b.Length - n)) > 0) n += k; if (n < b.Length) throw new Aviso("El archivo quedó a medias. Vuelve a descargarlo."); }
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
            using (var f = new FileStream(im.Ruta, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 16, FileOptions.SequentialScan))
            {
                dice("Revisando la descarga", 0); suma = Suma(f, im.Desde, im.Largo, p => dice("Revisando la descarga", p), sigue);
                if (im.Huella != null && im.Huella != suma) throw new Aviso("La descarga llegó dañada. Vuelve a bajarla; la USB no se tocó.");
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
    static FileStream Disco(uint n, bool escribe)
    {
        // Sin memoria intermedia al leer: asi la comprobacion lee la USB de verdad.
        for (int i = 0; ; i++)
        {
            var h = CreateFile(@"\\.\PhysicalDrive" + n, escribe ? 0xC0000000 : 0x80000000, 3, IntPtr.Zero, 3, escribe ? 0x80000000 : 0x20000000, IntPtr.Zero);
            if (!h.IsInvalid) return new FileStream(h, escribe ? FileAccess.ReadWrite : FileAccess.Read, 1);
            if (i == 8) throw new Aviso("Windows no me deja usar la USB (" + new Win32Exception(Marshal.GetLastWin32Error()).Message + "). Cierra lo que la esté usando.");
            Thread.Sleep(700);
        }
    }
    static int Llena(Stream f, byte[] b, int n) { int t = 0, k; while (t < n && (k = f.Read(b, t, n - t)) > 0) t += k; if (t < n) throw new Aviso("El archivo se cortó."); return t; }
    static string Suma(Stream f, long desde, long largo, Action<double> va, Func<bool> sigue)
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

class Ventana : Form
{
    Imagen im; List<Usb> usbs = new List<Usb>(); string paso = ""; double parte, vista; volatile bool andando, corta; bool listo; float t;
    readonly Boton bIso = new Boton(), bHaz = new Boton { Fuerte = true }, bOtro = new Boton(); readonly ComboBox cual = new ComboBox(); readonly CheckBox si = new CheckBox();
    readonly System.Windows.Forms.Timer reloj = new System.Windows.Forms.Timer { Interval = 33 }, mira = new System.Windows.Forms.Timer { Interval = 2500 };
    string nota = "";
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
        Pon(bHaz, 470, 452, 170, 44, "Crear la USB"); bHaz.Click += (o, e) => { if (listo) Reinicia(); else if (andando) corta = true; else Empieza(); };
        Pon(bOtro, 326, 452, 130, 44, "Cerrar"); bOtro.Visible = false; bOtro.Click += (o, e) => Close();
        reloj.Tick += (o, e) => { t += 0.033f; vista += (parte - vista) * 0.16; if (andando || listo) Invalidate(new Rectangle(0, E(100), Width, E(340))); }; reloj.Start();
        mira.Tick += (o, e) => { if (!andando && !listo) Usbs(); }; mira.Start();
        Load += (o, e) => { Encuentra(); Usbs(); }; FormClosing += (o, e) => { if (andando) { e.Cancel = true; corta = MessageBox.Show(this, "Todavía estoy trabajando en la USB. ¿Lo detengo?", Text, MessageBoxButtons.YesNo, MessageBoxIcon.Question) == DialogResult.Yes; } };
    }
    void Pon(Boton b, int x, int y, int w, int h, string s) { b.SetBounds(E(x), E(y), E(w), E(h)); b.Text = s; b.AccessibleName = s; Controls.Add(b); }
    // Si ya esta en Descargas o al lado del programa, no hay que buscar nada.
    void Encuentra()
    {
        try
        {
            string des = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), "Downloads");
            foreach (var f in new[] { Path.GetDirectoryName(Application.ExecutablePath), des }.Where(Directory.Exists).SelectMany(d => Directory.GetFiles(d, "onda-*.*")).Where(x => x.EndsWith(".iso") || x.EndsWith(".zip")).OrderByDescending(File.GetLastWriteTime)) try { im = Imagen.Abre(f); break; } catch (Aviso) { } catch (IOException) { }
        }
        catch (UnauthorizedAccessException) { }
        Al();
    }
    void Elige() { using (var d = new OpenFileDialog { Title = "Elige el archivo de Onda", Filter = "Onda (*.iso;*.zip)|*.iso;*.zip" }) if (d.ShowDialog(this) == DialogResult.OK) { try { im = Imagen.Abre(d.FileName); nota = ""; } catch (Aviso e) { im = null; nota = e.Message; } catch (IOException) { im = null; nota = "No pude abrir ese archivo."; } Al(); } }
    void Usbs()
    {
        List<Usb> l; try { l = Usb.Todas(); } catch (ManagementException) { return; }
        if (l.Select(u => u.Id + u.Numero).SequenceEqual(usbs.Select(u => u.Id + u.Numero))) return;
        string antes = cual.SelectedIndex >= 0 ? usbs[cual.SelectedIndex].Id : null; usbs = l; cual.Items.Clear(); foreach (var u in l) cual.Items.Add(u.ToString());
        int i = l.FindIndex(u => u.Id == antes); cual.SelectedIndex = i >= 0 ? i : l.Count == 1 && !l[0].Grande ? 0 : -1; if (i < 0) si.Checked = false; Al();
    }
    void Al()
    {
        var u = cual.SelectedIndex >= 0 ? usbs[cual.SelectedIndex] : null; si.Visible = u != null && !andando && !listo; cual.Visible = usbs.Count > 0 && !andando && !listo; bIso.Visible = !andando && !listo;
        si.Text = u == null ? "" : "Entiendo que se borra todo lo que hay en " + u.Nombre + (u.Grande ? ". ¡Ojo! Parece un disco con archivos, no una USB" : ""); si.ForeColor = u != null && u.Grande ? Color.FromArgb(255, 200, 97) : Color.White;
        bHaz.Enabled = andando || listo || (im != null && u != null && si.Checked); bHaz.Text = listo ? "Reiniciar ahora" : andando ? "Detener" : "Crear la USB"; bHaz.Fuerte = !andando; bOtro.Visible = listo; Invalidate();
    }
    void Empieza()
    {
        var u = usbs[cual.SelectedIndex]; andando = true; corta = false; nota = ""; parte = vista = 0; paso = "Empezando"; Al();
        new Thread(() =>
        {
            string mal = null;
            try { Trabajo.Haz(im, u, (p, k) => { if (p != paso) vista = 0; paso = p; parte = k; }, () => !corta); }
            catch (Aviso e) { mal = e.Message; } catch (IOException) { mal = "Se perdió la conexión con la USB. Conéctala bien y vuelve a empezar."; } catch (UnauthorizedAccessException) { mal = "Windows no me dejó escribir en la USB."; } catch (ManagementException) { mal = "Windows no pudo preparar la USB."; }
            BeginInvoke((Action)(() => { andando = false; listo = mal == null; nota = mal ?? ""; Al(); if (listo) { Activate(); System.Media.SystemSounds.Asterisk.Play(); } }));
        }) { IsBackground = true }.Start();
    }
    void Reinicia()
    {
        if (MessageBox.Show(this, "Guarda lo que tengas abierto. Windows se reinicia y muestra un menú azul:\n\n1. Toca «Usar un dispositivo».\n2. Elige tu USB.\n\nOnda abre sin instalar nada ni tocar Windows.", "Reiniciar en Onda", MessageBoxButtons.OKCancel, MessageBoxIcon.Information) != DialogResult.OK) return;
        Process.Start(new ProcessStartInfo("shutdown", "/r /o /t 0") { UseShellExecute = false, CreateNoWindow = true });
    }
    void Letra(Graphics g, string s, float tam, FontStyle e, int x, int y, int w, int h, Color c, TextFormatFlags f = TextFormatFlags.Left) { using (var l = new Font("Segoe UI" + (e == FontStyle.Bold ? " Semibold" : ""), tam)) TextRenderer.DrawText(g, s, l, new Rectangle(E(x), E(y), E(w), E(h)), c, f | TextFormatFlags.WordBreak | TextFormatFlags.EndEllipsis); }
    protected override void OnPaint(PaintEventArgs e)
    {
        var g = e.Graphics; g.SmoothingMode = SmoothingMode.AntiAlias; var claro = Color.FromArgb(222, 208, 226);
        using (var b = new LinearGradientBrush(ClientRectangle, Color.FromArgb(74, 40, 104), Color.FromArgb(122, 48, 84), 62f)) g.FillRectangle(b, ClientRectangle);
        Letra(g, listo ? "Tu USB está lista" : "Preparar Onda", 20, FontStyle.Bold, 38, 26, 600, 44, Color.White); Letra(g, listo ? "Ya puedes probar Onda sin instalarla." : "Pasa Onda a una USB para probarla o instalarla.", 11, FontStyle.Regular, 40, 66, 600, 26, claro);
        if (andando || listo) { Anillo(g); return; }
        Caja(g, 112, 98); Caja(g, 222, 160);
        Paso(g, 128, "1", im != null); Letra(g, im != null ? im.Nombre : "El archivo de Onda", 12, FontStyle.Bold, 104, 130, 390, 26, Color.White); Letra(g, im != null ? "Listo, " + (im.Largo / 1e9).ToString("0.0") + " GB" + (im.Huella != null ? ". Se revisa antes de empezar" : "") : "Búscalo donde lo descargaste (.zip o .iso)", 10, FontStyle.Regular, 104, 157, 390, 42, claro);
        Paso(g, 238, "2", cual.SelectedIndex >= 0 && si.Checked);
        if (usbs.Count == 0) { Letra(g, "Conecta una USB de 8 GB o más", 12, FontStyle.Bold, 104, 240, 520, 26, Color.White); Letra(g, "Aparece sola aquí. Usa una que puedas borrar.", 10, FontStyle.Regular, 104, 267, 520, 30, claro); }
        else Letra(g, "Se comprueba al terminar. Tus otros discos no se tocan.", 10, FontStyle.Regular, 104, 292, 520, 26, claro);
        Letra(g, nota != "" ? nota : "Antes de instalar, guarda una copia de tus archivos y tu clave de BitLocker.", 10, FontStyle.Regular, 40, 392, 600, 46, nota != "" ? Color.FromArgb(255, 200, 97) : claro);
    }
    void Caja(Graphics g, int y, int h) { using (var p = Redondo(new RectangleF(E(28), E(y), E(624), E(h)), E(20))) using (var b = new SolidBrush(Color.FromArgb(34, 255, 255, 255))) using (var l = new Pen(Color.FromArgb(60, 255, 255, 255))) { g.FillPath(b, p); g.DrawPath(l, p); } }
    void Paso(Graphics g, int y, string n, bool ya) { var r = new RectangleF(E(46), E(y), E(40), E(40)); using (var b = new SolidBrush(ya ? Color.FromArgb(47, 174, 125) : Color.FromArgb(70, 255, 255, 255))) g.FillEllipse(b, r); if (ya) Visto(g, r, 1); else Letra(g, n, 13, FontStyle.Bold, 46, y, 40, 40, Color.White, TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter); }
    void Visto(Graphics g, RectangleF r, float k) { using (var l = new Pen(Color.White, r.Width * 0.085f) { StartCap = LineCap.Round, EndCap = LineCap.Round, LineJoin = LineJoin.Round }) g.DrawLines(l, new[] { new PointF(r.X + r.Width * .29f, r.Y + r.Height * .52f), new PointF(r.X + r.Width * .44f, r.Y + r.Height * .67f), new PointF(r.X + r.Width * .72f, r.Y + r.Height * .36f) }); }
    void Anillo(Graphics g)
    {
        var r = new RectangleF(E(250), E(118), E(180), E(180));
        using (var a = new Pen(Color.FromArgb(48, 255, 255, 255), E(13))) g.DrawEllipse(a, r);
        if (listo) { using (var b = new SolidBrush(Color.FromArgb(47, 174, 125))) g.FillEllipse(b, r); Visto(g, r, 1); Letra(g, "Reinicia y elige la USB en el menú azul. Adentro, prueba todo con calma: Windows no se toca hasta que tú decidas instalar.", 11, FontStyle.Regular, 90, 330, 500, 90, Color.White, TextFormatFlags.HorizontalCenter); return; }
        using (var c = new Pen(Color.FromArgb(255, 122, 92), E(13)) { StartCap = LineCap.Round, EndCap = LineCap.Round }) g.DrawArc(c, r, -90, Math.Max(2f, (float)(360 * vista)));
        double an = t * 2.4; float ox = r.X + r.Width / 2 + (float)Math.Cos(an) * r.Width / 2, oy = r.Y + r.Height / 2 + (float)Math.Sin(an) * r.Height / 2; using (var b = new SolidBrush(Color.FromArgb(210, 255, 255, 255))) g.FillEllipse(b, ox - E(4), oy - E(4), E(8), E(8));
        Letra(g, (int)Math.Round(vista * 100) + " %", 24, FontStyle.Bold, 250, 118, 180, 180, Color.White, TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter);
        Letra(g, paso, 14, FontStyle.Bold, 90, 322, 500, 32, Color.White, TextFormatFlags.HorizontalCenter); Letra(g, "No desconectes la USB. Puedes seguir usando la PC.", 10.5f, FontStyle.Regular, 90, 356, 500, 30, claroC, TextFormatFlags.HorizontalCenter);
    }
    static readonly Color claroC = Color.FromArgb(222, 208, 226);
    // Para revisar el diseño: dibuja cada momento en una foto.
    public void Fotos(string a)
    {
        ShowInTaskbar = false; Show(); Application.DoEvents(); mira.Stop(); Action<string> toma = n => { Al(); Refresh(); Application.DoEvents(); using (var b = new Bitmap(Width, Height)) { DrawToBitmap(b, new Rectangle(0, 0, Width, Height)); b.Save(Path.Combine(a, n + ".png")); } };
        usbs.Clear(); cual.Items.Clear(); im = null; toma("1"); im = new Imagen { Nombre = "onda-0.8.iso", Largo = 5711104000, Huella = "x" }; usbs = new List<Usb> { new Usb { Nombre = "Kingston DataTraveler 3.0", Id = "a", Pesa = 31000000000 } }; cual.Items.Add(usbs[0].ToString()); cual.SelectedIndex = 0; si.Checked = true; toma("2");
        andando = true; paso = "Pasando Onda a la USB"; parte = vista = 0.46; toma("3"); andando = false; listo = true; toma("4"); listo = false;
    }
}

static class Programa
{
    [DllImport("user32.dll")] static extern bool SetProcessDPIAware();
    [STAThread] static int Main(string[] a)
    {
        if (a.Length == 2 && a[0] == "--fotos") { Application.EnableVisualStyles(); new Ventana().Fotos(a[1]); return 0; }
        // Sin ventana, solo para la prueba automatica con un disco virtual.
        if (a.Length == 3 && a[0] == "--prueba")
        {
            try { var im = Imagen.Abre(a[1]); var u = Usb.Todas().FirstOrDefault(x => x.Numero.ToString() == a[2]); if (u == null) throw new Aviso("Ese disco no está en la lista"); string p = ""; Trabajo.Haz(im, u, (q, k) => { if (q != p) { p = q; File.AppendAllText("prueba.txt", q + "\r\n"); } }, () => true); File.AppendAllText("prueba.txt", "BIEN\r\n"); return 0; }
            catch (Aviso e) { File.AppendAllText("prueba.txt", "NO: " + e.Message + "\r\n"); return 3; }
        }
        bool nueva; using (new Mutex(true, "PrepararOnda", out nueva)) { if (!nueva) return 0; SetProcessDPIAware(); Application.EnableVisualStyles(); Application.SetCompatibleTextRenderingDefault(false); Application.Run(new Ventana()); }
        return 0;
    }
}
