"""Pluggable install destinations (targets) for the skills installer.

A Target knows where skills live for one consumer tool
(`resolve_location`), how a skill directory is copied (`copy_skill`), where
the installer lockfile goes (`lockfile_path`), and any tool-specific
permission step (`permission_hook`). All tool-specific layout strings must
live in the concrete target modules, never in install_skills.py.

Add a new consumer tool by dropping a module here that subclasses Target
and decorates the class with @register.
"""

from pathlib import Path


class Target:
    """Base class: one install destination per consumer tool."""

    name = "abstract"
    supports_opencode_features = False
    conflicts_only_selected = False

    def resolve_location(self, scope: str, home: str | None, project: str | None,
                         cwd: str, env) -> Path:
        """Return the install root for scope 'global' or 'project'."""
        raise NotImplementedError

    def project_base(self, project: str | None, cwd: str) -> Path:
        """Consumer project directory (root, not the skills subdir)."""
        return Path(project).expanduser().resolve() if project else Path(cwd).resolve()

    def copy_skill(self, src_dir: Path, dst_dir: Path) -> None:
        """Copy one skill directory verbatim into the install root."""
        raise NotImplementedError

    def lockfile_path(self, install_root: Path) -> Path:
        """Lockfile location derived from the resolved install root."""
        raise NotImplementedError

    def permission_hook(self, action: str, slug: str,
                        context: dict | None = None) -> None:
        """Tool-specific permission step for install/update/uninstall."""

    def agents_dir(self, install_root: Path) -> Path:
        """Directory for agent markdown files beside this install root."""
        raise NotImplementedError

    def find_config(self, project_base: Path) -> Path | None:
        """Existing consumer config file in the project, if any."""
        raise NotImplementedError

    def new_config_path(self, project_base: Path) -> Path:
        """Where to create a config file when the project has none."""
        raise NotImplementedError


_REGISTRY: dict[str, type] = {}


def register(cls: type) -> type:
    _REGISTRY[cls.name] = cls
    return cls


def get_target(name: str) -> Target:
    if name not in _REGISTRY:
        raise KeyError(name)
    return _REGISTRY[name]()


def target_names() -> list[str]:
    return sorted(_REGISTRY)


from . import copilot, opencode  # noqa: E402,F401  registers built-in targets
