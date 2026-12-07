from fastapi import FastAPI
from app.api import router as event_router


app = FastAPI(title='Dispatch')
app.include_router(event_router)


@app.get('/health')
def get_health():
    return {"status": "ok"}