from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, validator
import re


class ComplianceCheckRequest(BaseModel):
    """Request model for compliance check"""
    phone_number: str = Field(..., description="Phone number (10 digits, optional country code)")
    zip_code: str = Field(..., description="5-digit ZIP code")
    area_code: str = Field(..., description="3-digit area code")
    check_time: Optional[datetime] = Field(None, description="Optional specific time to check (ISO format)")
    
    @validator('phone_number')
    def validate_phone_number(cls, v):
        """Validate phone number format"""
        # Remove all non-digit characters
        digits = re.sub(r'\D', '', v)
        
        # Check if it's 10 digits (US number) or 11 digits starting with 1 (US with country code)
        if len(digits) == 10:
            return digits
        elif len(digits) == 11 and digits.startswith('1'):
            return digits[1:]  # Remove country code
        else:
            raise ValueError('Phone number must be 10 digits (US format) or 11 digits starting with 1')
    
    @validator('zip_code')
    def validate_zip_code(cls, v):
        """Validate ZIP code format"""
        # Remove all non-digit characters
        digits = re.sub(r'\D', '', v)
        
        if len(digits) != 5:
            raise ValueError('ZIP code must be exactly 5 digits')
        
        return digits.zfill(5)  # Ensure 5 digits with leading zeros
    
    @validator('area_code')
    def validate_area_code(cls, v):
        """Validate area code format"""
        # Remove all non-digit characters
        digits = re.sub(r'\D', '', v)
        
        if len(digits) != 3:
            raise ValueError('Area code must be exactly 3 digits')
        
        return digits


class QuietHoursInfo(BaseModel):
    """Quiet hours information"""
    state: Optional[str] = Field(None, description="State name")
    timezone: str = Field(..., description="Timezone identifier")
    mon_fri_allowed: Optional[str] = Field(None, description="Monday-Friday allowed hours")
    sat_allowed: Optional[str] = Field(None, description="Saturday allowed hours")
    sun_allowed: Optional[str] = Field(None, description="Sunday allowed hours")
    quiet_hours: Optional[str] = Field(None, description="Federal quiet hours fallback")
    holidays_notes: Optional[str] = Field(None, description="Holiday restrictions notes")
    current_day: str = Field(..., description="Current day of week")
    is_dst: bool = Field(..., description="Whether daylight saving time is active")
    
    # Intersection strategy fields
    strategy: Optional[str] = Field(None, description="Strategy used: standard or intersection")
    primary_timezone: Optional[str] = Field(None, description="Primary timezone for intersection")
    secondary_timezone: Optional[str] = Field(None, description="Secondary timezone for intersection")
    primary_window: Optional[str] = Field(None, description="Primary timezone window")
    secondary_window: Optional[str] = Field(None, description="Secondary timezone window")
    intersection_window: Optional[str] = Field(None, description="Intersection window")


class ComplianceCheckResponse(BaseModel):
    """Response model for compliance check"""
    status: str = Field(..., description="Compliance status: allowed, quiet_hours, or invalid_data")
    recommendation: str = Field(..., description="Recommendation: call_text_allowed, wait_until_allowed, respect_quiet_hours, or check_later")
    timezone: str = Field(..., description="User's timezone")
    quiet_hours: QuietHoursInfo = Field(..., description="Quiet hours information")
    current_local_time: datetime = Field(..., description="Current local time for user")
    next_allowed_time: Optional[datetime] = Field(None, description="Next time calling/texting is allowed")
    state: Optional[str] = Field(None, description="State name")
    message: str = Field(..., description="Human-readable message")
    details: Dict[str, Any] = Field(..., description="Additional details")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class UsageStatsResponse(BaseModel):
    """Response model for usage statistics"""
    api_key: str = Field(..., description="API key")
    total_requests: int = Field(..., description="Total number of requests")
    requests_today: int = Field(..., description="Requests made today")
    requests_this_hour: int = Field(..., description="Requests made this hour")
    average_requests_per_minute: float = Field(..., description="Average requests per minute")
    last_request_time: Optional[datetime] = Field(None, description="Time of last request")
    status_counts: Dict[str, int] = Field(..., description="Count of requests by status")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }


class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str = Field(..., description="Service status")
    timestamp: datetime = Field(..., description="Current timestamp")
    version: str = Field(..., description="API version")
    supported_states: int = Field(..., description="Number of supported states")
    uptime_seconds: Optional[float] = Field(None, description="Service uptime in seconds")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ErrorResponse(BaseModel):
    """Response model for errors"""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    timestamp: datetime = Field(..., description="Error timestamp")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ApiKeyInfo(BaseModel):
    """API key information"""
    api_key: str = Field(..., description="API key")
    name: str = Field(..., description="API key name/description")
    rate_limit: int = Field(..., description="Rate limit per minute")
    created_at: datetime = Field(..., description="API key creation time")
    is_active: bool = Field(..., description="Whether API key is active")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class DashboardConfig(BaseModel):
    """Configuration for Streamlit dashboard"""
    api_base_url: str = Field(..., description="Base URL for API")
    refresh_interval: int = Field(default=30, description="Dashboard refresh interval in seconds")
    max_chart_points: int = Field(default=100, description="Maximum data points for charts")
    theme: str = Field(default="light", description="Dashboard theme")


# Request/Response models for future DNC integration
class DNCCheckRequest(BaseModel):
    """Request model for DNC check (future implementation)"""
    phone_number: str = Field(..., description="Phone number to check")
    api_key: str = Field(..., description="API key for authentication")


class DNCCheckResponse(BaseModel):
    """Response model for DNC check (future implementation)"""
    phone_number: str = Field(..., description="Phone number that was checked")
    is_dnc_listed: bool = Field(..., description="Whether number is on DNC list")
    dnc_registry: Optional[str] = Field(None, description="DNC registry source")
    last_checked: datetime = Field(..., description="When the check was performed")
    message: str = Field(..., description="Result message")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
