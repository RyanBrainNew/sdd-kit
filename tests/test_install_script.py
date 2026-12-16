import io
import http.client
import os
import re
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import unittest
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


KIT_ROOT = Path(__file__).resolve().parents[1]
PWSH = shutil.which("pwsh")
POWERSHELL = shutil.which("pwsh") or shutil.which("powershell")
WINDOWS_POWERSHELL = shutil.which("powershell")
CURL = shutil.which("curl.exe") or shutil.which("curl")

PROXY_ENV_NAMES = (
    "SDD_PROXY",
    "HTTPS_PROXY",
    "https_proxy",
    "HTTP_PROXY",
    "http_proxy",
    "NO_PROXY",
    "no_proxy",
    "ALL_PROXY",
    "all_proxy",
)


def clean_env():
    env = os.environ.copy()
    for name in PROXY_ENV_NAMES:
        env.pop(name, None)
    return env


def make_zip_bytes(size=16 * 1024):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_STORED) as bundle:
        bundle.writestr("sdd-kit/payload.bin", b"x" * max(1, size - 200))
    return buffer.getvalue()


class RangeState:
    def __init__(self):
        self.ranges = []
        self.served = []
        self.requests = 0
        self.lock = threading.Lock()


class RangeServer:
    def __init__(
        self,
        payload,
        *,
        chunk_size=1024,
        delay=0.2,
        support_range=True,
        fail_first_after=None,
        omit_length=False,
    ):
        self.payload = payload
        self.chunk_size = chunk_size
        self.delay = delay
        self.support_range = support_range
        self.fail_first_after = fail_first_after
        self.omit_length = omit_length
        self.state = RangeState()
        self.stop = threading.Event()
        self.server = None
        self.thread = None

    def __enter__(self):
        payload = self.payload
        options = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.0"

            def do_GET(self):
                with options.state.lock:
                    options.state.requests += 1
                    request_number = options.state.requests
                header = self.headers.get("Range", "")
                start = 0
                match = re.match(r"bytes=(\d+)-", header)
                if match:
                    start = int(match.group(1))
                if start >= len(payload):
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{len(payload)}")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                partial = bool(match) and options.support_range
                if not partial:
                    start = 0
                remaining = payload[start:]
                if partial:
                    self.send_response(206)
                    self.send_header(
                        "Content-Range",
                        f"bytes {start}-{len(payload) - 1}/{len(payload)}",
                    )
                else:
                    self.send_response(200)
                self.send_header("Content-Type", "application/zip")
                if not options.omit_length:
                    self.send_header("Content-Length", str(len(remaining)))
                self.end_headers()
                with options.state.lock:
                    options.state.ranges.append(start)
                served = 0
                limit = len(remaining)
                if (
                    options.fail_first_after is not None
                    and request_number == 1
                ):
                    limit = min(limit, options.fail_first_after)
                try:
                    for offset in range(0, limit, options.chunk_size):
                        if options.stop.is_set():
                            return
                        end = min(offset + options.chunk_size, limit)
                        self.wfile.write(remaining[offset:end])
                        self.wfile.flush()
                        served += end - offset
                        if options.delay:
                            time.sleep(options.delay)
                except (BrokenPipeError, ConnectionResetError, OSError):
                    pass
                finally:
                    with options.state.lock:
                        options.state.served.append(served)
                if limit < len(remaining):
                    self.close_connection = True

            def log_message(self, format, *args):
                return

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(
            target=self.server.serve_forever, daemon=True
        )
        self.thread.start()
        return self

    @property
    def url(self):
        return (
            f"http://127.0.0.1:{self.server.server_port}/sdd-kit.zip"
        )

    def __exit__(self, exc_type, exc, traceback):
        self.stop.set()
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()


class ForwardProxy:
    def __init__(self, origin_port):
        self.origin_port = origin_port
        self.seen = []
        self.stop = threading.Event()
        self.server = None
        self.thread = None

    def __enter__(self):
        origin_port = self.origin_port
        seen = self.seen

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.0"

            def do_GET(self):
                seen.append(self.path)
                target = urlsplit(self.path)
                if target.scheme != "http" or not target.hostname:
                    self.send_error(400, "absolute http URI required")
                    return
                path = target.path or "/"
                if target.query:
                    path += "?" + target.query
                headers = {
                    name: value
                    for name, value in self.headers.items()
                    if name.lower() != "host"
                }
                connection = http.client.HTTPConnection(
                    "127.0.0.1", origin_port, timeout=15
                )
                try:
                    connection.request("GET", path, headers=headers)
                    response = connection.getresponse()
                    self.send_response(response.status)
                    for name, value in response.getheaders():
                        if name.lower() in ("connection", "transfer-encoding"):
                            continue
                        self.send_header(name, value)
                    self.end_headers()
                    while True:
                        chunk = response.read(8192)
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError, OSError):
                    pass
                finally:
                    connection.close()

            def log_message(self, format, *args):
                return

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(
            target=self.server.serve_forever, daemon=True
        )
        self.thread.start()
        return self

    @property
    def url(self):
        return f"http://127.0.0.1:{self.server.server_port}"

    def __exit__(self, exc_type, exc, traceback):
        self.stop.set()
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()


