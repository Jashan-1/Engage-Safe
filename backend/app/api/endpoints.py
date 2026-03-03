from fastapi import APIRouter, HTTPException, Request, Depends, status
from fastapi.responses import JSONResponse
from typing import Dict, Any, Optional
from datetime import datetime
import time

from ..models import (
    ComplianceCheckRequest, 
    ComplianceCheckResponse, 
    UsageStatsResponse,
    HealthResponse,
    ErrorResponse,
    QuietHoursInfo
)
from ..services.compliance import get_compliance_service, ComplianceStatus, RecommendationType
from ..utils.usage_tracker import get_usage_tracker
from .middleware import verify_api_key, get_api_key_info


# Create router
router = APIRouter()


@router.post("/check-compliance", response_model=ComplianceCheckResponse)
async def check_compliance(
    request: ComplianceCheckRequest,
    api_key: str = Depends(verify_api_key)
) -> ComplianceCheckResponse:
    """
    Check if calling/texting is allowed based on TCPA quiet hours compliance
    
    Args:
        request: Compliance check request with phone, ZIP, area code
        api_key: Valid API key (injected from middleware)
    
    Returns:
        Compliance check result with recommendation
    """
    try:
        # Get compliance service
        compliance_service = get_compliance_service()
        
        # Perform compliance check
        result = compliance_service.check_compliance(
            phone_number=request.phone_number,
            zip_code=request.zip_code,
            area_code=request.area_code,
            check_time=request.check_time
        )
        
        # Debug: print result
        print(f"DEBUG: Compliance result status: {result.status.value}")
        print(f"DEBUG: Compliance result quiet_hours keys: {list(result.quiet_hours.keys())}")
        
        # Convert to response model
        quiet_hours_info = QuietHoursInfo(**result.quiet_hours)
        
        response = ComplianceCheckResponse(
            status=result.status.value,
            recommendation=result.recommendation.value,
            timezone=result.timezone,
            quiet_hours=quiet_hours_info,
            current_local_time=result.current_local_time,
            next_allowed_time=result.next_allowed_time,
            state=result.state,
            message=result.message,
            details=result.details
        )
        
        # Record successful request
        usage_tracker = get_usage_tracker()
        usage_tracker.record_request(api_key, result.status.value)
        
        return response
        
    except ValueError as e:
        # Validation error
        usage_tracker = get_usage_tracker()
        usage_tracker.record_request(api_key, "validation_error")
        
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "validation_error",
                "message": str(e),
                "timestamp": datetime.now().isoformat()
            }
        )
    except Exception as e:
        # Internal server error
        usage_tracker = get_usage_tracker()
        usage_tracker.record_request(api_key, "error")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "internal_error",
                "message": "An error occurred while checking compliance",
                "timestamp": datetime.now().isoformat()
            }
        )


@router.get("/usage-stats", response_model=UsageStatsResponse)
async def get_usage_stats(
    request: Request,
    api_key: str = Depends(verify_api_key)
) -> UsageStatsResponse:
    """
    Get usage statistics for the provided API key
    
    Args:
        request: FastAPI request object
        api_key: Valid API key (injected from middleware)
    
    Returns:
        Usage statistics for the API key
    """
    try:
        usage_tracker = get_usage_tracker()
        stats = usage_tracker.get_stats(api_key)
        
        if not stats:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No usage statistics found for this API key"
            )
        
        # Convert status counts to regular dict
        status_counts = dict(stats.status_counts)
        
        response = UsageStatsResponse(
            api_key=stats.api_key,
            total_requests=stats.total_requests,
            requests_today=stats.requests_today,
            requests_this_hour=stats.requests_this_hour,
            average_requests_per_minute=stats.get_average_requests_per_minute(),
            last_request_time=stats.last_request_time,
            status_counts=status_counts
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "internal_error",
                "message": "Failed to retrieve usage statistics",
                "timestamp": datetime.now().isoformat()
            }
        )


