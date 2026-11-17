#!/usr/bin/env python3
"""Refresh the venera-lean manifests from the latest GitHub release.

Writes the current manifest plus a versioned snapshot for every release, so
'scoop install venera-lean@<version>' works without relying on git history.
"""

import json
import os
import pathlib
import sys
import urllib.request

OWNER = 'Arteiimis'
REPO = 'venera-lean'
HOME = f'https://github.com/{OWNER}/{REPO}'
BUCKET = pathlib.Path(__file__).resolve().parent.parent / 'bucket'
ASSET_SUFFIX = 'windows-x64.zip'


def api(path):
    request = urllib.request.Request(
        f'https://api.github.com{path}',
        headers={
            'Accept': 'application/vnd.github+json',
            'User-Agent': 'scoop-venera-manifest-updater',
            **(
                {'Authorization': f'Bearer {os.environ["GH_TOKEN"]}'}
                if os.environ.get('GH_TOKEN')
                else {}
            ),
        },
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def download(url):
    request = urllib.request.Request(
        url, headers={'User-Agent': 'scoop-venera-manifest-updater'}
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read().decode('utf-8')


def zip_hash(version, release):
    asset = next(
        (item for item in release['assets'] if item['name'] == 'SHA256SUMS'), None
    )
    if asset is None:
        sys.exit('Release has no SHA256SUMS asset')
    expected = f'venera-lean-{version}-{ASSET_SUFFIX}'
    for line in download(asset['browser_download_url']).splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1] == expected:
            return parts[0].lower()
    sys.exit(f'SHA256SUMS has no entry for {expected}')


def manifest(version, digest):
    return {
        '$schema': 'https://raw.githubusercontent.com/ScoopInstaller/Scoop/master/schema.json',
        '##': f'Auto-generated from {HOME}/releases by scripts/update_manifest.py',
        'version': version,
        'description': 'Comic reader. Windows build of Venera Lean, an independently maintained fork of Venera Prime.',
        'homepage': HOME,
        'license': 'GPL-3.0-only',
        'url': f'{HOME}/releases/download/v{version}/venera-lean-{version}-{ASSET_SUFFIX}',
        'hash': digest,
        'bin': [['venera-lean.exe', 'venera-lean']],
        'shortcuts': [['venera-lean.exe', 'Venera Lean']],
        'checkver': {'github': HOME},
        'autoupdate': {
            'url': f'{HOME}/releases/download/v$version/venera-lean-$version-{ASSET_SUFFIX}',
            'hash': {
                'url': f'{HOME}/releases/download/v$version/SHA256SUMS',
                # No '$' anchor: the checksum asset may use CRLF line endings.
                'regex': rf'(?m)^([a-fA-F0-9]{{64}})\s+venera-lean-$version-{ASSET_SUFFIX.replace(".", r"\.")}',
            },
        },
        'notes': [
            'Comics and app data are not stored inside the app directory.',
            'Data lives in %APPDATA%\\Arteiimis\\Venera Lean and is shared by every installed version, so downgrading after a newer version migrated the data can break the app. Export a backup before switching versions.',
            'The Windows build is not code signed; SmartScreen may warn about an unknown publisher on the first launch.',
        ],
    }


def write(path, data):
    text = json.dumps(data, indent=4, ensure_ascii=False) + '\n'
    if path.exists() and path.read_text(encoding='utf-8') == text:
        return False
    path.write_text(text, encoding='utf-8')
    return True


def main():
    release = api(f'/repos/{OWNER}/{REPO}/releases/latest')
    if release.get('draft') or release.get('prerelease'):
        sys.exit('Latest release is a draft or prerelease')
    version = release['tag_name'].lstrip('v')
    digest = zip_hash(version, release)
    data = manifest(version, digest)
    BUCKET.mkdir(parents=True, exist_ok=True)
    changed = write(BUCKET / 'venera-lean.json', data)
    changed = write(BUCKET / f'venera-lean@{version}.json', data) or changed
    print(f'venera-lean {version} sha256={digest} changed={changed}')


if __name__ == '__main__':
    main()
