import json
import locale
import os
import platform
import shutil
import sqlite3
import subprocess
from datetime import datetime
from pathlib import Path


class SystemDiscoveryDriver:
    """Pure discovery driver: probes real environment and populates MyData.db without assumptions."""

    CLI_TOOLS = [
        "python", "git", "dotnet", "msbuild", "sqlite3",
        "code", "pwsh", "powershell", "winget", "pip"
    ]

    def __init__(self, base_dir: Path):
        self.base_dir = base_dir.resolve()
        self.data_dir = self.base_dir / "Data"
        self.core_dir = self.data_dir / "Core"
        self.drivers_dir = self.core_dir / "Drivers"
        self.scripts_dir = self.core_dir / "Scripts"
        self.templates_dir = self.core_dir / "Templates"
        self.tools_dir = self.core_dir / "Tools"
        self.db_path = self.data_dir / "MyData.db"

    def detect_first_use(self, conn: sqlite3.Connection) -> bool:
            cur = conn.execute("SELECT COUNT(*) FROM Application")
            count, = cur.fetchone()
            return count == 0


    def detect_git_state(self) -> tuple[bool, str, str]:
        if not shutil.which("git"):
            return False, "", ""
        try:
            res = subprocess.run(
                ["git", "rev-parse", "--is-inside-work-tree"],
                cwd=self.base_dir,
                capture_output=True,
                text=True,
                timeout=3,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if res.returncode != 0 or res.stdout.strip().lower() != "true":
                return False, "", ""
            branch = subprocess.run(
                ["git", "branch", "--show-current"],
                cwd=self.base_dir,
                capture_output=True,
                text=True,
                timeout=3,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            ).stdout.strip()
            remote = subprocess.run(
                ["git", "remote", "get-url", "origin"],
                cwd=self.base_dir,
                capture_output=True,
                text=True,
                timeout=3,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            ).stdout.strip()
            return True, branch, remote
        except Exception:
            return False, "", ""

    def resolve_docs_dirs(self) -> tuple[Path, Path, Path]:
        appdata = os.environ.get("APPDATA", "")
        appdata_docs = Path(appdata) / "HydraOS" / "Docs" if appdata else Path("C:/HydraOS/Docs")
        local_docs = Path("C:/HydraOS/Docs")
        active_docs = local_docs
        try:
            appdata_docs.mkdir(parents=True, exist_ok=True)
            active_docs = appdata_docs
        except OSError:
            local_docs.mkdir(parents=True, exist_ok=True)
            active_docs = local_docs
        return appdata_docs, local_docs, active_docs

    def probe_version(self, exe_path: str) -> str:
        for flag in ("--version", "-version", "-V"):
            try:
                res = subprocess.run(
                    [exe_path, flag],
                    capture_output=True,
                    text=True,
                    timeout=3,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                lines = (res.stdout or res.stderr or "").strip().splitlines()
                if lines:
                    first_line = lines.pop(0)
                    return first_line[:120]


            except Exception:
                continue
        return "detected"

    def run(self) -> dict:
        now = datetime.now().isoformat(timespec="seconds")
        today = datetime.now().strftime("%Y-%m-%d")

        appdata_docs, local_docs, active_docs = self.resolve_docs_dirs()
        is_git, git_branch, git_remote = self.detect_git_state()
        user_home = Path.home()

        discovered_paths = [
            ("BASE_DIR", self.base_dir, "SYSTEM"),
            ("DATA_DIR", self.data_dir, "SYSTEM"),
            ("DATABASE", self.db_path, "SYSTEM"),
            ("CORE_DIR", self.core_dir, "SYSTEM"),
            ("DRIVERS_DIR", self.drivers_dir, "SYSTEM"),
            ("SCRIPTS_DIR", self.scripts_dir, "SYSTEM"),
            ("TEMPLATES_DIR", self.templates_dir, "SYSTEM"),
            ("TOOLS_DIR", self.tools_dir, "SYSTEM"),
            ("APPDATA_DOCS_DIR", appdata_docs, "USER"),
            ("LOCAL_FALLBACK_DOCS_DIR", local_docs, "USER"),
            ("ACTIVE_DOCS_DIR", active_docs, "USER"),
            ("USER_HOME", user_home, "USER"),
            ("USER_DESKTOP", user_home / "Desktop", "USER"),
            ("USER_DOCUMENTS", user_home / "Documents", "USER"),
            ("USER_MUSIC", user_home / "Music", "USER"),
            ("USER_VIDEOS", user_home / "Videos", "USER"),
        ]

        discovered_drivers = []
        if self.drivers_dir.exists():
            for f in sorted(self.drivers_dir.iterdir()):
                if f.is_file() and f.suffix.lower() in (".py", ".cs", ".ps1"):
                    discovered_drivers.append((f.stem, str(f), "READY", now))

        discovered_tools = []
        for tool in self.CLI_TOOLS:
            exe = shutil.which(tool)
            if exe:
                discovered_tools.append((tool, "CLI_RUNTIME", exe, self.probe_version(exe), 1, now))
            else:
                discovered_tools.append((tool, "CLI_RUNTIME", "", "", 0, now))

        if self.tools_dir.exists():
            for f in sorted(self.tools_dir.iterdir()):
                if f.is_file():
                    discovered_tools.append((f.stem, "LOCAL_TOOL", str(f), "local", 1, now))

        with sqlite3.connect(self.db_path) as conn:
            conn.execute("PRAGMA foreign_keys = ON;")
            first_use = self.detect_first_use(conn)

            conn.execute("DELETE FROM Application")
            conn.execute(
                """
                INSERT INTO Application (CodexID, AppName, Version, Codename, BaseDir, FirstUse, IsGitRepo, GitBranch, InitializedAt)
                VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                ("HydraOS", "0.0.2", "PURE_OBSIDIAN", str(self.base_dir), int(first_use), int(is_git), git_branch, now),
            )

            for key, path_obj, scope in discovered_paths:
                conn.execute(
                    """
                    INSERT INTO Paths (CodexID, KeyName, FullPath, Scope, ExistsOnDisk, VerifiedAt)
                    VALUES (1, ?, ?, ?, ?, ?)
                    ON CONFLICT(KeyName) DO UPDATE SET
                        FullPath = excluded.FullPath,
                        Scope = excluded.Scope,
                        ExistsOnDisk = excluded.ExistsOnDisk,
                        VerifiedAt = excluded.VerifiedAt
                    """,
                    (key, str(path_obj), scope, int(path_obj.exists()), now),
                )

            for drv_name, drv_path, status, loaded_at in discovered_drivers:
                conn.execute(
                    """
                    INSERT INTO Drivers (CodexID, DriverName, FilePath, Status, LoadedAt)
                    VALUES (1, ?, ?, ?, ?)
                    ON CONFLICT(DriverName) DO UPDATE SET
                        FilePath = excluded.FilePath,
                        Status = excluded.Status,
                        LoadedAt = excluded.LoadedAt
                    """,
                    (drv_name, drv_path, status, loaded_at),
                )

            for tool_row in discovered_tools:
                conn.execute(
                    """
                    INSERT INTO Tools (CodexID, ToolName, Category, ExecutablePath, Version, IsAvailable, VerifiedAt)
                    VALUES (1, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(ToolName) DO UPDATE SET
                        Category = excluded.Category,
                        ExecutablePath = excluded.ExecutablePath,
                        Version = excluded.Version,
                        IsAvailable = excluded.IsAvailable,
                        VerifiedAt = excluded.VerifiedAt
                    """,
                    tool_row,
                )

            conn.execute(
                """
                INSERT INTO "Index" (CodexID, EntryDate, Title, Summary, Status, CreatedAt)
                VALUES (1, ?, ?, ?, ?, ?)
                """,
                (
                    today,
                    "System Discovery & Tables Initialized",
                    f"Host {platform.node()} | Paths: {len(discovered_paths)} | Drivers: {len(discovered_drivers)} | Tools: {sum(1 for t in discovered_tools if t == 1)}",
                    "COMPLETED",
                    now,
                ),
            )
            conn.commit()

        sys_locale = locale.getlocale() or "pt_PT"
        context = {
            "app_name": "HydraOS",
            "version": "0.0.2",
            "theme": "PureObsidian",
            "power_profile": "HighPerf",
            "effects_enabled": "true",
            "effects_enabled_json": "true",
            "first_use": str(first_use).lower(),
            "first_use_json": "true" if first_use else "false",
            "is_git_repo": str(is_git).lower(),
            "is_git_repo_json": "true" if is_git else "false",
            "git_branch": git_branch,
            "git_remote": git_remote,
            "culture": sys_locale,
            "currency": "EUR",
            "currency_symbol": "€",
            "phone_prefix": "+351",
            "phone_format": "### ### ###",
            "encoding": "UTF-8",
            "hostname": platform.node(),
            "username": os.environ.get("USERNAME") or "unknown",
            "os_info": f"{platform.system()} {platform.release()}",
            "architecture": platform.machine(),
            "data_dir": str(self.data_dir).replace("\\", "/"),
            "database": str(self.db_path).replace("\\", "/"),
            "db_path": str(self.db_path).replace("\\", "/"),
            "drivers_dir": str(self.drivers_dir).replace("\\", "/"),
            "scripts_dir": self.scripts_dir.as_posix(),
            "templates_dir": self.templates_dir.as_posix(),
            "tools_dir": self.tools_dir.as_posix(),
            "appdata_dir": appdata_docs.as_posix(),
            "local_fallback_dir": local_docs.as_posix(),
            "active_docs_dir": active_docs.as_posix(),
            "storage_json": "[]",
            "discovered_at": now,
        }

        for tpl_name, out_name in (
            ("defaults.cfg.tpl", "defaults.cfg"),
            ("host.json.tpl", "host.json"),
            ("application.json.tpl", "application.json"),
        ):
            tpl_file = self.templates_dir / tpl_name
            if tpl_file.exists():
                rendered = tpl_file.read_text(encoding="utf-8")
                for key, val in context.items():
                    rendered = rendered.replace("{" + key + "}", str(val))
                (self.data_dir / out_name).write_text(rendered, encoding="utf-8")

            return {
            "first_use": first_use,
            "is_git_repo": is_git,
            "paths_count": len(discovered_paths),
            "drivers_count": len(discovered_drivers),
            "tools_available": [name for (name, _, _, _, avail, _) in discovered_tools if avail == 1],
        }


