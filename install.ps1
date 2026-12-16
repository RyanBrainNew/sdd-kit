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
    [string]$Proxy,
    [switch]$NoPath,
    [switch]$Force,
    [ValidateRange(1, 3600)]
    [int]$TimeoutSec = 300,
    [ValidateRange(1, 600)]
    [int]$AttemptTimeoutSec = 60,
    [ValidateRange(1, 5)]
    [int]$MaxAttempts = 3
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$script:EmbeddedVersion = "0.15.12"

function Write-Step {
    param([string]$Message)
    Write-Host "[sdd] $Message"
}

$script:DownloadTimeoutSec = $TimeoutSec
$script:DownloadAttemptTimeoutSec = $AttemptTimeoutSec
$script:DownloadMaxAttempts = $MaxAttempts
$script:DownloadProgressIntervalSec = 10
$script:DownloadProxy = ""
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
    -not $PSBoundParameters.ContainsKey("AttemptTimeoutSec") -and
    $env:SDD_DOWNLOAD_ATTEMPT_TIMEOUT
) {
    $parsedAttemptTimeout = 0
    if (
        [int]::TryParse(
            $env:SDD_DOWNLOAD_ATTEMPT_TIMEOUT,
            [ref]$parsedAttemptTimeout
        ) -and
        $parsedAttemptTimeout -ge 1 -and
        $parsedAttemptTimeout -le 600
    ) {
        $script:DownloadAttemptTimeoutSec = $parsedAttemptTimeout
    } else {
        Write-Step (
            "Ignoring invalid SDD_DOWNLOAD_ATTEMPT_TIMEOUT=" +
            "'$env:SDD_DOWNLOAD_ATTEMPT_TIMEOUT'; using " +
            "$script:DownloadAttemptTimeoutSec"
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
if ($PSBoundParameters.ContainsKey("Proxy")) {
    $script:DownloadProxy = $Proxy
} elseif ($env:SDD_PROXY) {
    $script:DownloadProxy = $env:SDD_PROXY
} elseif ($env:HTTPS_PROXY) {
    $script:DownloadProxy = $env:HTTPS_PROXY
} elseif ($env:https_proxy) {
    $script:DownloadProxy = $env:https_proxy
}
if ($script:DownloadProxy) {
    Write-Step "Using proxy $script:DownloadProxy"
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

function Get-DownloadCachePath {
    param([string]$Url)
    $cacheRoot = Join-Path ([IO.Path]::GetTempPath()) (
        "sdd-kit-download-cache"
    )
    New-Item -ItemType Directory -Path $cacheRoot -Force | Out-Null
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        $bytes = [Text.Encoding]::UTF8.GetBytes($Url)
        $hashBytes = $sha.ComputeHash($bytes)
        $hash = ($hashBytes | ForEach-Object {
            $_.ToString("x2")
        }) -join ""
    } finally {
        $sha.Dispose()
    }
    return (Join-Path $cacheRoot (
        "sdd-kit-" + $hash.Substring(0, 16) + ".zip"
    ))
}

function Test-ZipHeader {
    param([string]$Path)
    try {
        $stream = [IO.File]::OpenRead($Path)
    } catch {
        return $false
    }
    try {
        $buffer = New-Object byte[] 4
        try {
            $read = $stream.Read($buffer, 0, $buffer.Length)
        } catch {
            return $false
        }
    } finally {
        $stream.Dispose()
    }
    if ($read -lt 4) {
        return $false
    }
    return (
        $buffer[0] -eq 0x50 -and
        $buffer[1] -eq 0x4B -and
        (
            ($buffer[2] -eq 0x03 -and $buffer[3] -eq 0x04) -or
            ($buffer[2] -eq 0x05 -and $buffer[3] -eq 0x06) -or
            ($buffer[2] -eq 0x07 -and $buffer[3] -eq 0x08)
        )
    )
}

function Test-ZipArchive {
    param([string]$Path)
    Add-Type -AssemblyName System.IO.Compression.FileSystem `
        -ErrorAction Stop
    $archive = $null
    try {
        $archive = [IO.Compression.ZipFile]::OpenRead($Path)
        return $true
    } catch {
        return $false
    } finally {
        if ($archive) {
            $archive.Dispose()
        }
    }
}

function Find-KitSourceRoot {
    param([string]$Root)
    if (Test-Path (Join-Path $Root "sdd/scripts/sdd.py")) {
        return $Root
    }
    foreach ($entry in @(Get-ChildItem -LiteralPath $Root -Directory -Force)) {
        if (Test-Path (Join-Path $entry.FullName "sdd/scripts/sdd.py")) {
            return $entry.FullName
        }
    }
    return ""
}

function Expand-ZipArchive {
    param(
        [string]$ArchivePath,
        [string]$DestinationPath
    )
    if (Test-Path -LiteralPath $DestinationPath) {
        Remove-Item -LiteralPath $DestinationPath -Recurse -Force
    }
    New-Item -ItemType Directory -Path $DestinationPath -Force | Out-Null
    Add-Type -AssemblyName System.IO.Compression.FileSystem `
        -ErrorAction Stop
    [IO.Compression.ZipFile]::ExtractToDirectory(
        $ArchivePath,
        $DestinationPath
    )
}

function Get-CurlCommand {
    if ($env:SDD_CURL) {
        if (-not (Test-Path -LiteralPath $env:SDD_CURL)) {
            Stop-Install "SDD_CURL does not exist: $env:SDD_CURL"
        }
        return (Resolve-Path -LiteralPath $env:SDD_CURL).Path
    }
    $curl = Get-Command curl.exe -ErrorAction SilentlyContinue
    if ($curl -and $curl.CommandType -eq "Application") {
        return $curl.Source
    }
    $curl = Get-Command curl -ErrorAction SilentlyContinue
    if ($curl -and $curl.CommandType -eq "Application") {
        return $curl.Source
    }
    Stop-Install (
        "curl or curl.exe is required for downloads; " +
        "use -SourcePath <sdd-kit.zip|dir> to install offline."
    )
}

function Get-DownloadAttemptTimeout {
    param(
        [int]$RemainingSec,
        [int]$AttemptLimitSec
    )
    return [int][Math]::Min($AttemptLimitSec, $RemainingSec)
}

function Get-SafeFileLength {
    param([string]$Path)
    if (-not $Path -or -not (Test-Path -LiteralPath $Path)) {
        return 0
    }
    try {
        return [long](Get-Item -LiteralPath $Path).Length
    } catch {
        return 0
    }
}

function ConvertTo-ProcessArgument {
    param([string]$Value)
    if ($null -eq $Value -or $Value.Length -eq 0) {
        return '""'
    }
    if ($Value -notmatch '[\s"]') {
        return $Value
    }
    return '"' + ($Value -replace '"', '\"') + '"'
}

function New-CurlProcessStartInfo {
    param(
        [string]$CurlPath,
        [string]$Arguments
    )
    $info = New-Object System.Diagnostics.ProcessStartInfo
    $info.UseShellExecute = $false
    $info.RedirectStandardOutput = $true
    $info.RedirectStandardError = $true
    $info.CreateNoWindow = $true
    $extension = [IO.Path]::GetExtension($CurlPath).ToLowerInvariant()
    if ($extension -eq ".cmd" -or $extension -eq ".bat") {
        $info.FileName = $env:ComSpec
        $info.Arguments = (
            '/d /s /c ""' + $CurlPath + '" ' + $Arguments + '"'
        )
    } elseif ($extension -eq ".ps1") {
        $info.FileName = (Get-Process -Id $PID).Path
        $info.Arguments = (
            '-NoProfile -NonInteractive -ExecutionPolicy Bypass -File "' +
            $CurlPath + '" ' + $Arguments
        )
    } else {
        $info.FileName = $CurlPath
        $info.Arguments = $Arguments
    }
    return $info
}

function Get-DownloadTotalBytes {
    param([string]$HeaderPath)
    if (-not (Test-Path -LiteralPath $HeaderPath)) {
        return [long]0
    }
    try {
        $text = [IO.File]::ReadAllText($HeaderPath)
    } catch {
        return [long]0
    }
    $ranges = [regex]::Matches(
        $text,
        "(?im)^Content-Range:\s*bytes\s+\d+-\d+/(\d+)\s*$"
    )
    if ($ranges.Count -gt 0) {
        return [long]$ranges[$ranges.Count - 1].Groups[1].Value
    }
    $statuses = [regex]::Matches($text, "(?im)^HTTP/\S+\s+(\d{3})")
    $status = 0
    if ($statuses.Count -gt 0) {
        $status = [int]$statuses[$statuses.Count - 1].Groups[1].Value
    }
    if ($status -eq 206) {
        return [long]0
    }
    $lengths = [regex]::Matches($text, "(?im)^Content-Length:\s*(\d+)\s*$")
    if ($lengths.Count -gt 0) {
        return [long]$lengths[$lengths.Count - 1].Groups[1].Value
    }
    return [long]0
}

function Format-DownloadProgress {
    param(
        [long]$Bytes,
        [long]$TotalBytes = 0
    )
    if ($TotalBytes -gt 0) {
        $percent = [Math]::Round(($Bytes * 100.0 / $TotalBytes), 1)
        return (
            "Download progress: {0:N0} / {1:N0} bytes ({2:N1}%)" -f
            $Bytes, $TotalBytes, $percent
        )
    }
    return ("Download progress: {0:N0} bytes" -f $Bytes)
}

function Invoke-CurlProcessOnce {
    param(
        [string]$CurlPath,
        [string]$Url,
        [string]$Destination,
        [int]$TimeoutSec,
        [bool]$Resume
    )
    $connectTimeout = [int][Math]::Min(10, [Math]::Max(1, $TimeoutSec))
    $headerPath = "$Destination.headers"
    Remove-Item -LiteralPath $headerPath -Force -ErrorAction SilentlyContinue
    $arguments = @(
        "-sS",
        "-L",
        "-f",
        "--connect-timeout",
        [string]$connectTimeout,
        "--max-time",
        [string]$TimeoutSec
    )
    if ($script:DownloadProxy) {
        $arguments += @("--proxy", [string]$script:DownloadProxy)
    }
    if ($Resume) {
        $arguments += @("--continue-at", "-")
    }
    $arguments += @(
        "-D",
        $headerPath,
        "-o",
        $Destination,
        "-w",
        "HTTP_CODE:%{http_code}",
        $Url
    )
    $argumentLine = ($arguments | ForEach-Object {
        ConvertTo-ProcessArgument ([string]$_)
    }) -join " "
    $startInfo = New-CurlProcessStartInfo `
        -CurlPath $CurlPath -Arguments $argumentLine
    $process = New-Object System.Diagnostics.Process
    $process.StartInfo = $startInfo
    [void]$process.Start()
    $stdoutTask = $process.StandardOutput.ReadToEndAsync()
    $stderrTask = $process.StandardError.ReadToEndAsync()
    $lastProgressAt = [DateTime]::UtcNow
    $lastProgressBytes = [long]-1
    while (-not $process.HasExited) {
        Start-Sleep -Milliseconds 250
        $now = [DateTime]::UtcNow
        if (
            ($now - $lastProgressAt).TotalSeconds -ge
            $script:DownloadProgressIntervalSec
        ) {
            $currentBytes = Get-SafeFileLength $Destination
            if ($currentBytes -ne $lastProgressBytes) {
                $totalBytes = Get-DownloadTotalBytes $headerPath
                Write-Step (Format-DownloadProgress `
                    -Bytes $currentBytes -TotalBytes $totalBytes)
                $lastProgressBytes = $currentBytes
            }
            $lastProgressAt = $now
        }
    }
    $process.WaitForExit()
    $stdout = $stdoutTask.Result
    $stderr = $stderrTask.Result
    $exitCode = $process.ExitCode
    $process.Dispose()
    $text = (($stdout + [Environment]::NewLine + $stderr).Trim())
    $httpCode = 0
    if ($text -match "HTTP_CODE:(\d{3})") {
        $httpCode = [int]$Matches[1]
    }
    Remove-Item -LiteralPath $headerPath -Force -ErrorAction SilentlyContinue
    return [pscustomobject]@{
        ExitCode = $exitCode
        HttpCode = $httpCode
        Output = $text
        DownloadBytes = (Get-SafeFileLength $Destination)
    }
}

