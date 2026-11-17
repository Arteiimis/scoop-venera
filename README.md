# scoop-venera

Scoop bucket for [Venera Lean](https://github.com/Arteiimis/venera-lean), a comic reader for Windows and Android.

## Install

```powershell
scoop bucket add venera https://github.com/Arteiimis/scoop-venera
scoop install venera-lean
```

## Update

```powershell
scoop update
scoop status
scoop update venera-lean
```

`scoop update` on its own only refreshes the bucket; the app is upgraded by `scoop update venera-lean` (or `scoop update *`).

## Manage versions

```powershell
scoop install venera-lean@2026.11.0   # install a specific version alongside the current one
scoop list venera-lean                # show installed versions
scoop reset venera-lean@2026.11.0      # switch the active version
scoop hold venera-lean                # freeze the app so 'scoop update' leaves it alone
scoop unhold venera-lean
scoop cleanup venera-lean             # delete versions that are no longer active
scoop uninstall venera-lean           # remove the app, keeps user data
```

Older versions are resolved from the versioned manifests in `bucket/`, which `scripts/update_manifest.py` writes for every release.

## Where your data lives

Venera Lean stores everything outside the install directory, so `scoop cleanup`, `scoop reset` and reinstalling never touch it:

- App data: `%APPDATA%\Arteiimis\Venera Lean`
- Comics: wherever you pointed the app (local comics are referenced, never copied)

`scoop uninstall venera-lean` leaves that directory in place. Delete it yourself if you want a clean slate.

Because every installed version shares one data directory, **do not downgrade after a newer version has migrated the data**. Run `scoop hold venera-lean` if you need a stable version, and export a backup (Settings → App → Export App Data) before switching.

## Notes

- Only Windows x64 is published here. Android builds are APKs on the [releases page](https://github.com/Arteiimis/venera-lean/releases).
- The build is not code signed, so SmartScreen may warn on first launch.
- The manifest is refreshed automatically (scheduled workflow) from the latest GitHub release and its `SHA256SUMS` asset.
