import os
import logging
from datetime import datetime
from typing import Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SMSService:
    """
    SMS Service for sending attendance notifications.
    Supports both mock (demo) mode and real Twilio integration.
    """
    
    def __init__(self, mock_mode=True):
        self.mock_mode = mock_mode
        self.twilio_client = None
        self.from_number = None
        
        if not mock_mode:
            self._initialize_twilio()
    
    def _initialize_twilio(self):
        """Initialize Twilio client with credentials from environment variables."""
        try:
            from twilio.rest import Client
            
            account_sid = os.getenv('TWILIO_ACCOUNT_SID')
            auth_token = os.getenv('TWILIO_AUTH_TOKEN')
            self.from_number = os.getenv('TWILIO_FROM_NUMBER')
            
            if not all([account_sid, auth_token, self.from_number]):
                raise ValueError("Missing Twilio credentials in environment variables")
            
            self.twilio_client = Client(account_sid, auth_token)
            logger.info("Twilio client initialized successfully")
            
        except ImportError:
            logger.error("Twilio library not installed. Run: pip install twilio")
            self.mock_mode = True
        except Exception as e:
            logger.error(f"Failed to initialize Twilio client: {e}")
            self.mock_mode = True
    
    def send_attendance_notification(self, student_name: str, phone_number: str, 
                                   student_id: str, timestamp: datetime = None) -> Dict[str, Any]:
        """
        Send attendance notification SMS to parent/guardian.
        
        Args:
            student_name: Name of the student
            phone_number: Phone number to send SMS to
            student_id: Unique student identifier
            timestamp: Time of attendance (defaults to current time)
        
        Returns:
            Dict containing success status and additional information
        """
        if timestamp is None:
            timestamp = datetime.now()
        
        # Format timestamp for display
        time_str = timestamp.strftime("%I:%M %p on %B %d, %Y")
        
        # Create message content
        message_body = self._create_message_template(student_name, student_id, time_str)
        
        if self.mock_mode:
            return self._send_mock_sms(phone_number, message_body)
        else:
            return self._send_real_sms(phone_number, message_body)
    
    def _create_message_template(self, student_name: str, student_id: str, time_str: str) -> str:
        """Create standardized SMS message template."""
        return (
            f"🎓 School Attendance Alert\n\n"
            f"Hello! {student_name} (ID: {student_id}) has arrived at school at {time_str}.\n\n"
            f"Have a wonderful day!\n"
            f"- School Administration"
        )
    
    def _send_mock_sms(self, phone_number: str, message_body: str) -> Dict[str, Any]:
        """
        Mock SMS sending for demonstration purposes.
        Logs the message instead of actually sending it.
        """
        logger.info(f"[MOCK SMS] To: {phone_number}")
        logger.info(f"[MOCK SMS] Message: {message_body}")
        
        # Simulate successful sending
        mock_message_id = f"mock_msg_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        return {
            "success": True,
            "message_id": mock_message_id,
            "provider": "mock",
            "phone_number": phone_number,
            "message": "SMS sent successfully (mock mode)",
            "timestamp": datetime.now().isoformat()
        }
    
    def _send_real_sms(self, phone_number: str, message_body: str) -> Dict[str, Any]:
        """
        Send real SMS using Twilio API.
        """
        try:
            message = self.twilio_client.messages.create(
                body=message_body,
                from_=self.from_number,
                to=phone_number
            )
            
            logger.info(f"SMS sent successfully to {phone_number}. Message SID: {message.sid}")
            
            return {
                "success": True,
                "message_id": message.sid,
                "provider": "twilio",
                "phone_number": phone_number,
                "message": "SMS sent successfully",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to send SMS to {phone_number}: {e}")
            
            return {
                "success": False,
                "error": str(e),
                "provider": "twilio",
                "phone_number": phone_number,
                "message": "Failed to send SMS",
                "timestamp": datetime.now().isoformat()
            }
    
    def validate_phone_number(self, phone_number: str) -> bool:
        """
        Basic phone number validation.
        In production, you might want to use a more sophisticated validation library.
        """
        # Remove common formatting characters
        cleaned = phone_number.replace('+', '').replace('-', '').replace(' ', '').replace('(', '').replace(')', '')
        
        # Check if it's all digits and has reasonable length
        return cleaned.isdigit() and 10 <= len(cleaned) <= 15
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get current SMS service status and configuration."""
        return {
            "mock_mode": self.mock_mode,
            "provider": "mock" if self.mock_mode else "twilio",
            "initialized": self.twilio_client is not None if not self.mock_mode else True,
            "from_number": self.from_number if not self.mock_mode else "mock_number"
        }


# Global SMS service instance
sms_service = SMSService(mock_mode=False)

