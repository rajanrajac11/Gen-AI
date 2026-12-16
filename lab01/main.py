

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# Create the app
app = FastAPI(title="Book API", description="Simple CRUD API for books")


# Data models
# Data the user sends when creating or updating a book
class BookIn(BaseModel):
    title: str = Field(..., min_length=1, example="Atomic Habits")
    author: str = Field(..., min_length=1, example="James Clear")
    price: float = Field(..., gt=0, example=499.0)
    in_stock: bool = True


# Data we send back (same as BookIn + an id)
class Book(BookIn):
    id: int


# Fake database: a dictionary kept in memory {id: book}
books_db: dict[int, Book] = {
    1: Book(id=1, title="The Alchemist", author="Paulo Coelho", price=350.0, in_stock=True),
    2: Book(id=2, title="Deep Work", author="Cal Newport", price=450.0, in_stock=False),
}
next_id = 3


# Home route
@app.get("/")
def home():
    return {"message": "Welcome to the Book API. Go to /docs to try it."}


# CREATE  ->  POST /books
@app.post("/books", response_model=Book, status_code=201)
def create_book(book: BookIn):
    global next_id

    new_book = Book(id=next_id, **book.model_dump())   # add an id to the data
    books_db[next_id] = new_book
    next_id += 1

    return new_book


# READ ALL  ->  GET /books
@app.get("/books", response_model=list[Book])
def get_all_books():
    return list(books_db.values())


# READ ONE  ->  GET /books/{book_id}
@app.get("/books/{book_id}", response_model=Book)
def get_book(book_id: int):
    if book_id not in books_db:
        raise HTTPException(status_code=404, detail="Book not found")

    return books_db[book_id]


# UPDATE  ->  PUT /books/{book_id}
@app.put("/books/{book_id}", response_model=Book)
def update_book(book_id: int, book: BookIn):
    if book_id not in books_db:
        raise HTTPException(status_code=404, detail="Book not found")

    updated_book = Book(id=book_id, **book.model_dump())
    books_db[book_id] = updated_book

    return updated_book


# DELETE  ->  DELETE /books/{book_id}
@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    if book_id not in books_db:
        raise HTTPException(status_code=404, detail="Book not found")

    del books_db[book_id]

    return {"message": f"Book {book_id} deleted successfully"}