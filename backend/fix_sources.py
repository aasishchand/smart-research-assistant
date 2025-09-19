#!/usr/bin/env python3
"""
Script to update the live sources with working URLs
"""

import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import LiveSource
from database import DATABASE_URL

load_dotenv()

def main():
    # Create database connection
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        print("=== Updating Live Sources with Working URLs ===")
        
        # Define working URLs
        working_sources = [
            {
                "id": 1,
                "name": "Hacker News Top Stories",
                "source_type": "news",
                "url": "https://hacker-news.firebaseio.com/v0/topstories.json",
                "update_frequency": 3600
            },
            {
                "id": 2,
                "name": "ArXiv Recent Papers",
                "source_type": "research",
                "url": "http://export.arxiv.org/api/query?search_query=cat:cs.AI&start=0&max_results=10&sortBy=submittedDate&sortOrder=descending",
                "update_frequency": 7200
            },
            {
                "id": 3,
                "name": "Reddit Technology",
                "source_type": "social",
                "url": "https://www.reddit.com/r/technology/hot.json?limit=10",
                "update_frequency": 1800
            },
            {
                "id": 4,
                "name": "GitHub Trending",
                "source_type": "code",
                "url": "https://api.github.com/search/repositories?q=created:>2024-01-01&sort=stars&order=desc&per_page=10",
                "update_frequency": 5400
            }
        ]
        
        for source_data in working_sources:
            source = db.query(LiveSource).filter(LiveSource.id == source_data["id"]).first()
            if source:
                print(f"Updating source {source_data['id']}: {source.name} -> {source_data['name']}")
                source.name = source_data["name"]
                source.source_type = source_data["source_type"]
                source.url = source_data["url"]
                source.update_frequency = source_data["update_frequency"]
                source.status = "active"
                source.last_updated = None  # Reset to trigger fresh fetch
        
        db.commit()
        print("✅ Successfully updated all sources with working URLs!")
        
        # Verify the updates
        print("\n=== Updated Sources ===")
        sources = db.query(LiveSource).all()
        for source in sources:
            print(f"ID {source.id}: {source.name} -> {source.url}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()