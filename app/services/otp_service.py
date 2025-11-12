"""
OTP service with Twilio integration and development mock
"""
import random
from datetime import datetime, timedelta
from typing import Optional, Dict
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.config import get_settings
from app.utils.logger import get_logger

settings = get_settings()
logger = get_logger()


class OTPService:
    """OTP service for phone verification"""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.twilio_client = None
        
        # Initialize Twilio client for production
        if not settings.MOCK_OTP_ENABLED and settings.TWILIO_ACCOUNT_SID:
            try:
                self.twilio_client = Client(
                    settings.TWILIO_ACCOUNT_SID,
                    settings.TWILIO_AUTH_TOKEN
                )
                logger.info("Twilio client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Twilio client: {str(e)}")
    
    async def send_otp(self, phone_number: str) -> Dict[str, any]:
        """
        Send OTP to phone number
        
        Args:
            phone_number: Phone number with country code
            
        Returns:
            Dictionary with success status and message
        """
        try:
            # Generate OTP
            if settings.MOCK_OTP_ENABLED:
                otp_code = settings.MOCK_OTP_CODE
                logger.info(f"Mock OTP generated: {otp_code} for {phone_number}")
            else:
                otp_code = str(random.randint(100000, 999999))
            
            # Store OTP in database
            expires_at = datetime.utcnow() + timedelta(minutes=5)
            
            await self.db.otp_verifications.update_one(
                {"phone_number": phone_number},
                {
                    "$set": {
                        "otp_code": otp_code,
                        "expires_at": expires_at,
                        "verified": False,
                        "attempts": 0,
                        "created_at": datetime.utcnow()
                    }
                },
                upsert=True
            )
            
            # Send OTP via Twilio (production only)
            if not settings.MOCK_OTP_ENABLED and self.twilio_client:
                try:
                    if settings.TWILIO_VERIFY_SERVICE_SID:
                        # Use Twilio Verify Service
                        verification = self.twilio_client.verify \
                            .v2 \
                            .services(settings.TWILIO_VERIFY_SERVICE_SID) \
                            .verifications \
                            .create(to=phone_number, channel='sms')
                        
                        logger.info(f"OTP sent via Twilio Verify: {verification.status}")
                    else:
                        # Use regular SMS
                        message = self.twilio_client.messages.create(
                            body=f"Your verification code is: {otp_code}. Valid for 5 minutes.",
                            from_=settings.TWILIO_PHONE_NUMBER,
                            to=phone_number
                        )
                        logger.info(f"OTP sent via Twilio SMS: {message.sid}")
                        
                except TwilioRestException as e:
                    logger.error(f"Twilio error: {str(e)}")
                    return {
                        "success": False,
                        "message": "Failed to send OTP. Please try again."
                    }
            
            return {
                "success": True,
                "message": "OTP sent successfully",
                "phone_number": phone_number,
                "expires_in": 300  # 5 minutes
            }
            
        except Exception as e:
            logger.error(f"Error sending OTP: {str(e)}")
            return {
                "success": False,
                "message": "Failed to send OTP"
            }
    
    async def verify_otp(self, phone_number: str, otp_code: str) -> Dict[str, any]:
        """
        Verify OTP code
        
        Args:
            phone_number: Phone number with country code
            otp_code: OTP code to verify
            
        Returns:
            Dictionary with verification status
        """
        try:
            # Get OTP from database
            otp_record = await self.db.otp_verifications.find_one({
                "phone_number": phone_number
            })
            
            if not otp_record:
                return {
                    "success": False,
                    "message": "OTP not found. Please request a new one."
                }
            
            # Check if already verified
            if otp_record.get("verified"):
                return {
                    "success": False,
                    "message": "OTP already used"
                }
            
            # Check expiration
            if datetime.utcnow() > otp_record["expires_at"]:
                return {
                    "success": False,
                    "message": "OTP expired. Please request a new one."
                }
            
            # Check attempts
            if otp_record.get("attempts", 0) >= 3:
                return {
                    "success": False,
                    "message": "Too many failed attempts. Please request a new OTP."
                }
            
            # Verify OTP
            if otp_record["otp_code"] == otp_code:
                # Mark as verified
                await self.db.otp_verifications.update_one(
                    {"phone_number": phone_number},
                    {
                        "$set": {
                            "verified": True,
                            "verified_at": datetime.utcnow()
                        }
                    }
                )
                
                return {
                    "success": True,
                    "message": "OTP verified successfully"
                }
            else:
                # Increment attempts
                await self.db.otp_verifications.update_one(
                    {"phone_number": phone_number},
                    {
                        "$inc": {"attempts": 1}
                    }
                )
                
                return {
                    "success": False,
                    "message": "Invalid OTP"
                }
                
        except Exception as e:
            logger.error(f"Error verifying OTP: {str(e)}")
            return {
                "success": False,
                "message": "Failed to verify OTP"
            }

