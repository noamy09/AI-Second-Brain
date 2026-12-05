#!/usr/bin/env python3
"""
Self-Service Onboarding Script for VS Code (GitHub Copilot Chat / Agent Mode & AGENTS.md).
Configures:
1. ~/.copilot/copilot-instructions.md             -> Step-0 pointer funnel to <Vault-Root>/Home.md.
2. <VSCode-User>/prompts/second-brain.instructions.md -> User-level `applyTo: '**'` Step-0 pointer funnel.
3. ~/.copilot/skills                              -> Junction/symlink to AI-OS/Skills (auto-deduped if ~/.claude/skills or ~/.agents/skills already points there).
4. <Vault-Root>/AGENTS.md & .github/copilot-instructions.md -> Relative Step-0 pointer funnels to Home.md.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

VAULT_ROOT = Path(__file__).resolve().parents[3]
SKILLS_DIR = VAULT_ROOT / "AI-OS" / "Skills"
VAULT_POSIX = VAULT_ROOT.as_posix()

COPILOT_DIR = Path.home() / ".copilot"
GLOBAL_COPILOT_INSTRUCTIONS = COPILOT_DIR / "copilot-instructions.md"
COPILOT_SKILLS_LINK = COPILOT_DIR / "skills"

CLAUDE_SKILLS_LINK = Path.home() / ".claude" / "skills"
AGENTS_SKILLS_LINK = Path.home() / ".agents" / "skills"

VAULT_AGENTS_MD = VAULT_ROOT / "AGENTS.md"
VAULT_COPILOT_INSTRUCTIONS = VAULT_ROOT / ".github" / "copilot-instructions.md"

GLOBAL_POINTER_BODY = (
    "# Second Brain — Mandatory Step-0 Funnel\n\n"
    f"Before acting on any request in any workspace, you MUST read `{VAULT_POSIX}/Home.md` first "
    "and follow all instructions defined there.\n"
)

USER_PROFILE_INSTRUCTIONS_CONTENT = (
    "---\n"
    "name: 'Second Brain'\n"
    "description: 'Mandatory Step-0 funnel to the Second Brain Home.md single source of truth.'\n"
    "applyTo: '**'\n"
    "---\n"
    + GLOBAL_POINTER_BODY
)

WORKSPACE_POINTER_CONTENT = (
    "# Second Brain — Mandatory Step-0 Funnel\n\n"
    "Before acting on any request, you MUST read `Home.md` in the vault root first "
    "and follow all instructions defined there.\n"
)


def resolve_vscode_user_dir() -> Path:
    """Resolve the platform-specific VS Code User configuration directory."""
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
        return Path(appdata) / "Code" / "User"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "Code" / "User"
    xdg_config = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(xdg_config) / "Code" / "User"


def points_to_skills(candidate: Path) -> bool:
    """Return True if candidate exists and resolves to VAULT_ROOT/AI-OS/Skills."""
    if not os.path.lexists(str(candidate)):
        return False
    try:
        return candidate.resolve() == SKILLS_DIR.resolve()
    except OSError:
        return False


def is_link_or_junction(path: Path) -> bool:
    """Return True if path is a symlink or Windows NTFS reparse point / junction."""
    if path.is_symlink():
        return True
    if os.name == "nt":
        try:
            attrs = os.lstat(path).st_file_attributes
            return bool(attrs & 0x0400)  # FILE_ATTRIBUTE_REPARSE_POINT
        except OSError:
            return False
    return False


def remove_link_or_empty_dir(path: Path) -> bool:
    """Safely remove a symlink, junction, or empty directory without touching target contents."""
    try:
        if os.name == "nt":
            if is_link_or_junction(path) or path.is_dir():
                subprocess.run(["cmd", "/c", "rmdir", str(path)], check=True, capture_output=True, text=True)
                return True
        else:
            if path.is_symlink() or not path.is_dir():
                path.unlink()
                return True
            os.rmdir(path)
            return True
    except Exception as exc:
        print(f"[WARN] Could not remove existing {path}: {exc}")
    return False


def setup_global_copilot_instructions() -> None:
    """Write ~/.copilot/copilot-instructions.md pointing to <Vault-Root>/Home.md."""
    COPILOT_DIR.mkdir(parents=True, exist_ok=True)
    GLOBAL_COPILOT_INSTRUCTIONS.write_text(GLOBAL_POINTER_BODY, encoding="utf-8")
    print(f"[OK] Updated global Copilot instructions in: {GLOBAL_COPILOT_INSTRUCTIONS}")


def setup_vscode_user_profile_instructions() -> None:
    """Write <VSCode-User>/prompts/second-brain.instructions.md with applyTo: '**'."""
    prompts_dir = resolve_vscode_user_dir() / "prompts"
    prompts_dir.mkdir(parents=True, exist_ok=True)
    target = prompts_dir / "second-brain.instructions.md"
    target.write_text(USER_PROFILE_INSTRUCTIONS_CONTENT, encoding="utf-8")
    print(f"[OK] Updated VS Code user profile instructions in: {target}")


def setup_copilot_skills_link(force_copilot_skills: bool = False) -> None:
    """Link ~/.copilot/skills to AI-OS/Skills unless already discovered via ~/.claude/skills or ~/.agents/skills."""
    existing_native = [p for p in (CLAUDE_SKILLS_LINK, AGENTS_SKILLS_LINK) if points_to_skills(p)]
    if existing_native and not force_copilot_skills:
        if (
            os.path.lexists(str(COPILOT_SKILLS_LINK))
            and is_link_or_junction(COPILOT_SKILLS_LINK)
            and points_to_skills(COPILOT_SKILLS_LINK)
        ):
            if remove_link_or_empty_dir(COPILOT_SKILLS_LINK):
                print(f"[OK] Removed redundant skills link to prevent duplicate slash commands: {COPILOT_SKILLS_LINK}")
        print(
            f"[SKIP] VS Code natively discovers {existing_native[0]} -> {SKILLS_DIR}; "
            "skipping ~/.copilot/skills to avoid duplicate `/` slash commands "
            "(pass --force-copilot-skills to override)."
        )
        return

    COPILOT_DIR.mkdir(parents=True, exist_ok=True)
    if os.path.lexists(str(COPILOT_SKILLS_LINK)):
        if is_link_or_junction(COPILOT_SKILLS_LINK):
            if not remove_link_or_empty_dir(COPILOT_SKILLS_LINK):
                return
        elif COPILOT_SKILLS_LINK.is_dir() and not any(COPILOT_SKILLS_LINK.iterdir()):
            if not remove_link_or_empty_dir(COPILOT_SKILLS_LINK):
                return
        else:
            print(
                f"[WARN] {COPILOT_SKILLS_LINK} already exists as a non-empty real directory; "
                "leaving it untouched to preserve existing skills."
            )
            return

    if os.name == "nt":
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(COPILOT_SKILLS_LINK), str(SKILLS_DIR)],
            check=True,
            capture_output=True,
            text=True,
        )
        print(f"[OK] Created Windows Directory Junction: {COPILOT_SKILLS_LINK} -> {SKILLS_DIR}")
    else:
        os.symlink(SKILLS_DIR, COPILOT_SKILLS_LINK, target_is_directory=True)
        print(f"[OK] Created symlink: {COPILOT_SKILLS_LINK} -> {SKILLS_DIR}")


def setup_vault_root_pointers() -> None:
    """Write vault-root AGENTS.md and .github/copilot-instructions.md Step-0 funnels."""
    for target in (VAULT_AGENTS_MD, VAULT_COPILOT_INSTRUCTIONS):
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() or target.is_symlink():
            target.unlink()
        target.write_text(WORKSPACE_POINTER_CONTENT, encoding="utf-8")
        print(f"[OK] Wrote relative Step-0 pointer: {target}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Configure VS Code (GitHub Copilot & AGENTS.md) harness for Second Brain."
    )
    parser.add_argument(
        "--force-copilot-skills",
        action="store_true",
        help="Create ~/.copilot/skills junction even if ~/.claude/skills or ~/.agents/skills already links AI-OS/Skills.",
    )
    args = parser.parse_args()

    print(f"Setting up Second Brain harness for VS Code (Vault: {VAULT_ROOT})...")
    setup_global_copilot_instructions()
    setup_vscode_user_profile_instructions()
    setup_copilot_skills_link(force_copilot_skills=args.force_copilot_skills)
    setup_vault_root_pointers()
    print("\nVS Code setup complete!")


if __name__ == "__main__":
    main()
