#!/usr/bin/env python3
"""Install the tested macOS arm64 scanner versions only inside .tools/."""
import hashlib
import io
import pathlib
import platform
import subprocess
import tarfile
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
if platform.system() != 'Darwin' or platform.machine() != 'arm64':
    raise SystemExit('This bootstrap targets macOS arm64. Install equivalent official releases locally on other hosts.')
TOOLS = ROOT / '.tools'
BIN = TOOLS / 'bin'
BIN.mkdir(parents=True, exist_ok=True)
# SHA256 digests from official GitHub release assets, captured 2026-12-09.
RELEASES = [
    ('trivy', 'aquasecurity/trivy', 'v0.77.0', 'trivy_0.77.0_macOS-ARM64.tar.gz', '83a0ed9b360e31c07b9bdfed3dadea01136f83fbe3b7f6f57112b2aa033783c5'),
    ('osv-scanner', 'google/osv-scanner', 'v2.7.1', 'osv-scanner_darwin_arm64', 'b22c02877a811c8f78956e8643efa554932b7378f590d13f8e97d4e9448a29f3'),
    ('gitleaks', 'gitleaks/gitleaks', 'v8.30.1', 'gitleaks_8.30.1_darwin_arm64.tar.gz', 'b40ab0ae55c505963e365f271a8d3846efbc170aa17f2607f13df610a9aeb6a5'),
    ('trufflehog', 'trufflesecurity/trufflehog', 'v3.100.1', 'trufflehog_3.100.1_darwin_arm64.tar.gz', 'baf7600403c029adcaabbc7efd262c5e26b7c654fb88d7334eb56682aaa2f000'),
    ('actionlint', 'rhysd/actionlint', 'v1.7.12', 'actionlint_1.7.12_darwin_arm64.tar.gz', 'aba9ced2dee8d27fecca3dc7feb1a7f9a52caefa1eb46f3271ea66b6e0e6953f'),
]
for name, repo, tag, asset, digest in RELEASES:
    cached = TOOLS / asset
    if not cached.exists():
        urllib.request.urlretrieve(f'https://github.com/{repo}/releases/download/{tag}/{asset}', cached)
    data = cached.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise SystemExit(f'Checksum mismatch: {asset}')
    if asset.endswith('.tar.gz'):
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            # Extract only the expected regular binary, never paths or links.
            member = next(m for m in archive.getmembers() if pathlib.PurePosixPath(m.name).name == name and m.isfile())
            data = archive.extractfile(member).read()
    target = BIN / name
    target.write_bytes(data)
    target.chmod(0o755)
    print(f'Installed {name} {tag}, checksum verified')
venv = TOOLS / 'venv'
if not venv.exists():
    subprocess.run(['python3', '-m', 'venv', str(venv)], check=True)
subprocess.run([str(venv / 'bin/pip'), 'install', 'semgrep==1.188.0', 'checkov==3.4.14'], check=True)
