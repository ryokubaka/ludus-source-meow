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
    if (Test-Path $docxFile) {
      $p1 = Start-Process -FilePath $soffice -ArgumentList "--writer", "`"$docxFile`"" -PassThru
      Start-Sleep -Seconds 10
      if ($p1 -and -not $p1.HasExited) { Stop-Process -Id $p1.Id -Force }
    }

    $htmlSlide = Join-Path $docsDir "$topic-$stamp.html"
    Set-Content -Path $htmlSlide -Value "<html><body><h1>$topic</h1><p>$paragraph</p></body></html>" -Encoding UTF8
    & $soffice --headless --convert-to pptx --outdir $docsDir $htmlSlide | Out-Null
    $pptxFile = Join-Path $docsDir "$topic-$stamp.pptx"
    if (Test-Path $pptxFile) {
      $p2 = Start-Process -FilePath $soffice -ArgumentList "--impress", "`"$pptxFile`"" -PassThru
      Start-Sleep -Seconds 10
      if ($p2 -and -not $p2.HasExited) { Stop-Process -Id $p2.Id -Force }
    }
    Remove-Item -Path $htmlSlide -Force -ErrorAction SilentlyContinue
  }
}

# Keep Documents folder bounded to the 15 most recent working files
Get-ChildItem -Path $docsDir -File | Sort-Object LastWriteTime -Descending | Select-Object -Skip 15 | Remove-Item -Force

if (-not (Invoke-MsOffice)) {
  Invoke-LibreOffice
}
