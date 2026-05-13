from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers.analysis import router as analysis_router


app = FastAPI(
    title='Indoor Trajectory Analysis API',
    description='Backend API for indoor human trajectory analysis system',
    version='0.1.0'
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


@app.get('/')
def read_root():
    return {
        'message': 'Indoor Trajectory Analysis API is running'
    }


app.include_router(analysis_router)