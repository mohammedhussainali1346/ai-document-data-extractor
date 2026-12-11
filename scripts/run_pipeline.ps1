$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$venvPython = Join-Path $project 'task3_venv\Scripts\python.exe'

if (Test-Path -LiteralPath $venvPython) {
    $python = $venvPython
} else {
    $python = (Get-Command python -ErrorAction Stop).Source
    Write-Warning 'Project virtual environment was not found. Using the current Python command instead.'
}

$notebooks = @(
    '01_Document_Text_Extraction.ipynb',
    '02_LLM_Extraction.ipynb',
    '03_Data_Validation.ipynb',
    '04_Excel_Export.ipynb',
    '05_Final_Testing.ipynb'
)

foreach ($notebook in $notebooks) {
    & $python -m jupyter nbconvert --to notebook --execute --inplace (Join-Path $project "notebooks\$notebook") --ExecutePreprocessor.timeout=300
    if ($LASTEXITCODE -ne 0) { throw "Notebook failed: $notebook" }
}

Write-Host 'Pipeline completed. Review output\Invoice_Extraction_Output.xlsx.'
