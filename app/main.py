from fastapi import FastAPI
from app.core.logging import setup_logging
from interfaces.api.v1 import excel

setup_logging()

app = FastAPI(
    title="AI-Ready Excel Exporter",
    description="تبدیل داده به اکسل و آماده توسعه هوش مصنوعی",
    version="0.1.0"
)

app.include_router(excel.router, tags=["Excel"])

@app.get("/")
def root():
    return {"message": "Welcome to AI-Ready Excel Exporter!"}
