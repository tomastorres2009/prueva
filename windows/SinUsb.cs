// «No tengo USB»: deja Onda en un pedazo del mismo disco y arranca desde ahi una sola vez.
// Windows sigue siendo lo primero que prende. Si algo sale mal a la mitad, todo vuelve a como estaba.
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Management;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Windows.Forms;
using Microsoft.Win32;

// Lee los archivos de adentro de la ISO (ISO 9660 con nombres largos Rock Ridge), sin montarla ni sacarla del zip.
class Adentro
{
    public class Archivo { public string Ruta; public List<long[]> Trozos = new List<long[]>(); public long Pesa { get { return Trozos.Sum(t => t[1]); } } }
    public readonly List<Archivo> Todo = new List<Archivo>(); readonly Stream f; readonly long desde;
    public Adentro(Stream s, Imagen im)
    {
        f = s; desde = im.Desde; var p = Lee(16 * 2048L, 2048);
        if (Encoding.ASCII.GetString(p, 1, 5) != "CD001") throw new Aviso("Ese archivo no es la imagen de Onda.");
        Baja(BitConverter.ToUInt32(p, 158), BitConverter.ToUInt32(p, 166), "", 0);
        foreach (var hace in new[] { "live/filesystem.squashfs", "EFI/boot/bootx64.efi", "EFI/boot/grubx64.efi", "boot/grub/grub.cfg", ".disk/info" }) if (!Todo.Any(a => a.Ruta == hace)) throw new Aviso("A esa imagen le falta una parte (" + hace + "). Descarga la más nueva.");
        if (Todo.Any(a => a.Trozos.Any(t => t[0] < 0 || t[0] + t[1] > im.Largo))) throw new Aviso("La imagen está incompleta. Vuelve a descargarla.");
    }
    byte[] Lee(long donde, int n) { var b = new byte[n]; f.Seek(desde + donde, SeekOrigin.Begin); Trabajo.Llena(f, b, n); return b; }
    void Baja(long sector, long pesa, string ruta, int hondo)
    {
        if (hondo > 12 || pesa > 32 << 20) throw new Aviso("Esa imagen está dañada.");
        var b = Lee(sector * 2048, (int)pesa); Archivo sigue = null;
        for (int o = 0; o < b.Length;)
        {
            int l = b[o]; if (l == 0) { o = (o / 2048 + 1) * 2048; continue; }
            int ln = b[o + 32], marcas = b[o + 25]; long ext = BitConverter.ToUInt32(b, o + 2), t = BitConverter.ToUInt32(b, o + 10);
            string nombre = ""; for (int p = o + 33 + ln + (1 - ln % 2); p + 4 <= o + l && b[p + 2] >= 4; p += b[p + 2]) if (b[p] == 'N' && b[p + 1] == 'M') nombre += Encoding.UTF8.GetString(b, p + 5, b[p + 2] - 5);
            bool punto = ln == 1 && b[o + 33] < 2; if (nombre == "") nombre = Encoding.ASCII.GetString(b, o + 33, ln).Split(';')[0]; o += l; if (punto) continue;
            if (nombre.IndexOfAny(Path.GetInvalidFileNameChars()) >= 0 || nombre == "..") throw new Aviso("Esa imagen está dañada.");
            if ((marcas & 2) != 0) { Baja(ext, t, ruta + nombre + "/", hondo + 1); continue; }
            // Un archivo de mas de 4 GB viene en varios trozos seguidos con el mismo nombre
            if (sigue == null) { sigue = new Archivo { Ruta = ruta + nombre }; Todo.Add(sigue); }
            sigue.Trozos.Add(new[] { ext * 2048, t }); if ((marcas & 128) == 0) sigue = null;
        }
    }
    public byte[] Dame(string ruta) { var a = Todo.First(x => x.Ruta == ruta); var m = new MemoryStream(); foreach (var t in a.Trozos) { var b = Lee(t[0], (int)t[1]); m.Write(b, 0, b.Length); } return m.ToArray(); }
    public IEnumerable<int> Copia(Archivo a, byte[] b) { foreach (var t in a.Trozos) for (long h = 0; h < t[1];) { int n = (int)Math.Min(b.Length, t[1] - h); f.Seek(desde + t[0] + h, SeekOrigin.Begin); Trabajo.Llena(f, b, n); h += n; yield return n; } }
}

