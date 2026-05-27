# AutoCAD COM Test - PowerShell
# Run this script to test AutoCAD COM API

Start-Sleep -Seconds 2

$acad = New-Object -ComObject AutoCAD.Application
Write-Host "AutoCAD Version: $($acad.Version)"
Write-Host "Active Document: $($acad.ActiveDocument.Name)"

$doc = $acad.ActiveDocument
$ms = $doc.ModelSpace

# Create line
try {
    $line = $ms.AddLine(@(0, 0, 0), @(100, 0, 0))
    Write-Host "Line created: $($line.ObjectID)" -ForegroundColor Green
} catch {
    Write-Host "Line error: $($_.Exception.Message)" -ForegroundColor Red
}

# Create dimension
try {
    $dim = $ms.AddDimAligned($line, @(50, -10, 0))
    Write-Host "Dimension created: $($dim.ObjectID)" -ForegroundColor Green
} catch {
    Write-Host "Dimension error: $($_.Exception.Message)" -ForegroundColor Red
}
