"""Exercise real Codex installation in a disposable home; never run a model.

Requires Codex CLI 0.159.1, Git, and requirements-dev.txt dependencies.
Use --source checkout to test the working package instead of published main.
"""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from check_receipt import git, package_inventory, verify_reader


ROOT = Path(__file__).resolve().parents[1]
MARKETPLACE = "ymas-workflows"
PLUGIN = "ymas-agent-workflows"
SELECTOR = f"{PLUGIN}@{MARKETPLACE}"
# Keep the published release test meaningful while a candidate is not yet on main.
SKILLS_BY_VERSION = {
    "0.2.0": {"project-bootstrap", "spec-driven-development", "audit-repair", "bug-knowledge"},
    "0.3.0": {"project-bootstrap", "spec-driven-development", "audit-repair", "bug-knowledge",
              "evaluate-repository", "documentation-consolidation"},
    "0.4.0": {"project-bootstrap", "spec-driven-development", "audit-repair", "bug-knowledge",
              "evaluate-repository", "documentation-consolidation", "workflow-orientation", "true-spec-worksheet"},
    "0.4.1": {"project-bootstrap", "spec-driven-development", "audit-repair", "bug-knowledge",
              "evaluate-repository", "documentation-consolidation", "workflow-orientation", "true-spec-worksheet"},
    "0.5.0": {"project-bootstrap", "spec-driven-development", "audit-repair", "bug-knowledge",
              "evaluate-repository", "documentation-consolidation", "workflow-orientation", "true-spec-worksheet",
              "like-im-5"},
    "0.5.1": {"project-bootstrap", "spec-driven-development", "audit-repair", "bug-knowledge",
              "evaluate-repository", "documentation-consolidation", "workflow-orientation", "true-spec-worksheet",
              "like-im-5"},
    "0.5.2": {"project-bootstrap", "spec-driven-development", "audit-repair", "bug-knowledge",
              "evaluate-repository", "documentation-consolidation", "workflow-orientation", "true-spec-worksheet",
              "like-im-5"},
    "0.6.0": {"project-bootstrap", "spec-driven-development", "audit-repair", "bug-knowledge",
              "evaluate-repository", "documentation-consolidation", "workflow-orientation", "true-spec-worksheet",
              "like-im-5"},
    "0.5.3": {"project-bootstrap", "spec-driven-development", "audit-repair", "bug-knowledge",
              "evaluate-repository", "documentation-consolidation", "workflow-orientation", "true-spec-worksheet",
              "like-im-5"},
}
SKILLS_BY_VERSION["0.7.0"] = SKILLS_BY_VERSION["0.6.0"].copy()


def verify_skill_contract(version, installed_skills):
    """Check the release-specific catalog without installing or running a model."""
    expected = SKILLS_BY_VERSION.get(version)
    if expected is None:
        raise RuntimeError(f"No documented skill contract for installed version {version}.")
    if set(installed_skills) != expected:
        raise RuntimeError(f"Installed skill set differs from the {len(expected)} documented skills for {version}.")


def verify_installed_snapshot(expected, installed):
    """Compare all tracked candidate files, not just version/skill names."""
    actual = package_inventory(installed, expected["files"])
    if actual != expected:
        changed = [name for name, digest in expected["files"].items()
                   if actual["files"].get(name) != digest]
        raise RuntimeError(f"Installed candidate bytes differ: {', '.join(changed)}")


