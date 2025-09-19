import aiohttp
import json
import hmac
import hashlib
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models import Usage
from database import DATABASE_URL

load_dotenv()

class FlexpriceService:
    """
    Service for integrating with Flexprice for usage tracking and billing
    """
    
    def __init__(self):
        self.api_key = os.getenv("FLEXPRICE_API_KEY")
        self.webhook_secret = os.getenv("FLEXPRICE_WEBHOOK_SECRET")
        self.base_url = "https://api.flexprice.com/v1"
        
        # Create database session for usage tracking
        engine = create_engine(DATABASE_URL)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        self.db_session = SessionLocal
        
        # Pricing configuration
        self.pricing = {
            "question": 1,  # 1 credit per question
            "report": 2,    # 2 credits per report generated
            "upload": 0.5   # 0.5 credits per file upload
        }
    
    async def track_question(self, user_id: str = "anonymous", metadata: Optional[Dict] = None) -> bool:
        """
        Track a question asked by user for billing
        """
        try:
            # Record usage in local database
            await self._record_usage(
                user_id=user_id,
                action_type="question",
                credits_used=self.pricing["question"],
                metadata=metadata
            )
            
            # Send to Flexprice API
            if self.api_key:
                await self._send_usage_event({
                    "event_type": "question_asked",
                    "user_id": user_id,
                    "credits": self.pricing["question"],
                    "timestamp": datetime.utcnow().isoformat(),
                    "metadata": metadata or {}
                })
            
            return True
            
        except Exception as e:
            print(f"Error tracking question: {str(e)}")
            return False
    
    async def track_report(self, report_id: int, user_id: str = "anonymous", metadata: Optional[Dict] = None) -> bool:
        """
        Track a report generated for billing
        """
        try:
            # Record usage in local database
            await self._record_usage(
                user_id=user_id,
                action_type="report",
                resource_id=report_id,
                credits_used=self.pricing["report"],
                metadata=metadata
            )
            
            # Send to Flexprice API
            if self.api_key:
                await self._send_usage_event({
                    "event_type": "report_generated",
                    "user_id": user_id,
                    "resource_id": report_id,
                    "credits": self.pricing["report"],
                    "timestamp": datetime.utcnow().isoformat(),
                    "metadata": metadata or {}
                })
            
            return True
            
        except Exception as e:
            print(f"Error tracking report: {str(e)}")
            return False
    
    async def track_upload(self, document_id: int, user_id: str = "anonymous", metadata: Optional[Dict] = None) -> bool:
        """
        Track a file upload for billing
        """
        try:
            # Record usage in local database
            await self._record_usage(
                user_id=user_id,
                action_type="upload",
                resource_id=document_id,
                credits_used=self.pricing["upload"],
                metadata=metadata
            )
            
            # Send to Flexprice API
            if self.api_key:
                await self._send_usage_event({
                    "event_type": "file_uploaded",
                    "user_id": user_id,
                    "resource_id": document_id,
                    "credits": self.pricing["upload"],
                    "timestamp": datetime.utcnow().isoformat(),
                    "metadata": metadata or {}
                })
            
            return True
            
        except Exception as e:
            print(f"Error tracking upload: {str(e)}")
            return False
    
    async def _record_usage(self, user_id: str, action_type: str, credits_used: float, 
                           resource_id: Optional[int] = None, metadata: Optional[Dict] = None):
        """
        Record usage in local database
        """
        try:
            db = self.db_session()
            
            usage = Usage(
                user_id=user_id,
                action_type=action_type,
                resource_id=resource_id,
                credits_used=int(credits_used * 10),  # Store as integer (multiply by 10 for decimals)
                metadata=metadata
            )
            
            db.add(usage)
            db.commit()
            db.close()
            
        except Exception as e:
            print(f"Error recording usage: {str(e)}")
    
    async def _send_usage_event(self, event_data: Dict[str, Any]) -> bool:
        """
        Send usage event to Flexprice API
        """
        try:
            if not self.api_key:
                return False
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/usage",
                    headers=headers,
                    json=event_data,
                    timeout=10
                ) as response:
                    if response.status == 200:
                        return True
                    else:
                        print(f"Flexprice API error: {response.status}")
                        return False
                        
        except Exception as e:
            print(f"Error sending usage event: {str(e)}")
            return False
    
    async def get_usage_stats(self, user_id: str = "anonymous", days: int = 30) -> Dict[str, Any]:
        """
        Get usage statistics for a user
        """
        try:
            db = self.db_session()
            
            # Calculate date range
            start_date = datetime.utcnow() - timedelta(days=days)
            
            # Get usage from local database
            usage_records = db.query(Usage).filter(
                Usage.user_id == user_id,
                Usage.created_at >= start_date
            ).all()
            
            # Calculate totals
            total_credits = sum(record.credits_used for record in usage_records) / 10  # Convert back from integer
            question_count = len([r for r in usage_records if r.action_type == "question"])
            report_count = len([r for r in usage_records if r.action_type == "report"])
            upload_count = len([r for r in usage_records if r.action_type == "upload"])
            
            # Get usage by day for chart
            usage_by_day = {}
            for record in usage_records:
                day = record.created_at.date().isoformat()
                if day not in usage_by_day:
                    usage_by_day[day] = 0
                usage_by_day[day] += record.credits_used / 10
            
            # Calculate remaining credits locally (starting with 100 credits)
            starting_credits = 100
            remaining_credits = max(0, starting_credits - total_credits)
            
            db.close()
            
            return {
                "credits_used": total_credits,
                "credits_remaining": remaining_credits,
                "questions_asked": question_count,
                "reports_generated": report_count,
                "files_uploaded": upload_count,
                "usage_by_day": usage_by_day,
                "billing_period": "monthly",
                "period_start": start_date.isoformat(),
                "period_end": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            print(f"Error getting usage stats: {str(e)}")
            return {
                "credits_used": 0,
                "credits_remaining": 100,
                "questions_asked": 0,
                "reports_generated": 0,
                "files_uploaded": 0,
                "usage_by_day": {},
                "billing_period": "monthly"
            }
    
    async def _get_remaining_credits(self, user_id: str) -> int:
        """
        Get remaining credits from Flexprice API
        """
        try:
            if not self.api_key:
                return 100  # Default for demo
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.base_url}/users/{user_id}/credits",
                    headers=headers,
                    timeout=10
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get("remaining_credits", 100)
                    else:
                        return 100  # Default fallback
                        
        except Exception as e:
            print(f"Error getting remaining credits: {str(e)}")
            return 100  # Default fallback
    
    async def handle_webhook(self, payload: Dict[str, Any]) -> bool:
        """
        Handle webhook events from Flexprice
        """
        try:
            # Verify webhook signature if secret is configured
            if self.webhook_secret:
                signature = payload.get("signature", "")
                if not self._verify_webhook_signature(payload, signature):
                    print("Invalid webhook signature")
                    return False
            
            event_type = payload.get("event_type")
            
            if event_type == "credit_balance_low":
                await self._handle_low_credit_warning(payload)
            elif event_type == "payment_successful":
                await self._handle_payment_success(payload)
            elif event_type == "subscription_updated":
                await self._handle_subscription_update(payload)
            
            return True
            
        except Exception as e:
            print(f"Error handling webhook: {str(e)}")
            return False
    
    def _verify_webhook_signature(self, payload: Dict[str, Any], signature: str) -> bool:
        """
        Verify webhook signature for security
        """
        try:
            # Remove signature from payload for verification
            payload_copy = payload.copy()
            payload_copy.pop("signature", None)
            
            # Create expected signature
            payload_string = json.dumps(payload_copy, sort_keys=True)
            expected_signature = hmac.new(
                self.webhook_secret.encode(),
                payload_string.encode(),
                hashlib.sha256
            ).hexdigest()
            
            return hmac.compare_digest(signature, expected_signature)
            
        except Exception as e:
            print(f"Error verifying webhook signature: {str(e)}")
            return False
    
    async def _handle_low_credit_warning(self, payload: Dict[str, Any]):
        """
        Handle low credit balance warning
        """
        user_id = payload.get("user_id", "anonymous")
        remaining_credits = payload.get("remaining_credits", 0)
        
        print(f"Low credit warning for user {user_id}: {remaining_credits} credits remaining")
        
        # Here you could send notifications, emails, etc.
    
    async def _handle_payment_success(self, payload: Dict[str, Any]):
        """
        Handle successful payment notification
        """
        user_id = payload.get("user_id", "anonymous")
        amount = payload.get("amount", 0)
        credits_added = payload.get("credits_added", 0)
        
        print(f"Payment successful for user {user_id}: ${amount}, {credits_added} credits added")
    
    async def _handle_subscription_update(self, payload: Dict[str, Any]):
        """
        Handle subscription update notification
        """
        user_id = payload.get("user_id", "anonymous")
        plan = payload.get("plan", "unknown")
        
        print(f"Subscription updated for user {user_id}: {plan}")
    
    async def get_pricing_info(self) -> Dict[str, Any]:
        """
        Get current pricing information
        """
        return {
            "pricing": self.pricing,
            "currency": "credits",
            "plans": {
                "starter": {
                    "credits": 100,
                    "price": 10,
                    "currency": "USD"
                },
                "professional": {
                    "credits": 500,
                    "price": 40,
                    "currency": "USD"
                },
                "enterprise": {
                    "credits": 2000,
                    "price": 150,
                    "currency": "USD"
                }
            }
        }
    
    async def create_checkout_session(self, user_id: str, plan: str) -> Optional[str]:
        """
        Create a checkout session for purchasing credits
        """
        try:
            if not self.api_key:
                return None
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            checkout_data = {
                "user_id": user_id,
                "plan": plan,
                "success_url": "http://localhost:3000/payment/success",
                "cancel_url": "http://localhost:3000/payment/cancel"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/checkout",
                    headers=headers,
                    json=checkout_data,
                    timeout=10
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get("checkout_url")
                    else:
                        return None
                        
        except Exception as e:
            print(f"Error creating checkout session: {str(e)}")
            return None