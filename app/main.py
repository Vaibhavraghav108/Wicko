import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.database import init_db
from app.chains import init_chains
from app.webhook import router as webhook_router
from app.config import HOST, PORT

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(application: FastAPI):
    logger.info("Initializing database...")
    await init_db()
    logger.info("Initializing LangChain chains...")
    init_chains()
    logger.info("WhatsApp Auto-Reply Agent started")
    yield
    logger.info("Shutting down...")


app = FastAPI(title="WhatsApp Auto-Reply Agent", lifespan=lifespan)
app.include_router(webhook_router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=HOST, port=PORT)