@router.get("/all-api-keys-stats")
async def get_all_api_keys_stats(
    api_key: str = Depends(verify_api_key)
) -> Dict[str, Any]:
    """
    Get statistics for all API keys (admin endpoint)
    
    Args:
        api_key: Valid API key (injected from middleware)
    
    Returns:
        Statistics for all API keys
    """
    try:
        usage_tracker = get_usage_tracker()
        all_stats = usage_tracker.get_all_stats()
        
        # Format response
        api_keys_data = {}
        for key, stats in all_stats.items():
            api_keys_data[key] = {
                "total_requests": stats.total_requests,
                "requests_today": stats.requests_today,
                "requests_this_hour": stats.requests_this_hour,
                "average_requests_per_minute": stats.get_average_requests_per_minute(),
                "last_request_time": stats.last_request_time.isoformat() if stats.last_request_time else None,
                "status_counts": dict(stats.status_counts),
                "endpoint_counts": dict(stats.endpoint_counts),
                "compliance_check_requests": stats.endpoint_counts.get("POST /api/v1/check-compliance", 0)
            }
        
        return {
            "api_keys": api_keys_data,
            "total_api_keys": len(all_stats),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "internal_error",
                "message": "Failed to retrieve all API keys statistics",
                "timestamp": datetime.now().isoformat()
            }
        )


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Health check endpoint for monitoring service status
    
    Returns:
        Service health information
    """
    try:
        compliance_service = get_compliance_service()
        supported_states = len(compliance_service.get_supported_states())
        
        # Calculate uptime (simplified - in production use actual start time)
        uptime_seconds = None  # Would be calculated from actual start time
        
        response = HealthResponse(
            status="healthy",
            timestamp=datetime.now(),
            version="1.0.0",
            supported_states=supported_states,
            uptime_seconds=uptime_seconds
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "error": "service_unavailable",
                "message": "Service is not healthy",
                "timestamp": datetime.now().isoformat()
            }
        )


@router.get("/api-key-info")
async def get_api_key_info_endpoint(
    api_key: str = Depends(verify_api_key)
) -> Dict[str, Any]:
    """
    Get information about the current API key
    
    Args:
        api_key: Valid API key (injected from middleware)
    
    Returns:
        API key information
    """
    try:
        key_info = get_api_key_info(api_key)
        usage_tracker = get_usage_tracker()
        rate_limit_info = usage_tracker.get_rate_limit_info(api_key)
        
        return {
            "api_key": api_key,
            "name": key_info.get("name", "Unknown"),
            "rate_limit": key_info.get("rate_limit", 0),
            "current_usage": rate_limit_info.get("current_usage", 0),
            "remaining_requests": rate_limit_info.get("remaining", 0),
            "reset_time": rate_limit_info.get("reset_time", ""),
            "is_active": True
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "internal_error",
                "message": "Failed to retrieve API key information",
                "timestamp": datetime.now().isoformat()
            }
        )


@router.get("/supported-states")
async def get_supported_states(
    api_key: str = Depends(verify_api_key)
) -> Dict[str, Any]:
    """
    Get list of all supported states
    
    Returns:
        List of supported states and count
    """
    try:
        compliance_service = get_compliance_service()
        states = compliance_service.get_supported_states()
        
        return {
            "supported_states": sorted(states),
            "count": len(states),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "internal_error",
                "message": "Failed to retrieve supported states",
                "timestamp": datetime.now().isoformat()
            }
        )


@router.post("/validate-area-code")
async def validate_area_code(
    area_code: str,
    api_key: str = Depends(verify_api_key)
) -> Dict[str, Any]:
    """
    Validate if an area code is supported
    
    Args:
        area_code: 3-digit area code to validate
        api_key: Valid API key (injected from middleware)
    
    Returns:
        Validation result with state information if available
    """
    try:
        compliance_service = get_compliance_service()
        is_valid = compliance_service.validate_area_code(area_code)
        
        result = {
            "area_code": area_code,
            "is_valid": is_valid,
            "timestamp": datetime.now().isoformat()
        }
        
        if is_valid:
            # Get state information
            quiet_hours_service = compliance_service.quiet_hours_service
            state = quiet_hours_service.get_state_by_area_code(area_code)
            if state:
                rule = quiet_hours_service.get_rule_by_state(state)
                if rule:
                    result.update({
                        "state": state,
                        "timezone": rule.timezone,
                        "mon_fri_window": f"{rule.mon_fri_window[0].strftime('%H:%M')}-{rule.mon_fri_window[1].strftime('%H:%M')}",
                        "sat_window": f"{rule.sat_window[0].strftime('%H:%M')}-{rule.sat_window[1].strftime('%H:%M')}",
                        "sun_window": f"{rule.sun_window[0].strftime('%H:%M')}-{rule.sun_window[1].strftime('%H:%M')}"
                    })
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "internal_error",
                "message": "Failed to validate area code",
                "timestamp": datetime.now().isoformat()
            }
        )


# Note: Exception handlers are defined in main.py for the FastAPI app
