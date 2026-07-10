# SPT plugin for Mod Organizer 2

Manage SPT 4.x client and server mods with Mod Organizer 2. Tested with MO2
2.5.2 and SPT 4.0.13 on Windows.

SPT 3.x/Aki is not supported.

## Requirements

| Software | Version |
| --- | --- |
| Mod Organizer 2 | 2.5.0 or newer; 2.5.2 recommended |
| SPT | 4.x |
| Windows | Required |

## Installation

1. Close MO2.
2. Extract the release zip into the MO2 installation folder.
3. Start MO2 and create or select an SPT instance.
4. Select the SPT client root when MO2 asks for the game folder.

The client root contains `EscapeFromTarkov.exe`, `BepInEx`, `winhttp.dll`, and
the `SPT` folder. For example, select `C:\Games\SPT`, not
`C:\Games\SPT\SPT`.

## Launching SPT

Select `Launch SPT` in MO2 and click `Run`. It starts the server and opens the
launcher once the server is accepting connections. The server, launcher, and
game all use the same virtual mod setup.

A PowerShell window may briefly appear while the launch process starts.

The separate `SPT Server` and `SPT Launcher` entries are useful for
troubleshooting. To use them:

1. Run `SPT Server` from MO2.
2. Click `Unlock` in MO2's lock dialog.
3. Run `SPT Launcher` from MO2.

Always start the launcher through MO2. A launcher started from File Explorer
cannot see enabled client mods.

## Installing mods

Install mod archives through MO2 as usual.

| Mod type | Archive path |
| --- | --- |
| Client/BepInEx mod | `BepInEx/plugins/...` |
| Server mod | `SPT/user/mods/...` |

An archive can contain `BepInEx/`, `SPT/`, or both. Extra top-level files such
as readmes and configurators are kept.

## User data

Profiles, logs, launcher data, certificates, and settings stay in the real SPT
installation under `SPT/user`. Server mods stay virtual under
`SPT/user/mods`, so enabling or disabling a mod in MO2 does not alter the SPT
installation.

## Troubleshooting

### Mods load on the server but not in the game

The launcher was probably started outside MO2. Close the game, launcher, and
server, then use `Launch SPT` from MO2.

### Core Patch Failed

Close MO2, the SPT server, the launcher, and Escape from Tarkov before trying to
recover.

1. Back up `SPT/user/profiles`.
2. Restore or reinstall a clean, matching SPT game root.
3. Check that `EscapeFromTarkov_Data/Managed/Assembly-CSharp.dll` exists and is
   not empty.
4. Remove or quarantine
   `<MO2 install>/overwrite/EscapeFromTarkov_Data/Managed`.
5. Install the fixed plugin before launching SPT through MO2 again.

Do not restore `Assembly-CSharp.dll.spt-bak` from MO2's overwrite folder unless
you have independently verified its game version and contents.
