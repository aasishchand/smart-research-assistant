import os
import shutil
import aiofiles
from typing import Dict, Any
from fastapi import UploadFile
import PyPDF2
import docx
from pathlib import Path
import hashlib
from datetime import datetime

class DocumentService:
    """
    Service for handling document upload, processing, and content extraction
    """
    
    def __init__(self):
        self.upload_dir = Path(os.getenv("UPLOAD_DIRECTORY", "./uploads"))
        self.upload_dir.mkdir(exist_ok=True)
        self.max_file_size = int(os.getenv("MAX_FILE_SIZE", "10485760"))  # 10MB
    
    async def process_upload(self, file: UploadFile) -> Dict[str, Any]:
        """
        Process uploaded file and extract content
        """
        try:
            # Validate file size
            if file.size and file.size > self.max_file_size:
                raise ValueError(f"File size exceeds maximum allowed size of {self.max_file_size} bytes")
            
            # Generate unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_hash = hashlib.md5(file.filename.encode()).hexdigest()[:8]
            safe_filename = f"{timestamp}_{file_hash}_{file.filename}"
            file_path = self.upload_dir / safe_filename
            
            # Save file
            async with aiofiles.open(file_path, 'wb') as f:
                content = await file.read()
                await f.write(content)
            
            # Extract content preview
            content_preview = await self.extract_content(str(file_path))
            
            return {
                "filename": file.filename,
                "file_path": str(file_path),
                "file_type": file.content_type,
                "file_size": len(content),
                "content_preview": content_preview[:500] + "..." if len(content_preview) > 500 else content_preview
            }
            
        except Exception as e:
            raise Exception(f"Error processing upload: {str(e)}")
    
    async def extract_content(self, file_path: str) -> str:
        """
        Extract text content from various file types
        """
        try:
            file_path = Path(file_path)
            
            if not file_path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")
            
            # Determine file type and extract content
            if file_path.suffix.lower() == '.pdf':
                return await self._extract_pdf_content(file_path)
            elif file_path.suffix.lower() in ['.docx', '.doc']:
                return await self._extract_docx_content(file_path)
            elif file_path.suffix.lower() == '.txt':
                return await self._extract_text_content(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_path.suffix}")
                
        except Exception as e:
            raise Exception(f"Error extracting content: {str(e)}")
    
    async def _extract_pdf_content(self, file_path: Path) -> str:
        """
        Extract text content from PDF files
        """
        try:
            content = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    content += page.extract_text() + "\n"
            
            return content.strip()
            
        except Exception as e:
            raise Exception(f"Error extracting PDF content: {str(e)}")
    
    async def _extract_docx_content(self, file_path: Path) -> str:
        """
        Extract text content from DOCX files
        """
        try:
            doc = docx.Document(file_path)
            content = ""
            
            for paragraph in doc.paragraphs:
                content += paragraph.text + "\n"
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        content += cell.text + " "
                    content += "\n"
            
            return content.strip()
            
        except Exception as e:
            raise Exception(f"Error extracting DOCX content: {str(e)}")
    
    async def _extract_text_content(self, file_path: Path) -> str:
        """
        Extract content from plain text files
        """
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as file:
                content = await file.read()
            return content.strip()
            
        except UnicodeDecodeError:
            # Try with different encoding
            try:
                async with aiofiles.open(file_path, 'r', encoding='latin-1') as file:
                    content = await file.read()
                return content.strip()
            except Exception as e:
                raise Exception(f"Error reading text file with encoding: {str(e)}")
        except Exception as e:
            raise Exception(f"Error extracting text content: {str(e)}")
    
    async def delete_file(self, file_path: str) -> bool:
        """
        Delete uploaded file
        """
        try:
            file_path = Path(file_path)
            if file_path.exists():
                file_path.unlink()
                return True
            return False
            
        except Exception as e:
            raise Exception(f"Error deleting file: {str(e)}")
    
    async def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """
        Get information about uploaded file
        """
        try:
            file_path = Path(file_path)
            
            if not file_path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")
            
            stat = file_path.stat()
            
            return {
                "filename": file_path.name,
                "file_size": stat.st_size,
                "created_at": datetime.fromtimestamp(stat.st_ctime),
                "modified_at": datetime.fromtimestamp(stat.st_mtime),
                "file_type": self._get_file_type(file_path.suffix)
            }
            
        except Exception as e:
            raise Exception(f"Error getting file info: {str(e)}")
    
    def _get_file_type(self, suffix: str) -> str:
        """
        Get file type from file extension
        """
        type_mapping = {
            '.pdf': 'application/pdf',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.doc': 'application/msword',
            '.txt': 'text/plain'
        }
        return type_mapping.get(suffix.lower(), 'application/octet-stream')
    
    async def cleanup_old_files(self, days_old: int = 30) -> int:
        """
        Clean up files older than specified days
        """
        try:
            deleted_count = 0
            cutoff_time = datetime.now().timestamp() - (days_old * 24 * 60 * 60)
            
            for file_path in self.upload_dir.iterdir():
                if file_path.is_file() and file_path.stat().st_ctime < cutoff_time:
                    file_path.unlink()
                    deleted_count += 1
            
            return deleted_count
            
        except Exception as e:
            raise Exception(f"Error cleaning up files: {str(e)}")
    
    async def get_storage_stats(self) -> Dict[str, Any]:
        """
        Get storage statistics
        """
        try:
            total_size = 0
            file_count = 0
            
            for file_path in self.upload_dir.iterdir():
                if file_path.is_file():
                    total_size += file_path.stat().st_size
                    file_count += 1
            
            return {
                "total_files": file_count,
                "total_size_bytes": total_size,
                "total_size_mb": round(total_size / (1024 * 1024), 2),
                "upload_directory": str(self.upload_dir)
            }
            
        except Exception as e:
            raise Exception(f"Error getting storage stats: {str(e)}")