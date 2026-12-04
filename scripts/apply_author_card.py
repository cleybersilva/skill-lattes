"""Append a standardized author card to READMEs in confined repositories."""
import argparse
import json
import shutil
import subprocess
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
RESERVED_NAMES = {".", "..", ".git", ".aios", ".claude", ".codex", ".opencode", "AI-Engineering-OS", "basic-memory"}


def safe_repo(repo_root: Path, name: object) -> Path:
    if not isinstance(name, str):
        raise ValueError("Cada repositório precisa ter nome string.")
    original = name
    name = name.strip()
    if not name or name != original or name in RESERVED_NAMES or name.startswith(("-", "~", ".")):
        raise ValueError("Nome de repositório inseguro.")
    if any(ch in name for ch in ('/', '\\', ':', '\0')) or Path(name).name != name or Path(name).is_absolute():
        raise ValueError("Nome de repositório inseguro.")
    root = repo_root.resolve()
    repo = (root / name).resolve()
    repo.relative_to(root)
    if repo == root or repo.is_symlink() or not repo.is_dir():
        raise ValueError("Repositório fora do repo-root ou inexistente.")
    return repo


def apply_card(repo: Path, template: str) -> bool:
    readme = repo / "README.md"
    if readme.is_symlink() or not readme.is_file():
        return False
    original = readme.read_text(encoding="utf-8")
    marker = "## 👤 Autor"
    prefix = original.split(marker, 1)[0].rstrip() if marker in original else original.rstrip()
    readme.write_text(prefix + "\n\n" + template.strip() + "\n", encoding="utf-8")

    logo = repo / "assets" / "logo-cesar.png"
    assets = repo / "assets"
    if assets.is_symlink() or logo.is_symlink():
        raise ValueError("Symlink em assets não permitido.")
    if not logo.is_file():
        assets.mkdir(parents=True, exist_ok=True)
        source = SKILL_ROOT / "assets" / "logo-cesar.png"
        if source.is_file() and not source.is_symlink():
            shutil.copy2(source, logo)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--template", type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument("--commit", action="store_true")
    args = parser.parse_args()

    repos = json.loads(args.manifest.read_text(encoding="utf-8"))
    if not isinstance(repos, list):
        raise ValueError("Manifesto deve ser uma lista.")
    template = args.template.read_text(encoding="utf-8")
    changed = []

    for name in repos:
        repo = safe_repo(args.repo_root, name)
        if not apply_card(repo, template):
            continue
        changed.append(name)
        if args.commit:
            paths = ["README.md", "assets/logo-cesar.png"]
            subprocess.run(["git", "-C", str(repo), "add", "--", *paths], check=True)
            staged = subprocess.run(["git", "-C", str(repo), "diff", "--cached", "--quiet", "--", *paths]).returncode
            if staged not in {0, 1}:
                raise RuntimeError("Falha ao verificar alterações staged.")
            if staged == 1:
                subprocess.run([
                    "git", "-C", str(repo),
                    "-c", "user.name=Cleyber Silva",
                    "-c", "user.email=cleybersilva@users.noreply.github.com",
                    "commit", "-m", "Standardize author card in README", "--", *paths,
                ], check=True)

    print(json.dumps({"changed": changed}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
