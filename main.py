from fastapi import FastAPI
from database import DB as db

app = FastAPI()

@app.get("/login")
def login(email, password):
    result = db().verifyuser(email, password)

    if result == "logged in":
        return {"message": "Login successful"}

    return {"message": result}
    
@app.put("/register")
def register(name,email,password):
    if db().adduser(name,email,password):
        return {"message": "User registered successfully"}