// La lista de arranque de la placa. Se agrega una entrada al final y se pide usarla solo la proxima vez.
static class Placa
{
    const string Global = "{8be4df61-93ca-11d2-aa0d-00e098032b8c}"; public const string Nombre = "Onda sin USB";
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)] static extern uint GetFirmwareEnvironmentVariable(string n, string g, byte[] b, uint t);
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)] static extern bool SetFirmwareEnvironmentVariable(string n, string g, byte[] b, uint t);
    [DllImport("advapi32.dll", SetLastError = true)] static extern bool OpenProcessToken(IntPtr p, uint a, out IntPtr t);
    [DllImport("advapi32.dll", SetLastError = true, CharSet = CharSet.Unicode)] static extern bool LookupPrivilegeValue(string s, string n, out long l);
    [StructLayout(LayoutKind.Sequential, Pack = 4)] struct Permiso { public uint Cuantos; public long Cual; public uint Como; }
    [DllImport("advapi32.dll", SetLastError = true)] static extern bool AdjustTokenPrivileges(IntPtr t, bool d, ref Permiso n, uint l, IntPtr a, IntPtr b);
    [DllImport("kernel32.dll")] static extern IntPtr GetCurrentProcess();
    [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
    static void Pide()
    {
        IntPtr t; if (!OpenProcessToken(GetCurrentProcess(), 0x28, out t)) throw new Aviso("Windows no me deja ver el arranque.");
        try { var p = new Permiso { Cuantos = 1, Como = 2 }; if (!LookupPrivilegeValue(null, "SeSystemEnvironmentPrivilege", out p.Cual) || !AdjustTokenPrivileges(t, false, ref p, 0, IntPtr.Zero, IntPtr.Zero) || Marshal.GetLastWin32Error() != 0) throw new Aviso("Windows no me deja cambiar el arranque."); } finally { CloseHandle(t); }
    }
    // En una PC vieja, sin UEFI, contesta «funcion incorrecta»
    public static bool Moderna { get { GetFirmwareEnvironmentVariable("", "{00000000-0000-0000-0000-000000000000}", null, 0); return Marshal.GetLastWin32Error() != 1; } }
    static byte[] Lee(string n) { var b = new byte[8192]; uint k = GetFirmwareEnvironmentVariable(n, Global, b, (uint)b.Length); if (k == 0) { int e = Marshal.GetLastWin32Error(); if (e == 203) return null; throw new Aviso("No pude leer el arranque de la placa (" + new Win32Exception(e).Message + ")."); } return b.Take((int)k).ToArray(); }
    static void Pon(string n, byte[] b) { if (!SetFirmwareEnvironmentVariable(n, Global, b, (uint)b.Length)) { int e = Marshal.GetLastWin32Error(); if (b.Length == 0 && e == 203) return; throw new Aviso("La placa no me dejó guardar el arranque (" + new Win32Exception(e).Message + ")."); } }
    public static byte[] Entrada(uint numero, long inicio, long largo, Guid id)
    {
        // EFI_LOAD_OPTION: disco (particion por su identificador), archivo y fin
        var m = new MemoryStream(); var w = new BinaryWriter(m); var archivo = Encoding.Unicode.GetBytes("\\EFI\\boot\\bootx64.efi\0");
        w.Write(1u); w.Write((ushort)(42 + 4 + archivo.Length + 4)); w.Write(Encoding.Unicode.GetBytes(Nombre + "\0"));
        w.Write((byte)4); w.Write((byte)1); w.Write((ushort)42); w.Write(numero); w.Write(inicio); w.Write(largo); w.Write(id.ToByteArray()); w.Write((byte)2); w.Write((byte)2);
        w.Write((byte)4); w.Write((byte)4); w.Write((ushort)(4 + archivo.Length)); w.Write(archivo); w.Write(new byte[] { 0x7f, 0xff, 4, 0 }); w.Flush(); return m.ToArray();
    }
    static bool Mia(byte[] b) { var n = Encoding.Unicode.GetBytes(Nombre + "\0"); return b != null && b.Length > 6 + n.Length && b.Skip(6).Take(n.Length).SequenceEqual(n); }
    static List<ushort> Orden() { var b = Lee("BootOrder") ?? new byte[0]; var l = new List<ushort>(); for (int i = 0; i + 1 < b.Length; i += 2) l.Add(BitConverter.ToUInt16(b, i)); return l; }
    static void Orden(List<ushort> l) { Pon("BootOrder", l.SelectMany(BitConverter.GetBytes).ToArray()); }
    public static void Agrega(byte[] entrada)
    {
        Pide(); var orden = Orden(); ushort n = 0; bool hay = false;
        foreach (var o in orden) if (Mia(Lee("Boot" + o.ToString("X4")))) { n = o; hay = true; break; }
        if (!hay) while (orden.Contains(n) || (Lee("Boot" + n.ToString("X4")) != null && !Mia(Lee("Boot" + n.ToString("X4"))))) n++;
        Pon("Boot" + n.ToString("X4"), entrada); if (!hay) { orden.Add(n); Orden(orden); }   // de ultima: Windows sigue primero
        if (!(Lee("Boot" + n.ToString("X4")) ?? new byte[0]).SequenceEqual(entrada)) throw new Aviso("La placa no guardó el arranque de Onda.");
    }
    public static bool Lista() { Pide(); return Orden().Any(o => Mia(Lee("Boot" + o.ToString("X4")))); }
    public static void Proxima() { Pide(); foreach (var o in Orden()) if (Mia(Lee("Boot" + o.ToString("X4")))) { Pon("BootNext", BitConverter.GetBytes(o)); if (!(Lee("BootNext") ?? new byte[0]).SequenceEqual(BitConverter.GetBytes(o))) break; return; } throw new Aviso("La placa no aceptó arrancar en Onda. No cambió nada."); }
    public static void Quita() { Pide(); var orden = Orden(); var prox = Lee("BootNext"); if (prox != null && prox.Length == 2 && Mia(Lee("Boot" + BitConverter.ToUInt16(prox, 0).ToString("X4")))) Pon("BootNext", new byte[0]); foreach (var o in orden.ToList()) if (Mia(Lee("Boot" + o.ToString("X4")))) { orden.Remove(o); Orden(orden); Pon("Boot" + o.ToString("X4"), new byte[0]); } }
}