function Invoke-CurlDownload {
    param(
        [string]$Url,
        [string]$Destination,
        [int]$TimeoutSec
    )
    $curl = Get-CurlCommand
    $resumeFrom = Get-SafeFileLength $Destination
    $result = Invoke-CurlProcessOnce `
        -CurlPath $curl -Url $Url -Destination $Destination `
        -TimeoutSec $TimeoutSec -Resume $true
    if (
        $result.ExitCode -eq 33 -and
        $result.HttpCode -eq 200 -and
        $resumeFrom -gt 0
    ) {
        Write-Step (
            "Server does not support byte ranges; restarting this " +
            "attempt without resume"
        )
        $result = Invoke-CurlProcessOnce `
            -CurlPath $curl -Url $Url -Destination $Destination `
            -TimeoutSec $TimeoutSec -Resume $false
    }
    $result | Add-Member -NotePropertyName ResumeFrom `
        -NotePropertyValue $resumeFrom -Force
    return $result
}

function Get-CurlErrorInfo {
    param([object]$Result)
    $message = ($Result.Output -replace "HTTP_CODE:\d{3}", "").Trim()
    if (-not $message) {
        $message = "curl exited with code $($Result.ExitCode)"
    }
    switch ($Result.ExitCode) {
        6 {
            return [pscustomobject]@{
                Kind = "dns"
                Type = "curl exit 6 (could not resolve host)"
                Message = $message
                Retryable = $false
            }
        }
        7 {
            return [pscustomobject]@{
                Kind = "connection"
                Type = "curl exit 7 (connection failed)"
                Message = $message
                Retryable = $true
            }
        }
        18 {
            return [pscustomobject]@{
                Kind = "connection"
                Type = "curl exit 18 (partial transfer)"
                Message = $message
                Retryable = $true
            }
        }
        22 {
            return [pscustomobject]@{
                Kind = "http"
                Type = "curl exit 22 (HTTP $($Result.HttpCode))"
                Message = $message
                Retryable = $false
            }
        }
        28 {
            return [pscustomobject]@{
                Kind = "timeout"
                Type = "curl exit 28 (timeout)"
                Message = $message
                Retryable = $true
            }
        }
        33 {
            return [pscustomobject]@{
                Kind = "range"
                Type = "curl exit 33 (range request failed)"
                Message = $message
                Retryable = $false
            }
        }
        35 {
            return [pscustomobject]@{
                Kind = "tls"
                Type = "curl exit 35 (TLS failure)"
                Message = $message
                Retryable = $false
            }
        }
        52 {
            return [pscustomobject]@{
                Kind = "connection"
                Type = "curl exit 52 (empty reply)"
                Message = $message
                Retryable = $true
            }
        }
        56 {
            return [pscustomobject]@{
                Kind = "connection"
                Type = "curl exit 56 (receive failure)"
                Message = $message
                Retryable = $true
            }
        }
        default {
            return [pscustomobject]@{
                Kind = "error"
                Type = "curl exit $($Result.ExitCode)"
                Message = $message
                Retryable = $false
            }
        }
    }
}

function New-DownloadFailureMessage {
    param(
        [string]$Url,
        [double]$Elapsed,
        [object]$Info,
        [int]$AttemptCount,
        [string]$PartialPath,
        [int]$BudgetSec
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
        ("Total download budget: {0}s" -f $BudgetSec),
        (
            "Check your proxy or network, pass -Proxy <url> " +
            "(or set SDD_PROXY / HTTPS_PROXY), or download " +
            "sdd-kit.zip manually and install it offline with " +
            "-SourcePath <sdd-kit.zip>."
        ),
        ("  gh release download --repo {0} --pattern sdd-kit.zip" -f $Repo),
        "  .\install.ps1 -SourcePath .\sdd-kit.zip -Force"
    )
    if ($PartialPath -and (Test-Path -LiteralPath $PartialPath)) {
        $lines = @($lines) + @(
            (
                (
                    "Partial download kept at {0} ({1} bytes); " +
                    "rerun the installer to resume."
                ) -f
                $PartialPath, (Get-SafeFileLength $PartialPath)
            )
        )
    }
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
        Type = "download timeout budget exhausted"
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
        $attemptTimeout = Get-DownloadAttemptTimeout `
            -RemainingSec $remaining `
            -AttemptLimitSec $script:DownloadAttemptTimeoutSec
        $resumeFrom = Get-SafeFileLength $Destination
        Write-Step (
            (
                "Downloading {0} (attempt {1}/{2}, timeout {3}s, " +
                "resume from {4} bytes)"
            ) -f
            $Url, $attempt, $script:DownloadMaxAttempts,
            $attemptTimeout, $resumeFrom
        )
        $started = [DateTime]::UtcNow
        try {
            $result = Invoke-CurlDownload -Url $Url `
                -Destination $Destination -TimeoutSec $attemptTimeout
        } catch {
            $elapsed = ([DateTime]::UtcNow - $started).TotalSeconds
            $info = [pscustomobject]@{
                Kind = "error"
                Type = "download helper error"
                Message = [string]$_
                Retryable = $false
            }
            Stop-Install (New-DownloadFailureMessage `
                -Url $Url -Elapsed $elapsed -Info $info `
                -AttemptCount $attempt -PartialPath $Destination `
                -BudgetSec $script:DownloadTimeoutSec)
        }
        $elapsed = ([DateTime]::UtcNow - $started).TotalSeconds
        if ($result.HttpCode -eq 404) {
            if (Test-Path -LiteralPath $Destination) {
                Remove-Item -LiteralPath $Destination -Force `
                    -ErrorAction SilentlyContinue
            }
            return $false
        }
        $alreadyComplete = (
            $result.HttpCode -eq 416 -and
            (Get-SafeFileLength $Destination) -gt 0
        )
        if ($result.ExitCode -ne 0 -and -not $alreadyComplete) {
            $lastInfo = Get-CurlErrorInfo $result
            $lastElapsed = $elapsed
            $canRetry = (
                $lastInfo.Retryable -and
                $attempt -lt $script:DownloadMaxAttempts -and
                ([DateTime]::UtcNow -lt $deadline)
            )
            if (-not $canRetry) {
                Stop-Install (New-DownloadFailureMessage `
                    -Url $Url -Elapsed $lastElapsed -Info $lastInfo `
                    -AttemptCount $attempt -PartialPath $Destination `
                    -BudgetSec $script:DownloadTimeoutSec)
            }
            $backoff = [Math]::Min(2, $attempt)
            $remaining = [int][Math]::Floor(
                ($deadline - [DateTime]::UtcNow).TotalSeconds
            )
            if ($remaining -le $backoff) {
                Stop-Install (New-DownloadFailureMessage `
                    -Url $Url -Elapsed $lastElapsed -Info $lastInfo `
                    -AttemptCount $attempt -PartialPath $Destination `
                    -BudgetSec $script:DownloadTimeoutSec)
            }
            Write-Step (
                (
                    "Download attempt {0}/{1} failed after {2:N1}s: " +
                    "{3} ({4}); retrying in {5}s"
                ) -f
                $attempt, $script:DownloadMaxAttempts, $elapsed,
                $lastInfo.Kind, $lastInfo.Type, $backoff
            )
            Start-Sleep -Seconds $backoff
            continue
        }
        if (-not (Test-Path -LiteralPath $Destination)) {
            $lastInfo = [pscustomobject]@{
                Kind = "error"
                Type = "curl exit 0 (missing downloaded file)"
                Message = "curl succeeded but did not create $Destination."
                Retryable = $false
            }
            $lastElapsed = $elapsed
            Stop-Install (New-DownloadFailureMessage `
                -Url $Url -Elapsed $lastElapsed -Info $lastInfo `
                -AttemptCount $attempt -PartialPath $Destination `
                -BudgetSec $script:DownloadTimeoutSec)
        }
        if ($alreadyComplete) {
            Write-Step "Server reports the archive is already complete"
        }
        $size = (Get-Item -LiteralPath $Destination).Length
        if (-not (Test-ZipArchive $Destination)) {
            Remove-Item -LiteralPath $Destination -Force `
                -ErrorAction SilentlyContinue
            Stop-Install (
                "Downloaded archive failed zip validation and was " +
                "removed: $Destination"
            )
        }
        Write-Step ("Download complete in {0:N1}s" -f $elapsed)
        Write-Step ("Archive size: {0} bytes" -f $size)
        return $true
    }
    Stop-Install (New-DownloadFailureMessage `
        -Url $Url -Elapsed $lastElapsed -Info $lastInfo `
        -AttemptCount $attempt -PartialPath $Destination `
        -BudgetSec $script:DownloadTimeoutSec)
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
        if (Test-Path -LiteralPath $candidate -PathType Leaf) {
            $isZip = [IO.Path]::GetExtension($candidate) -ieq ".zip"
            if (-not $isZip) {
                $isZip = Test-ZipHeader $candidate
            }
            if (-not $isZip) {
                Stop-Install (
                    "SourcePath must be an sdd-kit directory or .zip " +
                    "archive: $candidate"
                )
            }
            Write-Step "Extracting local archive $candidate"
            $extract = Join-Path $temp "source"
            try {
                Expand-ZipArchive -ArchivePath $candidate `
                    -DestinationPath $extract
            } catch {
                Stop-Install (
                    "Could not extract SourcePath archive " +
                    "${candidate}: $($_.Exception.Message)"
                )
            }
            $sourceRoot = Find-KitSourceRoot $extract
            if (-not $sourceRoot) {
                Stop-Install (
                    "SourcePath archive does not look like sdd-kit: " +
                    $candidate
                )
            }
        } else {
            if (-not (Test-Path (Join-Path $candidate "sdd/scripts/sdd.py"))) {
                Stop-Install "SourcePath is not an sdd-kit checkout: $candidate"
            }
            $sourceRoot = $candidate
        }
        Write-Step "Using local source $sourceRoot"
    } else {
        $zip = ""
        $downloaded = $false
        if ($Ref -eq "latest") {
            $kitVersion = Get-KitVersion $PSScriptRoot
            $releaseUrl = (
                "https://github.com/$Repo/releases/latest/download/sdd-kit.zip"
            )
            $zip = Get-DownloadCachePath $releaseUrl
            $downloaded = Save-KitArchive -Url $releaseUrl -Destination $zip
            if (-not $downloaded) {
                Write-Step (
                    "no release published yet; trying tag v$kitVersion, " +
                    "then main (unreleased)"
                )
                $tagUrl = (
                    "https://github.com/$Repo/archive/refs/tags/v$kitVersion.zip"
                )
                $zip = Get-DownloadCachePath $tagUrl
                $downloaded = Save-KitArchive -Url $tagUrl -Destination $zip
                if (-not $downloaded) {
                    Write-Step (
                        "tag v$kitVersion not found; installing from main " +
                        "(unreleased)"
                    )
                    $mainUrl = (
                        "https://github.com/$Repo/archive/refs/heads/main.zip"
                    )
                    $zip = Get-DownloadCachePath $mainUrl
                    $downloaded = Save-KitArchive -Url $mainUrl -Destination $zip
                }
            }
        } elseif ($Ref -match '^v?[0-9]') {
            $url = "https://github.com/$Repo/archive/refs/tags/$Ref.zip"
            $zip = Get-DownloadCachePath $url
            $downloaded = Save-KitArchive -Url $url -Destination $zip
        } else {
            $url = "https://github.com/$Repo/archive/refs/heads/$Ref.zip"
            $zip = Get-DownloadCachePath $url
            $downloaded = Save-KitArchive -Url $url -Destination $zip
        }

        if (-not $downloaded) {
            Stop-Install "Could not download sdd-kit from $Repo ($Ref)."
        }

        $extract = Join-Path $temp "extract"
        try {
            Expand-ZipArchive -ArchivePath $zip -DestinationPath $extract
        } catch {
            Stop-Install (
                "Could not extract downloaded archive " +
                "${zip}: $($_.Exception.Message)"
            )
        }
        $sourceRoot = Get-ChildItem -LiteralPath $extract -Directory -Force |
            Select-Object -First 1 -ExpandProperty FullName
        if (
            -not $sourceRoot -or
            -not (Test-Path (Join-Path $sourceRoot "sdd/scripts/sdd.py"))
        ) {
            Stop-Install "Downloaded archive does not look like sdd-kit."
        }
        if (Test-Path -LiteralPath $zip) {
            Remove-Item -LiteralPath $zip -Force -ErrorAction SilentlyContinue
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
