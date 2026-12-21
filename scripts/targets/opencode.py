"""OpenCode V2 install target.

All OpenCode-specific layout knowledge lives here: the `.opencode/skills`
project layout, the `.config/opencode/skills` global layout with
XDG_CONFIG_HOME support, and the lockfile convention (a dotfile sibling of
the skills root).
"""

import shutil
from pathlib import Path

from . import Target, register


@register
class OpenCodeTarget(Target):
    name = "opencode"
    supports_opencode_features = True
    PROJECT_DIR = ".opencode"
    SKILLS_DIR = "skills"
    LOCKFILE_NAME = ".skills-installer.lock.json"

    def resolve_location(self, scope: str, home: str | None, project: str | None,
                         cwd: str, env) -> Path:
        if scope == "global":
            if home:
                base = Path(home).expanduser().resolve() / ".config"
            else:
                xdg = env.get("XDG_CONFIG_HOME", "")
                base = (Path(xdg).resolve() if xdg and Path(xdg).is_absolute()
                        else Path(env.get("HOME", str(Path.home()))) / ".config")
            return base / self.name / self.SKILLS_DIR
        return self.project_base(project, cwd) / self.PROJECT_DIR / self.SKILLS_DIR

    def lockfile_path(self, install_root: Path) -> Path:
        return install_root.parent / self.LOCKFILE_NAME

    AGENTS_DIR = "agents"

    def agents_dir(self, install_root: Path) -> Path:
        """V2 agent files: .opencode/agents/ (project) or <config>/agents/."""
        return install_root.parent / self.AGENTS_DIR

    def copy_skill(self, src_dir: Path, dst_dir: Path) -> None:
        shutil.copytree(src_dir, dst_dir, dirs_exist_ok=True)

    def permission_hook(self, action: str, slug: str,
                        context: dict | None = None) -> None:
        """OpenCode needs no extra permissions; phase 4c will use this hook."""

    CONFIG_NAMES = ("opencode.jsonc", "opencode.json")

    def find_config(self, project_base: Path) -> Path | None:
        for name in self.CONFIG_NAMES:
            path = project_base / name
            if path.is_file():
                return path
        return None

    def new_config_path(self, project_base: Path) -> Path:
        return project_base / "opencode.json"
