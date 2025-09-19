#!/usr/bin/env python3
"""
Debug script to check the actual URLs and status of live sources in the database
"""

import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import LiveSource, SourceContent
from database import DATABASE_URL

load_dotenv()

def main():
    # Create database connection
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        print("=== Live Sources in Database ===")
        sources = db.query(LiveSource).all()
        
        for source in sources:
            print(f"\nID: {source.id}")
            print(f"Name: {source.name}")
            print(f"Type: {source.source_type}")
            print(f"URL: {source.url}")
            print(f"Status: {source.status}")
            print(f"Update Frequency: {source.update_frequency} seconds")
            print(f"Last Updated: {source.last_updated}")
            
            # Check content count
            content_count = db.query(SourceContent).filter(SourceContent.source_id == source.id).count()
            print(f"Total Content Count: {content_count}")
            
            print("-" * 50)
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    main()