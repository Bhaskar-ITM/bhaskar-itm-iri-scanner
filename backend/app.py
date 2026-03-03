from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
from config.settings import CORS_ORIGINS
from api import auth, projects, scans, health

app = FastAPI(title="IRI Security Scanner API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

init_db()

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(scans.router)

@app.get("/")
def root():
    return {"message": "IRI Security Scanner API", "version": "2.0.0", "status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
