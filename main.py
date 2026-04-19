from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from db import init_db, get_db
from config_loader import load_config
from scheduler import setup_scheduler
from routers import posts as posts_router
from routers import scanner as scanner_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    config = load_config()
    scheduler = setup_scheduler(config, get_db)
    app.state.scheduler = scheduler
    yield
    scheduler.shutdown(wait=False)


app = FastAPI(lifespan=lifespan)

app.include_router(posts_router.router)
app.include_router(scanner_router.router)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def serve_index():
    return FileResponse("static/index.html")
