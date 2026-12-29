# Starts the program from a copy of the given folder, and reports what happened.
param([string]$folder, [string]$solo = "")
$smoke = "smoke$solo"
Copy-Item $folder $smoke -Recurse
if ($solo -ne "") { $env:CROSSOVER_SOLO = $solo }
"===== solo: [$solo]"
$env:SDL_AUDIODRIVER = 'dummy' # the build machine has no sound device
$env:CROSSOVER_START = 'new' # nobody is here to answer the title screen
$p = Start-Process "$PWD/$smoke/Crossover.exe" -PassThru -RedirectStandardError "$smoke-err.txt" -RedirectStandardOutput "$smoke-out.txt"
Start-Sleep 20
"still running: $(-not $p.HasExited)"
if ($p.HasExited) { "exit code: $($p.ExitCode)" }
Add-Type 'using System;using System.Text;using System.Runtime.InteropServices;public class W{public delegate bool P(IntPtr h,IntPtr l);[DllImport("user32.dll")]public static extern bool EnumWindows(P p,IntPtr l);[DllImport("user32.dll")]public static extern bool EnumChildWindows(IntPtr h,P p,IntPtr l);[DllImport("user32.dll")]public static extern uint GetWindowThreadProcessId(IntPtr h,out uint p);[DllImport("user32.dll",CharSet=CharSet.Unicode)]public static extern int GetWindowText(IntPtr h,StringBuilder s,int n);[DllImport("user32.dll")]public static extern bool IsWindowVisible(IntPtr h);static void Show(IntPtr h,string pre){var s=new StringBuilder(400);GetWindowText(h,s,400);Console.WriteLine(pre+"["+s+"] visible="+IsWindowVisible(h));}public static void All(uint pid){EnumWindows((h,l)=>{uint q;GetWindowThreadProcessId(h,out q);if(q==pid&&IsWindowVisible(h)){Show(h,"window ");EnumChildWindows(h,(c,m)=>{Show(c,"   child ");return true;},IntPtr.Zero);}return true;},IntPtr.Zero);}}'
if (-not $p.HasExited) { [W]::All($p.Id); $p.Kill(); $p.WaitForExit() }
"== stderr"; Get-Content "$smoke-err.txt" -Tail 60
"== stdout"; Get-Content "$smoke-out.txt" -Tail 30
foreach ($f in Get-ChildItem $smoke -Recurse -Include crossover.log, game.log, ap_checks.log, 'Ship of Harkinian.log') { "== $f"; Get-Content $f -Tail 50 }
Get-WinEvent -FilterHashtable @{LogName='Application'; ProviderName='Application Error'} -MaxEvents 2 -ErrorAction SilentlyContinue | Format-List Message
exit 0
