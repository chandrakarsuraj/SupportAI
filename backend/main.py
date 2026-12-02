from fastapi import FastAPI

app = FastAPI(
    title="SupportAI",
    docs_url="/docs",
    redoc_url="/redoc"
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}