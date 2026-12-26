from pathlib import Path


def test_migration_json_defaults_use_valid_sql_literals():
    versions = Path(__file__).resolve().parents[1] / "alembic" / "versions"
    offenders = []
    for path in versions.glob("*.py"):
        text = path.read_text()
        for line in text.splitlines():
            if "sa.JSON()" in line and "server_default=" in line:
                if "server_default=\"[]\"" in line or "server_default=\"{}\"" in line:
                    offenders.append(f"{path.name}:{line.strip()}")
                if "server_default='[]'" in line or "server_default='{}'" in line:
                    offenders.append(f"{path.name}:{line.strip()}")
    assert offenders == []
