param(
  [string]$Profile = "office_worker"
)

$ErrorActionPreference = "SilentlyContinue"
$docsDir = Join-Path $env:USERPROFILE "Documents\WorkDocs"
New-Item -ItemType Directory -Force -Path $docsDir | Out-Null

$stamp = Get-Date -Format "yyyyMMdd-HHmm"
$topics = @(
  "Quarterly_Water_Quality_Summary",
  "Plant_Operations_Shift_Handoff",
  "SCADA_Maintenance_Schedule",
  "Utility_Budget_Forecast",
  "Compliance_Audit_Checklist",
  "Treatment_Pump_Telemetry_Notes",
  "Regional_Infrastructure_Briefing"
)
$topic = Get-Random -InputObject $topics
$paragraph = "Iron Water Municipal Authority ($Profile) working draft updated at $(Get-Date -Format 'u'). Review treatment plant turbidity baselines, routine filter backwash schedules, and upcoming vendor firmware maintenance windows."

function Invoke-MsOffice {
  try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $true
    $doc = $word.Documents.Add()
    $sel = $word.Selection
    $sel.TypeText("$topic`r`n`r`n$paragraph")
    $outDoc = Join-Path $docsDir "$topic-$stamp.docx"
    $doc.SaveAs([ref]$outDoc)
    Start-Sleep -Seconds 8
    $doc.Close()
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null

    $ppt = New-Object -ComObject PowerPoint.Application
    $pres = $ppt.Presentations.Add()
    $slide = $pres.Slides.Add(1, 1)
    $slide.Shapes.Title.TextFrame.TextRange.Text = $topic -replace "_", " "
    $slide.Shapes.Placeholders.Item(2).TextFrame.TextRange.Text = $paragraph
    $outPpt = Join-Path $docsDir "$topic-$stamp.pptx"
    $pres.SaveAs($outPpt)
    Start-Sleep -Seconds 6
    $pres.Close()
    $ppt.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($ppt) | Out-Null
    return $true
  } catch {
    return $false
  }
}

# Show a document for a few seconds. soffice.exe only starts soffice.bin, so both have to go.
function Show-OfficeFile($soffice, $app, $file) {
  if (-not (Test-Path $file)) { return }
  Start-Process -FilePath $soffice -ArgumentList "--norestore", $app, "`"$file`""
  $deadline = (Get-Date).AddSeconds(90)
  do {
    Start-Sleep -Seconds 2
    $shown = Get-Process -Name "soffice.bin" | Where-Object { $_.MainWindowTitle }
  } until ($shown -or (Get-Date) -gt $deadline)
  Start-Sleep -Seconds 10
  Get-Process -Name "soffice", "soffice.bin" | Stop-Process -Force
  Start-Sleep -Seconds 1
  Remove-Item -Path (Join-Path $docsDir ".~lock.*") -Force
}

function Invoke-LibreOffice {
  $soffice = @(
    "C:\Program Files\LibreOffice\program\soffice.exe",
    "C:\Program Files (x86)\LibreOffice\program\soffice.exe"
  ) | Where-Object { Test-Path $_ } | Select-Object -First 1

  $rtfFile = Join-Path $docsDir "$topic-$stamp.rtf"
  $rtfBody = "{\rtf1\ansi\deff0 {\b $topic}\par\par $paragraph\par}"
  Set-Content -Path $rtfFile -Value $rtfBody -Encoding ASCII

  if ($soffice) {
    # Convert to real .docx and .pptx files and launch GUI briefly so Sysmon/EDR/VNC
    # observe genuine office-suite process creation and document activity.
    & $soffice --headless --convert-to docx --outdir $docsDir $rtfFile | Out-Null
    $docxFile = Join-Path $docsDir "$topic-$stamp.docx"
    Show-OfficeFile $soffice "--writer" $docxFile

    # LibreOffice cannot export HTML to .pptx, so the slide starts as flat ODF.
    $slideFile = Join-Path $docsDir "$topic-$stamp.fodp"
    $title = $topic -replace "_", " "
    Set-Content -Path $slideFile -Encoding UTF8 -Value @"
<?xml version="1.0" encoding="UTF-8"?>
<office:document xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0" xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0" office:version="1.3" office:mimetype="application/vnd.oasis.opendocument.presentation">
<office:body><office:presentation><draw:page draw:name="Slide1">
<draw:frame svg:x="1.5cm" svg:y="1cm" svg:width="22cm" svg:height="3cm"><draw:text-box><text:p>$title</text:p></draw:text-box></draw:frame>
<draw:frame svg:x="1.5cm" svg:y="5cm" svg:width="22cm" svg:height="9cm"><draw:text-box><text:p>$paragraph</text:p></draw:text-box></draw:frame>
</draw:page></office:presentation></office:body></office:document>
"@
    & $soffice --headless --convert-to pptx --outdir $docsDir $slideFile | Out-Null
    Show-OfficeFile $soffice "--impress" (Join-Path $docsDir "$topic-$stamp.pptx")
    Remove-Item -Path $slideFile -Force -ErrorAction SilentlyContinue
  }
}

# Keep Documents folder bounded to the 15 most recent working files
Get-ChildItem -Path $docsDir -File | Sort-Object LastWriteTime -Descending | Select-Object -Skip 15 | Remove-Item -Force

if (-not (Invoke-MsOffice)) {
  Invoke-LibreOffice
}
