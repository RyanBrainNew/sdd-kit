[CmdletBinding()]
param(
    [string]$Repo = "RyanBrainNew/sdd-kit",
    [string]$Ref = "latest",
    [string]$InstallDir = (
        Join-Path $(
            if ($env:LOCALAPPDATA) {
                $env:LOCALAPPDATA
            } elseif ($HOME) {
                $HOME
            } else {
                [IO.Path]::GetTempPath()
            }
        ) "sdd-kit"
    ),
    [string]$SourcePath,
    [switch]$NoPath,
    [switch]$Force,
    [ValidateRange(1, 3600)]
    [int]$TimeoutSec = 60,
    [ValidateRange(1, 5)]
    [int]$MaxAttempts = 3
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$script:EmbeddedVersion = "0.15.2"

function Write-Step {
    param([string]$Message)
    Write-Host "[sdd] $Message"
}

$script:DownloadTimeoutSec = $TimeoutSec
$script:DownloadMaxAttempts = $MaxAttempts
if (
    -not $PSBoundParameters.ContainsKey("TimeoutSec") -and
    $env:SDD_DOWNLOAD_TIMEOUT
) {
    $parsedTimeout = 0
    if (
        [int]::TryParse($env:SDD_DOWNLOAD_TIMEOUT, [ref]$parsedTimeout) -and
        $parsedTimeout -ge 1 -and
        $parsedTimeout -le 3600
    ) {
        $script:DownloadTimeoutSec = $parsedTimeout
    } else {
        Write-Step (
            "Ignoring invalid SDD_DOWNLOAD_TIMEOUT=" +
            "'$env:SDD_DOWNLOAD_TIMEOUT'; using $script:DownloadTimeoutSec"
        )
    }
}
if (
    -not $PSBoundParameters.ContainsKey("MaxAttempts") -and
    $env:SDD_DOWNLOAD_ATTEMPTS
) {
    $parsedAttempts = 0
    if (
        [int]::TryParse($env:SDD_DOWNLOAD_ATTEMPTS, [ref]$parsedAttempts) -and
        $parsedAttempts -ge 1 -and
        $parsedAttempts -le 5
    ) {
        $script:DownloadMaxAttempts = $parsedAttempts
    } else {
        Write-Step (
            "Ignoring invalid SDD_DOWNLOAD_ATTEMPTS=" +
            "'$env:SDD_DOWNLOAD_ATTEMPTS'; using $script:DownloadMaxAttempts"
        )
    }
}

function Stop-Install {
    param([string]$Message)
    throw "[sdd] $Message"
}

function Get-KitVersion {
    param([string]$ScriptRoot)
    if ($ScriptRoot) {
        $versionFile = Join-Path $ScriptRoot "sdd/VERSION"
        if (Test-Path -LiteralPath $versionFile) {
            return (Get-Content -LiteralPath $versionFile -Raw).Trim()
        }
    }
    return $script:EmbeddedVersion
}

function Test-NotFoundResponse {
    param([object]$ErrorRecord)
    if (-not $ErrorRecord -or -not $ErrorRecord.Exception) {
        return $false
    }
    $response = $ErrorRecord.Exception.Response
    if ($response) {
        $status = 0
        try {
            $status = [int]$response.StatusCode
        } catch {
            $status = 0
        }
        if ($status -eq 404) {
            return $true
        }
    }
    return ($ErrorRecord.Exception.Message -match "\(404\)")
}

function Get-ExceptionChain {
    param([object]$Exception)
    $types = @()
    $messages = @()
    $current = $Exception
    $depth = 0
    while ($current -and $depth -lt 4) {
        $types += $current.GetType().FullName
        $messages += [string]$current.Message
        $current = $current.InnerException
        $depth++
    }
    if ($types.Count -eq 0) {
        $types += "System.Exception"
    }
    return [pscustomobject]@{
        Type = ($types -join " <- ")
        Message = ($messages -join " | ")
    }
}

function Get-DownloadErrorInfo {
    param([object]$ErrorRecord)
    $exception = $null
    if ($ErrorRecord -and $ErrorRecord.Exception) {
        $exception = $ErrorRecord.Exception
    }
    $chain = Get-ExceptionChain $exception
    if (-not $chain.Message) {
        $chain = [pscustomobject]@{
            Type = "System.Exception"
            Message = [string]$ErrorRecord
        }
    }
    $kind = "error"
    $retryable = $false
    if (
        $chain.Type -match "Timeout|TaskCanceled|OperationCanceled" -or
        $chain.Message -match "timed out|timeout|operation was canceled"
    ) {
        $kind = "timeout"
        $retryable = $true
    } elseif (
        $chain.Message -match (
            "connection (was )?(reset|closed|aborted|forcibly closed)|" +
            "connection reset|remote party|broken pipe|" +
            "network is unreachable|temporarily unavailable"
        )
    ) {
        $kind = "connection"
        $retryable = $true
    } elseif ($exception -is [System.Net.WebException]) {
        $status = $exception.Status
        if (
            $status -eq [System.Net.WebExceptionStatus]::Timeout -or
            $status -eq [System.Net.WebExceptionStatus]::ConnectionFailure
        ) {
            $kind = "connection"
            $retryable = $true
        }
    }
    return [pscustomobject]@{
        Kind = $kind
        Type = $chain.Type
        Message = $chain.Message
        Retryable = $retryable
    }
}

function New-DownloadFailureMessage {
    param(
        [string]$Url,
        [double]$Elapsed,
        [object]$Info,
        [int]$AttemptCount
    )
    $attemptWord = if ($AttemptCount -eq 1) {
        "1 attempt"
    } else {
        "$AttemptCount attempts"
    }
    $lines = @(
        (
            "Download failed after {0:N1}s ({1}, {2}): {3}" -f
            $Elapsed, $Info.Kind, $attemptWord, $Url
        ),
        ("Error type: {0}" -f $Info.Type),
        ("Error detail: {0}" -f $Info.Message),
        (
            "Check your proxy or network, or download sdd-kit.zip " +
            "manually and install it offline with -SourcePath <dir>."
        ),
        ("  gh release download --repo {0} --pattern sdd-kit.zip" -f $Repo),
        "  Expand-Archive .\sdd-kit.zip -DestinationPath .\sdd-kit",
        "  .\install.ps1 -SourcePath .\sdd-kit -Force"
    )
    return ($lines -join [Environment]::NewLine)
}

function Save-KitArchive {
    param(
        [string]$Url,
        [string]$Destination
    )
    $deadline = [DateTime]::UtcNow.AddSeconds($script:DownloadTimeoutSec)
    $attempt = 0
    $lastInfo = [pscustomobject]@{
        Kind = "timeout"
        Type = "System.TimeoutException"
        Message = "download timeout budget exhausted"
        Retryable = $true
    }
    $lastElapsed = 0.0
    while ($attempt -lt $script:DownloadMaxAttempts) {
        $remaining = [int][Math]::Ceiling(
            ($deadline - [DateTime]::UtcNow).TotalSeconds
        )
        if ($remaining -lt 1) {
            break
        }
        $attempt++
        $attemptTimeout = [int][Math]::Min(
            $script:DownloadTimeoutSec,
            $remaining
        )
        Write-Step (
            "Downloading {0} (attempt {1}/{2}, timeout {3}s)" -f
            $Url, $attempt, $script:DownloadMaxAttempts, $attemptTimeout
        )
        $started = [DateTime]::UtcNow
        try {
            Invoke-WebRequest -Uri $Url -OutFile $Destination `
                -UseBasicParsing -TimeoutSec $attemptTimeout
            $elapsed = ([DateTime]::UtcNow - $started).TotalSeconds
            if (-not (Test-Path -LiteralPath $Destination)) {
                throw "Download completed without creating $Destination."
            }
            $size = (Get-Item -LiteralPath $Destination).Length
            Write-Step ("Download complete in {0:N1}s" -f $elapsed)
            Write-Step ("Archive size: {0} bytes" -f $size)
            return $true
        } catch {
            $elapsed = ([DateTime]::UtcNow - $started).TotalSeconds
            if (Test-NotFoundResponse $_) {
                return $false
            }
            $lastInfo = Get-DownloadErrorInfo $_
            $lastElapsed = $elapsed
            if (Test-Path -LiteralPath $Destination) {
                Remove-Item -LiteralPath $Destination -Force `
                    -ErrorAction SilentlyContinue
            }
            $canRetry = (
                $lastInfo.Retryable -and
                $attempt -lt $script:DownloadMaxAttempts -and
                ([DateTime]::UtcNow -lt $deadline)
            )
            if (-not $canRetry) {
                Stop-Install (New-DownloadFailureMessage `
                    -Url $Url -Elapsed $lastElapsed -Info $lastInfo `
                    -AttemptCount $attempt)
            }
            $backoff = [Math]::Min(2, $attempt)
            $remaining = [int][Math]::Floor(
                ($deadline - [DateTime]::UtcNow).TotalSeconds
            )
            if ($remaining -le $backoff) {
                Stop-Install (New-DownloadFailureMessage `
                    -Url $Url -Elapsed $lastElapsed -Info $lastInfo `
                    -AttemptCount $attempt)
            }
            Write-Step (
                "Download attempt {0}/{1} failed after {2:N1}s: " +
                "{3} ({4}); retrying in {5}s" -f
                $attempt, $script:DownloadMaxAttempts, $elapsed,
                $lastInfo.Kind, $lastInfo.Type, $backoff
            )
            Start-Sleep -Seconds $backoff
        }
    }
    Stop-Install (New-DownloadFailureMessage `
        -Url $Url -Elapsed $lastElapsed -Info $lastInfo `
        -AttemptCount $attempt)
}

