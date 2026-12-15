"""Деплой webapp/ на GitHub Pages через gh CLI (одна команда после gh auth login).

Запуск: D:/arbitr/.venv/Scripts/python.exe D:/arbitr/webapp/deploy.py
Создаёт публичный репо arbitr-webapp, пушит index.html, включает Pages,
печатает URL https://<user>.github.io/arbitr-webapp/
"""
import json
import subprocess
import sys
from pathlib import Path

GH = r"D:\arbitr\tools\bin\gh.exe"
REPO = "arbitr-webapp"
WEBAPP = Path(r"D:\arbitr\webapp")


def run(cmd, cwd=None, capture=True):
    r = subprocess.run(cmd, cwd=cwd, capture_output=capture, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(f"FAIL: {' '.join(map(str, cmd))}\n{r.stdout}\n{r.stderr}")
        sys.exit(1)
    return (r.stdout or "").strip()


def main():
    user = run([GH, "api", "user", "-q", ".login"])
    print(f"GitHub аккаунт: {user}")

    run(["git", "init", "-q", "-b", "main"], cwd=WEBAPP)
    run(["git", "-C", str(WEBAPP), "add", "-A"])
    run(["git", "-C", str(WEBAPP), "-c", "user.name=" + user,
         "-c", "user.email=" + user + "@users.noreply.github.com",
         "commit", "-qm", "arbiter anketa webapp"])
    # дистанция/пуш (репо создаётся вместе с пушем)
    exists = run([GH, "repo", "view", f"{user}/{REPO}", "--json", "name", "-q", ".name"],
                 capture=True) if subprocess.run(
        [GH, "repo", "view", f"{user}/{REPO}", "--json", "name"],
        capture_output=True, text=True).returncode == 0 else None
    if not exists:
        run([GH, "repo", "create", REPO, "--public", "--source", ".",
             "--description", "«Арбитр» — анкета персонажа (Telegram Mini App)",
             "--push"], cwd=WEBAPP)
    else:
        run(["git", "-C", str(WEBAPP), "remote", "remove", "origin"],
            cwd=WEBAPP) if subprocess.run(
            ["git", "-C", str(WEBAPP), "remote"], cwd=WEBAPP,
            capture_output=True, text=True).stdout.strip() else None
        run(["git", "-C", str(WEBAPP), "remote", "add", "origin",
             f"https://github.com/{user}/{REPO}.git"])
        run(["git", "-C", str(WEBAPP), "push", "-u", "origin", "main"])

    # включить Pages (main / root); если уже включён — тихо пропустить
    payload = json.dumps({"source": {"branch": "main", "path": "/"}})
    r = subprocess.run(
        [GH, "api", "-X", "POST", f"repos/{user}/{REPO}/pages", "--input", "-"],
        input=payload, capture_output=True, text=True)
    if r.returncode != 0 and "already exists" not in (r.stderr or ""):
        print(f"Pages API: {r.stdout} {r.stderr}")  # не падаем — pages может уже быть

    url = f"https://{user}.github.io/{REPO}/"
    print(f"\nГотово. Проверь через ~1 минуту:\n  {url}")
    print("Обнови webapp_url в D:/arbitr/data/config.yaml и перезапусти бота.")


if __name__ == "__main__":
    main()
