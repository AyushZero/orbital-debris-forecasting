$ErrorActionPreference = 'Stop'
$env:PYTHONPATH = '.deps'
foreach ($model in 'encoder','joint') {
    foreach ($fold in 'cosmos1408','fengyun','both2009') {
        $source = "results/ablation-seed0/$model-$fold.json"
        $done = "results/ablation-seed0/$model/$fold/complete.json"
        if (Test-Path -LiteralPath $done) { continue }
        if (!(Test-Path -LiteralPath $source)) {
            Write-Output "Waiting for $source"
            $deadline = (Get-Date).AddMinutes(55)
            while (!(Test-Path -LiteralPath $source)) {
                if ((Get-Date) -gt $deadline) { throw "Pilot still unavailable. Inspect TASKS.md and rerun this queue after training." }
                Start-Sleep -Seconds 15
            }
        }
        Add-Content TASKS.md "- E09A running python -m research.encoder_analysis $model $fold. Resume using research/encoder_queue.ps1."
        python -u -m research.encoder_analysis $model $fold
        if ($LASTEXITCODE -ne 0) {throw "Failed analysis for $model $fold"}
        $result = Get-Content -LiteralPath $done -Raw | ConvertFrom-Json
        Add-Content TASKS.md "- E09A $model $fold completed. $($result.eligible) prefixes, $($result.saturated) saturated, $($result.status.paired) of 64 supplementary forecasts scored. See $done"
    }
}
python -m research.encoder_analysis compare
if ($LASTEXITCODE -ne 0) {throw 'Failed paired comparison'}
Add-Content TASKS.md '- E09A comparisons complete. Audit results/ablation-seed0/summary.csv against saved scores before writing the manuscript.'