function Get-PythonCommand {
    $python = Get-Command python -ErrorAction SilentlyContinue
    if ($python) {
        return @{ Exe = $python.Source; Prefix = @() }
    }
    $py = Get-Command py -ErrorAction SilentlyContinue
    if ($py) {
        return @{ Exe = $py.Source; Prefix = @("-3") }
    }
    Stop-Install "Python 3.11+ is required, but neither python nor py was found."
}

function Invoke-Python {
    param(
        [hashtable]$Python,
        [string[]]$Arguments
    )
    $all = @()
    $all += $Python.Prefix
    $all += $Arguments
    return (& $Python.Exe @all)
}

if ($MyInvocation.InvocationName -eq ".") {
    return
}

$python = Get-PythonCommand
$version = (
    Invoke-Python $python @(
        "-c",
        "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
    )
).Trim()
if ([version]$version -lt [version]"3.11") {
    Stop-Install "Python 3.11+ is required; found $version."
}
Write-Step "Python $version"

$temp = Join-Path ([IO.Path]::GetTempPath()) (
    "sdd-kit-install-" + [guid]::NewGuid().ToString("N")
)
New-Item -ItemType Directory -Path $temp -Force | Out-Null

$installFull = ""
$installCreated = $false
try {
    $sourceRoot = ""
    if ($SourcePath) {
        $candidate = (Resolve-Path -LiteralPath $SourcePath).Path
        if (-not (Test-Path (Join-Path $candidate "sdd/scripts/sdd.py"))) {
            Stop-Install "SourcePath is not an sdd-kit checkout: $candidate"
        }
        $sourceRoot = $candidate
        Write-Step "Using local source $sourceRoot"
    } else {
        $zip = Join-Path $temp "sdd-kit.zip"
        $downloaded = $false
        if ($Ref -eq "latest") {
            $kitVersion = Get-KitVersion $PSScriptRoot
            $releaseUrl = (
                "https://github.com/$Repo/releases/latest/download/sdd-kit.zip"
            )
            $downloaded = Save-KitArchive -Url $releaseUrl -Destination $zip
            if (-not $downloaded) {
                Write-Step (
                    "no release published yet; trying tag v$kitVersion, " +
                    "then main (unreleased)"
                )
                $tagUrl = (
                    "https://github.com/$Repo/archive/refs/tags/v$kitVersion.zip"
                )
                $downloaded = Save-KitArchive -Url $tagUrl -Destination $zip
                if (-not $downloaded) {
                    Write-Step (
                        "tag v$kitVersion not found; installing from main " +
                        "(unreleased)"
                    )
                    $mainUrl = (
                        "https://github.com/$Repo/archive/refs/heads/main.zip"
                    )
                    $downloaded = Save-KitArchive -Url $mainUrl -Destination $zip
                }
            }
        } elseif ($Ref -match '^v?[0-9]') {
            $url = "https://github.com/$Repo/archive/refs/tags/$Ref.zip"
            $downloaded = Save-KitArchive -Url $url -Destination $zip
        } else {
            $url = "https://github.com/$Repo/archive/refs/heads/$Ref.zip"
            $downloaded = Save-KitArchive -Url $url -Destination $zip
        }

        if (-not $downloaded) {
            Stop-Install "Could not download sdd-kit from $Repo ($Ref)."
        }

        $extract = Join-Path $temp "extract"
        Expand-Archive -LiteralPath $zip -DestinationPath $extract -Force
        $sourceRoot = Get-ChildItem -LiteralPath $extract -Directory -Force |
            Select-Object -First 1 -ExpandProperty FullName
        if (
            -not $sourceRoot -or
            -not (Test-Path (Join-Path $sourceRoot "sdd/scripts/sdd.py"))
        ) {
            Stop-Install "Downloaded archive does not look like sdd-kit."
        }
    }

    $installFull = [IO.Path]::GetFullPath($InstallDir)
    $sourceFull = [IO.Path]::GetFullPath($sourceRoot)
    $separator = [IO.Path]::DirectorySeparatorChar
    $installTrimmed = $installFull.TrimEnd("\", "/")
    $sourceTrimmed = $sourceFull.TrimEnd("\", "/")
    $driveRoot = [IO.Path]::GetPathRoot($installFull).TrimEnd("\", "/")
    if ($installTrimmed -eq $driveRoot) {
        Stop-Install "Refusing to install to a drive root: $installFull"
    }
    foreach ($protected in @($env:LOCALAPPDATA, $env:APPDATA, $env:USERPROFILE)) {
        if (
            $protected -and
            $installTrimmed -eq [IO.Path]::GetFullPath($protected).TrimEnd("\", "/")
        ) {
            Stop-Install "Refusing to install over a system profile directory: $installFull"
        }
    }
    if (
        $installTrimmed -eq $sourceTrimmed -or
        $installTrimmed.StartsWith("$sourceTrimmed$separator") -or
        $sourceTrimmed.StartsWith("$installTrimmed$separator")
    ) {
        Stop-Install "InstallDir and SourcePath must not contain each other."
    }

    if (Test-Path -LiteralPath $installFull) {
        $isKit = Test-Path (Join-Path $installFull "sdd/scripts/sdd.py")
        $entries = @(Get-ChildItem -LiteralPath $installFull -Force)
        if (-not $isKit -and $entries.Count -gt 0 -and -not $Force) {
            Stop-Install (
                "$installFull is not empty and is not an sdd-kit install; " +
                "use -Force to replace it."
            )
        }
        $installCreated = $true
        Remove-Item -LiteralPath $installFull -Recurse -Force
    }
    New-Item -ItemType Directory -Path $installFull -Force | Out-Null
    $installCreated = $true

    $skip = @(
        ".git",
        ".sdd",
        "build",
        "dist",
        "sdd_kit.egg-info"
    )
    Get-ChildItem -LiteralPath $sourceFull -Force |
        Where-Object { $skip -notcontains $_.Name } |
        Copy-Item -Destination $installFull -Recurse -Force

    $binDir = Join-Path $installFull "bin"
    $cmdShim = Join-Path $binDir "sdd.cmd"
    if (-not (Test-Path -LiteralPath $cmdShim)) {
        $shim = @'
@echo off
setlocal
set "SDD_KIT_ROOT=%~dp0.."
where python >nul 2>nul
if errorlevel 1 goto usepy
python "%SDD_KIT_ROOT%\sdd\launcher.py" %*
exit /b %ERRORLEVEL%
:usepy
py -3 "%SDD_KIT_ROOT%\sdd\launcher.py" %*
exit /b %ERRORLEVEL%
'@
        New-Item -ItemType Directory -Path $binDir -Force | Out-Null
        Set-Content -LiteralPath $cmdShim -Value $shim -Encoding ascii
    }

    if (-not $NoPath) {
        $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
        $parts = @()
        if ($userPath) {
            $parts = $userPath -split ";" | Where-Object { $_ }
        }
        if ($parts -notcontains $binDir) {
            $newPath = if ($userPath) { "$userPath;$binDir" } else { $binDir }
            [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
            Write-Step "Added $binDir to the user PATH"
        } else {
            Write-Step "PATH already contains $binDir"
        }
        $env:Path = "$binDir;$env:Path"
    }

    $installed = (
        Invoke-Python $python @(
            (Join-Path $installFull "sdd/launcher.py"),
            "--version"
        )
    ).Trim()

    Write-Step "Installed sdd $installed to $installFull"
    Write-Host ""
    Write-Host "Next:"
    Write-Host "  cd <repo>"
    Write-Host "  sdd init"
    if (-not $NoPath) {
        Write-Host "Open a new terminal if 'sdd' is not found in this session."
    }
} catch {
    if (
        $installCreated -and
        $installFull -and
        (Test-Path -LiteralPath $installFull)
    ) {
        Remove-Item -LiteralPath $installFull -Recurse -Force `
            -ErrorAction SilentlyContinue
    }
    throw
} finally {
    if (Test-Path -LiteralPath $temp) {
        Remove-Item -LiteralPath $temp -Recurse -Force
    }
}
