from fastapi import FastAPI

from app.routers import items

app = FastAPI(title="FYP Backend")

app.include_router(items.router)


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
