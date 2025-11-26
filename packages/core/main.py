import os
import requests
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = "project-gutenberg-free-books-api1.p.rapidapi.com"
API_URL = "https://project-gutenberg-free-books-api1.p.rapidapi.com/subjects"

@app.get("/books")
async def get_books(
    page: int = Query(1, ge=1),
    page_size: int = Query(32, ge=1, le=100),
    search: str = None,
    ids: str = None,
    category: str = None,
    min_book_count: int = None,
):
    headers = {
        "x-rapidapi-key": RAPIDAPI_KEY,
        "x-rapidapi-host": RAPIDAPI_HOST,
    }

    query_params = {
        "page": page,
        "page_size": page_size,
        "search": search,
        "ids": ids,
        "category": category,
        "min_book_count": min_book_count,
    }

    # Filter out None values
    query_params = {k: v for k, v in query_params.items() if v is not None}

    try:
        response = requests.get(API_URL, headers=headers, params=query_params)
        response.raise_for_status()  # Raise an exception for bad status codes
        return response.json()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Error fetching data from Gutenberg API: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
