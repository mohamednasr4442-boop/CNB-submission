param(
    [switch]$Fresh,
    [string]$Url
)

if (-not $Url) { $Url = "http://$(minikube ip):30080" }
$k8s = Join-Path $PSScriptRoot "k8s"
$inv = [System.Globalization.CultureInfo]::InvariantCulture

function Get-Code($target) {
    return (& curl.exe -s -o NUL -m 3 -w '%{http_code}' $target)
}

function Stop-All {
    kubectl delete deployment web mysql --ignore-not-found --wait=true | Out-Null
    if ($Fresh) { kubectl delete pvc mysql-pvc --ignore-not-found --wait=true | Out-Null }
}

$label = if ($Fresh) { "empty data volume, database.sql imported" } else { "existing data volume" }
Write-Host "URL: $Url"
Write-Host "Startup time: kubectl apply until /health = 200 ($label)"

$times = @()
for ($i = 1; $i -le 3; $i++) {
    Stop-All
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    kubectl apply -f $k8s | Out-Null
    while ((Get-Code "$Url/health") -ne "200") {
        Start-Sleep -Milliseconds 100
        if ($sw.Elapsed.TotalSeconds -gt 180) { Write-Host "Not ready after 180 s"; exit 1 }
    }
    $t = $sw.Elapsed.TotalSeconds
    $times += $t
    Write-Host ("  run {0}: {1} s" -f $i, $t.ToString("0.00", $inv))
}
$avg = ($times | Measure-Object -Average).Average
Write-Host ("  average: {0} s" -f $avg.ToString("0.00", $inv))

Write-Host "Page response time: 10 x curl of $Url/"
$resp = @()
for ($i = 1; $i -le 10; $i++) {
    $out = & curl.exe -s -o NUL -w '%{http_code} %{time_total}' "$Url/"
    $parts = $out.Split(" ")
    $sec = [double]::Parse($parts[1], $inv)
    $resp += $sec
    Write-Host ("  request {0}: HTTP {1}  {2} s" -f $i, $parts[0], $sec.ToString("0.0000", $inv))
}
$avgR = ($resp | Measure-Object -Average).Average
Write-Host ("  average: {0} s" -f $avgR.ToString("0.0000", $inv))
