# Update Control 1.9.1 — Rebuild-Worksheet (MediaPortal 1.39)

## Ausgangslage

| | |
|---|---|
| Original | "Update Control" 1.9.1, Micropolis, 20.02.2016 (MediaPortal Extensions, Plugins / System / Utilities), keine Quelle verfuegbar |
| Plan | Neubau (S): Prozess-Plugin, Windows Update Agent per Late-Binding-COM, Skin-Properties, Setup-Dialog |

## Umsetzung (Neubau, C#)

- `src/UpdateControlPlugin.cs`: `IPlugin` + `ISetupForm` (`GetHome(out ...)`), `CompatibleVersion("1.39.0.0", "1.4.0.0")`.
  Windows Update ueber `Type.GetTypeFromProgID("Microsoft.Update.Session")` + `InvokeMember`:
  `CreateUpdateSearcher()` -> `Search("IsInstalled=0 and Type='Software' and IsHidden=0")` -> `Updates.Count`.
  Check laeuft in einem Hintergrund-Thread (Start blockiert MediaPortal nicht, Start-Rueckkehr nach 2 ms).
  Skin-Properties `#UpdateControl.PendingUpdates/Status/LastCheck` via `GUIPropertyManager.SetProperty`.
  Konfiguration `%Config%\UpdateControl.xml` (`CheckOnStart`), Setup-Dialog: Checkbox, "Check now", "Open Windows Update" (`ms-settings:windowsupdate`), "Save", "Close".
- `UpdateControl.csproj`: .NET 4.7.2, AnyCPU, Referenzen Core/Utils/Common.Utils (1.39) + WinForms. Build ueber `mp-tools/build_plugin.py` x64/x86: 0 Fehler, 4/6 Warnungen, 13.312 B AnyCPU.

## Tests

| Lauf | Ergebnis |
|---|---|
| Build x64 / x86 | 0 Fehler, 13.312 B AnyCPU |
| x64 Client | `Plugin: '...\UpdateControl.dll' / Version: 1.9.1.0`, `starting (MediaPortal 1.39 rebuild 1.9.1.999)`, nach ~13 s `UpdateControl: 1 update(s) available (count=1)` (echte Antwort des Windows Update Agent) |
| x86 Client | dito, `1 update(s) available (count=1)` |
| Paketinstall x64 | 2 Dateien, danach `1 update(s) available (count=1)` aus dem Paket |

Nicht geprueft: Update-Installation aus MediaPortal heraus (bewusst Windows Update ueberlassen, braucht Adminrechte).

## Paket

`tools/build_template.py` (Vorlage NetworkDriveReconnector), MpeIndex `installable=1`, `tools/package.py` -> 1 Datei, 7.936 B,
SHA-256 `eed5981da8d95a1cdf7d4cc782f709ee2fe27a05c35d8815fa4f03dd469e60e3`.
