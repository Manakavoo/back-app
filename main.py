import utils.http_session
import utils.transport
import utils.session
from fastapi import FastAPI
from auth.routes import router as auth_router
from tutor.routes import router as tutor_router
from youtube.routes import router as youtube_router

app = FastAPI()

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Or set to your frontend domain like ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],  # Or specify: ["GET", "POST", "OPTIONS", "PUT", "DELETE"]
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(tutor_router, prefix="/api/tutor", tags=["tutor"])
app.include_router(youtube_router, prefix="/api/youtube", tags=["youtube"])

@app.get("/")
def read_root():
    return {"message": "Welcome to the API"}

