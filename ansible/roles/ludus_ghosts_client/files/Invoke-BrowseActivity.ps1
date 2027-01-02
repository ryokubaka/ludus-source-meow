param(
  [string]$Profile = "office_worker"
)

$ErrorActionPreference = "SilentlyContinue"

$profileUrls = @{
  office_worker = @(
    "https://ironwater-municipal.gov/",
    "https://epa-water-alerts.gov/",
    "https://scada-vendor-updates.com/",
    "https://google.com/",
    "https://bbc.com/",
    "https://reuters.com/",
    "https://wikipedia.org/",
    "https://nytimes.com/",
    "https://weather.com/",
    "https://regional-weather.org/",
    "https://linkedin.com/",
    "https://amazon.com/"
  )
  executive = @(
    "https://ironwater-municipal.gov/",
    "https://wsj.com/",
    "https://bloomberg.com/",
    "https://reuters.com/",
    "https://ft.com/",
    "https://epa-water-alerts.gov/",
    "https://cnbc.com/",
    "https://forbes.com/"
  )
  it_admin = @(
    "https://scada-vendor-updates.com/",
    "https://github.com/",
    "https://stackoverflow.com/",
    "https://learn.microsoft.com/",
    "https://cisa.gov/",
    "https://cve-feed.org/",
    "https://nist.gov/",
    "https://debian.org/"
  )
  heavy_browser = @(
    "https://ironwater-municipal.gov/",
    "https://google.com/",
    "https://bbc.com/",
    "https://cnn.com/",
    "https://reddit.com/",
    "https://wikipedia.org/",
    "https://nytimes.com/",
    "https://theguardian.com/",
    "https://amazon.com/",
    "https://github.com/"
  )
  quiet = @(
    "https://ironwater-municipal.gov/",
    "https://weather.com/"
  )
}

$urls = $profileUrls[$Profile]
if (-not $urls) { $urls = $profileUrls["office_worker"] }

$selected = $urls | Get-Random -Count ([Math]::Min(3, $urls.Count))

$chrome = @(
  "C:\Program Files\Google\Chrome\Application\chrome.exe",
  "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
  "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if ($chrome) {
  $argsList = @(
    "--no-first-run",
    "--no-default-browser-check",
    "--disable-background-networking",
    "--new-window"
  ) + $selected
  # With a browser already open, the new process hands over its tabs and exits. Follow it by name.
  $browser = [IO.Path]::GetFileNameWithoutExtension($chrome)
  Start-Process -FilePath $chrome -ArgumentList $argsList
  # On a busy VM a page can take a minute to appear. Count the reading time from then.
  $deadline = (Get-Date).AddSeconds(120)
  do {
    Start-Sleep -Seconds 2
    $shown = Get-Process -Name $browser | Where-Object { $_.MainWindowTitle -and $_.MainWindowTitle -notmatch "^(Untitled|New Tab|about:blank)" }
  } until ($shown -or (Get-Date) -gt $deadline)
  Start-Sleep -Seconds 25
  Stop-Process -Name $browser -Force
} else {
  foreach ($u in $selected) {
    try {
      Invoke-WebRequest -Uri $u -UseBasicParsing -TimeoutSec 10 | Out-Null
    } catch {
      # Continue on transient errors
    }
  }
}
