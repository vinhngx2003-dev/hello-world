#!/usr/bin/python3
"""Vẽ HELLO WORLD lên biểu đồ commit GitHub năm 2027.

launchd chạy mỗi ngày (và khi máy mở lại): với mỗi ngày trong days.txt đã tới (giờ Việt Nam)
mà chưa có trong log.txt thì tạo COMMITS_PER_DAY commit ghi đúng ngày đó (12:00 +07:00), rồi đẩy.
Máy tắt vài ngày thì lần chạy sau tự bù đúng ngày. Hết ngày cuối thì không làm gì nữa.
Biến thử: HELLO_TODAY=2027-01-12 (giả hôm nay), NO_PUSH=1 (không đẩy).
"""
import datetime as dt, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
COMMITS_PER_DAY = 20
NAME = "vinhngx2003-dev"
EMAIL = "272083581+vinhngx2003-dev@users.noreply.github.com"


def git(*args, env=None):
    subprocess.run(["/usr/bin/git", "-C", HERE, *args], check=True, env=env)


def main():
    tz = dt.timezone(dt.timedelta(hours=7))
    today = dt.date.fromisoformat(os.environ["HELLO_TODAY"]) if os.environ.get("HELLO_TODAY") else dt.datetime.now(tz).date()
    days = [dt.date.fromisoformat(x) for x in open(os.path.join(HERE, "days.txt")).read().split()]
    log_path = os.path.join(HERE, "log.txt")
    done = set(open(log_path).read().split()) if os.path.exists(log_path) else set()
    todo = [d for d in days if d <= today and d.isoformat() not in done]
    if not todo:
        print(f"{today}: không có ngày nào cần commit ({len(done)}/{len(days)} đã xong)")
        return
    for d in todo:
        stamp = f"{d.isoformat()}T12:00:00+07:00"
        env = dict(os.environ, GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp)
        for k in range(1, COMMITS_PER_DAY + 1):
            with open(log_path, "a") as f:
                f.write(d.isoformat() + "\n" if k == COMMITS_PER_DAY else "")
            with open(os.path.join(HERE, "pulse.txt"), "w") as f:
                f.write(f"{d.isoformat()} {k}\n")
            git("add", "log.txt", "pulse.txt")
            git("-c", f"user.name={NAME}", "-c", f"user.email={EMAIL}", "commit", "-q", "-m", f"hello world {d.isoformat()} ({k}/{COMMITS_PER_DAY})", env=env)
        print(f"đã commit {d} × {COMMITS_PER_DAY}")
    if os.environ.get("NO_PUSH") != "1":
        git("push", "-q", "origin", "main")
        print("đã đẩy")


if __name__ == "__main__":
    sys.exit(main())
