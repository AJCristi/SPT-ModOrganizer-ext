# SPT Support Plugin for Mod Organizer 2

Use Mod Organizer 2 to manage SPT 4.x client and server mods.

Tested with MO2 2.5.2 and SPT 4.0.13.

## Requirements

| Requirement | Version |
| --- | --- |
| Mod Organizer 2 | 2.5.2 or newer recommended |
| SPT | 4.x |
| Windows | Required |

SPT 3.x/Aki is not supported.

## Install

1. Close MO2.
2. Download the release zip.
3. Extract it into your MO2 install folder.
4. Start MO2 and create/select an SPT instance.
5. When asked for the game folder, choose the SPT client root.

Choose the folder with `EscapeFromTarkov.exe`, `BepInEx`, `winhttp.dll`, and the
nested `SPT` folder.

Correct: `C:\Games\SPT`

Wrong: `C:\Games\SPT\SPT`

## Launch

Run these from MO2:

1. `SPT Server`
2. `SPT Launcher`

Wait for the server to finish starting before opening the launcher.

## Mods

Install mods through MO2 like normal.

| Mod Type | Expected Path |
| --- | --- |
| Client/BepInEx mods | `BepInEx/plugins/...` |
| Server mods | `SPT/user/mods/...` |

Most SPT 4.x mods should contain `BepInEx/`, `SPT/`, or both.

Loose client DLL mods are installed to `BepInEx/plugins/` automatically.

## Saves

Profiles and user data stay in your real SPT install under `SPT/user`.

Server mods stay virtual under `SPT/user/mods` so MO2 can enable and disable
them cleanly.

## Notes

Some overwrite files are normal, including BepInEx logs/configs, EFT `Logs/`,
launcher cache, and SPT backup files.

Update SPT outside MO2, then test with a small mod list before enabling all mods.
