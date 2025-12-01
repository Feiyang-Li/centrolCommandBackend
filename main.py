from fastapi import Depends, FastAPI
from contextlib import asynccontextmanager
from .Program import Friend
from psycopg2.extras import RealDictCursor
from psycopg2 import pool
from .config import DB_CONFIG
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


def start_connection_pool(app: FastAPI):
    app.state.connection_pool = pool.SimpleConnectionPool(**DB_CONFIG)
    if app.state.connection_pool:
        print("Sucessful connection of sale database")
    else:
        print("database failure of connection")

def end_connection_pool(app: FastAPI):
    if app.state.connection_pool:
        app.state.connection_pool.closeall()
        print("Sucessfully close of the connection pool")

connection_pool = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # inital connection
    start_connection_pool(app)
    yield  ## process
    # settle
    end_connection_pool(app)


app = FastAPI(lifespan=lifespan)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return{"message": "Established initial connection"}

app.include_router(Friend.router)