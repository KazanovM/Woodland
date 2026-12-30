# Сборка WOODLAND: настройка импорта ассетов + сборка сцены + Windows-сборка.
# Unity - GUI-приложение, поэтому запускаем через Start-Process -Wait: обычный
# вызов & Unity.exe возвращает управление сразу и не ждёт готовности билда.
$unity = "C:\Program Files\Unity\Hub\Editor\6000.6.8f1\Editor\Unity.exe"
$proj = Split-Path -Parent $MyInvocation.MyCommand.Path
$log = Join-Path $proj "build.log"
Remove-Item $log -ErrorAction SilentlyContinue
$unityArgs = '-batchmode -quit -projectPath "{0}" -logFile "{1}" -executeMethod WoodlandBuilder.BuildAll' -f $proj, $log
$p = Start-Process -FilePath $unity -ArgumentList $unityArgs -Wait -PassThru -WindowStyle Hidden
$code = $p.ExitCode
"EXITCODE=$code"
if (Test-Path $log) {
    $result = Select-String -Path $log -Pattern '\[Woodland\] Build result|error CS|No valid Unity Editor license' | Select-Object -Last 8
    $result | ForEach-Object { $_.Line }
}
if ($code -ne 0) { exit $code }

# Unity может вернуть 0 даже при ошибке компиляции до запуска сборки — проверяем лог.
if (-not (Test-Path $log) -or -not (Select-String -Path $log -Pattern '\[Woodland\] Build result: Succeeded' -Quiet)) {
    Write-Error 'Сборка не подтверждена в логе. Смотри build.log.'
    exit 1
}
