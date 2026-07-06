"""Mod Organizer 2 game plugin for SPT (Single Player Tarkov), 4.x generation.

Verified against a real SPT 4.x install and the MO2 2.5.2 basic_games API.
Key facts this file relies on:

Install layout (GAME_PATH = the EFT client root the user browses to)::

    <GAME_PATH>/
      EscapeFromTarkov.exe          the game client (BepInEx doorstop-hooked)
      winhttp.dll, doorstop_config.ini
      BepInEx/plugins/              client mods live here (spt/ is the base install)
      SPT/
        SPT.Server.exe             HTTPS server on 127.0.0.1:6969
        SPT.Launcher.exe
        SPT_Data/
        user/
          mods/                    server mods (C# dll folders) - VFS managed
          profiles/                saves (+ profiles/backups)   - real disk
          logs/                    runtime logs                 - real disk
          certs/                   self-signed TLS cert         - real disk

Because the server writes user data relative to its own working directory
(SPT/), runtime `SPT/user` output is synced from MO2's overwrite back to the
real game directory. `user/mods` is deliberately excluded: it stays in the
virtual tree so MO2 manages server mods like any other mod.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from PyQt6.QtCore import QDir, QFileInfo, qWarning

import mobase

from ..basic_features import BasicModDataChecker, GlobPatterns
from ..basic_game import BasicGame


class SPTModDataChecker(BasicModDataChecker):
    """Recognise/fix SPT 4.0 mod archive layouts.

    Per the SPT wiki (Installing Mods / Mod Types), correctly packaged 4.0 mods
    ship a top-level ``BepInEx/`` and/or ``SPT/`` folder dropped into the game
    root as-is:

    * client mods -> ``BepInEx/plugins`` (prepatchers -> ``BepInEx/patchers``)
    * server mods -> ``SPT/user/mods/<Mod>`` (C#)
    * combination mods ship both

    So ``valid=["BepInEx", "SPT"]`` accepts any correctly structured mod. The
    ``move`` rules only help loose/legacy client archives (a stray ``plugins``
    folder or bare ``*.dll``). A bare ``user/`` at the archive root is
    intentionally NOT marked valid: with GameDataPath="" it would install to
    ``<root>/user`` instead of the correct ``<root>/SPT/user``.

    Deliberately conservative: anything else is left INVALID rather than guessed
    at (a manual-install prompt beats a wrong auto-install). A single
    arbitrarily-named wrapper folder (e.g. ``MyMod v1.2/`` containing
    ``BepInEx/``) is not yet auto-unfolded; revisit with real samples if that
    layout proves common.
    """

    def __init__(self) -> None:
        super().__init__(
            GlobPatterns(
                valid=["BepInEx", "SPT"],
                move={
                    # order matters: first match wins
                    "plugins": "BepInEx/",
                    "patchers": "BepInEx/",
                    "config": "BepInEx/",
                    "*.dll": "BepInEx/plugins/",
                },
            )
        )


class SPTGame(BasicGame, mobase.IPluginFileMapper):
    Name = "SPT Support Plugin"
    Author = "SPT Community"
    Version = "1.0.1"
    Description = "Adds support for SPT (Single Player Tarkov), 4.x generation."

    GameName = "SPT"
    GameShortName = "spt"
    GameBinary = "SPT/SPT.Launcher.exe"
    GameDataPath = ""  # mods overlay the game root (BepInEx/ and SPT/user/mods/)
    GameSaveExtension = "json"
    GameSavesDirectory = "%GAME_PATH%/SPT/user/profiles"

    # Runtime-write dirs pre-created on real disk. MO2 still catches some newly
    # created files in overwrite with a root overlay, so _sync_runtime_overwrite
    # is the persistence safety net.
    _WRITE_THROUGH_DIRS = (
        "SPT/user/profiles",
        "SPT/user/logs",
        "SPT/user/certs",
        "SPT/user/launcher",
        "SPT/user/sptappdata",
        "SPT/user/sptRegistry",
        "SPT/user/sptSettings",
    )
    _RUNTIME_USER_DIR = "SPT/user"
    _RUNTIME_SYNC_EXCLUDES = {"mods"}

    def __init__(self):
        BasicGame.__init__(self)
        mobase.IPluginFileMapper.__init__(self)

    def init(self, organizer: mobase.IOrganizer) -> bool:
        BasicGame.init(self, organizer)
        self._register_mod_data_checker(SPTModDataChecker())
        organizer.onAboutToRun(lambda _path: self._on_about_to_run())
        organizer.onFinishedRun(lambda _path, _result: self._sync_runtime_overwrite())
        return True

    def _register_mod_data_checker(self, checker: mobase.ModDataChecker) -> bool:
        register_feature = getattr(self, "_register_feature", None)
        if callable(register_feature):
            return register_feature(checker)

        self._featureMap[mobase.ModDataChecker] = checker
        return True

    def executables(self) -> list[mobase.ExecutableInfo]:
        game = self.gameDirectory()
        spt_dir = QDir(game.absoluteFilePath("SPT"))
        return [
            mobase.ExecutableInfo(
                "SPT Server",
                QFileInfo(game.absoluteFilePath("SPT/SPT.Server.exe")),
            ).withWorkingDirectory(spt_dir),
            mobase.ExecutableInfo(
                "SPT Launcher",
                QFileInfo(game.absoluteFilePath("SPT/SPT.Launcher.exe")),
            ).withWorkingDirectory(spt_dir),
        ]

    def gameVersion(self) -> str:
        # SPT version is stamped into the server assembly at build time.
        version = mobase.getFileVersion(
            self.gameDirectory().absoluteFilePath("SPT/SPT.Server.exe")
        )
        return version or super().gameVersion()

    def mappings(self) -> list[mobase.Mapping]:
        game = self.gameDirectory()
        result: list[mobase.Mapping] = []
        for rel in self._WRITE_THROUGH_DIRS:
            real = game.absoluteFilePath(rel)
            m = mobase.Mapping()
            m.createTarget = True
            m.isDirectory = True
            m.source = real
            m.destination = real
            result.append(m)
        return result

    def _on_about_to_run(self) -> bool:
        # Flush previous SPT runtime output before building a new VFS tree.
        self._sync_runtime_overwrite()

        game = self.gameDirectory()
        if game.exists():
            for rel in self._WRITE_THROUGH_DIRS:
                Path(game.absoluteFilePath(rel)).mkdir(parents=True, exist_ok=True)
        return True

    def _sync_runtime_overwrite(self) -> None:
        overwrite_user = Path(self._organizer.overwritePath()) / self._RUNTIME_USER_DIR
        if not overwrite_user.exists():
            return

        real_user = Path(self.gameDirectory().absoluteFilePath(self._RUNTIME_USER_DIR))
        real_user.mkdir(parents=True, exist_ok=True)

        for child in list(overwrite_user.iterdir()):
            if child.name.casefold() in self._RUNTIME_SYNC_EXCLUDES:
                continue
            try:
                self._move_into(child, real_user / child.name)
            except OSError as error:
                qWarning(f"SPT: failed to sync {child} to real user data: {error}")

        self._remove_empty_dirs(overwrite_user)

    def _move_into(self, source: Path, target: Path) -> None:
        if not source.exists():
            return

        if source.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            for child in list(source.iterdir()):
                self._move_into(child, target / child.name)
            source.rmdir()
            return

        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            if target.is_dir():
                shutil.rmtree(target)
            else:
                target.unlink()
        shutil.move(str(source), str(target))

    def _remove_empty_dirs(self, path: Path) -> None:
        if not path.exists() or not path.is_dir():
            return

        for child in list(path.iterdir()):
            if child.name.casefold() in self._RUNTIME_SYNC_EXCLUDES:
                continue
            self._remove_empty_dirs(child)
        try:
            path.rmdir()
        except OSError:
            pass
