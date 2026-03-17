from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from infrastructure.neo4j.driver import init_constraints, init_vector_index
from presentation.routers import entries, search, ai


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_constraints()
    init_vector_index()
    yield


app = FastAPI(title="Diary Graph API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(entries.router)
app.include_router(search.router)
app.include_router(ai.router)


@app.get("/health")
def health():
    return {"status": "ok"}
