from fastapi import FastAPI
from routes import upload
from routes.reset import router as reset_router
from routes import file_ops  # misalnya file_ops.py
from databases.database import Base, engine
import databases.models


app = FastAPI()

# Buat DB schema
Base.metadata.create_all(bind=engine)

# Include router
app.include_router(upload.router)
app.include_router(reset_router)
app.include_router(file_ops.router)


@app.get("/")
def root():
    return {"message": "AI File Search API is running"}
