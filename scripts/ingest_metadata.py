import os
import requests
from dotenv import load_dotenv
from pymongo import MongoClient, UpdateOne
import time

# --- CONFIGURATION ---
load_dotenv()

# MongoDB Configuration
# Updated to use local instance
MONGODB_URI = "mongodb://localhost:27017/"
DB_NAME = "tome-library"
BOOK_COLLECTION = "books"

# RapidAPI Configuration
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = "project-gutenberg-free-books-api1.p.rapidapi.com"
# CHANGED: Endpoint corrected to /books (common standard) or fallback to Gutendex if this fails
API_URL = "https://project-gutenberg-free-books-api1.p.rapidapi.com/books"

# --- VALIDATION ---
if not RAPIDAPI_KEY:
    print("❌ Error: RAPIDAPI_KEY not found in .env file")
    exit(1)

# Initialize MongoDB Client
try:
    client = MongoClient(MONGODB_URI)
    db = client[DB_NAME]
    books_collection = db[BOOK_COLLECTION]
    print(f"✅ Connected to MongoDB at {MONGODB_URI} (DB: {DB_NAME})")
except Exception as e:
    print(f"❌ MongoDB Connection Error: {e}")
    exit(1)

# --- DATA TRANSFORMATION ---
def transform_metadata(item: dict) -> dict:
    """Transforms raw Gutenberg API data into our MongoDB schema."""
    pg_id = item.get("id")
    
    # Construct raw text URL
    gutenberg_url = f"https://www.gutenberg.org/ebooks/{pg_id}.txt.utf-8" if pg_id else None
    
    # Extract cover
    cover_url = item.get("formats", {}).get("image/jpeg", None)
    
    # Safe extraction of author
    authors = item.get("authors", [])
    author_name = authors[0].get("name", "Unknown Author") if authors else "Unknown Author"

    # Safe extraction of language
    languages = item.get("languages", [])
    language = languages[0] if languages else "en"

    return {
        "pgId": pg_id,
        "title": item.get("title", "Untitled"),
        "author": author_name,
        "language": language,
        "categories": item.get("subjects", []),
        "gutenbergDownloadUrl": gutenberg_url, 
        "coverUrl": cover_url,
        "isIndexed": False, 
        "createdAt": item.get("issued", None),
    }

# --- MAIN INGESTION LOGIC ---
def run_ingestion():
    print("--- Starting Tome Metadata Ingestion ---")
    
    # You can adjust these parameters to fetch more books
    params = {
        "page": 1,
        "page_size": 32, # Adjust this number to get more books (e.g., 50 or 100)
        # "min_book_count": 10 # Removed: This is typically for filtering subjects, not books
    }

    headers = {
        "x-rapidapi-key": RAPIDAPI_KEY,
        "x-rapidapi-host": RAPIDAPI_HOST,
    }

    print(f"📡 Fetching data from RapidAPI (Page {params['page']})...")

    try:
        response = requests.get(API_URL, headers=headers, params=params)
        response.raise_for_status()
        
        data = response.json()
        raw_books = data.get('results', [])
        
        if not raw_books:
            print("⚠️ No books found in API response.")
            return

        print(f"📥 Downloaded metadata for {len(raw_books)} books. Processing...")

        operations = []
        for item in raw_books:
            book_data = transform_metadata(item)
            
            if book_data.get("pgId"):
                # Prepare MongoDB Upsert using the correct UpdateOne class
                operations.append(
                    UpdateOne(
                        {"pgId": book_data["pgId"]},     # Filter
                        {"$set": book_data},             # Update
                        upsert=True                      # Options
                    )
                )

        if operations:
            print(f"💾 Writing {len(operations)} documents to MongoDB...")
            result = books_collection.bulk_write(operations)
            print(f"✅ Success! New: {result.upserted_count}, Updated: {result.modified_count}")
        else:
            print("⚠️ No valid operations to perform.")

    except requests.exceptions.RequestException as e:
        print(f"❌ API Request Error: {e}")
    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}")
    finally:
        client.close()
        print("--- Ingestion Finished ---")

# --- EXECUTION ---
if __name__ == "__main__":
    # This ensures the function runs immediately when you call `python ingest_metadata.py`
    run_ingestion()