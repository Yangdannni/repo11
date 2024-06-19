param (
    [int] $port = 5000
)
function stop_fask_app($port) {
    Write-Host "port is $port"
    $process = (netstat -ano | Select-String ":$port")
    # 如果应用已经存在，则提示，否则启动
    if ( $null -eq $process) {
        Write-Host  "* Server port [$port] Not Running !!!" -ForegroundColor  Red 
        return;
    }
    $processId = $process.Line.split(" ")[-1]
    Write-Host "processId is $processId"
    # 停止进程
    & Stop-Process -Id  $processId -Force
    # 休眠3秒
    & Start-Sleep -Seconds 3
    $process = (netstat -ano | Select-String ":$port")
    if ($null -eq $process) {
        Write-Host "* Server pid [$processId] port [$port]" -NoNewline
        Write-Host "Stop Successfully !!!" -ForegroundColor  Green 
    }
}
Write-Host "*****************************************" -ForegroundColor Green
"* Stop Server Start ..."
stop_fask_app($port)
Write-Host "*****************************************" -ForegroundColor Green
