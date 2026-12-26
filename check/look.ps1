param($out)
$l = "$out\log.txt"
"$((Get-CimInstance Win32_OperatingSystem).Caption) $([Environment]::OSVersion.Version)" >> $l
foreach ($k in 'HKLM:\SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}', 'HKCU:\Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}') { "WebView2 $k : $((Get-ItemProperty $k -ErrorAction SilentlyContinue).pv)" >> $l }
"python $(python --version)  user $env:USERNAME  session $((Get-Process -Id $PID).SessionId)" >> $l
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$s = [System.Windows.Forms.SystemInformation]::VirtualScreen; "screen $($s.Width) x $($s.Height)" >> $l
$i = New-Object System.Drawing.Bitmap $s.Width, $s.Height; $g = [System.Drawing.Graphics]::FromImage($i); $g.CopyFromScreen(0, 0, 0, 0, $i.Size); $i.Save("$out\screen.png")
foreach ($u in 'https://query1.finance.yahoo.com/v8/finance/chart/%5ENSEI?range=1d&interval=5m', 'https://www.nseindia.com/api/marketStatus', 'https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv') { try { $r = Invoke-WebRequest $u -TimeoutSec 20 -UserAgent 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36'; "$u : $($r.StatusCode) $($r.RawContentLength)" >> $l } catch { "$u : $($_.Exception.Message)" >> $l } }
