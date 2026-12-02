from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import citizens
from app.routes import admins
from app.routes import grievances
from app.routes import auth
from app.routes import grievance_api
from app.routes import blockchain

app = FastAPI(
    title="Grievance Management System",
    description="Backend API for the grievance management system",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000","http://172.17.113.145:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(citizens.router)
app.include_router(admins.router)
app.include_router(grievances.router)
app.include_router(auth.router)
app.include_router(grievance_api.router)
app.include_router(blockchain.router)


@app.get("/")
def root():
    return {"message": "Grievance Management System API is running"}