def verify_installed_package(installed):
    """Validate the installed release with its own versioned package contract."""
    result = subprocess.run(
        [sys.executable, "-B", str(installed / "scripts/validate_package.py")],
        cwd=installed, capture_output=True, text=True, encoding="utf-8", timeout=180,
    )
    if result.returncode:
        raise RuntimeError(f"Installed package validation failed ({result.returncode})\n{result.stdout}\n{result.stderr}")
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=("published", "checkout"), default="published")
    args = parser.parse_args()
    expected_snapshot = None
    if args.source == "checkout":
        if git(ROOT, "status", "--porcelain", "--untracked-files=normal"):
            raise RuntimeError("Commit/reconcile candidate changes before its installation identity test.")
        expected_snapshot = package_inventory(ROOT, [name for name in git(ROOT, "ls-files", "-z").split("\0") if name])
    codex = shutil.which("codex.cmd" if os.name == "nt" else "codex")
    if not codex or not shutil.which("git"):
        raise RuntimeError("Install Codex CLI 0.159.1 and Git, then rerun this check.")

    # TemporaryDirectory owns this exact directory and only removes its contents.
    with tempfile.TemporaryDirectory(prefix="ymas-install-") as directory:
        scratch = Path(directory)
        task_home = scratch / "codex-home"
        task_home.mkdir()
        env = dict(os.environ, CODEX_HOME=str(task_home), GIT_TERMINAL_PROMPT="0")

        def run(*arguments):
            result = subprocess.run(
                [codex, *arguments], cwd=scratch, env=env,
                capture_output=True, text=True, encoding="utf-8", timeout=180,
            )
            if result.returncode:
                raise RuntimeError(
                    f"codex {' '.join(arguments)} failed ({result.returncode})\n"
                    f"{result.stdout}\n{result.stderr}"
                )
            return result.stdout

        print(run("--version").strip(), flush=True)
        run("plugin", "marketplace", "--help")
        source = "YouMissedASpot/ymas-agent-workflows"
        if args.source == "checkout":
            catalog_root = scratch / "catalog"
            shutil.copytree(ROOT, catalog_root / "plugin", ignore=shutil.ignore_patterns(".git", "__pycache__"))
            catalog = catalog_root / ".agents" / "plugins"
            catalog.mkdir(parents=True)
            (catalog / "marketplace.json").write_text(json.dumps({
                "name": MARKETPLACE,
                "plugins": [{"name": PLUGIN, "source": {"source": "local", "path": "./plugin"},
                             "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"}}],
            }), encoding="utf-8")
            source = str(catalog_root)

        reference = ROOT
        if args.source == "published":
            reference = scratch / "reference"
            subprocess.run(["git", "clone", "--quiet", "--depth", "1", "--no-tags", "--branch", "main",
                            f"https://github.com/{source}.git", str(reference)], env=env, check=True, timeout=180)
        expected_version = json.loads((reference / "plugin.json").read_text(encoding="utf-8"))["version"]
        reader = "scripts/records.py"
        pin = package_inventory(reference, [reader])["files"][reader]
        print(f"Reference {git(reference, 'rev-parse', 'HEAD')} reader {pin}", flush=True)
        run("plugin", "marketplace", "add", source)
        if MARKETPLACE not in run("plugin", "marketplace", "list"):
            raise RuntimeError("Marketplace registration was not discoverable.")

        def verify_install():
            run("plugin", "add", SELECTOR)
            listing = json.loads(run("plugin", "list", "--marketplace", MARKETPLACE, "--json"))
            entries = [entry for entry in listing["installed"] if entry["pluginId"] == SELECTOR]
            if len(entries) != 1 or not entries[0]["installed"] or not entries[0]["enabled"]:
                raise RuntimeError("Plugin must be installed and enabled exactly once.")
            manifests = list((task_home / "plugins" / "cache" / MARKETPLACE / PLUGIN).glob("*/plugin.json"))
            if len(manifests) != 1:
                raise RuntimeError(f"Expected one installed package, found {len(manifests)}.")
            installed = manifests[0].parent
            if expected_snapshot is not None:
                verify_installed_snapshot(expected_snapshot, installed)
            version = verify_reader(installed, pin, expected_version)["version"]
            verify_skill_contract(version, (path.parent.name for path in (installed / "skills").glob("*/SKILL.md")))
            print(verify_installed_package(installed).strip(), flush=True)

        verify_install()
        print("PASS: fresh registration, installation, versioned skill set, and package validation", flush=True)
        verify_install()
        print("PASS: repeat installation", flush=True)
        if args.source == "published":
            run("plugin", "marketplace", "upgrade", MARKETPLACE)
            verify_install()
            print("PASS: marketplace refresh and reinstall", flush=True)
        run("plugin", "remove", SELECTOR)
        listing = json.loads(run("plugin", "list", "--marketplace", MARKETPLACE, "--json"))
        if any(entry["pluginId"] == SELECTOR for entry in listing["installed"]):
            raise RuntimeError("Plugin still listed as installed after removal.")
        verify_install()
        print("PASS: removal and reinstall; no model session or user-home changes", flush=True)


if __name__ == "__main__":
    main()