class SinUsb
{
    const string Etapa1 = "ONDA-ARR", Etapa2 = "ONDA-VIVO", Llave = @"SOFTWARE\Onda\SinUsb"; const long MB = 1 << 20, GB = 1L << 30; const long Arranque = GB;
    public static readonly string Prueba = Environment.GetEnvironmentVariable("ONDA_PRUEBA_DISCO"); public static byte[] Ultima;
    public uint Disco; public long Cabe, Libre, Pesa; public bool Cifrado, Hecho; public long Podria; public string No; public long Sector;
    static IEnumerable<ManagementObject> Busca(string q, string donde = @"root\Microsoft\Windows\Storage") { using (var s = new ManagementObjectSearcher(donde, q)) return s.Get().Cast<ManagementObject>().ToList(); }
    static ManagementBaseObject Llama(ManagementObject o, string que, string mal, params object[] v)
    {
        var p = o.GetMethodParameters(que); for (int i = 0; p != null && i < v.Length; i += 2) p[(string)v[i]] = v[i + 1]; ManagementBaseObject r;
        try { r = o.InvokeMethod(que, p, null); } catch (ManagementException e) { throw new Aviso(mal + " (" + e.Message.Trim() + ")"); }
        uint k = Convert.ToUInt32(r["ReturnValue"]); if (k != 0) throw new Aviso(mal + " (código " + k + ")"); return r;
    }
    static long N(object o) { return Convert.ToInt64(o); }
    static Guid Id(ManagementBaseObject p) { Guid g; return Guid.TryParse(Convert.ToString(p["Guid"]), out g) ? g : Guid.Empty; }
    static ManagementObject Volumen(ManagementBaseObject p) { var r = p["AccessPaths"] as string[]; if (r == null) return null; return Busca("SELECT * FROM MSFT_Volume").FirstOrDefault(v => r.Contains(Convert.ToString(v["Path"]), StringComparer.OrdinalIgnoreCase)); }
    static List<ManagementObject> Partes(uint d) { return Busca("SELECT * FROM MSFT_Partition WHERE DiskNumber=" + d).OrderBy(p => N(p["Offset"])).ToList(); }
    static ManagementObject Win() { return Prueba == null ? Busca("SELECT * FROM MSFT_Partition").FirstOrDefault(p => Convert.ToBoolean(p["IsBoot"])) : Partes(uint.Parse(Prueba)).FirstOrDefault(p => { var v = Volumen(p); return v != null && Convert.ToString(v["FileSystemLabel"]) == "Windows"; }); }
    static ManagementObject ElDisco(uint n) { return Busca("SELECT * FROM MSFT_Disk WHERE Number=" + n).First(); }
    // Las que puso este programa: por el identificador que se guardo y ademas por su nombre
    static List<ManagementObject> Mias(uint d)
    {
        var l = new List<ManagementObject>(); using (var k = Registry.LocalMachine.OpenSubKey(Llave)) { if (k == null) return l; foreach (var n in new[] { Etapa1, Etapa2 }) { Guid g; if (!Guid.TryParse(Convert.ToString(k.GetValue(n)), out g)) continue; var p = Partes(d).FirstOrDefault(x => Id(x) == g); if (p == null) continue; var v = Volumen(p); if (v == null || Convert.ToString(v["FileSystemLabel"]) == n || Convert.ToString(v["FileSystemLabel"]) == "") l.Add(p); } }
        return l;
    }
    public static SinUsb Mira(long imagen)
    {
        var r = new SinUsb(); var c = Win(); if (c == null) { r.No = "No encontré el disco de Windows."; return r; }
        r.Disco = Convert.ToUInt32(c["DiskNumber"]); var d = ElDisco(r.Disco); r.Sector = N(d["LogicalSectorSize"]); r.Hecho = Mias(r.Disco).Count == 2;
        using (var k = Registry.LocalMachine.OpenSubKey(Llave)) r.Hecho &= k != null && Convert.ToString(k.GetValue("listo")) == "si";
        if (Prueba == null && !Placa.Moderna) { r.No = "Esta PC arranca a la antigua (sin UEFI). Aquí hace falta una USB."; return r; }
        if (Convert.ToInt32(d["PartitionStyle"]) != 2) { r.No = "El disco tiene un formato viejo (MBR). Aquí hace falta una USB."; return r; }
        var v = Volumen(c); if (v == null || Convert.ToString(v["FileSystem"]) != "NTFS") { r.No = "Windows no está en un disco normal. Aquí hace falta una USB."; return r; }
        try
        {
            foreach (var e in Busca("SELECT * FROM Win32_EncryptableVolume", @"root\cimv2\security\MicrosoftVolumeEncryption")) if (string.Equals(Convert.ToString(e["DeviceID"]), Convert.ToString(v["Path"]), StringComparison.OrdinalIgnoreCase))
            { var s = e.InvokeMethod("GetConversionStatus", null, null); int como = Convert.ToInt32(s["ConversionStatus"]); r.Cifrado = como != 0; if (como > 1) { r.No = "Windows está cifrando o descifrando el disco. Espera a que termine y vuelve."; return r; } }
        }
        catch (ManagementException) { }
        if (r.Hecho) return r;
        // Se le dejan a Windows al menos 25 GB libres, y nunca se pide mas de lo que Windows dice que puede soltar
        long pesa = N(c["Size"]), libre = N(v["SizeRemaining"]); var t = Llama(c, "GetSupportedSize", "Windows no me dijo cuánto espacio puede soltar"); r.Pesa = pesa; r.Libre = libre;
        r.Podria = libre - 25 * GB - Copia(imagen);   // lo que cabria si Windows no tuviera archivos atravesados al final
        r.Cabe = pesa - Math.Max(N(t["SizeMin"]), pesa - libre + 25 * GB) - Copia(imagen); if (r.Cabe < 0) r.No = "No hay espacio: libera unos " + Math.Ceiling((double)-r.Cabe / GB + 1) + " GB en Windows y vuelve.";
        return r;
    }
    // Windows no se achica mas alla del ultimo archivo que no sabe mover: la hibernacion, la memoria virtual y los puntos de restauracion.
    // Primero se quita lo que se puede en caliente y se junta lo demas; la memoria virtual solo se suelta reiniciando, y vuelve al terminar.
    static int Corre(string que, string con, int minutos)
    {
        var i = new ProcessStartInfo(Path.Combine(Environment.SystemDirectory, que), con) { UseShellExecute = false, CreateNoWindow = true, RedirectStandardOutput = true, RedirectStandardError = true };
        using (var p = Process.Start(i)) { p.OutputDataReceived += (o, e) => { }; p.ErrorDataReceived += (o, e) => { }; p.BeginOutputReadLine(); p.BeginErrorReadLine(); if (!p.WaitForExit(minutos * 60000)) { try { p.Kill(); } catch (Exception) { } return -1; } return p.ExitCode; }
    }
    static string Unidad() { return Prueba == null ? Path.GetPathRoot(Environment.SystemDirectory).TrimEnd('\\') : Convert.ToChar(Win()["DriveLetter"]) + ":"; }
    // Por la puerta de Restaurar sistema, la misma que usa la limpieza de Windows
    [DllImport("srclient.dll")] static extern int SRRemoveRestorePoint(int numero);
    static void Puntos() { if (Prueba != null) return; try { foreach (var r in Busca("SELECT SequenceNumber FROM SystemRestore", @"root\default")) SRRemoveRestorePoint(Convert.ToInt32(r["SequenceNumber"])); } catch (Exception) { } }   // si esta apagado, no hay ninguno
    // Devuelve si hace falta reiniciar para soltar la memoria virtual
    public static bool HazLugar(long imagen, long quiero, Action<string, double> dice, Func<bool> sigue)
    {
        string u = Unidad(); Trabajo.SetThreadExecutionState(0x80000001);
        try
        {
            Func<bool> ya = () => { var m = Mira(imagen); return m.No == null && m.Cabe >= quiero; };
            dice("Apagando la hibernación", 0.05); if (Prueba == null) Corre("powercfg.exe", "/hibernate off", 2); if (ya()) return false; if (!sigue()) throw new Aviso("Se detuvo.");
            dice("Quitando puntos de restauración viejos", 0.15); Puntos(); if (ya()) return false; if (!sigue()) throw new Aviso("Se detuvo.");
            // Junta los archivos al principio del disco. Puede tomar varios minutos
            dice("Juntando los archivos de Windows", 0.3); Corre("defrag.exe", u + " /X", 40); if (ya()) return false; if (!sigue()) throw new Aviso("Se detuvo.");
            // La memoria virtual se quita solo si es ella la que estorba: con 8 GB de RAM, Windows la echa de menos enseguida
            string x = Estorba(); if (x != "" && !EsMemoria(x)) return false; dice("Soltando la memoria virtual", 0.9); return Memoria(false);
        }
        finally { Trabajo.SetThreadExecutionState(0x80000000); }
    }
    public static bool EsMemoria(string x) { return x.EndsWith("pagefile.sys", StringComparison.OrdinalIgnoreCase) || x.EndsWith("swapfile.sys", StringComparison.OrdinalIgnoreCase); }
    public static bool EsRestauracion(string x) { return x.IndexOf("System Volume Information", StringComparison.OrdinalIgnoreCase) >= 0; }
    // Le da a Windows memoria virtual en el acto, sin reiniciar: se usa al volver del encendido que arranco sin ella.
    [StructLayout(LayoutKind.Sequential)] struct Nombre { public ushort Largo, Tope; public IntPtr Texto; }
    [StructLayout(LayoutKind.Sequential, Pack = 4)] struct Privilegio { public int Cuantos; public long Id; public int Como; }
    [DllImport("ntdll.dll")] static extern int NtCreatePagingFile(ref Nombre n, ref long minimo, ref long tope, int cero);
    [DllImport("advapi32.dll", SetLastError = true)] static extern bool OpenProcessToken(IntPtr p, int que, out IntPtr t);
    [DllImport("advapi32.dll", SetLastError = true, CharSet = CharSet.Unicode)] static extern bool LookupPrivilegeValue(string s, string n, out long id);
    [DllImport("advapi32.dll", SetLastError = true)] static extern bool AdjustTokenPrivileges(IntPtr t, bool no, ref Privilegio p, int l, IntPtr a, IntPtr b);
    [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
    public static int DaMemoria(string archivo, long minimo, long tope)
    {
        IntPtr t; if (!OpenProcessToken(Process.GetCurrentProcess().Handle, 0x28, out t)) return Marshal.GetLastWin32Error();
        try { var p = new Privilegio { Cuantos = 1, Como = 2 }; if (!LookupPrivilegeValue(null, "SeCreatePagefilePrivilege", out p.Id) || !AdjustTokenPrivileges(t, false, ref p, 0, IntPtr.Zero, IntPtr.Zero) || Marshal.GetLastWin32Error() != 0) return -1; } finally { CloseHandle(t); }
        string r = @"\??\" + archivo; var n = new Nombre { Largo = (ushort)(r.Length * 2), Tope = (ushort)(r.Length * 2 + 2), Texto = Marshal.StringToHGlobalUni(r) };
        try { return NtCreatePagingFile(ref n, ref minimo, ref tope, 0); } finally { Marshal.FreeHGlobal(n.Texto); }
    }
    // Vuelve a abrir este programa al entrar, para que el rato sin memoria virtual sea corto
    static void VuelveSolo() { try { using (var k = Registry.LocalMachine.CreateSubKey(@"SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce")) k.SetValue("PrepararOnda", "\"" + Process.GetCurrentProcess().MainModule.FileName + "\""); } catch (Exception) { } }
    // Quita la memoria virtual por un solo encendido. Al prender, una tarea de Windows la vuelve a dejar como estaba aunque nadie abra este programa.
    static string Resguardo { get { return Path.Combine(Environment.SystemDirectory, "onda-memoria.reg"); } }
    const string Virtual = @"SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management";
    static bool Memoria(bool vuelve)
    {
        if (Prueba != null) return false;
        using (var k = Registry.LocalMachine.OpenSubKey(Virtual, true)) using (var mia = Registry.LocalMachine.CreateSubKey(Llave + "-memoria"))
        {
            if (k == null) return false;
            if (vuelve) { Corre("schtasks.exe", "/delete /f /tn OndaMemoria", 1); try { File.Delete(Resguardo); } catch (Exception) { } var a = mia.GetValue("PagingFiles") as string[]; if (a != null) k.SetValue("PagingFiles", a, RegistryValueKind.MultiString); Registry.LocalMachine.DeleteSubKeyTree(Llave + "-memoria", false); return a != null; }
            var hoy = k.GetValue("PagingFiles") as string[] ?? new string[0]; if (hoy.All(x => x.Trim() == "")) return false;
            if (Corre("reg.exe", "export \"HKLM\\" + Virtual + "\" \"" + Resguardo + "\" /y", 1) != 0 || !File.Exists(Resguardo) || Corre("schtasks.exe", "/create /f /tn OndaMemoria /sc onstart /ru SYSTEM /rl highest /tr \"reg.exe import " + Resguardo + "\"", 1) != 0) return false;   // sin forma segura de devolverla, no se quita
            if (mia.GetValue("PagingFiles") == null) mia.SetValue("PagingFiles", hoy, RegistryValueKind.MultiString); k.SetValue("PagingFiles", new string[0], RegistryValueKind.MultiString); VuelveSolo(); return true;
        }
    }
    public static bool FaltaMemoria { get { using (var k = Registry.LocalMachine.OpenSubKey(Llave + "-memoria")) return k != null && k.GetValue("PagingFiles") != null; } }
    public static void DevuelveMemoria() { if (Memoria(true)) DaMemoria(Path.GetPathRoot(Environment.SystemDirectory) + "pagefile.sys", 2048 * MB, 4096 * MB); }
    // Que archivo estorba: Windows lo escribe en su registro cada vez que se le pregunta cuanto puede soltar
    public static string Estorba()
    {
        try
        {
            using (var l = new EventLog("Application")) for (int i = l.Entries.Count - 1, n = 0; i >= 0 && n < 4000; i--, n++) { var e = l.Entries[i]; if ((e.InstanceId & 0xffff) != 259 || (DateTime.Now - e.TimeGenerated).TotalMinutes > 60) continue; foreach (var x in e.ReplacementStrings) { int j = x.IndexOf("::$"); if (x.StartsWith("\\") && j > 0) return x.Substring(0, j); if (x.StartsWith("\\")) return x; } }
        }
        catch (Exception) { }
        return "";
    }
    public static long Copia(long imagen) { return Arranque + (imagen + 600 * MB) / MB * MB; }
    static char Letra(uint d, Guid id)
    {
        for (int i = 0; i < 12; i++) { var p = Partes(d).First(x => Id(x) == id); char l = Convert.ToChar(p["DriveLetter"]); if (l >= 'A') return l; if (i % 4 == 0) Llama(p, "AddAccessPath", "Windows no me dio una letra para copiar", "AssignDriveLetter", true); Thread.Sleep(700); }
        throw new Aviso("Windows no me dio una letra para copiar.");
    }
    static Guid Crea(uint d, long donde, long pesa, string sistema, string nombre)
    {
        Llama(ElDisco(d), "CreatePartition", "Windows no pudo crear el espacio", "Size", (ulong)pesa, "Offset", (ulong)donde, "AssignDriveLetter", false, "GptType", "{ebd0a0a2-b9e5-4433-87c0-68b6b72699c7}");
        var p = Partes(d).First(x => N(x["Offset"]) == donde); var id = Id(p); if (id == Guid.Empty) throw new Aviso("Windows no identificó el espacio nuevo.");
        // Se anota antes de seguir: si se va la luz, el programa sabe que es suyo y lo puede quitar
        using (var k = Registry.LocalMachine.CreateSubKey(Llave)) k.SetValue(nombre, id.ToString("B"));
        ManagementObject v = null; for (int i = 0; i < 20 && v == null; i++) { Thread.Sleep(500); v = Volumen(Partes(d).First(x => Id(x) == id)); } if (v == null) throw new Aviso("Windows no abrió el espacio nuevo.");
        Llama(v, "Format", "Windows no pudo preparar el espacio", "FileSystem", sistema, "FileSystemLabel", nombre, "Full", false, "Force", true); return id;
    }
    public static void Pon(Imagen im, long paraOnda, Action<string, double> dice, Func<bool> sigue)
    {
        var bateria = SystemInformation.PowerStatus; if (Prueba == null && bateria.PowerLineStatus == PowerLineStatus.Offline) throw new Aviso("Conecta el cargador antes de empezar.");
        var m = Mira(im.Largo); if (m.No != null) throw new Aviso(m.No); if (m.Hecho) return; if (paraOnda > m.Cabe) throw new Aviso("Ya no hay tanto espacio libre. Elige menos.");
        Trabajo.SetThreadExecutionState(0x80000001); long antes = 0; bool tocado = false;
        try
        {
            using (var f = im.Flujo())
            {
                dice("Revisando la descarga", 0); string suma = Trabajo.Suma(f, im.Desde, im.Largo, p => dice("Revisando la descarga", p), sigue); im.Comprueba(suma, sigue, p => dice("Buscando qué pedazo se dañó", p));
                var iso = new Adentro(f, im); if (Mias(m.Disco).Count > 0) Quita();   // restos de un intento que se corto
                dice("Haciendo espacio", 0.02); var c = Win(); antes = N(c["Size"]); long ini = N(c["Offset"]), copia = Copia(im.Largo), queda = (antes - copia - paraOnda) / MB * MB, fin = (ini + antes) / MB * MB;
                tocado = true; Llama(c, "Resize", "Windows no pudo soltar ese espacio. Reinicia la PC y vuelve a intentarlo", "Size", (ulong)queda);
                if (!sigue()) throw new Aviso("Se detuvo.");
                // Al final del hueco va la copia; lo demas queda libre y pegado a Windows para instalar Onda
                long d1 = fin - copia, d2 = d1 + Arranque; dice("Haciendo espacio", 0.5); var g1 = Crea(m.Disco, d1, Arranque, "FAT32", Etapa1); dice("Haciendo espacio", 0.8); var g2 = Crea(m.Disco, d2, fin - d2, "exFAT", Etapa2); dice("Haciendo espacio", 1);
                string a = Letra(m.Disco, g1) + ":\\", b = Letra(m.Disco, g2) + ":\\"; long total = iso.Todo.Sum(x => x.Pesa), hecho = 0; var trae = new byte[4 << 20]; var sumas = new Dictionary<string, string>();
                foreach (var x in iso.Todo)
                {
                    string va = (x.Ruta.EndsWith(".squashfs") ? b : a) + x.Ruta.Replace('/', '\\'); Directory.CreateDirectory(Path.GetDirectoryName(va));
                    if (x.Ruta == "boot/grub/grub.cfg")
                    {
                        // Que busque el sistema aqui y no en una USB que este puesta. La marca le dice a Onda de donde arranco.
                        string s = Encoding.UTF8.GetString(iso.Dame(x.Ruta)).Replace("boot=live ", "boot=live live-media=/dev/disk/by-label/" + Etapa2 + " onda.disco=1 "); if (!s.Contains("onda.disco=1")) throw new Aviso("Esa imagen es muy vieja para este modo."); File.WriteAllText(va, s, new UTF8Encoding(false)); hecho += x.Pesa; continue;
                    }
                    using (var h = SHA256.Create()) using (var o = new FileStream(va, FileMode.Create, FileAccess.Write, FileShare.None, 1 << 16))
                    {
                        foreach (int n in iso.Copia(x, trae)) { if (!sigue()) throw new Aviso("Se detuvo."); o.Write(trae, 0, n); h.TransformBlock(trae, 0, n, null, 0); hecho += n; dice("Copiando Onda al disco", (double)hecho / total); }
                        h.TransformFinalBlock(trae, 0, 0); o.Flush(true); sumas[va] = BitConverter.ToString(h.Hash).Replace("-", "").ToLowerInvariant();
                    }
                }
                hecho = 0; foreach (var x in sumas) { long n = new FileInfo(x.Key).Length; long van = hecho; if (Relee(x.Key, n, p => dice("Comprobando la copia", (van + p * n) / total), sigue) != x.Value) throw new Aviso("La copia no quedó igual."); hecho += n; }
                foreach (var g in new[] { g1, g2 }) { var p = Partes(m.Disco).First(x => Id(x) == g); Llama(p, "SetAttributes", "Windows no pudo esconder el espacio", "NoDefaultDriveLetter", true); Llama(p, "RemoveAccessPath", "Windows no soltó la letra", "AccessPath", Convert.ToChar(p["DriveLetter"]) + ":\\"); }
                var q = Partes(m.Disco).First(x => Id(x) == g1); Ultima = Placa.Entrada(Puesto(m.Disco, m.Sector, g1), N(q["Offset"]) / m.Sector, N(q["Size"]) / m.Sector, g1); if (Prueba == null) Placa.Agrega(Ultima);
                using (var k = Registry.LocalMachine.CreateSubKey(Llave)) k.SetValue("listo", "si"); tocado = false;
            }
        }
        catch (Exception e)
        {
            if (!tocado) throw; dice("Dejando todo como estaba", 0.5); string mal = "";
            try { Quita(); var c = Win(); if (N(c["Size"]) < antes) Llama(c, "Resize", "", "Size", (ulong)antes); } catch (Exception) { mal = " Quedó un pedazo del disco sin usar; abre otra vez este programa para devolverlo."; }
            throw new Aviso((e is Aviso ? e.Message : "Algo falló: " + e.Message) + (mal == "" ? " Tu disco volvió a como estaba." : mal));
        }
        finally { Trabajo.SetThreadExecutionState(0x80000000); }
    }
    // El numero que usa la placa es el lugar en la tabla del disco, que no siempre es el que muestra Windows
    static uint Puesto(uint d, long sector, Guid id)
    {
        using (var f = Trabajo.Abre(@"\\.\PhysicalDrive" + d, false))
        {
            var b = new byte[1 << 16]; Trabajo.Llena(f, b, b.Length); int c = (int)sector; if (Encoding.ASCII.GetString(b, c, 8) != "EFI PART") throw new Aviso("No pude leer la tabla del disco.");
            long ini = BitConverter.ToInt64(b, c + 72) * sector; int n = BitConverter.ToInt32(b, c + 80), t = BitConverter.ToInt32(b, c + 84); var g = id.ToByteArray();
            for (int i = 0; i < n && ini + (i + 1L) * t <= b.Length; i++) if (b.Skip((int)ini + i * t + 16).Take(16).SequenceEqual(g)) return (uint)i + 1;
        }
        throw new Aviso("La tabla del disco no muestra el espacio nuevo.");
    }
    // Lee del disco y no de la memoria, para que la comprobacion sirva. Sin memoria intermedia hay que pedir siempre trozos enteros, tambien el ultimo.
    static string Relee(string ruta, long n, Action<double> va, Func<bool> sigue)
    {
        using (var h = SHA256.Create()) using (var f = Trabajo.Abre(ruta, false))
        {
            var b = new byte[4 << 20]; long t = 0; while (t < n) { if (!sigue()) throw new Aviso("Se detuvo."); int k = f.Read(b, 0, b.Length); if (k <= 0) break; h.TransformBlock(b, 0, k, null, 0); t += k; va((double)t / n); }
            h.TransformFinalBlock(b, 0, 0); return t == n ? BitConverter.ToString(h.Hash).Replace("-", "").ToLowerInvariant() : "";
        }
    }
    // Borra solo lo que puso este programa y le devuelve a Windows lo que quede libre al lado
    public static void Quita()
    {
        var c = Win(); if (c == null) return; uint d = Convert.ToUInt32(c["DiskNumber"]); foreach (var p in Mias(d)) Llama(p, "DeleteObject", "Windows no pudo quitar la copia");
        if (Prueba == null && Placa.Moderna) Placa.Quita(); Registry.LocalMachine.DeleteSubKeyTree(Llave, false);
        c = Win(); long cabe = N(Llama(c, "GetSupportedSize", "Windows no me dijo cuánto espacio tiene")["SizeMax"]); if (cabe > N(c["Size"]) + MB) Llama(c, "Resize", "Windows no pudo recuperar el espacio", "Size", (ulong)cabe);
    }
}
