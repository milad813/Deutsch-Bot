import os
from pathlib import Path
import shutil
import subprocess

WEBAPP = Path(__file__).resolve().parents[1]


def test_build_context_excludes_deploy_secrets_and_backups():
    patterns = {
        line.strip()
        for line in (WEBAPP / ".dockerignore").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    }

    assert ".env" in patterns
    assert "**/.env" in patterns
    assert "deploy/.env" in patterns
    assert "deploy/backups/" in patterns
    assert ".git/" in patterns


def test_update_script_requires_authorization_and_skips_backups():
    script = (WEBAPP / "deploy" / "update.sh").read_text(encoding="utf-8")

    assert script.startswith("#!/bin/sh\n")
    assert "set -eu" in script
    assert 'if [ "${DEPLOY_AUTHORIZED:-}" != "1" ]' in script
    assert "pg_dump" not in script
    assert "tar -czf" not in script
    assert "backups" not in script
    assert script.index("docker compose build") < script.index("docker compose up -d")
    assert script.index("docker compose up -d") < script.index("curl ")
    assert "https://deutsch.miladpaykar.ir/healthz/" in script


def _run_update_with_fakes(tmp_path, *, authorized=True):
    deploy_dir = tmp_path / "deploy"
    deploy_dir.mkdir(exist_ok=True)
    script = deploy_dir / "update.sh"
    script.write_text((WEBAPP / "deploy" / "update.sh").read_text(encoding="utf-8"), encoding="utf-8")
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir(exist_ok=True)
    command_log = tmp_path / "commands.log"

    docker = fake_bin / "docker"
    docker.write_text(
        """#!/bin/sh
printf 'docker %s\\n' "$*" >> "$COMMAND_LOG"
""",
        encoding="utf-8",
    )
    curl = fake_bin / "curl"
    curl.write_text(
        """#!/bin/sh
printf 'curl %s\\n' "$*" >> "$COMMAND_LOG"
""",
        encoding="utf-8",
    )
    docker.chmod(0o755)
    curl.chmod(0o755)
    env = {
        **os.environ,
        "PATH": f"{fake_bin}{os.pathsep}{os.environ['PATH']}",
        "COMMAND_LOG": str(command_log),
    }
    if authorized:
        env["DEPLOY_AUTHORIZED"] = "1"
    else:
        env.pop("DEPLOY_AUTHORIZED", None)
    result = subprocess.run(
        ["sh", str(script)], capture_output=True, text=True, check=False, env=env
    )
    return result, command_log


def test_update_script_builds_and_checks_health_without_backups(tmp_path):
    result, command_log = _run_update_with_fakes(tmp_path)

    assert result.returncode == 0, result.stderr
    commands = command_log.read_text(encoding="utf-8")
    assert commands.index("docker compose build") < commands.index("docker compose up -d")
    assert commands.index("docker compose up -d") < commands.index("docker compose ps")
    assert commands.index("docker compose ps") < commands.index("curl ")
    assert "exec" not in commands
    assert "backup" not in commands.lower()


def test_update_script_rejects_missing_authorization(tmp_path):
    result, command_log = _run_update_with_fakes(tmp_path, authorized=False)

    assert result.returncode != 0
    assert "explicit authorization" in result.stderr
    assert not command_log.exists() or not command_log.read_text(encoding="utf-8").strip()


def test_update_script_has_valid_posix_shell_syntax():
    assert shutil.which("sh"), "A POSIX shell is required to validate update.sh"
    result = subprocess.run(
        ["sh", "-n", str(WEBAPP / "deploy" / "update.sh")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_deploy_readme_documents_update_without_backups():
    readme = (WEBAPP / "deploy" / "README.md").read_text(encoding="utf-8")

    assert "rsync" in readme
    assert "DEPLOY_AUTHORIZED=1" in readme
    assert "https://deutsch.miladpaykar.ir/healthz/" in readme
    assert "/today/" in readme
    assert "backup" not in readme.lower()
    assert "بکاپ" not in readme
    assert "rollback" not in readme.lower()


def test_entrypoint_passes_gunicorn_forwarded_allow_ips():
    entrypoint = (WEBAPP / "deploy" / "entrypoint.sh").read_text(encoding="utf-8")
    assert '--forwarded-allow-ips "${GUNICORN_FORWARDED_ALLOW_IPS:-127.0.0.1}"' in entrypoint


def test_compose_sets_hsts_and_trusted_proxy_defaults():
    compose = (WEBAPP / "deploy" / "docker-compose.yml").read_text(encoding="utf-8")
    assert "DJANGO_HSTS_SECONDS: ${DJANGO_HSTS_SECONDS:-300}" in compose
    assert "DJANGO_TRUSTED_PROXIES:" in compose
    # gunicorn accepts IPs, not CIDR ranges.
    assert "GUNICORN_FORWARDED_ALLOW_IPS: ${GUNICORN_FORWARDED_ALLOW_IPS:-127.0.0.1}" in compose


def test_production_hsts_default_is_enabled():
    production = (WEBAPP / "config" / "settings" / "production.py").read_text(encoding="utf-8")
    assert 'env_int("DJANGO_HSTS_SECONDS", 300)' in production


def test_gitignore_covers_backups_and_secret_material():
    patterns = {
        line.strip()
        for line in (WEBAPP / ".gitignore").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    }
    assert "deploy/backups/" in patterns
    assert "*.sqlite3" in patterns
    assert "*.dump" in patterns
    assert "*.pem" in patterns
    assert "*.key" in patterns
