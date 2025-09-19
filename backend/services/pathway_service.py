import asyncio
import aiohttp
import json
import xml.etree.ElementTree as ET
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# import pathway as pw
# from pathway.stdlib.ml import OpenAIEmbedder
# Pathway not available - using placeholder implementation

from models import LiveSource, SourceContent
from database import DATABASE_URL

load_dotenv()

class PathwayService:
    """
    Service for managing live data sources and incremental ingestion using Pathway
    """
    
    def __init__(self):
        self.license_key = os.getenv("PATHWAY_LICENSE_KEY")
        self.news_api_key = os.getenv("NEWS_API_KEY")
        self.update_interval = 3600  # 1 hour default
        self.running = False
        self.tasks = []
        
        # Create database session for background tasks
        engine = create_engine(DATABASE_URL)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        self.db_session = SessionLocal
    
    async def start(self):
        """
        Start the Pathway service and begin monitoring live sources
        """
        try:
            self.running = True
            
            # Initialize default live sources if none exist
            await self._initialize_default_sources()
            
            # Start background tasks for each source
            await self._start_monitoring_tasks()
            
            print("Pathway service started successfully")
            
        except Exception as e:
            print(f"Error starting Pathway service: {str(e)}")
    
    async def stop(self):
        """
        Stop the Pathway service and cleanup tasks
        """
        try:
            self.running = False
            
            # Cancel all running tasks
            for task in self.tasks:
                task.cancel()
            
            # Wait for tasks to complete
            if self.tasks:
                await asyncio.gather(*self.tasks, return_exceptions=True)
            
            print("Pathway service stopped")
            
        except Exception as e:
            print(f"Error stopping Pathway service: {str(e)}")
    
    async def _initialize_default_sources(self):
        """
        Initialize default live data sources
        """
        try:
            db = self.db_session()
            
            # Check if sources already exist
            existing_sources = db.query(LiveSource).count()
            
            if existing_sources == 0:
                # Add default sources
                default_sources = [
                    {
                        "name": "Hacker News Top Stories",
                        "source_type": "news",
                        "url": "https://hacker-news.firebaseio.com/v0/topstories.json",
                        "update_frequency": 3600
                    },
                    {
                        "name": "ArXiv Recent Papers",
                        "source_type": "research",
                        "url": "http://export.arxiv.org/api/query?search_query=cat:cs.AI&start=0&max_results=10&sortBy=submittedDate&sortOrder=descending",
                        "update_frequency": 7200
                    },
                    {
                        "name": "Reddit Technology",
                        "source_type": "social",
                        "url": "https://www.reddit.com/r/technology/hot.json?limit=10",
                        "update_frequency": 1800
                    },
                    {
                        "name": "GitHub Trending",
                        "source_type": "code",
                        "url": "https://api.github.com/search/repositories?q=created:>2024-01-01&sort=stars&order=desc&per_page=10",
                        "update_frequency": 5400
                    }
                ]
                
                for source_data in default_sources:
                    source = LiveSource(**source_data)
                    db.add(source)
                
                db.commit()
                print(f"Initialized {len(default_sources)} default live sources")
            
            db.close()
            
        except Exception as e:
            print(f"Error initializing default sources: {str(e)}")
    
    async def _start_monitoring_tasks(self):
        """
        Start background monitoring tasks for all active sources
        """
        try:
            db = self.db_session()
            
            # Get all active sources
            sources = db.query(LiveSource).filter(LiveSource.status == "active").all()
            
            # Start monitoring task for each source
            for source in sources:
                task = asyncio.create_task(self._monitor_source(source.id))
                self.tasks.append(task)
            
            db.close()
            print(f"Started monitoring {len(sources)} live sources")
            
        except Exception as e:
            print(f"Error starting monitoring tasks: {str(e)}")
    
    async def _monitor_source(self, source_id: int):
        """
        Monitor a specific live source for updates
        """
        while self.running:
            try:
                db = self.db_session()
                
                # Get source details
                source = db.query(LiveSource).filter(LiveSource.id == source_id).first()
                
                if not source or source.status != "active":
                    db.close()
                    break
                
                # Check if it's time to update
                if source.last_updated:
                    time_since_update = datetime.utcnow() - source.last_updated
                    if time_since_update.total_seconds() < source.update_frequency:
                        db.close()
                        await asyncio.sleep(60)  # Check again in 1 minute
                        continue
                
                # Fetch new content
                new_content = await self._fetch_source_content(source)
                
                if new_content:
                    # Process and store new content
                    await self._process_new_content(source, new_content, db)
                    
                    # Update source timestamp
                    source.last_updated = datetime.utcnow()
                    db.commit()
                    
                    print(f"Updated source '{source.name}' with {len(new_content)} new items")
                
                db.close()
                
                # Wait before next check
                await asyncio.sleep(min(source.update_frequency, 3600))  # Max 1 hour
                
            except Exception as e:
                print(f"Error monitoring source {source_id}: {str(e)}")
                await asyncio.sleep(300)  # Wait 5 minutes on error
    
    async def _fetch_source_content(self, source: LiveSource) -> List[Dict[str, Any]]:
        """
        Fetch content from a live source
        """
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(source.url, timeout=30) as response:
                    if response.status == 200:
                        # Handle different content types
                        if source.source_type == "research":  # ArXiv returns XML
                            data = await response.text()
                        else:  # Other sources return JSON
                            data = await response.json()
                        return await self._parse_source_data(source, data)
                    else:
                        print(f"Error fetching {source.name}: HTTP {response.status}")
                        return []
                        
        except asyncio.TimeoutError:
            print(f"Timeout fetching {source.name}")
            return []
        except Exception as e:
            print(f"Error fetching {source.name}: {str(e)}")
            return []
    
    async def _parse_source_data(self, source: LiveSource, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Parse data from different source types
        """
        try:
            parsed_content = []
            
            if source.source_type == "news":
                # Parse Hacker News format - data is a list of story IDs
                if isinstance(data, list):
                    # For now, create placeholder content for the top stories
                    for i, story_id in enumerate(data[:10]):
                        parsed_content.append({
                            "title": f"Hacker News Story #{story_id}",
                            "content": f"Top story from Hacker News with ID {story_id}",
                            "url": f"https://news.ycombinator.com/item?id={story_id}",
                            "published_at": datetime.now()
                        })
            
            elif source.source_type == "research":
                # Parse ArXiv XML format
                if isinstance(data, str):
                    try:
                        root = ET.fromstring(data)
                        # Define namespace for ArXiv XML
                        ns = {'atom': 'http://www.w3.org/2005/Atom'}
                        
                        # Extract entries from XML
                        entries = root.findall('atom:entry', ns)
                        for entry in entries[:10]:  # Limit to 10 entries
                            title_elem = entry.find('atom:title', ns)
                            summary_elem = entry.find('atom:summary', ns)
                            id_elem = entry.find('atom:id', ns)
                            published_elem = entry.find('atom:published', ns)
                            
                            if title_elem is not None and summary_elem is not None:
                                # Extract ArXiv ID from the id field
                                arxiv_id = id_elem.text.split('/')[-1] if id_elem is not None else ""
                                
                                parsed_content.append({
                                    "title": title_elem.text.strip() if title_elem.text else "",
                                    "content": summary_elem.text.strip()[:500] if summary_elem.text else "",  # Limit content length
                                    "url": f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else "",
                                    "published_at": self._parse_datetime(published_elem.text) if published_elem is not None else datetime.now()
                                })
                    except ET.ParseError as e:
                        print(f"Error parsing ArXiv XML: {str(e)}")
                        # Fallback to placeholder content
                        parsed_content.append({
                            "title": "Recent AI Research Papers",
                            "content": "Latest research papers from ArXiv in AI category",
                            "url": "https://arxiv.org/list/cs.AI/recent",
                            "published_at": datetime.now()
                        })
            
            elif source.source_type == "social":
                # Parse Reddit JSON format
                reddit_data = data.get("data", {})
                children = reddit_data.get("children", [])
                for post in children[:10]:
                    post_data = post.get("data", {})
                    parsed_content.append({
                        "title": post_data.get("title", ""),
                        "content": post_data.get("selftext", "")[:500],  # Limit content length
                        "url": f"https://reddit.com{post_data.get('permalink', '')}",
                        "published_at": datetime.fromtimestamp(post_data.get("created_utc", 0))
                    })
            
            elif source.source_type == "code":
                # Parse GitHub API format
                items = data.get("items", [])
                for repo in items[:5]:
                    # Validate required fields with null checks
                    title = (repo.get("full_name") or "").strip()
                    content = (repo.get("description") or "").strip()
                    url = (repo.get("html_url") or "").strip()
                    
                    # Skip if essential fields are missing
                    if not title:
                        continue
                        
                    # Provide default content if description is empty
                    if not content:
                        content = f"GitHub repository: {title}"
                    
                    parsed_content.append({
                        "title": title[:500],  # Ensure title fits database constraint
                        "content": content[:1000],  # Limit content length
                        "url": url[:500] if url else f"https://github.com/{title}",
                        "published_at": self._parse_datetime(repo.get("created_at")) or datetime.now()
                    })
            
            return parsed_content
            
        except Exception as e:
            print(f"Error parsing source data: {str(e)}")
            return []
    
    async def _process_new_content(self, source: LiveSource, content_list: List[Dict], db: Session):
        """
        Process and store new content from live sources
        """
        try:
            for content_data in content_list:
                # Validate required fields
                title = content_data.get("title", "").strip()
                content_text = content_data.get("content", "").strip()
                
                # Skip if essential fields are missing or empty
                if not title or not content_text:
                    print(f"Skipping content with missing title or content: {title}")
                    continue
                
                # Check if content already exists
                existing = db.query(SourceContent).filter(
                    SourceContent.source_id == source.id,
                    SourceContent.title == title
                ).first()
                
                if not existing:
                    # Create new content entry with validation
                    content = SourceContent(
                        source_id=source.id,
                        title=title[:500],  # Ensure title fits constraint
                        content=content_text[:2000],  # Limit content length
                        url=content_data.get("url", "")[:500] if content_data.get("url") else None,
                        published_at=content_data.get("published_at") or datetime.now(),
                        relevance_score=0.5  # Default relevance
                    )
                    db.add(content)
            
            db.commit()
            
        except Exception as e:
            print(f"Error processing new content: {str(e)}")
            db.rollback()
    
    def _parse_datetime(self, date_string: Optional[str]) -> Optional[datetime]:
        """
        Parse datetime string from various formats
        """
        if not date_string:
            return None
        
        try:
            # Try ISO format first
            return datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        except:
            try:
                # Try common formats
                for fmt in ["%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"]:
                    return datetime.strptime(date_string, fmt)
            except:
                return None
    
    async def get_source_status(self) -> List[Dict[str, Any]]:
        """
        Get status of all live sources
        """
        try:
            db = self.db_session()
            
            sources = db.query(LiveSource).all()
            source_status = []
            
            for source in sources:
                # Get recent content count
                recent_content = db.query(SourceContent).filter(
                    SourceContent.source_id == source.id,
                    SourceContent.created_at >= datetime.utcnow() - timedelta(days=1)
                ).count()
                
                source_status.append({
                    "id": source.id,
                    "name": source.name,
                    "type": source.source_type,
                    "status": source.status,
                    "last_updated": source.last_updated.isoformat() if source.last_updated else None,
                    "update_frequency": source.update_frequency,
                    "recent_content_count": recent_content
                })
            
            db.close()
            return source_status
            
        except Exception as e:
            print(f"Error getting source status: {str(e)}")
            return []
    
    async def refresh_sources(self, source_ids: Optional[List[int]] = None):
        """
        Manually refresh specific sources or all sources
        """
        try:
            db = self.db_session()
            
            if source_ids:
                sources = db.query(LiveSource).filter(LiveSource.id.in_(source_ids)).all()
            else:
                sources = db.query(LiveSource).filter(LiveSource.status == "active").all()
            
            for source in sources:
                # Force update by resetting last_updated
                source.last_updated = None
                
            db.commit()
            db.close()
            
            print(f"Triggered refresh for {len(sources)} sources")
            
        except Exception as e:
            print(f"Error refreshing sources: {str(e)}")
    
    async def add_source(self, name: str, source_type: str, url: str, update_frequency: int = 3600) -> int:
        """
        Add a new live source
        """
        try:
            db = self.db_session()
            
            source = LiveSource(
                name=name,
                source_type=source_type,
                url=url,
                update_frequency=update_frequency,
                status="active"
            )
            
            db.add(source)
            db.commit()
            db.refresh(source)
            
            # Start monitoring the new source
            if self.running:
                task = asyncio.create_task(self._monitor_source(source.id))
                self.tasks.append(task)
            
            db.close()
            return source.id
            
        except Exception as e:
            print(f"Error adding source: {str(e)}")
            raise