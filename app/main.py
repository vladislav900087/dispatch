from fastapi import FastAPI


app = FastAPI(title='Dispatch')


@app.get('/health')
def get_health():
    return {"status": "ok"}