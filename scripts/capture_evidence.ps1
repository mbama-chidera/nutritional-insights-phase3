param([Parameter(Mandatory=$true)][int]$Number,[switch]$Retake)
Add-Type @'
using System; using System.Runtime.InteropServices;
public class Phase3NativeCapture {
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
 [DllImport("user32.dll")] public static extern int GetSystemMetrics(int i);
 [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr w,int n);
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr w);
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y);
 [DllImport("user32.dll",CharSet=CharSet.Unicode)] public static extern IntPtr FindWindow(string c,string t);
}
'@
[Phase3NativeCapture]::SetProcessDPIAware() | Out-Null
Add-Type -AssemblyName System.Drawing
$edge=Get-Process msedge | Where-Object {$_.MainWindowHandle -eq 395084} | Select-Object -First 1
if (-not $edge) {throw 'Evidence Edge window is not available'}
$target=Join-Path ([Environment]::GetFolderPath('MyDocuments')) "screen-$Number.png"
if((Test-Path -LiteralPath $target) -and -not $Retake){throw "Refusing to overwrite $target"}
[Phase3NativeCapture]::ShowWindow($edge.MainWindowHandle,3) | Out-Null
[Phase3NativeCapture]::SetForegroundWindow($edge.MainWindowHandle) | Out-Null
[Phase3NativeCapture]::SetCursorPos(2559,1599) | Out-Null
$overlay=[Phase3NativeCapture]::FindWindow($null,'Codex Computer Use Cursor Overlay')
if($overlay -ne [IntPtr]::Zero){[Phase3NativeCapture]::ShowWindow($overlay,0) | Out-Null}
Start-Sleep -Seconds 2
$overlayProcess=Get-Process codex-computer-use | Where-Object {$_.MainWindowTitle -eq 'Codex Computer Use Cursor Overlay'} | Select-Object -First 1
if($overlayProcess){[Phase3NativeCapture]::ShowWindow($overlayProcess.MainWindowHandle,0) | Out-Null}
$bitmap=New-Object System.Drawing.Bitmap([Phase3NativeCapture]::GetSystemMetrics(0),[Phase3NativeCapture]::GetSystemMetrics(1))
$graphics=[System.Drawing.Graphics]::FromImage($bitmap)
try {
 $graphics.CopyFromScreen(0,0,0,0,$bitmap.Size)
 $bitmap.Save($target,[System.Drawing.Imaging.ImageFormat]::Png)
} finally {$graphics.Dispose();$bitmap.Dispose()}
Copy-Item -LiteralPath $target -Destination (Join-Path $PSScriptRoot "../evidence/screen-$Number.png")
Write-Output $target
