from fastapi import FastAPI, APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
from passlib.context import CryptContext
import jwt

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Config
SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 43200  # 30 days

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Utility functions
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired")
    except jwt.JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = credentials.credentials
    payload = decode_token(token)
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    
    user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user

# Models
class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    password: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    name: str
    email: EmailStr

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class QuestionOption(BaseModel):
    text: str

class Question(BaseModel):
    question_text: str
    options: List[str]
    correct_index: int

class Quiz(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: Optional[str] = ""
    questions: List[Question]
    created_by: str
    created_by_name: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class QuizCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    questions: List[Question]

class QuizResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    title: str
    description: Optional[str]
    questions: List[Question]
    created_by: str
    created_by_name: str
    created_at: datetime

class QuizListItem(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    title: str
    description: Optional[str]
    created_by_name: str
    created_at: datetime
    question_count: int

class Answer(BaseModel):
    question_index: int
    selected_index: int

class ResultSubmit(BaseModel):
    quiz_id: str
    answers: List[Answer]

class Result(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    user_name: str
    quiz_id: str
    quiz_title: str
    score: int
    total: int
    answers: List[Answer]
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ResultResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    user_id: str
    user_name: str
    quiz_id: str
    quiz_title: str
    score: int
    total: int
    answers: List[Answer]
    created_at: datetime

# Routes
@api_router.post("/auth/register", response_model=Token)
async def register(user_input: UserCreate):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_input.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    user_dict = user_input.model_dump()
    user_dict["password"] = hash_password(user_dict["password"])
    user_obj = User(**user_dict)
    
    doc = user_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.users.insert_one(doc)
    
    # Create token
    access_token = create_access_token(data={"sub": user_obj.id})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse(id=user_obj.id, name=user_obj.name, email=user_obj.email)
    )

@api_router.post("/auth/login", response_model=Token)
async def login(credentials: UserLogin):
    user = await db.users.find_one({"email": credentials.email}, {"_id": 0})
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    if not verify_password(credentials.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    access_token = create_access_token(data={"sub": user["id"]})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse(id=user["id"], name=user["name"], email=user["email"])
    )

@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    return UserResponse(**current_user)

@api_router.post("/quizzes", response_model=QuizResponse)
async def create_quiz(quiz_input: QuizCreate, current_user: dict = Depends(get_current_user)):
    quiz_dict = quiz_input.model_dump()
    quiz_dict["created_by"] = current_user["id"]
    quiz_dict["created_by_name"] = current_user["name"]
    quiz_obj = Quiz(**quiz_dict)
    
    doc = quiz_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.quizzes.insert_one(doc)
    
    return QuizResponse(**quiz_obj.model_dump())

@api_router.get("/quizzes", response_model=List[QuizListItem])
async def get_quizzes():
    quizzes = await db.quizzes.find({}, {"_id": 0}).to_list(1000)
    
    for quiz in quizzes:
        if isinstance(quiz['created_at'], str):
            quiz['created_at'] = datetime.fromisoformat(quiz['created_at'])
    
    quiz_list = [
        QuizListItem(
            id=q["id"],
            title=q["title"],
            description=q.get("description", ""),
            created_by_name=q["created_by_name"],
            created_at=q["created_at"],
            question_count=len(q["questions"])
        )
        for q in quizzes
    ]
    
    return quiz_list

@api_router.get("/quizzes/{quiz_id}", response_model=QuizResponse)
async def get_quiz(quiz_id: str):
    quiz = await db.quizzes.find_one({"id": quiz_id}, {"_id": 0})
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    if isinstance(quiz['created_at'], str):
        quiz['created_at'] = datetime.fromisoformat(quiz['created_at'])
    
    return QuizResponse(**quiz)

@api_router.put("/quizzes/{quiz_id}", response_model=QuizResponse)
async def update_quiz(quiz_id: str, quiz_input: QuizCreate, current_user: dict = Depends(get_current_user)):
    quiz = await db.quizzes.find_one({"id": quiz_id}, {"_id": 0})
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    if quiz["created_by"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized to update this quiz")
    
    update_data = quiz_input.model_dump()
    await db.quizzes.update_one({"id": quiz_id}, {"$set": update_data})
    
    updated_quiz = await db.quizzes.find_one({"id": quiz_id}, {"_id": 0})
    if isinstance(updated_quiz['created_at'], str):
        updated_quiz['created_at'] = datetime.fromisoformat(updated_quiz['created_at'])
    
    return QuizResponse(**updated_quiz)

@api_router.delete("/quizzes/{quiz_id}")
async def delete_quiz(quiz_id: str, current_user: dict = Depends(get_current_user)):
    quiz = await db.quizzes.find_one({"id": quiz_id}, {"_id": 0})
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    if quiz["created_by"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized to delete this quiz")
    
    await db.quizzes.delete_one({"id": quiz_id})
    return {"message": "Quiz deleted successfully"}

@api_router.post("/results/submit", response_model=ResultResponse)
async def submit_result(result_input: ResultSubmit, current_user: dict = Depends(get_current_user)):
    # Get quiz
    quiz = await db.quizzes.find_one({"id": result_input.quiz_id}, {"_id": 0})
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    # Calculate score
    score = 0
    for answer in result_input.answers:
        if answer.question_index < len(quiz["questions"]):
            question = quiz["questions"][answer.question_index]
            if answer.selected_index == question["correct_index"]:
                score += 1
    
    # Create result
    result_dict = {
        "user_id": current_user["id"],
        "user_name": current_user["name"],
        "quiz_id": result_input.quiz_id,
        "quiz_title": quiz["title"],
        "score": score,
        "total": len(quiz["questions"]),
        "answers": [a.model_dump() for a in result_input.answers]
    }
    result_obj = Result(**result_dict)
    
    doc = result_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.results.insert_one(doc)
    
    return ResultResponse(**result_obj.model_dump())

@api_router.get("/results/user/{user_id}", response_model=List[ResultResponse])
async def get_user_results(user_id: str, current_user: dict = Depends(get_current_user)):
    if user_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    results = await db.results.find({"user_id": user_id}, {"_id": 0}).to_list(1000)
    
    for result in results:
        if isinstance(result['created_at'], str):
            result['created_at'] = datetime.fromisoformat(result['created_at'])
    
    return [ResultResponse(**r) for r in results]

@api_router.get("/results/quiz/{quiz_id}", response_model=List[ResultResponse])
async def get_quiz_results(quiz_id: str, current_user: dict = Depends(get_current_user)):
    # Verify user owns the quiz
    quiz = await db.quizzes.find_one({"id": quiz_id}, {"_id": 0})
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    if quiz["created_by"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    results = await db.results.find({"quiz_id": quiz_id}, {"_id": 0}).to_list(1000)
    
    for result in results:
        if isinstance(result['created_at'], str):
            result['created_at'] = datetime.fromisoformat(result['created_at'])
    
    return [ResultResponse(**r) for r in results]

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
