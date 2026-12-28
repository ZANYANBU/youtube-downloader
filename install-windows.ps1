# Installs "YouTube Downloader" with a Desktop shortcut. Needs Python 3 (https://python.org) and winget.
$ErrorActionPreference = 'Stop'
if (-not (Get-Command yt-dlp -ErrorAction SilentlyContinue)) {
    winget install --id yt-dlp.yt-dlp --exact --source winget  # brings ffmpeg and deno with it
}
$python = python -c "import sys; print(sys.executable)"
$pythonw = Join-Path (Split-Path $python) 'pythonw.exe'

$dir = "$env:LOCALAPPDATA\Programs\YouTube Downloader"
New-Item -ItemType Directory -Force $dir | Out-Null
Copy-Item "$PSScriptRoot\ytdl_app.py", "$PSScriptRoot\icons\icon.ico" $dir -Force

$link = (New-Object -ComObject WScript.Shell).CreateShortcut("$([Environment]::GetFolderPath('Desktop'))\YouTube Downloader.lnk")
$link.TargetPath = $pythonw
$link.Arguments = "`"$dir\ytdl_app.py`""
$link.WorkingDirectory = $dir
$link.IconLocation = "$dir\icon.ico"
$link.Save()
"Installed: $dir"
