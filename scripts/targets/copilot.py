"""GitHub Copilot skill locations for project and personal installations."""

import shutil
from pathlib import Path

from . import Target, register


@register
class CopilotTarget(Target):
    name = "copilot"
    conflicts_only_selected = True

    def resolve_location(self, scope: str, home: str | None, project: str | None,
                         cwd: str, env) -> Path:
        if scope == "global":
            base = Path(home).expanduser() if home else Path(env.get("HOME") or Path.home())
            return base.resolve() / ".copilot" / "skills"
        return self.project_base(project, cwd) / ".github" / "skills"

    def lockfile_path(self, install_root: Path) -> Path:
        return install_root.parent / ".skills-installer.lock.json"

    def copy_skill(self, src_dir: Path, dst_dir: Path) -> None:
        shutil.copytree(src_dir, dst_dir, dirs_exist_ok=True)
