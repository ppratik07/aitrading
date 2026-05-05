# Python Quick Reference for JS/C# Developers

A one-page cheat sheet for quick lookup while coding.

---

## 🔄 Syntax Translation

### Variables & Types
| JavaScript/C# | Python |
|---------------|--------|
| `const name = "John"` | `name = "John"` |
| `let age = 30` | `age = 30` |
| `var isActive = true` | `is_active = True` |
| `const MAX = 100` | `MAX = 100` |
| `let value = null` | `value = None` |

### Functions
| JavaScript | Python |
|------------|--------|
| `function add(a, b) { return a + b; }` | `def add(a, b): return a + b` |
| `const add = (a, b) => a + b` | `add = lambda a, b: a + b` |
| `async function fetch() { }` | `async def fetch(): pass` |

### Strings
| JavaScript/C# | Python |
|---------------|--------|
| `` `Hello ${name}` `` | `f"Hello {name}"` |
| `"Hello " + name` | `"Hello " + name` |
| `name.toUpperCase()` | `name.upper()` |
| `name.toLowerCase()` | `name.lower()` |
| `name.includes("x")` | `"x" in name` |

### Arrays/Lists
| JavaScript/C# | Python |
|---------------|--------|
| `const arr = [1, 2, 3]` | `arr = [1, 2, 3]` |
| `arr.push(4)` | `arr.append(4)` |
| `arr.length` | `len(arr)` |
| `arr.map(x => x * 2)` | `[x * 2 for x in arr]` |
| `arr.filter(x => x > 0)` | `[x for x in arr if x > 0]` |
| `arr.find(x => x > 5)` | `next((x for x in arr if x > 5), None)` |

### Objects/Dictionaries
| JavaScript/C# | Python |
|---------------|--------|
| `const obj = { name: "John" }` | `obj = {"name": "John"}` |
| `obj.name` or `obj['name']` | `obj["name"]` (only brackets) |
| `Object.keys(obj)` | `obj.keys()` |
| `Object.values(obj)` | `obj.values()` |
| `"name" in obj` | `"name" in obj` |

### Conditions
| JavaScript/C# | Python |
|---------------|--------|
| `if (x > 0) { }` | `if x > 0:` |
| `else if (x < 0) { }` | `elif x < 0:` |
| `x ? "yes" : "no"` | `"yes" if x else "no"` |
| `x && y` | `x and y` |
| `x \|\| y` | `x or y` |
| `!x` | `not x` |

### Loops
| JavaScript/C# | Python |
|---------------|--------|
| `for (let i = 0; i < 10; i++)` | `for i in range(10):` |
| `for (const item of items)` | `for item in items:` |
| `items.forEach(item => {})` | `for item in items:` |
| `while (condition)` | `while condition:` |

### Classes
```javascript
// JavaScript
class User {
    constructor(name) {
        this.name = name;
    }
    
    greet() {
        return `Hello ${this.name}`;
    }
}
```

```python
# Python
class User:
    def __init__(self, name):
        self.name = name
    
    def greet(self):
        return f"Hello {self.name}"
```

---

## 📦 FastAPI Quick Reference

### Basic App
```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

# Run: uvicorn main:app --reload
```

### Route Parameters
```python
# Path parameter
@app.get("/users/{user_id}")
async def get_user(user_id: int):
    return {"user_id": user_id}

# Query parameter
@app.get("/search")
async def search(q: str, limit: int = 10):
    return {"query": q, "limit": limit}

# Request body
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int

@app.post("/users")
async def create_user(user: User):
    return user
```

### Dependency Injection
```python
from fastapi import Depends

async def get_db():
    db = Database()
    try:
        yield db
    finally:
        db.close()

@app.get("/users")
async def get_users(db = Depends(get_db)):
    return db.get_all_users()
```

### Authentication
```python
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    user = decode_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user

@app.get("/profile")
async def profile(user = Depends(get_current_user)):
    return user
```

### Status Codes
```python
from fastapi import status

@app.post("/users", status_code=status.HTTP_201_CREATED)
@app.delete("/users/{id}", status_code=status.HTTP_204_NO_CONTENT)
@app.get("/users", status_code=status.HTTP_200_OK)
```

### Error Handling
```python
from fastapi import HTTPException

@app.get("/users/{id}")
async def get_user(id: int):
    user = find_user(id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    return user
```

---

## 🗄️ SQLAlchemy Quick Reference

### Model Definition
```python
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    name = Column(String)
    
    # One-to-many
    posts = relationship("Post", back_populates="author")

class Post(Base):
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True)
    title = Column(String)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Many-to-one
    author = relationship("User", back_populates="posts")
```

### CRUD Operations
```python
from sqlalchemy import select

# Create
user = User(email="test@example.com", name="Test")
db.add(user)
await db.commit()
await db.refresh(user)

# Read one
result = await db.execute(select(User).where(User.id == 1))
user = result.scalar_one_or_none()

# Read all
result = await db.execute(select(User).where(User.is_active == True))
users = result.scalars().all()

# Update
user.name = "New Name"
await db.commit()

# Delete
await db.delete(user)
await db.commit()
```

