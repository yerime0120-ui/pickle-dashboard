#!/usr/bin/env python3
"""data.json 부분 갱신 + 커밋/푸시.

예)
  python3 tools/update_data.py --patch '{"price":{"cash":2379000}}'
  python3 tools/update_data.py --patch-file /tmp/patch.json --push

깊은 병합(딕셔너리만 재귀 병합, 리스트는 통째로 교체) 후 generated_at / generated_label을
KST 기준 현재 시각으로 다시 씁니다.
"""
import argparse
import datetime as dt
import json
import pathlib
import subprocess
import sys

SITE = pathlib.Path(__file__).resolve().parent.parent
KST = dt.timezone(dt.timedelta(hours=9))
WEEK = ["월", "화", "수", "목", "금", "토", "일"]


def deep_merge(base, patch):
    for k, v in patch.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            deep_merge(base[k], v)
        else:
            base[k] = v
    return base


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--patch", help="JSON 문자열")
    ap.add_argument("--patch-file", help="JSON 파일 경로")
    ap.add_argument("--push", action="store_true", help="커밋하고 푸시")
    ap.add_argument("--message", default="data: 현황판 데이터 갱신")
    args = ap.parse_args()

    if not args.patch and not args.patch_file:
        ap.error("--patch 또는 --patch-file 중 하나가 필요합니다.")

    raw = args.patch if args.patch else pathlib.Path(args.patch_file).read_text(encoding="utf-8")
    patch = json.loads(raw)

    path = SITE / "data.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    deep_merge(data, patch)

    now = dt.datetime.now(KST).replace(microsecond=0)
    data["generated_at"] = now.isoformat()
    data["generated_label"] = f"{now:%Y-%m-%d} ({WEEK[now.weekday()]}) {now:%H:%M}"

    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"data.json 갱신: {data['generated_label']}")

    if args.push:
        def run(*cmd):
            out = subprocess.run(cmd, cwd=SITE, capture_output=True, text=True)
            if out.returncode != 0:
                print(out.stdout, out.stderr, file=sys.stderr)
                raise SystemExit(f"실패: {' '.join(cmd)}")
            return out.stdout.strip()

        run("git", "add", "data.json")
        run("git", "commit", "-m", args.message)
        print(run("git", "push", "origin", "HEAD:main"))
        print("푸시 완료 — 1~2분 뒤 Pages에 반영됩니다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
