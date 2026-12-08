# Export the defence deck to PDF with Windows PowerPoint (outline.md section 12).
#
#   powershell.exe -NoProfile -ExecutionPolicy Bypass -File export_pdf.ps1 -Pptx <in.pptx> -Pdf <out.pdf> -FontDir <dir>
#
# PowerPoint started fresh does not see a font installed for the current user only, and silently falls
# back to Browallia. AddFontResourceW loads every .ttf under -FontDir into this process's session first,
# so K2D, Readex Pro and Barlow resolve. Paths must be Windows paths, not WSL ones.

param(
  [Parameter(Mandatory = $true)][string]$Pptx,
  [Parameter(Mandatory = $true)][string]$Pdf,
  [Parameter(Mandatory = $true)][string]$FontDir
)

$ErrorActionPreference = 'Stop'
Add-Type -Name Gdi -Namespace Win -MemberDefinition @'
  [DllImport("gdi32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
  public static extern int AddFontResourceW(string path);
'@

$loaded = 0
Get-ChildItem -Path $FontDir -Filter *.ttf -Recurse | ForEach-Object {
  if ([Win.Gdi]::AddFontResourceW($_.FullName) -gt 0) { $loaded++ } else { Write-Warning "font not loaded: $($_.Name)" }
}
Write-Output "fonts loaded: $loaded"

$ppt = New-Object -ComObject PowerPoint.Application
try {
  # msoTrue = -1; the window must be allowed so PowerPoint lays the slides out before export.
  $deck = $ppt.Presentations.Open($Pptx, -1, 0, -1)
  try {
    $deck.SaveAs($Pdf, 32)   # 32 = ppSaveAsPDF
  } finally {
    $deck.Close()
  }
} finally {
  $ppt.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($ppt) | Out-Null
}
Write-Output "wrote $Pdf"
