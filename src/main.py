import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from helpers.config import get_settings, Settings

settings: Settings = get_settings()


class App(FastAPI):
    #define app-level attributes or methods
    # for example, a database connection pool, controller, services, models instances etc.
    pass


async def app_startup(app: App):
    pass
     


async def app_shutdown(app: App):
    pass


@asynccontextmanager 
async def lifespan(app: App):
    await app_startup(app)
    try:
        yield
    finally:
        await app_shutdown(app)

app = App(lifespan=lifespan)

origins = ["*"]
if settings.CORS_ORIGINS:
    origins = [origin.strip() for origin in settings.CORS_ORIGINS.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
