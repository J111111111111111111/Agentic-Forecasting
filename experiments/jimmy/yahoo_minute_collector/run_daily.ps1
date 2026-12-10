param(
    [Parameter(Mandatory=$true)][string]$RepoRoot,
    [Parameter(Mandatory=$true)][string]$PythonPath,
    [Parameter(Mandatory=$true)][string]$ConfigPath
)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $RepoRoot
# User variables make secrets available to a new scheduled process; nothing is printed.
foreach ($setting in @('SP500_GITHUB_TOKEN','SP500_GOOGLE_CLIENT_FILE','SP500_DRIVE_TOKEN_FILE')) {
    if (-not [Environment]::GetEnvironmentVariable($setting, 'Process')) {
        $savedValue = [Environment]::GetEnvironmentVariable($setting, 'User')
        if ($savedValue) { [Environment]::SetEnvironmentVariable($setting, $savedValue, 'Process') }
    }
}
& $PythonPath -m src.contributors.jimmy.jimmy_sp500_yahoo_minute_collector --config $ConfigPath collect --publish
exit $LASTEXITCODE
