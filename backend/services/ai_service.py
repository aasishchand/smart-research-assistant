import openai
# Simplified imports - using basic OpenAI client
# from langchain.text_splitter import RecursiveCharacterTextSplitter
# from langchain.embeddings import OpenAIEmbeddings
# from langchain.vectorstores import Chroma
import time
import json
from typing import Dict, List, Any
from sqlalchemy.orm import Session
import os
from dotenv import load_dotenv

from models import Document, SourceContent, LiveSource
from services.document_service import DocumentService
from services.pathway_service import PathwayService

load_dotenv()

class AIService:
    """
    Service for AI-powered research and report generation
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = os.getenv("MODEL_NAME", "gpt-3.5-turbo")
        self.max_tokens = int(os.getenv("MAX_TOKENS", "4000"))
        self.temperature = float(os.getenv("TEMPERATURE", "0.7"))
        self.document_service = DocumentService()
        self.pathway_service = PathwayService()
        # Simplified initialization without LangChain
        # self.embeddings = OpenAIEmbeddings()
        # self.text_splitter = RecursiveCharacterTextSplitter(
        #     chunk_size=1000,
        #     chunk_overlap=200
        # )
    
    async def process_question(self, question: str, question_id: int, db: Session) -> Dict[str, Any]:
        """
        Process a research question and generate a comprehensive report
        """
        start_time = time.time()
        
        try:
            # Step 1: Gather relevant content from uploaded documents
            document_content = await self._search_documents(question, db)
            
            # Step 2: Gather relevant content from live sources
            live_content = await self._search_live_sources(question, db)
            
            # Step 3: Generate comprehensive report using AI
            report = await self._generate_report(question, document_content, live_content)
            
            # Step 4: Calculate processing time
            processing_time = time.time() - start_time
            
            # Step 5: Add metadata
            report["processing_time"] = processing_time
            report["question_id"] = question_id
            
            return report
            
        except Exception as e:
            raise Exception(f"Error processing question: {str(e)}")
    
    async def _search_documents(self, question: str, db: Session) -> List[Dict[str, Any]]:
        """
        Search through uploaded documents for relevant content
        """
        try:
            documents = db.query(Document).filter(
                Document.processing_status == "completed"
            ).all()
            
            relevant_docs = []
            
            for doc in documents:
                # Read document content
                content = await self.document_service.extract_content(doc.file_path)
                
                # Use AI to determine relevance and extract key information
                relevance_prompt = f"""
                Question: {question}
                
                Document: {doc.filename}
                Content Preview: {content[:1000]}...
                
                Is this document relevant to the question? If yes, extract the most relevant information.
                Respond with JSON:
                {{
                    "relevant": true/false,
                    "relevance_score": 0.0-1.0,
                    "key_information": "extracted relevant text",
                    "citations": ["specific quotes or data points"]
                }}
                """
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": relevance_prompt}],
                    max_tokens=500,
                    temperature=0.3
                )
                
                try:
                    result = json.loads(response.choices[0].message.content)
                    if result.get("relevant", False):
                        relevant_docs.append({
                            "source": doc.filename,
                            "type": "document",
                            "content": result.get("key_information", ""),
                            "citations": result.get("citations", []),
                            "relevance_score": result.get("relevance_score", 0.0)
                        })
                except json.JSONDecodeError:
                    continue
            
            return relevant_docs
            
        except Exception as e:
            print(f"Error searching documents: {str(e)}")
            return []
    
    async def _search_live_sources(self, question: str, db: Session) -> List[Dict[str, Any]]:
        """
        Search through live source content for relevant information
        """
        try:
            # Get recent content from live sources
            live_content = db.query(SourceContent).join(LiveSource).filter(
                LiveSource.status == "active"
            ).order_by(SourceContent.created_at.desc()).limit(50).all()
            
            relevant_content = []
            
            for content in live_content:
                # Use AI to determine relevance
                relevance_prompt = f"""
                Question: {question}
                
                Source: {content.source.name} ({content.source.source_type})
                Title: {content.title}
                Content: {content.content[:800]}...
                
                Is this content relevant to the question? Extract key information if relevant.
                Respond with JSON:
                {{
                    "relevant": true/false,
                    "relevance_score": 0.0-1.0,
                    "key_information": "extracted relevant text",
                    "citations": ["specific quotes or data points"]
                }}
                """
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": relevance_prompt}],
                    max_tokens=400,
                    temperature=0.3
                )
                
                try:
                    result = json.loads(response.choices[0].message.content)
                    if result.get("relevant", False):
                        relevant_content.append({
                            "source": content.source.name,
                            "type": content.source.source_type,
                            "title": content.title,
                            "url": content.url,
                            "content": result.get("key_information", ""),
                            "citations": result.get("citations", []),
                            "relevance_score": result.get("relevance_score", 0.0),
                            "published_at": content.published_at.isoformat() if content.published_at else None
                        })
                except json.JSONDecodeError:
                    continue
            
            return relevant_content
            
        except Exception as e:
            print(f"Error searching live sources: {str(e)}")
            return []
    
    async def _generate_report(self, question: str, document_content: List[Dict], live_content: List[Dict]) -> Dict[str, Any]:
        """
        Generate a comprehensive research report using AI
        """
        try:
            # Prepare context from all sources
            context_sections = []
            all_sources = []
            
            # Add document content
            if document_content:
                doc_context = "UPLOADED DOCUMENTS:\n"
                for i, doc in enumerate(document_content, 1):
                    doc_context += f"{i}. {doc['source']}: {doc['content']}\n"
                    all_sources.append({
                        "type": "document",
                        "name": doc['source'],
                        "citations": doc['citations'],
                        "relevance": doc['relevance_score']
                    })
                context_sections.append(doc_context)
            
            # Add live content
            if live_content:
                live_context = "LIVE SOURCES:\n"
                for i, content in enumerate(live_content, 1):
                    live_context += f"{i}. {content['source']} ({content['type']}): {content['title']}\n{content['content']}\n"
                    all_sources.append({
                        "type": content['type'],
                        "name": content['source'],
                        "title": content.get('title', ''),
                        "url": content.get('url', ''),
                        "citations": content['citations'],
                        "relevance": content['relevance_score'],
                        "published_at": content.get('published_at')
                    })
                context_sections.append(live_context)
            
            # Create comprehensive prompt
            full_context = "\n\n".join(context_sections)
            
            report_prompt = f"""
            You are a professional research assistant. Generate a comprehensive, well-structured research report based on the following question and available sources.

            RESEARCH QUESTION: {question}

            AVAILABLE SOURCES:
            {full_context}

            Generate a detailed research report with the following structure:
            1. Executive Summary (2-3 sentences)
            2. Key Takeaways (3-5 bullet points)
            3. Detailed Analysis (comprehensive analysis with evidence)
            4. Source Citations (properly formatted)
            5. Confidence Assessment

            Requirements:
            - Be objective and evidence-based
            - Include specific citations from sources
            - Highlight any conflicting information
            - Note the freshness of information
            - Provide actionable insights where possible
            - Maintain academic rigor

            Respond with JSON:
            {{
                "summary": "executive summary",
                "key_takeaways": ["takeaway 1", "takeaway 2", ...],
                "detailed_analysis": "comprehensive analysis with evidence and citations",
                "sources_used": ["source 1", "source 2", ...],
                "confidence_score": 0.0-1.0,
                "limitations": "any limitations or gaps in the research",
                "recommendations": "actionable recommendations if applicable"
            }}
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": report_prompt}],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            # Parse AI response
            ai_report = json.loads(response.choices[0].message.content)
            
            # Combine with source metadata
            final_report = {
                "summary": ai_report.get("summary", ""),
                "key_takeaways": ai_report.get("key_takeaways", []),
                "detailed_analysis": ai_report.get("detailed_analysis", ""),
                "sources": all_sources,
                "confidence_score": ai_report.get("confidence_score", 0.7),
                "limitations": ai_report.get("limitations", ""),
                "recommendations": ai_report.get("recommendations", "")
            }
            
            return final_report
            
        except Exception as e:
            # Fallback response if AI generation fails
            return {
                "summary": f"Research completed for: {question}",
                "key_takeaways": ["Analysis completed based on available sources"],
                "detailed_analysis": "Unable to generate detailed analysis due to processing error.",
                "sources": all_sources if 'all_sources' in locals() else [],
                "confidence_score": 0.3,
                "limitations": f"Processing error: {str(e)}",
                "recommendations": "Please try rephrasing your question or check source availability."
            }
    
    async def summarize_document(self, content: str, filename: str) -> Dict[str, Any]:
        """
        Generate a summary of uploaded document content
        """
        try:
            summary_prompt = f"""
            Summarize the following document and extract key information:
            
            Document: {filename}
            Content: {content[:2000]}...
            
            Provide a JSON response with:
            {{
                "summary": "brief summary",
                "key_topics": ["topic 1", "topic 2", ...],
                "main_points": ["point 1", "point 2", ...],
                "document_type": "research paper/report/article/etc"
            }}
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": summary_prompt}],
                max_tokens=500,
                temperature=0.5
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            return {
                "summary": f"Document uploaded: {filename}",
                "key_topics": [],
                "main_points": [],
                "document_type": "unknown"
            }