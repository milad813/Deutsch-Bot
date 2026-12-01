import os
from pathlib import Path
import shutil
import subprocess
import tarfile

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


def test_update_script_requires_authorization_and_verified_backup():
    script = (WEBAPP / "deploy" / "update.sh").read_text(encoding="utf-8")

    assert script.startswith("#!/bin/sh\n")
    assert "set -eu" in script
    assert 'if [ "${DEPLOY_AUTHORIZED:-}" != "1" ]' in script
    assert 'mkdir -p backups' in script
    assert "pg_dump" in script
    assert 'test -s "$BACKUP_FILE"' in script
    assert script.index("pg_dump") < script.index("docker compose build")
    assert script.index('test -s "$BACKUP_FILE"') < script.index("docker compose build")
    assert "https://deutsch.miladpaykar.ir/healthz/" in script


def _run_update_with_fakes(tmp_path, *, fail_media=False, fixed_stamp=None, dump_label="dump"):
    deploy_dir = tmp_path / "deploy"
    deploy_dir.mkdir(exist_ok=True)
    script = deploy_dir / "update.sh"
    script.write_text((WEBAPP / "deploy" / "update.sh").read_text(encoding="utf-8"), encoding="utf-8")
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir(exist_ok=True)
    media_dir = tmp_path / "media"
    media_dir.mkdir(exist_ok=True)
    (media_dir / "lesson-audio.txt").write_text("fixture media", encoding="utf-8")
    command_log = tmp_path / "commands.log"

    docker = fake_bin / "docker"
    docker.write_text(
        """#!/bin/sh
printf 'docker %s\\n' "$*" >> "$COMMAND_LOG"
if [ "$1" = "compose" ] && [ "$2" = "exec" ] && [ "$3" = "-T" ]; then
  if [ "$4" = "db" ]; then
    printf 'PostgreSQL database dump %s\\n' "$DUMP_LABEL"
  elif [ "$4" = "web" ]; then
    if [ "${FAIL_MEDIA:-0}" = "1" ]; then exit 1; fi
    [ "$1" = "compose" ] && [ "$2" = "exec" ] && [ "$3" = "-T" ] || exit 1
    [ "$5" = "tar" ] && [ "$6" = "-czf" ] && [ "$7" = "-" ] || exit 1
    [ "$8" = "-C" ] && [ "$9" = "/app/media" ] && [ "${10}" = "." ] || exit 1
    tar -czf - -C "$FAKE_MEDIA_DIR" .
  fi
fi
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
    if fixed_stamp:
        date = fake_bin / "date"
        date.write_text(f"#!/bin/sh\nprintf '%s\\n' '{fixed_stamp}'\n", encoding="utf-8")
        date.chmod(0o755)
    env = {
        **os.environ,
        "PATH": f"{fake_bin}{os.pathsep}{os.environ['PATH']}",
        "DEPLOY_AUTHORIZED": "1",
        "COMMAND_LOG": str(command_log),
        "FAKE_MEDIA_DIR": str(media_dir),
        "FAIL_MEDIA": "1" if fail_media else "0",
        "DUMP_LABEL": dump_label,
    }
    result = subprocess.run(
        ["sh", str(script)], capture_output=True, text=True, check=False, env=env
    )
    return result, deploy_dir / "backups", command_log


def test_update_script_backs_up_database_and_media_before_build(tmp_path):
    assert shutil.which("tar"), "tar is required to validate the media backup"
    result, backups, command_log = _run_update_with_fakes(tmp_path)

    assert result.returncode == 0, result.stderr
    database_backup = next(backups.glob("deutsch-*.sql"))
    media_backup = next(backups.glob("media-*.tar.gz"))
    assert database_backup.stat().st_size > 0
    assert media_backup.stat().st_size > 0
    with tarfile.open(media_backup, "r:gz") as archive:
        assert any(name.removeprefix("./") == "lesson-audio.txt" for name in archive.getnames())
    commands = command_log.read_text(encoding="utf-8")
    assert commands.index("docker compose exec -T db") < commands.index("docker compose exec -T web")
    assert commands.index("docker compose exec -T web") < commands.index("docker compose build")
    assert "docker compose exec -T web tar -czf - -C /app/media ." in commands
    assert commands.index("docker compose build") < commands.index("docker compose up -d")
    assert commands.index("docker compose up -d") < commands.index("curl ")


def test_same_second_updates_do_not_overwrite_backups(tmp_path):
    first, backups, _ = _run_update_with_fakes(
        tmp_path, fixed_stamp="20261124T120000Z", dump_label="first"
    )
    second, _, _ = _run_update_with_fakes(
        tmp_path, fixed_stamp="20261124T120000Z", dump_label="second"
    )

    assert first.returncode == second.returncode == 0
    database_backups = list(backups.glob("deutsch-*.sql"))
    media_backups = list(backups.glob("media-*.tar.gz"))
    assert len(database_backups) == 2
    assert len(media_backups) == 2
    assert {path.read_text(encoding="utf-8") for path in database_backups} == {
        "PostgreSQL database dump first\n",
        "PostgreSQL database dump second\n",
    }


def test_media_backup_failure_stops_update_before_build(tmp_path):
    result, _, command_log = _run_update_with_fakes(tmp_path, fail_media=True)

    assert result.returncode != 0
    commands = command_log.read_text(encoding="utf-8")
    assert "docker compose exec -T web" in commands
    assert "docker compose build" not in commands
    assert "docker compose up -d" not in commands


def test_update_script_has_valid_posix_shell_syntax():
    assert shutil.which("sh"), "A POSIX shell is required to validate update.sh"
    result = subprocess.run(
        ["sh", "-n", str(WEBAPP / "deploy" / "update.sh")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_deploy_readme_documents_safe_update_and_rollback():
    readme = (WEBAPP / "deploy" / "README.md").read_text(encoding="utf-8")

    assert "rsync" in readme
    assert "DEPLOY_AUTHORIZED=1" in readme
    assert "backups" in readme
    assert "https://deutsch.miladpaykar.ir/healthz/" in readme
    assert "/today/" in readme
    assert "rollback" in readme
    assert "cd ~/deutsch/repo/deploy\nMEDIA_BACKUP=" in readme
    assert '-v "$PWD/backups:/backup:ro"' in readme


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
