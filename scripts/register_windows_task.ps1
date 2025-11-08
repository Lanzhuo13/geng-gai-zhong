param(
    [string]$TaskName = "商品解析自动运行",
    [string]$PythonExe = "python",
    [string]$WatcherScript = "d:\桌面\商品信息智能解析系统\tools\file_watcher.py",
    [string]$Trigger = "Logon"  # 可选: Logon / Daily / Once
)

# 示例：创建登录时启动任务
$action = "$PythonExe `"$WatcherScript`""
if ($Trigger -eq "Logon") {
    schtasks /Create /SC ONLOGON /RL HIGHEST /F /TN $TaskName /TR $action
} elseif ($Trigger -eq "Daily") {
    schtasks /Create /SC DAILY /ST 02:00 /RL HIGHEST /F /TN $TaskName /TR $action
} else {
    schtasks /Create /SC ONCE /ST 00:00 /RL HIGHEST /F /TN $TaskName /TR $action
}

Write-Host "任务已创建: $TaskName (触发器: $Trigger)"