def run_powershell_harness(script, env_extra, runtime=None, timeout=90):
    with tempfile.TemporaryDirectory() as work:
        harness = Path(work) / "harness.ps1"
        harness.write_text(script, encoding="utf-8")
        env = clean_env()
        for name in (
            "PYTHONPATH",
            "SDD_CURL",
            "SDD_DOWNLOAD_TIMEOUT",
            "SDD_DOWNLOAD_ATTEMPT_TIMEOUT",
            "SDD_DOWNLOAD_ATTEMPTS",
        ):
            env.pop(name, None)
        env.update(
            {
                "SDD_TEST_KIT": str(KIT_ROOT),
                "PYTHONIOENCODING": "utf-8",
            }
        )
        env.update({str(key): str(value) for key, value in env_extra.items()})
        result = subprocess.run(
            [
                runtime or POWERSHELL,
                "-NoProfile",
                "-NonInteractive",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(harness),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=timeout,
        )
        return result, result.stdout + result.stderr


HARNESS = r"""
$ErrorActionPreference = "Stop"
$kit = $env:SDD_TEST_KIT
$env:SDD_CURL = $env:SDD_TEST_MOCK_CURL

$installArgs = @{
    Repo = "example/sdd-kit"
    InstallDir = $env:SDD_TEST_INSTALL_DIR
    NoPath = $true
}
if ($env:SDD_TEST_REF) {
    $installArgs.Ref = $env:SDD_TEST_REF
}
if ($env:SDD_TEST_TIMEOUT_SEC) {
    $installArgs.TimeoutSec = [int]$env:SDD_TEST_TIMEOUT_SEC
}
if ($env:SDD_TEST_ATTEMPT_TIMEOUT_SEC) {
    $installArgs.AttemptTimeoutSec = [int]$env:SDD_TEST_ATTEMPT_TIMEOUT_SEC
}
if ($env:SDD_TEST_MAX_ATTEMPTS) {
    $installArgs.MaxAttempts = [int]$env:SDD_TEST_MAX_ATTEMPTS
}
if ($env:SDD_TEST_PROXY) {
    $installArgs.Proxy = $env:SDD_TEST_PROXY
}
if ($env:SDD_TEST_SOURCE_PATH) {
    $installArgs.SourcePath = $env:SDD_TEST_SOURCE_PATH
}
& (Join-Path $kit "install.ps1") @installArgs
"""

MOCK_CURL = r"""
$ErrorActionPreference = "Stop"
$url = $args[-1]
$dest = ""
$timeout = 0
$resume = $false
$proxy = ""
for ($i = 0; $i -lt $args.Count; $i++) {
    switch ($args[$i]) {
        "-o" {
            $i++
            $dest = [string]$args[$i]
        }
        "--max-time" {
            $i++
            $timeout = [int]$args[$i]
        }
        "--continue-at" {
            $i++
            $resume = $true
        }
        "--proxy" {
            $i++
            $proxy = [string]$args[$i]
        }
    }
}
Add-Content -LiteralPath $env:SDD_TEST_URL_LOG -Value ("GET {0}" -f $url)
if ($env:SDD_TEST_TIMEOUT_LOG) {
    Add-Content -LiteralPath $env:SDD_TEST_TIMEOUT_LOG -Value $timeout
}
if ($env:SDD_TEST_RESUME_LOG) {
    Add-Content -LiteralPath $env:SDD_TEST_RESUME_LOG -Value $resume
}
if ($env:SDD_TEST_PROXY_LOG) {
    Add-Content -LiteralPath $env:SDD_TEST_PROXY_LOG -Value $proxy
}
$counterPath = $env:SDD_TEST_COUNTER
$counter = 0
if ($counterPath -and (Test-Path -LiteralPath $counterPath)) {
    $counter = [int](Get-Content -LiteralPath $counterPath -Raw)
}
$counter++
if ($counterPath) {
    Set-Content -LiteralPath $counterPath -Value $counter
}

function Write-CurlError {
    param([string]$Message)
    Write-Output $Message
}

if ($env:SDD_TEST_TIMEOUT_ERROR -eq "1") {
    if ($env:SDD_TEST_TIMEOUT_SLEEP) {
        Start-Sleep -Seconds ([int]$env:SDD_TEST_TIMEOUT_SLEEP)
    }
    if ($dest) {
        Set-Content -LiteralPath $dest -Value ("partial" * 128) -NoNewline
    }
    Write-CurlError "curl: (28) Operation timed out after $timeout seconds"
    Write-Output "HTTP_CODE:200"
    exit 28
}
if (
    $env:SDD_TEST_CONNECTION_RESETS -and
    $counter -le [int]$env:SDD_TEST_CONNECTION_RESETS
) {
    Write-CurlError "curl: (56) Recv failure: Connection reset by peer"
    Write-Output "HTTP_CODE:0"
    exit 56
}
if ($url -match "/releases/latest/download/sdd-kit\.zip$") {
    if ($env:SDD_TEST_NETWORK_ERROR -eq "1") {
        Write-CurlError "curl: (6) Could not resolve host"
        Write-Output "HTTP_CODE:0"
        exit 6
    }
    if ($env:SDD_TEST_MISSING_RELEASE -eq "1") {
        Write-CurlError "curl: (22) The requested URL returned error: 404"
        Write-Output "HTTP_CODE:404"
        exit 22
    }
    Copy-Item -LiteralPath $env:SDD_TEST_ZIP -Destination $dest -Force
    Write-Output "HTTP_CODE:200"
    exit 0
}
if ($url -match "/archive/refs/tags/(.+)\.zip$") {
    if ($env:SDD_TEST_MISSING_TAG -and $Matches[1] -eq $env:SDD_TEST_MISSING_TAG) {
        Write-CurlError "curl: (22) The requested URL returned error: 404"
        Write-Output "HTTP_CODE:404"
        exit 22
    }
    Copy-Item -LiteralPath $env:SDD_TEST_ZIP -Destination $dest -Force
    Write-Output "HTTP_CODE:200"
    exit 0
}
if ($url -match "/archive/refs/heads/(.+)\.zip$") {
    Copy-Item -LiteralPath $env:SDD_TEST_ZIP -Destination $dest -Force
    Write-Output "HTTP_CODE:200"
    exit 0
}
Write-CurlError "curl: (22) The requested URL returned error: 404"
Write-Output "HTTP_CODE:404"
exit 22
"""

DOT_SOURCE_HARNESS = r"""
$ErrorActionPreference = "Stop"
. (Join-Path $env:SDD_TEST_KIT "install.ps1")
$started = Get-Date
$failed = $false
try {
    Save-KitArchive -Url $env:SDD_TEST_URL -Destination $env:SDD_TEST_DEST
    Write-Host "UNEXPECTED_SUCCESS"
} catch {
    $failed = $true
    $elapsed = ((Get-Date) - $started).TotalSeconds
    Write-Host ("ELAPSED={0:N3}" -f $elapsed)
    Write-Host ("ERROR={0}" -f $_)
}
Write-Host (
    "PARTIAL_EXISTS={0}" -f (Test-Path -LiteralPath $env:SDD_TEST_DEST)
)
if (Test-Path -LiteralPath $env:SDD_TEST_DEST) {
    Write-Host (
        "PARTIAL_SIZE={0}" -f
        (Get-Item -LiteralPath $env:SDD_TEST_DEST).Length
    )
}
if ($failed) {
    exit 1
}
"""

DOT_SOURCE_SUCCESS_HARNESS = r"""
$ErrorActionPreference = "Stop"
. (Join-Path $env:SDD_TEST_KIT "install.ps1")
Save-KitArchive -Url $env:SDD_TEST_URL -Destination $env:SDD_TEST_DEST
Write-Host (
    "SIZE={0}" -f (Get-Item -LiteralPath $env:SDD_TEST_DEST).Length
)
"""

DOT_SOURCE_PROXY_SUCCESS_HARNESS = r"""
$ErrorActionPreference = "Stop"
. (Join-Path $env:SDD_TEST_KIT "install.ps1") `
    -Proxy $env:SDD_TEST_PROXY
Save-KitArchive -Url $env:SDD_TEST_URL -Destination $env:SDD_TEST_DEST
Write-Host (
    "SIZE={0}" -f (Get-Item -LiteralPath $env:SDD_TEST_DEST).Length
)
"""

DOT_SOURCE_RESULT_HARNESS = r"""
$ErrorActionPreference = "Stop"
. (Join-Path $env:SDD_TEST_KIT "install.ps1")
$result = Save-KitArchive -Url $env:SDD_TEST_URL `
    -Destination $env:SDD_TEST_DEST
Write-Host ("RESULT={0}" -f $result)
Write-Host (
    "PARTIAL_EXISTS={0}" -f (Test-Path -LiteralPath $env:SDD_TEST_DEST)
)
if (Test-Path -LiteralPath $env:SDD_TEST_DEST) {
    Write-Host (
        "PARTIAL_SIZE={0}" -f
        (Get-Item -LiteralPath $env:SDD_TEST_DEST).Length
    )
}
"""

DOT_SOURCE_CONFIG_HARNESS = r"""
$ErrorActionPreference = "Stop"
$kit = $env:SDD_TEST_KIT
$params = @{}
if ($env:SDD_TEST_TIMEOUT_SEC) {
    $params.TimeoutSec = [int]$env:SDD_TEST_TIMEOUT_SEC
}
if ($env:SDD_TEST_ATTEMPT_TIMEOUT_SEC) {
    $params.AttemptTimeoutSec = [int]$env:SDD_TEST_ATTEMPT_TIMEOUT_SEC
}
. (Join-Path $kit "install.ps1") @params
Write-Host ("TOTAL={0}" -f $script:DownloadTimeoutSec)
Write-Host ("ATTEMPT={0}" -f $script:DownloadAttemptTimeoutSec)
Write-Host (
    "LIMIT={0}" -f (
        Get-DownloadAttemptTimeout -RemainingSec 5 -AttemptLimitSec 60
    )
)
Write-Host (
    "PROGRESS_KNOWN={0}" -f (
        Format-DownloadProgress -Bytes 512 -TotalBytes 1024
    )
)
Write-Host (
    "PROGRESS_UNKNOWN={0}" -f (
        Format-DownloadProgress -Bytes 512
    )
)
"""

DOT_SOURCE_PROGRESS_HARNESS = r"""
$ErrorActionPreference = "Stop"
. (Join-Path $env:SDD_TEST_KIT "install.ps1")
$script:DownloadProgressIntervalSec = 1
Save-KitArchive -Url $env:SDD_TEST_URL -Destination $env:SDD_TEST_DEST
Write-Host (
    "SIZE={0}" -f (Get-Item -LiteralPath $env:SDD_TEST_DEST).Length
)
"""


@unittest.skipUnless(POWERSHELL, "PowerShell is required for installer tests")
class InstallScriptTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        root = Path(cls.temp.name)
        cls.archive = root / "sdd-kit.zip"
        cls.header_archive = root / "sdd-kit.bin"
        cls.bad_archive = root / "bad-sdd-kit.zip"
        cls.corrupt_archive = root / "corrupt-sdd-kit.zip"
        cls.harness = root / "harness.ps1"
        cls.mock_curl = root / "mock-curl.ps1"
        cls.harness.write_text(HARNESS, encoding="utf-8")
        cls.mock_curl.write_text(MOCK_CURL, encoding="utf-8")
        cls.corrupt_archive.write_bytes(b"this is not a zip archive\n")
        with zipfile.ZipFile(cls.archive, "w", zipfile.ZIP_DEFLATED) as bundle:
            for source in sorted((KIT_ROOT / "sdd").rglob("*")):
                if not source.is_file():
                    continue
                if "__pycache__" in source.parts or source.suffix == ".pyc":
                    continue
                relative = source.relative_to(KIT_ROOT).as_posix()
                bundle.write(source, "sdd-kit/" + relative)
        with zipfile.ZipFile(cls.bad_archive, "w", zipfile.ZIP_DEFLATED) as bundle:
            bundle.writestr("sdd-kit/README.md", "not an sdd-kit checkout\n")
        shutil.copyfile(cls.archive, cls.header_archive)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def _run_installer(
        self,
        *,
        missing_release=False,
        missing_tag="",
        ref="",
        network_error=False,
        timeout_error=False,
        timeout_sleep=None,
        connection_resets=0,
        timeout_sec=None,
        max_attempts=None,
        proxy=None,
        sdd_proxy=None,
        https_proxy=None,
    ):
        with tempfile.TemporaryDirectory() as work:
            work_path = Path(work)
            url_log = work_path / "urls.log"
            timeout_log = work_path / "timeouts.log"
            proxy_log = work_path / "proxies.log"
            counter_log = work_path / "calls.txt"
            install_dir = work_path / "install"
            url_log.write_text("", encoding="utf-8")
            timeout_log.write_text("", encoding="utf-8")
            proxy_log.write_text("", encoding="utf-8")
            counter_log.write_text("0", encoding="utf-8")
            env = clean_env()
            env.pop("PYTHONPATH", None)
            env.update(
                {
                    "SDD_TEST_KIT": str(KIT_ROOT),
                    "SDD_TEST_ZIP": str(self.archive),
                    "SDD_TEST_URL_LOG": str(url_log),
                    "SDD_TEST_TIMEOUT_LOG": str(timeout_log),
                    "SDD_TEST_COUNTER": str(counter_log),
                    "SDD_TEST_MOCK_CURL": str(self.mock_curl),
                    "SDD_TEST_INSTALL_DIR": str(install_dir),
                    "SDD_TEST_MISSING_RELEASE": "1" if missing_release else "0",
                    "SDD_TEST_NETWORK_ERROR": "1" if network_error else "0",
                    "SDD_TEST_MISSING_TAG": missing_tag,
                    "SDD_TEST_REF": ref,
                    "SDD_TEST_TIMEOUT_ERROR": "1" if timeout_error else "0",
                    "SDD_TEST_TIMEOUT_SLEEP": (
                        str(timeout_sleep) if timeout_sleep is not None else ""
                    ),
                    "SDD_TEST_CONNECTION_RESETS": str(connection_resets),
                    "SDD_TEST_TIMEOUT_SEC": (
                        str(timeout_sec) if timeout_sec is not None else ""
                    ),
                    "SDD_TEST_MAX_ATTEMPTS": (
                        str(max_attempts) if max_attempts is not None else ""
                    ),
                    "SDD_TEST_PROXY": (
                        str(proxy) if proxy is not None else ""
                    ),
                    "SDD_TEST_PROXY_LOG": str(proxy_log),
                    "PYTHONIOENCODING": "utf-8",
                }
            )
            if sdd_proxy is not None:
                env["SDD_PROXY"] = str(sdd_proxy)
            if https_proxy is not None:
                env["HTTPS_PROXY"] = str(https_proxy)
            result = subprocess.run(
                [
                    POWERSHELL,
                    "-NoProfile",
                    "-NonInteractive",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-File",
                    str(self.harness),
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
                timeout=120,
            )
            output = result.stdout + result.stderr
            urls = [
                line.strip()
                for line in url_log.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            timeouts = [
                line.strip()
                for line in timeout_log.read_text(
                    encoding="utf-8"
                ).splitlines()
                if line.strip()
            ]
            proxies = [
                line.strip()
                for line in proxy_log.read_text(
                    encoding="utf-8"
                ).splitlines()
                if line.strip()
            ]
            return (
                result,
                output,
                urls,
                timeouts,
                install_dir.exists(),
                proxies,
            )

    def _run_source_installer(self, source_path, runtime=None):
        with tempfile.TemporaryDirectory() as work:
            work_path = Path(work)
            url_log = work_path / "urls.log"
            install_dir = work_path / "install"
            temp_dir = work_path / "tmp"
            temp_dir.mkdir()
            url_log.write_text("", encoding="utf-8")
            env = clean_env()
            env.pop("PYTHONPATH", None)
            env.update(
                {
                    "SDD_TEST_KIT": str(KIT_ROOT),
                    "SDD_TEST_MOCK_CURL": str(self.mock_curl),
                    "SDD_TEST_URL_LOG": str(url_log),
                    "SDD_TEST_INSTALL_DIR": str(install_dir),
                    "SDD_TEST_SOURCE_PATH": str(source_path),
                    "TEMP": str(temp_dir),
                    "TMP": str(temp_dir),
                    "PYTHONIOENCODING": "utf-8",
                }
            )
            result = subprocess.run(
                [
                    runtime or POWERSHELL,
                    "-NoProfile",
                    "-NonInteractive",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-File",
                    str(self.harness),
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
                timeout=120,
            )
            output = result.stdout + result.stderr
            state = {
                "installed": install_dir.exists(),
                "kit_script": (
                    install_dir / "sdd" / "scripts" / "sdd.py"
                ).is_file(),
                "shim": (install_dir / "bin" / "sdd.cmd").is_file(),
                "leftover_temp": [entry.name for entry in temp_dir.iterdir()],
                "urls": [
                    line.strip()
                    for line in url_log.read_text(encoding="utf-8").splitlines()
                    if line.strip()
                ],
            }
            return result, output, state

    def _run_dot_source(self, script, env_extra, runtime=None, timeout=90):
        return run_powershell_harness(
            script,
            env_extra,
            runtime=runtime,
            timeout=timeout,
        )

    def _run_config_harness(self, env_extra=None):
        return self._run_dot_source(
            DOT_SOURCE_CONFIG_HARNESS,
            env_extra or {},
        )

    def test_no_release_falls_back_to_version_tag_without_download_failed(self):
        version = (KIT_ROOT / "sdd" / "VERSION").read_text(
            encoding="utf-8"
        ).strip()
        result, output, urls, _, _, _ = self._run_installer(missing_release=True)
        self.assertEqual(result.returncode, 0, output)
        self.assertNotIn("Download failed", output)
        self.assertNotIn("curl: (22)", output)
        self.assertIn("no release published yet", output)
        self.assertIn(f"/archive/refs/tags/v{version}.zip", output)
        self.assertNotIn("/archive/refs/heads/main.zip", output)
        self.assertIn("Installed sdd", output)
        self.assertEqual(
            urls,
            [
                "GET https://github.com/example/sdd-kit/"
                "releases/latest/download/sdd-kit.zip",
                "GET https://github.com/example/sdd-kit/"
                f"archive/refs/tags/v{version}.zip",
            ],
        )

    def test_missing_version_tag_falls_back_to_main_with_notice(self):
        version = (KIT_ROOT / "sdd" / "VERSION").read_text(
            encoding="utf-8"
        ).strip()
        result, output, urls, _, _, _ = self._run_installer(
            missing_release=True,
            missing_tag=f"v{version}",
        )
        self.assertEqual(result.returncode, 0, output)
        self.assertNotIn("Download failed", output)
        self.assertNotIn("curl: (22)", output)
        self.assertIn("installing from main (unreleased)", output)
        self.assertIn("/archive/refs/heads/main.zip", output)
        self.assertEqual(
            urls,
            [
                "GET https://github.com/example/sdd-kit/"
                "releases/latest/download/sdd-kit.zip",
                "GET https://github.com/example/sdd-kit/"
                f"archive/refs/tags/v{version}.zip",
                "GET https://github.com/example/sdd-kit/"
                "archive/refs/heads/main.zip",
            ],
        )

    def test_existing_release_does_not_fall_back(self):
        result, output, urls, _, _, _ = self._run_installer()
        self.assertEqual(result.returncode, 0, output)
        self.assertNotIn("no release published yet", output)
        self.assertNotIn("archive/refs/tags", output)
        self.assertNotIn("archive/refs/heads/main.zip", output)
        self.assertEqual(
            urls,
            [
                "GET https://github.com/example/sdd-kit/"
                "releases/latest/download/sdd-kit.zip",
            ],
        )

    def test_real_network_error_still_fails_without_tag_fallback(self):
        result, output, urls, _, _, _ = self._run_installer(network_error=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Download failed", output)
        self.assertNotIn("no release published yet", output)
        self.assertEqual(
            urls,
            [
                "GET https://github.com/example/sdd-kit/"
                "releases/latest/download/sdd-kit.zip",
            ],
        )

    def test_explicit_ref_downloads_only_requested_archive(self):
        for ref, path in (
            ("v9.9.9", "archive/refs/tags/v9.9.9.zip"),
            ("feature-install", "archive/refs/heads/feature-install.zip"),
        ):
            with self.subTest(ref=ref):
                result, output, urls, _, _, _ = self._run_installer(ref=ref)
                self.assertEqual(result.returncode, 0, output)
                self.assertEqual(
                    urls,
                    [f"GET https://github.com/example/sdd-kit/{path}"],
                )
                self.assertNotIn("releases/latest", output)

    def test_download_passes_timeout_and_reports_progress(self):
        result, output, urls, timeouts, installed, _ = self._run_installer(
            timeout_sec=7
        )
        self.assertEqual(result.returncode, 0, output)
        self.assertTrue(installed, output)
        self.assertEqual(timeouts, ["7"])
        self.assertIn("Downloading https://github.com/example/sdd-kit/", output)
        self.assertIn("timeout 7s", output)
        self.assertIn("Download complete in", output)
        self.assertIn("Archive size:", output)

    def test_download_passes_explicit_proxy_to_curl(self):
        result, output, _, _, installed, proxies = self._run_installer(
            proxy="http://127.0.0.1:7897"
        )
        self.assertEqual(result.returncode, 0, output)
        self.assertTrue(installed, output)
        self.assertEqual(proxies, ["http://127.0.0.1:7897"])
        self.assertIn("Using proxy http://127.0.0.1:7897", output)

    def test_sdd_proxy_env_and_https_proxy_fallback(self):
        result, output, _, _, installed, proxies = self._run_installer(
            sdd_proxy="http://127.0.0.1:8888",
            https_proxy="http://127.0.0.1:7897",
        )
        self.assertEqual(result.returncode, 0, output)
        self.assertTrue(installed, output)
        self.assertEqual(proxies, ["http://127.0.0.1:8888"])
        result, output, _, _, installed, proxies = self._run_installer(
            https_proxy="http://127.0.0.1:7897"
        )
        self.assertEqual(result.returncode, 0, output)
        self.assertTrue(installed, output)
        self.assertEqual(proxies, ["http://127.0.0.1:7897"])

    def test_explicit_proxy_overrides_environment(self):
        result, output, _, _, installed, proxies = self._run_installer(
            proxy="http://127.0.0.1:7897",
            sdd_proxy="http://127.0.0.1:8888",
            https_proxy="http://127.0.0.1:9999",
        )
        self.assertEqual(result.returncode, 0, output)
        self.assertTrue(installed, output)
        self.assertEqual(proxies, ["http://127.0.0.1:7897"])

    def test_no_proxy_keeps_curl_call_unchanged(self):
        result, output, _, _, installed, proxies = self._run_installer()
        self.assertEqual(result.returncode, 0, output)
        self.assertTrue(installed, output)
        self.assertEqual(proxies, [])
        self.assertNotIn("Using proxy", output)

    def test_timeout_fails_with_actionable_message_without_fallback(self):
        result, output, urls, _, installed, _ = self._run_installer(
            timeout_error=True,
            timeout_sec=2,
            max_attempts=1,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(installed, output)
        lowered = output.lower()
        self.assertIn("download failed after", lowered)
        self.assertIn("timeout", lowered)
        self.assertIn("curl exit 28", output)
        self.assertIn("releases/latest/download/sdd-kit.zip", output)
        self.assertIn("proxy", lowered)
        self.assertIn("network", lowered)
        self.assertIn("-SourcePath", output)
        self.assertIn("release download", output)
        self.assertNotIn("no release published yet", output)
        self.assertNotIn("/archive/refs/tags", output)
        self.assertNotIn("/archive/refs/heads/main.zip", output)
        self.assertEqual(
            urls,
            [
                "GET https://github.com/example/sdd-kit/"
                "releases/latest/download/sdd-kit.zip",
            ],
        )

    def test_timeout_retries_are_bounded(self):
        result, output, urls, _, installed, _ = self._run_installer(
            timeout_error=True,
            timeout_sec=10,
            max_attempts=3,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(installed, output)
        self.assertIn("(timeout, 3 attempts)", output)
        self.assertIn("attempt 1/3", output)
        self.assertIn("attempt 2/3", output)
        self.assertIn("attempt 3/3", output)
        self.assertIn("retrying in 1s", output)
        self.assertIn("retrying in 2s", output)
        self.assertEqual(len(urls), 3)
        self.assertFalse(
            any("archive/refs" in url for url in urls),
            urls,
        )

    def test_connection_reset_retries_then_succeeds(self):
        result, output, urls, _, installed, _ = self._run_installer(
            connection_resets=2,
            timeout_sec=10,
        )
        self.assertEqual(result.returncode, 0, output)
        self.assertTrue(installed, output)
        self.assertIn("retrying in 1s", output)
        self.assertIn("retrying in 2s", output)
        self.assertIn("Download complete in", output)
        self.assertEqual(len(urls), 3)

    def test_default_budget_and_attempt_cap(self):
        result, output = self._run_config_harness()
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("TOTAL=300", output)
        self.assertIn("ATTEMPT=60", output)

    def test_timeout_sec_override_total_budget(self):
        result, output = self._run_config_harness(
            {"SDD_TEST_TIMEOUT_SEC": "45"}
        )
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("TOTAL=45", output)
        result, output, _, timeouts, _, _ = self._run_installer(
            timeout_sec=45
        )
        self.assertEqual(result.returncode, 0, output)
        self.assertEqual(timeouts, ["45"])

    def test_attempt_timeout_env_override_and_precedence(self):
        result, output = self._run_config_harness(
            {
                "SDD_DOWNLOAD_ATTEMPT_TIMEOUT": "2",
                "SDD_TEST_TIMEOUT_SEC": "301",
            }
        )
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("TOTAL=301", output)
        self.assertIn("ATTEMPT=2", output)
        result, output = self._run_config_harness(
            {
                "SDD_DOWNLOAD_ATTEMPT_TIMEOUT": "2",
                "SDD_TEST_ATTEMPT_TIMEOUT_SEC": "4",
            }
        )
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("ATTEMPT=4", output)

    def test_remaining_budget_truncates_attempt(self):
        result, output = self._run_config_harness()
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("LIMIT=5", output)

    def test_progress_format_known_total(self):
        result, output = self._run_config_harness()
        self.assertEqual(result.returncode, 0, output)
        self.assertIn(
            "PROGRESS_KNOWN=Download progress: "
            "512 / 1,024 bytes (50.0%)",
            output,
        )

    def test_progress_format_unknown_total(self):
        result, output = self._run_config_harness()
        self.assertEqual(result.returncode, 0, output)
        self.assertIn(
            "PROGRESS_UNKNOWN=Download progress: 512 bytes",
            output,
        )
        unknown_line = [
            line for line in output.splitlines()
            if line.startswith("PROGRESS_UNKNOWN=")
        ]
        self.assertTrue(unknown_line, output)
        self.assertNotIn("%", unknown_line[0])

    def test_embedded_version_matches_repository_version(self):
        version = (KIT_ROOT / "sdd" / "VERSION").read_text(
            encoding="utf-8"
        ).strip()
        text = (KIT_ROOT / "install.ps1").read_text(encoding="utf-8")
        self.assertIn(f'$script:EmbeddedVersion = "{version}"', text)

    def test_source_path_zip_installs(self):
        result, output, state = self._run_source_installer(self.archive)
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("Extracting local archive", output)
        self.assertIn("Using local source", output)
        self.assertIn("Installed sdd", output)
        self.assertTrue(state["installed"], output)
        self.assertTrue(state["kit_script"], output)
        self.assertTrue(state["shim"], output)
        self.assertEqual(state["urls"], [], output)
        self.assertEqual(state["leftover_temp"], [], output)

    @unittest.skipUnless(
        WINDOWS_POWERSHELL,
        "Windows PowerShell 5.1 is required for this installer test",
    )
    def test_source_path_zip_installs_with_windows_powershell_5_1(self):
        result, output, state = self._run_source_installer(
            self.archive,
            runtime=WINDOWS_POWERSHELL,
        )
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("Extracting local archive", output)
        self.assertIn("Installed sdd", output)
        self.assertTrue(state["installed"], output)
        self.assertTrue(state["kit_script"], output)
        self.assertTrue(state["shim"], output)
        self.assertEqual(state["leftover_temp"], [], output)

    @unittest.skipUnless(PWSH, "PowerShell 7 (pwsh) is required")
    def test_source_path_zip_installs_with_pwsh(self):
        result, output, state = self._run_source_installer(
            self.archive,
            runtime=PWSH,
        )
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("Extracting local archive", output)
        self.assertIn("Installed sdd", output)
        self.assertTrue(state["installed"], output)
        self.assertTrue(state["kit_script"], output)
        self.assertTrue(state["shim"], output)
        self.assertEqual(state["leftover_temp"], [], output)

    def test_source_path_zip_detected_by_header(self):
        result, output, state = self._run_source_installer(self.header_archive)
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("Extracting local archive", output)
        self.assertIn("Installed sdd", output)
        self.assertTrue(state["kit_script"], output)

    def test_source_path_archive_without_kit_fails(self):
        result, output, state = self._run_source_installer(self.bad_archive)
        self.assertNotEqual(result.returncode, 0, output)
        self.assertIn("SourcePath archive does not look like sdd-kit", output)
        self.assertIn(str(self.bad_archive), output)
        self.assertFalse(state["installed"], output)
        self.assertEqual(state["leftover_temp"], [], output)

    def test_source_path_corrupt_zip_fails(self):
        runtimes = []
        for runtime in (WINDOWS_POWERSHELL, PWSH):
            if runtime and runtime not in runtimes:
                runtimes.append(runtime)
        for runtime in runtimes or [POWERSHELL]:
            with self.subTest(powershell=Path(runtime).name):
                result, output, state = self._run_source_installer(
                    self.corrupt_archive,
                    runtime=runtime,
                )
                self.assertNotEqual(result.returncode, 0, output)
                self.assertIn("Could not extract SourcePath archive", output)
                self.assertIn(str(self.corrupt_archive), output)
                self.assertFalse(state["installed"], output)
                self.assertEqual(state["leftover_temp"], [], output)

    def test_source_path_plain_file_fails_with_clear_message(self):
        result, output, state = self._run_source_installer(
            KIT_ROOT / "README.md"
        )
        self.assertNotEqual(result.returncode, 0, output)
        self.assertIn(
            "SourcePath must be an sdd-kit directory or .zip archive",
            output,
        )
        self.assertFalse(state["installed"], output)

    def test_source_path_directory_still_installs(self):
        result, output, state = self._run_source_installer(KIT_ROOT)
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("Using local source", output)
        self.assertIn("Installed sdd", output)
        self.assertTrue(state["installed"], output)
        self.assertTrue(state["kit_script"], output)
        self.assertTrue(state["shim"], output)
        self.assertEqual(state["leftover_temp"], [], output)


@unittest.skipUnless(
    POWERSHELL and CURL,
    "PowerShell and curl are required for installer download tests",
)
class InstallDownloadTimeoutIntegrationTest(unittest.TestCase):
    def _run_range_resume(self, runtime):
        payload = make_zip_bytes(24 * 1024)
        with RangeServer(payload, chunk_size=1024, delay=0.2) as server:
            with tempfile.TemporaryDirectory() as work:
                destination = Path(work) / "sdd-kit.zip"
                result, output = run_powershell_harness(
                    DOT_SOURCE_SUCCESS_HARNESS,
                    {
                        "SDD_TEST_URL": server.url,
                        "SDD_TEST_DEST": str(destination),
                        "SDD_DOWNLOAD_TIMEOUT": "20",
                        "SDD_DOWNLOAD_ATTEMPTS": "5",
                        "SDD_DOWNLOAD_ATTEMPT_TIMEOUT": "2",
                    },
                    runtime=runtime,
                    timeout=60,
                )
                self.assertEqual(result.returncode, 0, output)
                self.assertIn("Download complete in", output)
                self.assertGreaterEqual(len(server.state.ranges), 2, output)
                self.assertEqual(server.state.ranges[0], 0)
                for index in range(1, len(server.state.ranges)):
                    self.assertGreater(
                        server.state.ranges[index],
                        server.state.ranges[index - 1],
                        server.state.ranges,
                    )
                self.assertEqual(destination.read_bytes(), payload)
                return len(server.state.ranges)

    def _run_proxy_install(self, use_env):
        payload = make_zip_bytes(4096)
        with RangeServer(payload, chunk_size=1024, delay=0.02) as origin:
            with ForwardProxy(origin.server.server_port) as proxy:
                with tempfile.TemporaryDirectory() as work:
                    destination = Path(work) / "sdd-kit.zip"
                    env = {
                        "SDD_TEST_URL": (
                            f"http://sdd-kit.invalid:"
                            f"{origin.server.server_port}/sdd-kit.zip"
                        ),
                        "SDD_TEST_DEST": str(destination),
                        "SDD_DOWNLOAD_TIMEOUT": "15",
                        "SDD_DOWNLOAD_ATTEMPTS": "1",
                    }
                    if use_env:
                        env["SDD_PROXY"] = proxy.url
                        harness = DOT_SOURCE_SUCCESS_HARNESS
                    else:
                        env["SDD_TEST_PROXY"] = proxy.url
                        harness = DOT_SOURCE_PROXY_SUCCESS_HARNESS
                    result, output = run_powershell_harness(
                        harness,
                        env,
                        timeout=60,
                    )
                    self.assertEqual(result.returncode, 0, output)
                    self.assertTrue(proxy.seen, output)
                    self.assertTrue(
                        proxy.seen[0].lower().startswith(
                            "http://sdd-kit.invalid"
                        ),
                        proxy.seen,
                    )
                    self.assertEqual(destination.read_bytes(), payload)
                    return output

    def test_explicit_proxy_installs_through_local_forward_proxy(self):
        output = self._run_proxy_install(use_env=False)
        self.assertIn("Using proxy", output)
        self.assertIn("Download complete in", output)

    def test_sdd_proxy_env_installs_through_local_forward_proxy(self):
        output = self._run_proxy_install(use_env=True)
        self.assertIn("Using proxy", output)
        self.assertIn("Download complete in", output)

    def test_static_server_download_succeeds(self):
        payload = make_zip_bytes(2048)

        class ArchiveHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type", "application/zip")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, format, *args):
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), ArchiveHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with tempfile.TemporaryDirectory() as work:
                work_path = Path(work)
                harness = work_path / "success-harness.ps1"
                harness.write_text(
                    DOT_SOURCE_SUCCESS_HARNESS,
                    encoding="utf-8",
                )
                destination = work_path / "sdd-kit.zip"
                env = clean_env()
                env.pop("PYTHONPATH", None)
                env.pop("SDD_CURL", None)
                env.update(
                    {
                        "SDD_TEST_KIT": str(KIT_ROOT),
                        "SDD_TEST_URL": (
                            f"http://127.0.0.1:{server.server_port}"
                            "/sdd-kit.zip"
                        ),
                        "SDD_TEST_DEST": str(destination),
                        "SDD_DOWNLOAD_TIMEOUT": "5",
                        "SDD_DOWNLOAD_ATTEMPTS": "1",
                        "PYTHONIOENCODING": "utf-8",
                    }
                )
                result = subprocess.run(
                    [
                        POWERSHELL,
                        "-NoProfile",
                        "-NonInteractive",
                        "-ExecutionPolicy",
                        "Bypass",
                        "-File",
                        str(harness),
                    ],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    env=env,
                    timeout=30,
                )
                output = result.stdout + result.stderr
                self.assertEqual(result.returncode, 0, output)
                self.assertIn("Download complete in", output)
                self.assertIn(
                    f"Archive size: {len(payload)} bytes",
                    output,
                )
                self.assertIn(f"SIZE={len(payload)}", output)
                self.assertEqual(destination.read_bytes(), payload)
        finally:
            server.shutdown()
            server.server_close()

    def test_404_returns_false_and_removes_partial(self):
        class MissingHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(404)
                self.send_header("Content-Length", "0")
                self.end_headers()

            def log_message(self, format, *args):
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), MissingHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with tempfile.TemporaryDirectory() as work:
                work_path = Path(work)
                harness = work_path / "result-harness.ps1"
                harness.write_text(
                    DOT_SOURCE_RESULT_HARNESS,
                    encoding="utf-8",
                )
                destination = work_path / "missing.zip"
                destination.write_bytes(b"partial bytes")
                env = clean_env()
                env.pop("PYTHONPATH", None)
                env.pop("SDD_CURL", None)
                env.update(
                    {
                        "SDD_TEST_KIT": str(KIT_ROOT),
                        "SDD_TEST_URL": (
                            f"http://127.0.0.1:{server.server_port}"
                            "/missing.zip"
                        ),
                        "SDD_TEST_DEST": str(destination),
                        "SDD_DOWNLOAD_TIMEOUT": "5",
                        "SDD_DOWNLOAD_ATTEMPTS": "1",
                        "PYTHONIOENCODING": "utf-8",
                    }
                )
                result = subprocess.run(
                    [
                        POWERSHELL,
                        "-NoProfile",
                        "-NonInteractive",
                        "-ExecutionPolicy",
                        "Bypass",
                        "-File",
                        str(harness),
                    ],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    env=env,
                    timeout=30,
                )
                output = result.stdout + result.stderr
                self.assertEqual(result.returncode, 0, output)
                self.assertIn("RESULT=False", output)
                self.assertIn("PARTIAL_EXISTS=False", output)
                self.assertFalse(destination.exists())
        finally:
            server.shutdown()
            server.server_close()

    def test_hanging_server_times_out_within_budget(self):
        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind(("127.0.0.1", 0))
        listener.listen(5)
        port = listener.getsockname()[1]
        stop = threading.Event()
        connections = []

        def accept_without_response():
            while not stop.is_set():
                try:
                    connection, _ = listener.accept()
                except OSError:
                    return
                connections.append(connection)

        thread = threading.Thread(
            target=accept_without_response,
            daemon=True,
        )
        thread.start()
        try:
            with tempfile.TemporaryDirectory() as work:
                work_path = Path(work)
                harness = work_path / "timeout-harness.ps1"
                harness.write_text(DOT_SOURCE_HARNESS, encoding="utf-8")
                destination = work_path / "partial.zip"
                env = clean_env()
                env.pop("PYTHONPATH", None)
                env.pop("SDD_CURL", None)
                env.update(
                    {
                        "SDD_TEST_KIT": str(KIT_ROOT),
                        "SDD_TEST_URL": (
                            f"http://127.0.0.1:{port}/sdd-kit.zip"
                        ),
                        "SDD_TEST_DEST": str(destination),
                        "SDD_DOWNLOAD_TIMEOUT": "2",
                        "SDD_DOWNLOAD_ATTEMPTS": "1",
                        "PYTHONIOENCODING": "utf-8",
                    }
                )
                result = subprocess.run(
                    [
                        POWERSHELL,
                        "-NoProfile",
                        "-NonInteractive",
                        "-ExecutionPolicy",
                        "Bypass",
                        "-File",
                        str(harness),
                    ],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    env=env,
                    timeout=30,
                )
                output = result.stdout + result.stderr
                self.assertNotEqual(result.returncode, 0, output)
                self.assertNotIn("UNEXPECTED_SUCCESS", output)
                self.assertIn("Download failed after", output)
                self.assertIn("timeout", output.lower())
                self.assertIn("curl exit 28", output)
                self.assertIn("127.0.0.1", output)
                self.assertIn("-SourcePath", output)
                match = re.search(r"ELAPSED=([0-9.]+)", output)
                self.assertIsNotNone(match, output)
                elapsed = float(match.group(1))
                self.assertGreaterEqual(elapsed, 1.5)
                self.assertLess(elapsed, 15)
        finally:
            stop.set()
            listener.close()
            for connection in connections:
                try:
                    connection.close()
                except OSError:
                    pass

    def test_timeout_keeps_partial_file(self):
        payload_size = 1024 * 1024
        stop = threading.Event()

        class SlowBodyHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type", "application/zip")
                self.send_header("Content-Length", str(payload_size))
                self.end_headers()
                try:
                    for _ in range(payload_size // 1024):
                        if stop.is_set():
                            return
                        self.wfile.write(b"x" * 1024)
                        self.wfile.flush()
                        time.sleep(0.2)
                except (BrokenPipeError, ConnectionResetError, OSError):
                    return

            def log_message(self, format, *args):
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), SlowBodyHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        runtimes = [POWERSHELL]
        if WINDOWS_POWERSHELL and WINDOWS_POWERSHELL != POWERSHELL:
            runtimes.append(WINDOWS_POWERSHELL)
        try:
            for runtime in runtimes:
                with self.subTest(powershell=Path(runtime).name):
                    with tempfile.TemporaryDirectory() as work:
                        work_path = Path(work)
                        harness = work_path / "slow-body-harness.ps1"
                        harness.write_text(
                            DOT_SOURCE_HARNESS,
                            encoding="utf-8",
                        )
                        destination = work_path / "partial.zip"
                        url = (
                            f"http://127.0.0.1:{server.server_port}"
                            "/sdd-kit.zip"
                        )
                        env = clean_env()
                        env.pop("PYTHONPATH", None)
                        env.pop("SDD_CURL", None)
                        env.update(
                            {
                                "SDD_TEST_KIT": str(KIT_ROOT),
                                "SDD_TEST_URL": url,
                                "SDD_TEST_DEST": str(destination),
                                "SDD_DOWNLOAD_TIMEOUT": "3",
                                "SDD_DOWNLOAD_ATTEMPTS": "1",
                                "PYTHONIOENCODING": "utf-8",
                            }
                        )
                        result = subprocess.run(
                            [
                                runtime,
                                "-NoProfile",
                                "-NonInteractive",
                                "-ExecutionPolicy",
                                "Bypass",
                                "-File",
                                str(harness),
                            ],
                            capture_output=True,
                            text=True,
                            encoding="utf-8",
                            errors="replace",
                            env=env,
                            timeout=30,
                        )
                        output = result.stdout + result.stderr
                        self.assertNotEqual(result.returncode, 0, output)
                        self.assertNotIn("UNEXPECTED_SUCCESS", output)
                        self.assertIn("Download failed after", output)
                        self.assertIn(url, output)
                        self.assertIn("timeout", output.lower())
                        self.assertIn("curl exit 28", output)
                        self.assertIn("PARTIAL_EXISTS=True", output)
                        size_match = re.search(
                            r"PARTIAL_SIZE=(\d+)", output
                        )
                        self.assertIsNotNone(size_match, output)
                        self.assertGreater(int(size_match.group(1)), 0)
                        match = re.search(r"ELAPSED=([0-9.]+)", output)
                        self.assertIsNotNone(match, output)
                        elapsed = float(match.group(1))
                        self.assertGreaterEqual(elapsed, 1.5)
                        self.assertLess(elapsed, 15)
                        self.assertTrue(destination.exists())
        finally:
            stop.set()
            server.shutdown()
            server.server_close()

    def test_range_server_resumes_multiple_rounds(self):
        rounds = self._run_range_resume(POWERSHELL)
        self.assertGreaterEqual(rounds, 2)

    @unittest.skipUnless(
        WINDOWS_POWERSHELL,
        "Windows PowerShell 5.1 is required for this installer test",
    )
    def test_range_server_resumes_under_budget_windows_powershell_5_1(self):
        rounds = self._run_range_resume(WINDOWS_POWERSHELL)
        self.assertGreaterEqual(rounds, 2)

    @unittest.skipUnless(PWSH, "PowerShell 7 (pwsh) is required")
    def test_range_server_resumes_under_budget_pwsh(self):
        rounds = self._run_range_resume(PWSH)
        self.assertGreaterEqual(rounds, 2)

    def test_server_ignoring_range_returns_complete_file(self):
        payload = make_zip_bytes(8 * 1024)
        with RangeServer(
            payload,
            chunk_size=1024,
            delay=0.01,
            support_range=False,
        ) as server:
            with tempfile.TemporaryDirectory() as work:
                destination = Path(work) / "sdd-kit.zip"
                destination.write_bytes(payload[:4096])
                result, output = run_powershell_harness(
                    DOT_SOURCE_SUCCESS_HARNESS,
                    {
                        "SDD_TEST_URL": server.url,
                        "SDD_TEST_DEST": str(destination),
                        "SDD_DOWNLOAD_TIMEOUT": "10",
                        "SDD_DOWNLOAD_ATTEMPTS": "1",
                    },
                )
                self.assertEqual(result.returncode, 0, output)
                self.assertIn(
                    "does not support byte ranges",
                    output,
                )
                self.assertGreaterEqual(server.state.requests, 2)
                self.assertEqual(destination.read_bytes(), payload)

    def test_connection_reset_retries_and_resumes(self):
        payload = make_zip_bytes(8 * 1024)
        with RangeServer(
            payload,
            chunk_size=1024,
            delay=0.01,
            fail_first_after=4096,
        ) as server:
            with tempfile.TemporaryDirectory() as work:
                destination = Path(work) / "sdd-kit.zip"
                result, output = run_powershell_harness(
                    DOT_SOURCE_SUCCESS_HARNESS,
                    {
                        "SDD_TEST_URL": server.url,
                        "SDD_TEST_DEST": str(destination),
                        "SDD_DOWNLOAD_TIMEOUT": "10",
                        "SDD_DOWNLOAD_ATTEMPTS": "2",
                        "SDD_DOWNLOAD_ATTEMPT_TIMEOUT": "5",
                    },
                    timeout=45,
                )
                self.assertEqual(result.returncode, 0, output)
                self.assertIn("retrying in 1s", output)
                self.assertEqual(server.state.ranges, [0, 4096])
                self.assertEqual(destination.read_bytes(), payload)

    def test_valid_zip_passes_validation(self):
        payload = make_zip_bytes(4096)
        with RangeServer(payload, delay=0.01) as server:
            with tempfile.TemporaryDirectory() as work:
                destination = Path(work) / "sdd-kit.zip"
                result, output = run_powershell_harness(
                    DOT_SOURCE_SUCCESS_HARNESS,
                    {
                        "SDD_TEST_URL": server.url,
                        "SDD_TEST_DEST": str(destination),
                        "SDD_DOWNLOAD_TIMEOUT": "10",
                        "SDD_DOWNLOAD_ATTEMPTS": "1",
                    },
                )
                self.assertEqual(result.returncode, 0, output)
                self.assertIn(f"SIZE={len(payload)}", output)
                self.assertTrue(destination.exists())
                self.assertEqual(destination.read_bytes(), payload)

    def test_invalid_zip_is_removed(self):
        payload = b"this is definitely not a zip archive\n"
        with RangeServer(payload, delay=0.01) as server:
            with tempfile.TemporaryDirectory() as work:
                destination = Path(work) / "bad.zip"
                result, output = run_powershell_harness(
                    DOT_SOURCE_HARNESS,
                    {
                        "SDD_TEST_URL": server.url,
                        "SDD_TEST_DEST": str(destination),
                        "SDD_DOWNLOAD_TIMEOUT": "10",
                        "SDD_DOWNLOAD_ATTEMPTS": "1",
                    },
                )
                self.assertNotEqual(result.returncode, 0, output)
                self.assertIn("zip validation", output)
                self.assertIn("PARTIAL_EXISTS=False", output)
                self.assertFalse(destination.exists())

    def test_partial_file_resumes_into_valid_zip(self):
        payload = make_zip_bytes(8 * 1024)
        with RangeServer(payload, delay=0.01) as server:
            with tempfile.TemporaryDirectory() as work:
                destination = Path(work) / "sdd-kit.zip"
                destination.write_bytes(payload[:4096])
                result, output = run_powershell_harness(
                    DOT_SOURCE_SUCCESS_HARNESS,
                    {
                        "SDD_TEST_URL": server.url,
                        "SDD_TEST_DEST": str(destination),
                        "SDD_DOWNLOAD_TIMEOUT": "10",
                        "SDD_DOWNLOAD_ATTEMPTS": "1",
                    },
                )
                self.assertEqual(result.returncode, 0, output)
                self.assertEqual(server.state.ranges[0], 4096)
                self.assertEqual(destination.read_bytes(), payload)

    def test_slow_download_prints_progress(self):
        payload = make_zip_bytes(12 * 1024)
        with RangeServer(payload, chunk_size=1024, delay=0.2) as server:
            with tempfile.TemporaryDirectory() as work:
                destination = Path(work) / "sdd-kit.zip"
                result, output = run_powershell_harness(
                    DOT_SOURCE_PROGRESS_HARNESS,
                    {
                        "SDD_TEST_URL": server.url,
                        "SDD_TEST_DEST": str(destination),
                        "SDD_DOWNLOAD_TIMEOUT": "20",
                        "SDD_DOWNLOAD_ATTEMPTS": "5",
                        "SDD_DOWNLOAD_ATTEMPT_TIMEOUT": "2",
                    },
                    timeout=60,
                )
                self.assertEqual(result.returncode, 0, output)
                self.assertIn("Download progress:", output)
                self.assertRegex(
                    output,
                    r"Download progress: [0-9,]+ / [0-9,]+ bytes "
                    r"\([0-9]+\.[0-9]%\)",
                )
                self.assertEqual(destination.read_bytes(), payload)


class InstallScriptStaticTest(unittest.TestCase):
    def test_irm_installer_supports_release_and_local_source(self):
        text = (KIT_ROOT / "install.ps1").read_text(encoding="utf-8")
        for expected in (
            "[CmdletBinding()]",
            "[string]$Repo",
            "[string]$Ref = \"latest\"",
            "[string]$SourcePath",
            "[string]$Proxy",
            "[switch]$NoPath",
            "[switch]$Force",
            "[int]$TimeoutSec = 300",
            "[int]$AttemptTimeoutSec = 60",
            "[int]$MaxAttempts = 3",
            "sdd/scripts/sdd.py",
            "releases/latest/download/sdd-kit.zip",
            "archive/refs/heads/main.zip",
            "-TimeoutSec $attemptTimeout",
            "--max-time",
            "--proxy",
            "--continue-at",
            "SDD_PROXY",
            "HTTPS_PROXY",
            "Get-DownloadCachePath",
            "HTTP_CODE:",
            "curl exit 28",
            "Download failed after",
            "proxy or network",
            "Test-ZipHeader",
            "Find-KitSourceRoot",
            "[IO.Compression.ZipFile]::ExtractToDirectory",
            "Extracting local archive",
            "SourcePath archive does not look like sdd-kit",
            "SetEnvironmentVariable(\"Path\"",
            "Refusing to install to a drive root",
            "must not contain each other",
            "sdd init",
        ):
            self.assertIn(expected, text)
        self.assertNotIn("Expand-Archive", text)

    def test_windows_command_shim_uses_launcher(self):
        text = (KIT_ROOT / "bin" / "sdd.cmd").read_text(encoding="utf-8")
        self.assertIn("launcher.py", text)
        self.assertNotIn("PYTHONPATH", text)
        self.assertNotIn("-m sdd", text)
        ps1 = (KIT_ROOT / "bin" / "sdd.ps1").read_text(encoding="utf-8")
        self.assertIn("launcher.py", ps1)
        self.assertNotIn("PYTHONPATH", ps1)
        self.assertNotIn("-m sdd", ps1)
        shim = (KIT_ROOT / "bin" / "sdd").read_text(encoding="utf-8")
        self.assertIn("launcher.py", shim)
        self.assertNotIn("PYTHONPATH", shim)
        self.assertNotIn("-m sdd", shim)

    def test_installer_fallback_shim_uses_launcher(self):
        text = (KIT_ROOT / "install.ps1").read_text(encoding="utf-8")
        self.assertIn("sdd\\launcher.py", text)
        self.assertNotIn("PYTHONPATH", text)
        self.assertIn('Join-Path $installFull "sdd/launcher.py"', text)

    def test_installer_has_no_ps7_only_apis(self):
        text = (KIT_ROOT / "install.ps1").read_text(encoding="utf-8")
        for forbidden in (
            "ForEach-Object -Parallel",
            "Start-ThreadJob",
            "ForEach-Object -AsJob",
        ):
            self.assertNotIn(forbidden, text)
        self.assertIn("Test-ZipArchive", text)
        self.assertIn("[IO.Compression.ZipFile]::OpenRead", text)
        self.assertIn(
            "[IO.Compression.ZipFile]::ExtractToDirectory(",
            text,
        )

    def test_pip_console_script_uses_launcher(self):
        text = (KIT_ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn('sdd = "sdd.launcher:main"', text)

    def test_release_workflow_publishes_installer_and_bundle(self):
        text = (KIT_ROOT / ".github" / "workflows" / "release.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("tags:", text)
        self.assertIn("git archive", text)
        self.assertIn("dist/sdd-kit.zip", text)
        self.assertIn("dist/install.ps1", text)
        self.assertIn("gh release create", text)

    def test_readme_documents_one_line_install(self):
        text = (KIT_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("irm ", text)
        self.assertIn("install.ps1", text)

    def test_readme_documents_resumable_slow_download(self):
        text = (KIT_ROOT / "README.md").read_text(encoding="utf-8")
        for expected in (
            "--continue-at",
            "300 秒",
            "60 秒",
            "-TimeoutSec",
            "SDD_DOWNLOAD_TIMEOUT",
            "-AttemptTimeoutSec",
            "SDD_DOWNLOAD_ATTEMPT_TIMEOUT",
            "404",
            "zip 校验失败",
            "每 10 秒",
            "-Proxy",
            "SDD_PROXY",
            "HTTPS_PROXY",
        ):
            self.assertIn(expected, text)

    def test_guide_documents_resumable_slow_download(self):
        text = (KIT_ROOT / "docs" / "GUIDE.md").read_text(
            encoding="utf-8"
        )
        for expected in (
            "--continue-at",
            "300 秒",
            "60 秒",
            "sdd-kit-download-cache",
            "-TimeoutSec",
            "SDD_DOWNLOAD_TIMEOUT",
            "-AttemptTimeoutSec",
            "SDD_DOWNLOAD_ATTEMPT_TIMEOUT",
            "ZipFile",
            "每 10 秒",
            "-Proxy",
            "SDD_PROXY",
            "HTTPS_PROXY",
        ):
            self.assertIn(expected, text)


if __name__ == "__main__":
    unittest.main()

