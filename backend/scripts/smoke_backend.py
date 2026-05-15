import subprocess
import sys
from pathlib import Path
import os


def main() -> int:
    repo_root = Path(__file__).resolve().parents[2]
    test_database_url = os.getenv("TEST_DATABASE_URL", "").strip()
    if not test_database_url:
        print("TEST_DATABASE_URL is required for backend readiness verification.")
        return 1
    env = os.environ.copy()
    env["TEST_DATABASE_URL"] = test_database_url
    backend_path = str(repo_root / "backend")
    existing_pythonpath = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = backend_path if not existing_pythonpath else backend_path + os.pathsep + existing_pythonpath
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "backend/tests/test_phase123_readiness.py",
        "-q",
    ]
    result = subprocess.run(cmd, cwd=str(repo_root), env=env, check=False)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
