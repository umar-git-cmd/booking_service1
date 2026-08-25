from fastapi import FastAPI
import uvicorn
from auth_app.api import users, auth
from auth_app.admin.setup import setup_admin

auth_app = FastAPI()

auth_app.include_router(users.user_router)
auth_app.include_router(auth.auth_router)
setup_admin(auth_app)




if __name__ == '__main__':
    uvicorn.run(auth_app, host='127.0.0.1', port=8000)