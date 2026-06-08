from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

app = FastAPI(
    title="Books API",
    version="1.0.0",
    openapi_version="3.0.2"
)

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="Books API",
        version="1.0.0",
        routes=app.routes,
    )

    # 👇 CRITICAL FIX FOR APIM
    openapi_schema["openapi"] = "3.0.1"

    # Fix float constraints that break APIM parsing
    components = openapi_schema.get("components", {}).get("schemas", {})

    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

books = [
    {"id": 1, "title": "Computer Science Pro", "author": "John Smith", "price": 29.99, "category": "Technology"},
    {"id": 2, "title": "Python Mastery", "author": "Jane Doe", "price": 34.99, "category": "Programming"},
    {"id": 3, "title": "Cloud Architecture", "author": "Bob Johnson", "price": 44.99, "category": "Cloud"},
    {"id": 4, "title": "Data Structures", "author": "Alice Brown", "price": 24.99, "category": "Computer Science"},
    {"id": 5, "title": "Machine Learning Basics", "author": "Charlie Wilson", "price": 49.99, "category": "AI"},
    {"id": 6, "title": "DevOps Handbook", "author": "Diana Prince", "price": 39.99, "category": "DevOps"},
]

class BookRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    author: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., gt=0, le=999.99)
    category: str = Field(..., min_length=1, max_length=50)

@app.get("/books")
def get_books():
    return books

@app.get("/books/{book_id}")
def get_book(book_id: int):
    book = next((b for b in books if b["id"] == book_id), None)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@app.post("/create-book", status_code=201)
def create_book(book: BookRequest):
    new_id = max(b["id"] for b in books) + 1
    new_book = {"id": new_id, **book.dict()}
    books.append(new_book)
    return new_book

@app.put("/books/{book_id}")
def update_book(book_id: int, book: BookRequest):
    idx = next((i for i, b in enumerate(books) if b["id"] == book_id), None)
    if idx is None:
        raise HTTPException(status_code=404, detail="Book not found")
    books[idx] = {"id": book_id, **book.dict()}
    return books[idx]

@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    idx = next((i for i, b in enumerate(books) if b["id"] == book_id), None)
    if idx is None:
        raise HTTPException(status_code=404, detail="Book not found")
    deleted = books.pop(idx)
    return {"message": "Book deleted", "book": deleted}

@app.get("/health")
def health():
    return {"status": "healthy", "total_books": len(books)}
