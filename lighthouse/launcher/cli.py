"""命令行入口：python -m lighthouse.launcher.cli {version,check,serve}"""
from __future__ import annotations

import argparse

import uvicorn

from lighthouse import __version__
from lighthouse.core.config import get_settings


def main() -> None:
    parser = argparse.ArgumentParser(prog="lighthouse")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("version", help="打印版本")
    sub.add_parser("check", help="打印生效配置（脱敏）")
    p = sub.add_parser("serve", help="启动 HTTP 服务")
    p.add_argument("--reload", action="store_true")
    args = parser.parse_args()

    if args.cmd == "version":
        print(__version__)
        return
    settings = get_settings()
    if args.cmd == "check":
        print(f"app={settings.app.name} env={settings.app.env} port={settings.app.port}")
        print(
            "switches: "
            f"db={settings.app.db.enabled} cache={settings.app.cache.enabled} "
            f"mq={settings.app.mq.enabled} job={settings.app.job.enabled}"
        )
        return
    uvicorn.run("lighthouse.launcher.main:app", host=settings.app.host, port=settings.app.port, reload=args.reload)


if __name__ == "__main__":
    main()
