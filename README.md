# Update Control for MediaPortal 1.39

## Original project

- Original repository: https://www.team-mediaportal.com/extensions/plugins/system-utilities/update-control
- Original author(s): Micropolis
- Licence: No licence restrictions apply to this clean-room rebuild; the original source is unavailable and all rights remain with the original author.
- This repository is an unofficial MediaPortal 1.39 port maintained by the
  Mediaportal-Plugin-Team. All credit for the original work remains with its authors.

A MediaPortal **process plugin** that checks Windows Update for pending software
updates when MediaPortal starts (in a background thread, using the Windows Update
Agent COM API `Microsoft.Update.Session`) and publishes the result as skin
properties:

| Property | Meaning |
|---|---|
| `#UpdateControl.PendingUpdates` | number of pending software updates (`?` on error) |
| `#UpdateControl.Status` | `Windows is up to date` / `N update(s) available` / error text |
| `#UpdateControl.LastCheck` | timestamp `yyyy-MM-dd HH:mm` of the last check |

This is a **clean-room rebuild** of the old plugin "Update Control" (Micropolis,
repository version 1.9.1, no public source) for MediaPortal 1.39. Installing
updates stays in Windows Update (needs administrator rights) - the setup dialog
offers `Open Windows Update` (`ms-settings:windowsupdate`).

## Version and package

| Item | Value |
|---|---|
| Version | **1.9.1.999** |
| Package | `dist/UpdateControl-1.9.1.999-MP139.mpe1` - 1 payload file, 7.936 B |
| Plugin | `%Plugins%\Process\UpdateControl.dll` - AnyCPU, 13.312 B, .NET Framework 4.7.2 |

## Configuration

`%Config%\UpdateControl.xml` (`<UpdateControl CheckOnStart="true" />`), edited in
*MediaPortal Configuration > Plugins > Update Control*: checkbox "Check Windows
Update when MediaPortal starts", buttons **Check now**, **Open Windows Update**,
**Save**, **Close**. Default: check on start enabled (`DefaultEnabled` returns
false so the plugin is opt-in in the plugin list).

## Log lines

```
UpdateControl: starting (MediaPortal 1.39 rebuild 1.9.1.999)
UpdateControl: 1 update(s) available (count=1)
```
or `UpdateControl: Windows is up to date (count=0)`.

## Verification

| Check | Result |
|---|---|
| Build x64 / x86 (MSBuild, Build Tools 18) | 0 errors (4 / 6 warnings), AnyCPU 13.312 B |
| Client x64 | `Plugin: '...\Plugins\process\UpdateControl.dll' / Version: 1.9.1.0`; starts; background check logs `UpdateControl: 1 update(s) available (count=1)` (real Windows Update Agent answer on the test machine) |
| Client x86 | same, `1 update(s) available (count=1)` |
| Package install (x64) | 2 files written; loads and reports the count from the package |

Not verified: installing updates from MediaPortal (by design left to Windows
Update; the Windows Update Agent search needs no admin rights, installation does).

Origin: see `NOTICE.md`.
