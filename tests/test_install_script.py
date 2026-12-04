import os
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path


KIT_ROOT = Path(__file__).resolve().parents[1]
POWERSHELL = shutil.which("pwsh") or shutil.which("powershell")

HARNESS = r"""
$ErrorActionPreference = "Stop"
$kit = $env:SDD_TEST_KIT
$log = $env:SDD_TEST_URL_LOG

function Write-UrlLog {
    param([string]$Line)
    Add-Content -LiteralPath $log -Value $Line
}

function New-MissingError {
    $message = "Response status code does not indicate success: 404 (Not Found)."
    $exception = New-Object System.Exception $message
    $response = [pscustomobject]@{ StatusCode = 404 }
    Add-Member -InputObject $exception -MemberType NoteProperty `
        -Name Response -Value $response
    return $exception
}

function New-NetworkError {
    return New-Object System.Exception "The remote name could not be resolved."
}

function Invoke-WebRequest {
    [CmdletBinding()]
    param(
        [string]$Uri,
        [string]$OutFile,
        [string]$Method = "Get",
        [switch]$UseBasicParsing
    )
    Write-UrlLog ("{0} {1}" -f $Method.ToUpperInvariant(), $Uri)
    if ($Method -eq "Head") {
        throw (New-MissingError)
    }
    if ($Uri -match "/releases/latest/download/sdd-kit\.zip$") {
        if ($env:SDD_TEST_NETWORK_ERROR -eq "1") {
            throw (New-NetworkError)
        }
        if ($env:SDD_TEST_MISSING_RELEASE -eq "1") {
            throw (New-MissingError)
        }
        Copy-Item -LiteralPath $env:SDD_TEST_ZIP -Destination $OutFile -Force
        return
    }
    if ($Uri -match "/archive/refs/tags/(.+)\.zip$") {
        if ($env:SDD_TEST_MISSING_TAG -and $Matches[1] -eq $env:SDD_TEST_MISSING_TAG) {
            throw (New-MissingError)
        }
        Copy-Item -LiteralPath $env:SDD_TEST_ZIP -Destination $OutFile -Force
        return
    }
    if ($Uri -match "/archive/refs/heads/(.+)\.zip$") {
        Copy-Item -LiteralPath $env:SDD_TEST_ZIP -Destination $OutFile -Force
        return
    }
    throw (New-MissingError)
}

$installArgs = @{
    Repo = "example/sdd-kit"
    InstallDir = $env:SDD_TEST_INSTALL_DIR
    NoPath = $true
}
if ($env:SDD_TEST_REF) {
    $installArgs.Ref = $env:SDD_TEST_REF
}
& (Join-Path $kit "install.ps1") @installArgs
"""


@unittest.skipUnless(POWERSHELL, "PowerShell is required for installer tests")
class InstallScriptTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        root = Path(cls.temp.name)
        cls.archive = root / "sdd-kit.zip"
        cls.harness = root / "harness.ps1"
        cls.harness.write_text(HARNESS, encoding="utf-8")
        with zipfile.ZipFile(cls.archive, "w", zipfile.ZIP_DEFLATED) as bundle:
            for source in sorted((KIT_ROOT / "sdd").rglob("*")):
                if not source.is_file():
                    continue
                if "__pycache__" in source.parts or source.suffix == ".pyc":
                    continue
                relative = source.relative_to(KIT_ROOT).as_posix()
                bundle.write(source, "sdd-kit/" + relative)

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
    ):
        with tempfile.TemporaryDirectory() as work:
            work_path = Path(work)
            url_log = work_path / "urls.log"
            install_dir = work_path / "install"
            url_log.write_text("", encoding="utf-8")
            env = os.environ.copy()
            env.pop("PYTHONPATH", None)
            env.update(
                {
                    "SDD_TEST_KIT": str(KIT_ROOT),
                    "SDD_TEST_ZIP": str(self.archive),
                    "SDD_TEST_URL_LOG": str(url_log),
                    "SDD_TEST_INSTALL_DIR": str(install_dir),
                    "SDD_TEST_MISSING_RELEASE": "1" if missing_release else "0",
                    "SDD_TEST_NETWORK_ERROR": "1" if network_error else "0",
                    "SDD_TEST_MISSING_TAG": missing_tag,
                    "SDD_TEST_REF": ref,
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
            return result, output, urls

    def test_no_release_falls_back_to_version_tag_without_download_failed(self):
        version = (KIT_ROOT / "sdd" / "VERSION").read_text(
            encoding="utf-8"
        ).strip()
        result, output, urls = self._run_installer(missing_release=True)
        self.assertEqual(result.returncode, 0, output)
        self.assertNotIn("Download failed", output)
        self.assertNotIn("404", output)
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
        result, output, urls = self._run_installer(
            missing_release=True,
            missing_tag=f"v{version}",
        )
        self.assertEqual(result.returncode, 0, output)
        self.assertNotIn("Download failed", output)
        self.assertNotIn("404", output)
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
        result, output, urls = self._run_installer()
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
        result, output, urls = self._run_installer(network_error=True)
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
                result, output, urls = self._run_installer(ref=ref)
                self.assertEqual(result.returncode, 0, output)
                self.assertEqual(
                    urls,
                    [f"GET https://github.com/example/sdd-kit/{path}"],
                )
                self.assertNotIn("releases/latest", output)

    def test_embedded_version_matches_repository_version(self):
        version = (KIT_ROOT / "sdd" / "VERSION").read_text(
            encoding="utf-8"
        ).strip()
        text = (KIT_ROOT / "install.ps1").read_text(encoding="utf-8")
        self.assertIn(f'$script:EmbeddedVersion = "{version}"', text)


class InstallScriptStaticTest(unittest.TestCase):
    def test_irm_installer_supports_release_and_local_source(self):
        text = (KIT_ROOT / "install.ps1").read_text(encoding="utf-8")
        for expected in (
            "[CmdletBinding()]",
            "[string]$Repo",
            "[string]$Ref = \"latest\"",
            "[string]$SourcePath",
            "[switch]$NoPath",
            "[switch]$Force",
            "sdd/scripts/sdd.py",
            "releases/latest/download/sdd-kit.zip",
            "archive/refs/heads/main.zip",
            "SetEnvironmentVariable(\"Path\"",
            "Refusing to install to a drive root",
            "must not contain each other",
            "sdd init",
        ):
            self.assertIn(expected, text)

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


if __name__ == "__main__":
    unittest.main()
