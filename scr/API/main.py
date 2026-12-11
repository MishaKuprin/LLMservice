from fastapi import FastAPI
from contextlib import asynccontextmanager
from typing import Any
import uvicorn
from scr.workflow.workflow import build_graph
import logging
from scr.Settings.app_settings import get_settings
from scr.API.routers.query import router as query_router
import asyncio
from scr.Settings.app_settings import get_settings
from scr.vectorbd.build_bd import build_vector_store
from pathlib import Path


logger = logging.getLogger(__name__)
settings = get_settings()

def _chroma_db_exists(path: str | Path) -> bool:
    p = Path(path)
    return p.exists() and any(p.iterdir())

async def _start_chroma_server(settings) -> asyncio.subprocess.Process:
    return await asyncio.create_subprocess_exec(
        "chroma", "run",
        "--host", settings.DATABASE_HOST,
        "--port", str(settings.DATABASE_PORT),
        "--path", str(settings.COLLECTION_PATH),
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.DEVNULL,
    )

async def _stop_process(proc: asyncio.subprocess.Process | None) -> None:
    if proc is None:
        return
    proc.terminate()
    try:
        await asyncio.wait_for(proc.wait(), timeout=10)
    except asyncio.TimeoutError:
        proc.kill()
        await proc.wait()

@asynccontextmanager
async def lifespan(app: FastAPI):

    proc: asyncio.subprocess.Process | None = None
    settings = get_settings()
 
    try:
        if not _chroma_db_exists(settings.COLLECTION_PATH):
            raise RuntimeError(
                f"БД не найдена по пути {settings.COLLECTION_PATH}"
            )

        logger.info("Starting chroma run on %s:%s",
                    settings.DATABASE_HOST, settings.DATABASE_PORT)
        proc = await _start_chroma_server(settings)

        await asyncio.sleep(1.0)
        if proc.returncode is not None:
            raise RuntimeError(f"ошибка при запуске {proc.returncode}")

        logger.info("Сервер базы данных запущен (pid=%s)", proc.pid)
        app.state.chroma_process = proc

    except Exception as e:
        logger.warning("База данных не доступна (%s) — строим локальную", e)
        await _stop_process(proc)
        proc = None

        try:
            await asyncio.get_event_loop().run_in_executor(None, build_vector_store)
            logger.info("Локальная база данных построена")
            proc = await _start_chroma_server(settings)
        except Exception as build_err:
            logger.exception("Ошибка при построении базы данных: %s", build_err)
            raise

        app.state.chroma_process = proc

    app.state.graph = build_graph()

    yield


app: FastAPI = FastAPI(
    title=get_settings().APP_NAME,
    version=get_settings().VERSION,
    openapi_url="/api/openapi.json",
    docs_url="/api",
    redoc_url=None,
    lifespan=lifespan,
)

def _configure_logging() -> None:
    level = getattr(logging, get_settings().LOG_LEVEL.upper(), logging.INFO)
    root_logger = logging.getLogger()
    if not root_logger.handlers:
        logging.basicConfig(level=level)
    else:
        root_logger.setLevel(level)


_configure_logging()

@app.get("/api/health")
async def health() -> dict[str, Any]:
    return {"status": "ok", "version": get_settings().VERSION}


app.include_router(query_router, prefix="/api")


if __name__ == '__main__':
    uvicorn.run(app, host='127.0.0.1',port=8080)