$toolsRoot = Join-Path (Resolve-Path "$PSScriptRoot/../../phase2") '.tools/azurecli'
$env:PYTHONPATH = "$toolsRoot;$toolsRoot/win32;$toolsRoot/win32/lib;$toolsRoot/pywin32_system32"
& 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1204-27-0_26.1204.27.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe' -m azure.cli @args
exit $LASTEXITCODE