### Queries
```python
from sqlalchemy import select, and_, or_, desc

# Where clause
query = select(User).where(User.age > 18)

# Multiple conditions
query = select(User).where(
    and_(User.age > 18, User.is_active == True)
)

# Or conditions
query = select(User).where(
    or_(User.role == "admin", User.role == "moderator")
)

# Order by
query = select(User).order_by(desc(User.created_at))

# Limit and offset
query = select(User).limit(10).offset(20)

# Join
query = select(User).join(User.posts)

# Count
from sqlalchemy import func
result = await db.execute(select(func.count(User.id)))
count = result.scalar()
```

---

## 📋 Pydantic Quick Reference

### Basic Model
```python
from pydantic import BaseModel, Field
from typing import Optional

class User(BaseModel):
    id: int
    name: str
    email: str
    age: Optional[int] = None  # Optional field
    is_active: bool = True     # Default value
```

### Validation
```python
from pydantic import validator, Field

class User(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    age: int = Field(..., ge=0, le=120)  # ge = >=, le = <=
    email: str
    
    @validator('email')
    def email_must_be_valid(cls, v):
        if '@' not in v:
            raise ValueError('Invalid email')
        return v
    
    @validator('name')
    def name_must_be_alphanumeric(cls, v):
        if not v.isalnum():
            raise ValueError('Name must be alphanumeric')
        return v
```

### Configuration
```python
class User(BaseModel):
    id: int
    name: str
    
    class Config:
        # Allow ORM models
        from_attributes = True
        
        # Example values in docs
        json_schema_extra = {
            "example": {
                "id": 1,
                "name": "John Doe"
            }
        }
```

---

## 🔐 Authentication Pattern

```python
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"])

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

# JWT tokens
SECRET_KEY = "your-secret-key"
ALGORITHM = "HS256"

def create_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None
```

---

## 🌐 WebSocket Pattern

```python
from fastapi import WebSocket, WebSocketDisconnect

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast(f"Message: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
```

---

## 🧪 Testing

```python
from fastapi.testclient import TestClient

def test_create_user():
    client = TestClient(app)
    
    response = client.post(
        "/users",
        json={"name": "Test", "email": "test@example.com"}
    )
    
    assert response.status_code == 201
    assert response.json()["name"] == "Test"

# Async tests
import pytest

@pytest.mark.asyncio
async def test_async_function():
    result = await some_async_function()
    assert result == expected
```

---

## 📝 Common Patterns

### Environment Variables
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str
    secret_key: str
    debug: bool = False
    
    class Config:
        env_file = ".env"

settings = Settings()
```

### Background Tasks
```python
from fastapi import BackgroundTasks

def send_email(email: str, message: str):
    # Send email logic
    pass

@app.post("/send")
async def send_notification(
    email: str,
    background_tasks: BackgroundTasks
):
    background_tasks.add_task(send_email, email, "Hello!")
    return {"message": "Sent"}
```

### CORS
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### File Upload
```python
from fastapi import File, UploadFile

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    contents = await file.read()
    return {"filename": file.filename, "size": len(contents)}
```

---

## 🎯 Type Hints

```python
from typing import List, Dict, Optional, Union, Any

# Basic types
name: str = "John"
age: int = 30
price: float = 9.99
is_active: bool = True

# Collections
numbers: List[int] = [1, 2, 3]
user: Dict[str, Any] = {"name": "John", "age": 30}

# Optional (can be None)
email: Optional[str] = None

# Union (multiple types)
id: Union[int, str] = "abc123"

# Function annotations
def add(a: int, b: int) -> int:
    return a + b

async def fetch_user(id: int) -> Optional[User]:
    return await db.get(User, id)
```

---

## 🐛 Debugging

```python
# Print debugging
print(f"Value: {variable}")

# Breakpoint (Python 3.7+)
breakpoint()  # Drops into debugger

# Logging
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
```

---

## 📦 Package Management

```bash
# Create virtual environment
python -m venv venv

# Activate
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows

# Install package
pip install fastapi

# Install from requirements.txt
pip install -r requirements.txt

# Save current packages
pip freeze > requirements.txt

# Uninstall
pip uninstall fastapi

# List installed
pip list
```

---

## 🚀 Running the App

```bash
# Development with auto-reload
uvicorn app.main:app --reload

# Specify host and port
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Production (with Gunicorn)
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

---

## 💡 Common Gotchas

1. **Indentation**: Use 4 spaces, not tabs
2. **True/False**: Capitalized, not lowercase
3. **None**: Not null or nil
4. **self**: Explicit first parameter in methods
5. **__init__**: Two underscores on each side
6. **imports**: Must activate virtual environment first
7. **Mutable defaults**: Don't use `def func(items=[]):`

---

## 🔗 Quick Links

- **FastAPI Docs**: https://fastapi.tiangolo.com
- **Python Docs**: https://docs.python.org
- **SQLAlchemy**: https://docs.sqlalchemy.org
- **Pydantic**: https://docs.pydantic.dev

---

**Save this as a reference while coding!** 📌
