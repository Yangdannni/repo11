param(
    [string]$debug
)

# 定义变量
$venvPath = ".\venv" # 虚拟环境的路径
$serverName = "applications" # Flask应用的服务器名称
$activateScript = "$venvPath\Scripts\activate"
$url = "0.0.0.0"
$port = 5000
$cert="D:\apps\root\192.168.2.222+4.pem"
$certKey="D:\apps\root\192.168.2.222+4-key.pem"

# 检查Python虚拟环境是否存在
Write-Host "*****************************************" -ForegroundColor Red
if (-not (Test-Path $venvPath)) {
    Write-Host "* Virtual environment not found. Creating..." -ForegroundColor Red
    python -m venv $venvPath
    Write-Host "* Virtual environment created." -ForegroundColor Red
} else {
    Write-Host "* Virtual environment found." -ForegroundColor green
}
 Write-Host "*****************************************" -ForegroundColor Red
# 激活虚拟环境
if ($null -eq $env:VIRTUAL_ENV) {
    Write-Host "* Activating virtual environment..." -ForegroundColor green
    & $activateScript
     Write-Host "*****************************************" -ForegroundColor Red
}

# 检查Flask应用是否已启动
$process = (netstat -ano | Select-String ":$port")
if ($null -eq $process) {
    # 应用未启动，启动Flask
    Write-Host "* Starting Flask application..." -ForegroundColor green
    if ($debug -eq "debug") {
        & flask --app app.py run --port=$port -h $url --debug --cert=$cert --key=$certKey
    }else {
        & waitress-serve --port=5000 --threads=12 --call "$serverName:create_app"
    }
    Write-Host "* Application started." -ForegroundColor green
} else {
    # 分割每一行，然后选取最后一列作为PID
    $pidValue = $process.Line.Split(' ')[-1]
    Write-Host "* Application is already running."  -ForegroundColor green
    Write-Host "* The process ID associated with port " -NoNewLine
    Write-Host "[$port] is: [$pidValue]"  -ForegroundColor green
}
 Write-Host "*****************************************" -ForegroundColor Red