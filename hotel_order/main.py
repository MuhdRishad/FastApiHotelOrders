from fastapi import FastAPI
from database import engine, Base
from routers import admin, auth
from fastapi.staticfiles import StaticFiles


app = FastAPI()


Base.metadata.create_all(bind=engine)


app.mount('/static', StaticFiles(directory='static'), name='static')


@app.get('/healthy/')
def health_checkup():
    return {'status': 'Healthy'}


app.include_router(admin.router)
app.include_router(auth.router)
