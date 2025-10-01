from fastapi import FastAPI, Depends, HTTPException, status, Header, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timedelta, timezone
from typing import List, Optional, Dict

app = FastAPI(title="Student Tracking API (Demo)")

# CORS: allow mobile app from anywhere (tighten in production if needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Simple demo auth ---
class LoginBody(BaseModel):
    email: str
    password: str

class User(BaseModel):
    email: str
    role: str
    student_id: Optional[str] = None

class LoginResponse(BaseModel):
    access_token: str
    user: User

# Super-simple demo auth; in production, verify hashed passwords in DB + issue JWT
def infer_role(email: str) -> User:
    email_l = email.lower()
    if email_l.startswith("parent"):
        return User(email=email, role="parent", student_id="S-001")
    if email_l.startswith("staff"):
        return User(email=email, role="staff")
    if email_l.startswith("admin"):
        return User(email=email, role="admin")
    # default parent for demo
    return User(email=email, role="parent", student_id="S-001")

@app.post("/auth/login", response_model=LoginResponse)
def login(body: LoginBody):
    user = infer_role(body.email)
    # in demo, any password works
    token = "demo-token"  # replace with real JWT if needed
    return LoginResponse(access_token=token, user=user)

def get_token(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing or invalid token")
    token = authorization.split(" ", 1)[1]
    if token != "demo-token":
        # accept any token in demo? keep simple safeguard
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return token

# --- Demo data ---
STUDENTS = [
    {"id": "S-001", "name": "Ana Santos", "zone": "Room A", "updated_at": "2025-09-30T08:05:00+08:00"},
    {"id": "S-002", "name": "Ben Cruz", "zone": "Library", "updated_at": "2025-09-30T08:10:00+08:00"},
    {"id": "S-003", "name": "Cara Lim", "zone": "Playground", "updated_at": "2025-09-30T08:12:30+08:00"},
]

ALERTS: Dict[str, List[Dict]] = {
    "S-001": [
        {"type":"arrival", "message":"Arrived at Main Gate", "ts":"2025-09-30T07:55:00+08:00"},
        {"type":"zone_change", "message":"Moved to Room A", "ts":"2025-09-30T08:05:00+08:00"}
    ]
}

class CurrentResponse(BaseModel):
    student_id: str
    zone: Optional[str] = None
    updated_at: Optional[str] = None

@app.get("/parent/child/current", response_model=CurrentResponse)
def parent_child_current(student_id: str = Query(...), token: str = Depends(get_token)):
    for s in STUDENTS:
        if s["id"] == student_id:
            return CurrentResponse(student_id=student_id, zone=s["zone"], updated_at=s["updated_at"])
    return CurrentResponse(student_id=student_id, zone=None, updated_at=None)

@app.get("/parent/alerts", response_model=List[Dict])
def parent_alerts(student_id: str = Query(...), token: str = Depends(get_token)):
    return ALERTS.get(student_id, [])

@app.get("/staff/students", response_model=List[Dict])
def staff_students(token: str = Depends(get_token)):
    return STUDENTS

@app.get("/staff/zones", response_model=List[Dict])
def staff_zones(token: str = Depends(get_token)):
    counts = {}
    for s in STUDENTS:
        z = s.get("zone") or "Unknown"
        counts[z] = counts.get(z, 0) + 1
    return [{"zone": z, "count": c} for z, c in counts.items()]
