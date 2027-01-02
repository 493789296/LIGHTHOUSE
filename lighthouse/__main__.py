"""支持 python -m lighthouse 启动服务。"""
import uvicorn

from lighthouse.core.config import get_settings
from lighthouse.launcher.main import app

if __name__ == "__main__":
    cfg = get_settings()
    uvicorn.run(app, host=cfg.app.host, port=cfg.app.port, log_level=cfg.app.log_level.lower())
