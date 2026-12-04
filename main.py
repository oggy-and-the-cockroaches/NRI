from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, Field
from database import DB
from auth import create_access_token, get_current_user

app = FastAPI(title="NRI Auth API", version="2.0.0")
db = DB()


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(..., min_length=6, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


class ResetPasswordRequest(BaseModel):
    email: str
    current_password: str
    new_password: str = Field(..., min_length=6, max_length=128)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest):
    created = db.adduser(payload.name, payload.email, payload.password)
    if not created:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )
    return {"message": "User registered successfully"}


@app.post("/login")
def login(payload: LoginRequest):
    result = db.verifyuser(payload.email, payload.password)
    if result != "logged in":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=result,
        )
    user = db.get_user_by_email(payload.email)
    token = create_access_token({"sub": user["email"], "name": user["name"], "id": user["id"]})
    return {"access_token": token, "token_type": "bearer", "user": user}


@app.post("/reset-password")
def reset_password(payload: ResetPasswordRequest):
    result = db.reset_pass(payload.email, payload.current_password, payload.new_password)
    if result == "User not found":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=result)
    if result == "Invalid current password":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=result)
    return {"message": result}


@app.get("/me")
def me(current_user: dict = Depends(get_current_user)):
    return {"user": current_user}
