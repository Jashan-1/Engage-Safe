from typing import Optional, Dict, Any, Tuple
from datetime import datetime, time, timedelta, timezone
from enum import Enum
from dataclasses import dataclass
from zoneinfo import ZoneInfo

from .quiet_hours import get_quiet_hours_service, QuietHoursRule
from .timezone import get_timezone_service


class ComplianceStatus(Enum):
    ALLOWED = "allowed"
    QUIET_HOURS = "quiet_hours"
    INVALID_DATA = "invalid_data"


class RecommendationType(Enum):
    CALL_TEXT_ALLOWED = "call_text_allowed"
    WAIT_UNTIL_ALLOWED = "wait_until_allowed"
    RESPECT_QUIET_HOURS = "respect_quiet_hours"
    CHECK_LATER = "check_later"


@dataclass
class ComplianceResult:
    """Result of compliance check"""
    status: ComplianceStatus
    recommendation: RecommendationType
    timezone: str
    quiet_hours: Dict[str, Any]
    current_local_time: datetime
    next_allowed_time: Optional[datetime]
    state: Optional[str]
    message: str
    details: Dict[str, Any]


class ComplianceService:
    """Main service for TCPA compliance checking"""
    
    def __init__(self):
        self.quiet_hours_service = get_quiet_hours_service()
        self.timezone_service = get_timezone_service()
    
    def check_compliance(
        self,
        phone_number: str,
        zip_code: str,
        area_code: str,
        check_time: Optional[datetime] = None
    ) -> ComplianceResult:
        """
        Main compliance check method using ZIP code as source of truth
        
        Args:
            phone_number: Phone number (for future DNC check)
            zip_code: ZIP code (primary for timezone)
            area_code: Area code (fallback for timezone and state)
            check_time: Time to check (defaults to current time)
        
        Returns:
            ComplianceResult with detailed information
        """
        
        # Validate input data
        validation_result = self._validate_input(phone_number, zip_code, area_code)
        if validation_result:
            return validation_result
        
        # Extract phone area code for comparison
        phone_area_code = phone_number[:3] if len(phone_number) >= 3 else ""
        
        # Get timezone information for all sources
        zip_timezone = self.timezone_service.get_timezone_by_zip(zip_code)
        explicit_area_timezone = self.timezone_service.get_timezone_by_area_code(area_code) if area_code else None
        phone_area_timezone = self.timezone_service.get_timezone_by_area_code(phone_area_code) if phone_area_code else None
        
        # Determine timezone strategy (ZIP code has priority)
        timezone_info = self._determine_timezone_strategy(
            zip_timezone, explicit_area_timezone, phone_area_timezone, 
            zip_code, area_code, phone_area_code
        )
        
        if not timezone_info["timezone"]:
            return ComplianceResult(
                status=ComplianceStatus.INVALID_DATA,
                recommendation=RecommendationType.CHECK_LATER,
                timezone="UTC",
                quiet_hours={
                    "timezone": "UTC",
                    "current_day": "Unknown",
                    "is_dst": False
                },
                current_local_time=datetime.utcnow(),
                next_allowed_time=None,
                state=None,
                message="Could not determine timezone for provided ZIP/area code",
                details={"error": "timezone_not_found", "zip_code": zip_code, "area_code": area_code}
            )
        
        # Get current time or use provided time
        if check_time is None:
            check_time = datetime.now(timezone.utc)
        
        # Check compliance using standard strategy
        return self._check_standard_compliance(
            timezone_info, check_time, phone_number, zip_code, area_code
        )
    
    def _validate_input(
        self, phone_number: str, zip_code: str, area_code: str
    ) -> Optional[ComplianceResult]:
        """Validate input data"""
        # Basic phone number validation (10 digits, optional country code)
        phone_clean = ''.join(filter(str.isdigit, phone_number))
        if len(phone_clean) not in [10, 11] or (len(phone_clean) == 11 and not phone_clean.startswith('1')):
            return ComplianceResult(
                status=ComplianceStatus.INVALID_DATA,
                recommendation=RecommendationType.CHECK_LATER,
                timezone="UTC",
                quiet_hours={
                    "timezone": "UTC",
                    "current_day": "Unknown",
                    "is_dst": False
                },
                current_local_time=datetime.utcnow(),
                next_allowed_time=None,
                state=None,
                message="Phone number must be 10 digits (US format)",
                details={"error": "invalid_phone_number", "phone_number": phone_number}
            )
        
        # ZIP code validation (5 digits)
        if not zip_code.isdigit() or len(zip_code) != 5:
            return ComplianceResult(
                status=ComplianceStatus.INVALID_DATA,
                recommendation=RecommendationType.CHECK_LATER,
                timezone="UTC",
                quiet_hours={
                    "timezone": "UTC",
                    "current_day": "Unknown",
                    "is_dst": False
                },
                current_local_time=datetime.utcnow(),
                next_allowed_time=None,
                state=None,
                message="ZIP code must be 5 digits",
                details={"error": "invalid_zip_code", "zip_code": zip_code}
            )
        
        # Area code validation (3 digits)
        if area_code and (not area_code.isdigit() or len(area_code) != 3):
            return ComplianceResult(
                status=ComplianceStatus.INVALID_DATA,
                recommendation=RecommendationType.CHECK_LATER,
                timezone="UTC",
                quiet_hours={
                    "timezone": "UTC",
                    "current_day": "Unknown",
                    "is_dst": False
                },
                current_local_time=datetime.utcnow(),
                next_allowed_time=None,
                state=None,
                message="Area code must be 3 digits",
                details={"error": "invalid_area_code", "area_code": area_code}
            )
        
        return None
    
    def _get_timezone(self, zip_code: str, area_code: str) -> Optional[str]:
        """Get timezone with ZIP code priority"""
        # Try ZIP code first (primary)
        timezone_str = self.timezone_service.get_timezone_by_zip(zip_code)
        if timezone_str:
            return timezone_str
        
        # Fallback to area code
        return self.timezone_service.get_timezone_by_area_code(area_code)
    
    def _determine_timezone_strategy(
        self, 
        zip_timezone: Optional[str], 
        explicit_area_timezone: Optional[str], 
        phone_area_timezone: Optional[str],
        zip_code: str, 
        area_code: str, 
        phone_area_code: str
    ) -> Dict[str, Any]:
        """
        Determine timezone using priority: ZIP code > area code > phone area code
        If there are conflicts, use ZIP code as source of truth
        """
        # Priority 1: ZIP code (source of truth)
        if zip_timezone:
            return {
                "strategy": "standard",
                "timezone": zip_timezone,
                "source": "zip_code",
                "conflicts": False,
                "all_timezones": [zip_timezone]
            }
        
        # Priority 2: Explicit area code
        elif explicit_area_timezone:
            return {
                "strategy": "standard",
                "timezone": explicit_area_timezone,
                "source": "explicit_area_code",
                "conflicts": False,
                "all_timezones": [explicit_area_timezone]
            }
        
        # Priority 3: Phone area code (least reliable)
        elif phone_area_timezone:
            return {
                "strategy": "standard", 
                "timezone": phone_area_timezone,
                "source": "phone_area_code",
                "conflicts": False,
                "all_timezones": [phone_area_timezone]
            }
        
        # No timezone found
        return {
            "strategy": "none",
            "timezone": None,
            "source": None,
            "conflicts": False,
            "all_timezones": []
        }
    
    def _get_state_and_rule(self, zip_code: str, area_code: str) -> Tuple[Optional[str], Optional[QuietHoursRule]]:
        """Get state and quiet hours rule"""
        # Try to get state from area code
        state = self.quiet_hours_service.get_state_by_area_code(area_code)
        if state:
            rule = self.quiet_hours_service.get_rule_by_state(state)
            return state, rule
        
        return None, None
    
    def _get_quiet_hours_rule(self, timezone_str: str, zip_code: str, area_code: str) -> Optional[QuietHoursRule]:
        """Get quiet hours rule for timezone"""
        # Try to get state from area code first
        state = self.quiet_hours_service.get_state_by_area_code(area_code)
        if state:
            return self.quiet_hours_service.get_rule_by_state(state)
        
        # Fallback: try to infer state from timezone
        timezone_to_state_map = {
            "America/New_York": ["New York", "New Jersey", "Connecticut", "Pennsylvania", "Massachusetts"],
            "America/Chicago": ["Illinois", "Wisconsin", "Minnesota", "Missouri", "Texas"],
            "America/Denver": ["Colorado", "Utah", "Wyoming", "Montana", "New Mexico"],
            "America/Los_Angeles": ["California", "Washington", "Oregon", "Nevada"],
            "America/Phoenix": ["Arizona"],
            "America/Anchorage": ["Alaska"],
            "Pacific/Honolulu": ["Hawaii"]
        }
        
        possible_states = timezone_to_state_map.get(timezone_str, [])
        for state in possible_states:
            rule = self.quiet_hours_service.get_rule_by_state(state)
            if rule:
                return rule
        
        return None
    
    def _calculate_intersection_window(
        self, 
        primary_rule: QuietHoursRule, 
        secondary_rule: QuietHoursRule, 
        check_time: datetime
    ) -> Dict[str, Any]:
        """
        Calculate the intersection of two quiet hours windows
        """
        # Get current day of week
        weekday = check_time.weekday()  # 0=Monday, 6=Sunday
        
        # Get time windows for both rules based on day
        if weekday <= 4:  # Monday-Friday
            primary_start, primary_end = primary_rule.mon_fri_window
            secondary_start, secondary_end = secondary_rule.mon_fri_window
        elif weekday == 5:  # Saturday
            primary_start, primary_end = primary_rule.sat_window
            secondary_start, secondary_end = secondary_rule.sat_window
        else:  # Sunday
            primary_start, primary_end = primary_rule.sun_window
            secondary_start, secondary_end = secondary_rule.sun_window
        
        # Calculate intersection window
        # The intersection is the LATER start time and EARLIER end time
        intersection_start = max(primary_start, secondary_start)
        intersection_end = min(primary_end, secondary_end)
        
        # Check if intersection exists
        if intersection_start >= intersection_end:
            # No intersection - no safe calling time
            return {
                "is_allowed": False,
                "window_start": None,
                "window_end": None,
                "next_allowed_time": None,
                "message": "No safe calling window - time zones have conflicting quiet hours"
            }
        
        # Check if current time falls within intersection
        current_time_primary = check_time.astimezone(ZoneInfo(primary_rule.timezone.split('/')[-1]))
        current_time_only = current_time_primary.time()
        
        is_allowed = intersection_start <= current_time_only < intersection_end
        
        # Calculate next allowed time if not currently allowed
        next_allowed = None
        if not is_allowed:
            # Find next time when intersection window is active
            if current_time_only < intersection_start:
                # Today's intersection window hasn't started yet
                next_allowed = check_time.replace(
                    hour=intersection_start.hour,
                    minute=intersection_start.minute,
                    second=0,
                    microsecond=0
                )
            else:
                # Today's window is over, check tomorrow
                tomorrow = check_time + timedelta(days=1)
                next_allowed = tomorrow.replace(
                    hour=intersection_start.hour,
                    minute=intersection_start.minute,
                    second=0,
                    microsecond=0
                )
        
        return {
            "is_allowed": is_allowed,
            "window_start": intersection_start.strftime("%H:%M"),
            "window_end": intersection_end.strftime("%H:%M"),
            "next_allowed_time": next_allowed,
            "message": f"Safe calling window: {intersection_start.strftime('%H:%M')}-{intersection_end.strftime('%H:%M')} ({primary_rule.timezone})"
        }
    
    def _check_quiet_hours(self, rule: QuietHoursRule, current_time: datetime) -> Tuple[bool, Optional[datetime]]:
        """Check if current time is within quiet hours"""
        weekday = current_time.weekday()  # 0=Monday, 6=Sunday
        
        # Get appropriate time window based on day of week
        if weekday <= 4:  # Monday-Friday
            start_time, end_time = rule.mon_fri_window
        elif weekday == 5:  # Saturday
            start_time, end_time = rule.sat_window
        else:  # Sunday
            start_time, end_time = rule.sun_window
        
        current_time_only = current_time.time()
        
        # Check if current time is outside allowed window (i.e., in quiet hours)
        if current_time_only < start_time or current_time_only >= end_time:
            # Calculate next allowed time
            next_allowed = self._calculate_next_allowed_time(current_time, start_time, end_time)
            return False, next_allowed
        
        return True, None
    
    def _get_quiet_hours_description(self, rule: QuietHoursRule, current_time: datetime) -> str:
        """Get quiet hours description for current day"""
        weekday = current_time.weekday()
        
        if weekday <= 4:  # Monday-Friday
            start_time, end_time = rule.mon_fri_window
        elif weekday == 5:  # Saturday
            start_time, end_time = rule.sat_window
        else:  # Sunday
            start_time, end_time = rule.sun_window
        
        return f"{end_time.strftime('%H:%M')}-{start_time.strftime('%H:%M')} daily"
    
    def _is_quiet_hours(self, current_time: datetime, rule: QuietHoursRule) -> Tuple[bool, Optional[datetime]]:
        """Check if current time is within quiet hours"""
        weekday = current_time.weekday()  # 0=Monday, 6=Sunday
        
        # Get appropriate time window based on day of week
        if weekday <= 4:  # Monday-Friday
            start_time, end_time = rule.mon_fri_window
        elif weekday == 5:  # Saturday
            start_time, end_time = rule.sat_window
        else:  # Sunday
            start_time, end_time = rule.sun_window
        
        current_time_only = current_time.time()
        
        # Check if current time is outside allowed window (i.e., in quiet hours)
        if current_time_only < start_time or current_time_only >= end_time:
            # Calculate next allowed time
            next_allowed = self._calculate_next_allowed_time(current_time, start_time, end_time)
            return True, next_allowed
        
        return False, None
    
    def _calculate_next_allowed_time(
        self, current_time: datetime, start_time: time, end_time: time
    ) -> datetime:
        """Calculate next allowed calling time"""
        current_date = current_time.date()
        current_time_only = current_time.time()
        
        # If before start time, next allowed is today at start_time
        if current_time_only < start_time:
            next_allowed = current_time.replace(
                hour=start_time.hour,
                minute=start_time.minute,
                second=start_time.second,
                microsecond=0
            )
        # If after end_time, next allowed is tomorrow at start_time
        else:
            from datetime import timedelta
            next_allowed = (current_time + timedelta(days=1)).replace(
                hour=start_time.hour,
                minute=start_time.minute,
                second=start_time.second,
                microsecond=0
            )
        
        return next_allowed
    
    def _check_intersection_compliance(
        self, 
        timezone_info: Dict[str, Any], 
        check_time: datetime,
        phone_number: str, 
        zip_code: str, 
        area_code: str, 
        phone_area_code: str
    ) -> ComplianceResult:
        """
        Check compliance using intersection strategy for conflicting timezones
        """
        primary_timezone = timezone_info["primary_timezone"]
        secondary_timezone = timezone_info["secondary_timezone"]
        
        # Get quiet hours rules for both timezones
        primary_rule = self._get_quiet_hours_rule(primary_timezone, zip_code, area_code)
        secondary_rule = self._get_quiet_hours_rule(secondary_timezone, zip_code, phone_area_code)
        
        print(f"DEBUG: primary_rule={primary_rule}, secondary_rule={secondary_rule}")
        
        if not primary_rule or not secondary_rule:
            raise Exception(f"Could not determine quiet hours for conflicting timezones: {primary_timezone}, {secondary_timezone}")
        
        # Calculate intersection window
        intersection_window = self._calculate_intersection_window(primary_rule, secondary_rule, check_time)
        
        # Check if current time falls within intersection
        current_time_primary = check_time.astimezone(ZoneInfo(primary_timezone))
        
        is_allowed = intersection_window["is_allowed"]
        next_allowed = intersection_window["next_allowed_time"]
        
        # Determine status and recommendation
        if is_allowed:
            status = ComplianceStatus.ALLOWED
            recommendation = RecommendationType.CALL_TEXT_ALLOWED
            message = f"Allowed calling/texting hours (intersection of {primary_timezone} and {secondary_timezone})"
        else:
            status = ComplianceStatus.QUIET_HOURS
            recommendation = RecommendationType.WAIT_UNTIL_ALLOWED
            message = f"Quiet hours in effect (intersection of {primary_timezone} and {secondary_timezone})"
        
        return ComplianceResult(
            status=status,
            recommendation=recommendation,
            timezone=f"{primary_timezone} (intersection)",
            quiet_hours={
                "strategy": "intersection",
                "primary_timezone": primary_timezone,
                "secondary_timezone": secondary_timezone,
                "primary_window": f"{primary_rule.mon_fri_window[0].strftime('%H:%M')}-{primary_rule.mon_fri_window[1].strftime('%H:%M')} (Mon-Fri)",
                "secondary_window": f"{secondary_rule.mon_fri_window[0].strftime('%H:%M')}-{secondary_rule.mon_fri_window[1].strftime('%H:%M')} (Mon-Fri)",
                "intersection_window": f"{intersection_window['window_start']}-{intersection_window['window_end']}",
                "current_day": current_time_primary.strftime("%A"),
                "is_dst": current_time_primary.dst() is not None and current_time_primary.dst().total_seconds() > 0
            },
            current_local_time=current_time_primary,
            next_allowed_time=next_allowed,
            state=primary_rule.state if primary_rule else None,
            message=message,
            details={
                "phone_number": phone_number,
                "zip_code": zip_code,
                "area_code": area_code,
                "phone_area_code": phone_area_code,
                "strategy": "intersection",
                "primary_timezone": primary_timezone,
                "secondary_timezone": secondary_timezone,
                "conflict_resolution": "intersection_window"
            }
        )
    
    def _check_standard_compliance(
        self, 
        timezone_info: Dict[str, Any], 
        check_time: datetime,
        phone_number: str, 
        zip_code: str, 
        area_code: str
    ) -> ComplianceResult:
        """
        Check compliance using standard strategy (no timezone conflicts)
        """
        timezone_str = timezone_info["timezone"]
        source = timezone_info["source"]
        
        # Get quiet hours rule
        rule = self._get_quiet_hours_rule(timezone_str, zip_code, area_code)
        
        if not rule:
            return ComplianceResult(
                status=ComplianceStatus.INVALID_DATA,
                recommendation=RecommendationType.CHECK_LATER,
                timezone=timezone_str,
                quiet_hours={
                    "timezone": timezone_str,
                    "current_day": "Unknown",
                    "is_dst": False
                },
                current_local_time=datetime.utcnow(),
                next_allowed_time=None,
                state=None,
                message="Could not determine quiet hours for timezone",
                details={"error": "quiet_hours_not_found", "timezone": timezone_str}
            )
        
        # Convert to local time
        try:
            tz = ZoneInfo(timezone_str)
            current_local_time = check_time.astimezone(tz)
        except Exception as e:
            return ComplianceResult(
                status=ComplianceStatus.INVALID_DATA,
                recommendation=RecommendationType.CHECK_LATER,
                timezone=timezone_str,
                quiet_hours={
                    "timezone": timezone_str,
                    "current_day": "Unknown",
                    "is_dst": False
                },
                current_local_time=datetime.utcnow(),
                next_allowed_time=None,
                state=None,
                message=f"Invalid timezone: {timezone_str}",
                details={"error": "invalid_timezone", "timezone": timezone_str}
            )
        
        # Check quiet hours
        is_allowed, next_allowed = self._check_quiet_hours(rule, current_local_time)
        
        # Determine status and recommendation
        if is_allowed:
            status = ComplianceStatus.ALLOWED
            recommendation = RecommendationType.CALL_TEXT_ALLOWED
            message = "Allowed calling/texting hours"
        else:
            status = ComplianceStatus.QUIET_HOURS
            recommendation = RecommendationType.WAIT_UNTIL_ALLOWED
            message = "Quiet hours in effect"
        
        # Add fallback note if applicable
        if source == "zip_code_fallback":
            message += " (Timezone determined by ZIP code due to conflicting area codes)"
        
        return ComplianceResult(
            status=status,
            recommendation=recommendation,
            timezone=timezone_str,
            quiet_hours={
                "state": rule.state,
                "timezone": rule.timezone,
                "mon_fri_allowed": f"{rule.mon_fri_window[0].strftime('%H:%M')}-{rule.mon_fri_window[1].strftime('%H:%M')}",
                "sat_allowed": f"{rule.sat_window[0].strftime('%H:%M')}-{rule.sat_window[1].strftime('%H:%M')}",
                "sun_allowed": f"{rule.sun_window[0].strftime('%H:%M')}-{rule.sun_window[1].strftime('%H:%M')}",
                "quiet_hours": rule.quiet_hours_federal_fallback,
                "holidays_notes": rule.holidays_notes,
                "current_day": current_local_time.strftime("%A"),
                "is_dst": current_local_time.dst() is not None and current_local_time.dst().total_seconds() > 0
            },
            current_local_time=current_local_time,
            next_allowed_time=next_allowed,
            state=rule.state,
            message=message,
            details={
                "phone_number": phone_number,
                "zip_code": zip_code,
                "area_code": area_code,
                "rule_timezone": rule.timezone,
                "holidays_notes": rule.holidays_notes,
                "is_dst": current_local_time.dst() is not None and current_local_time.dst().total_seconds() > 0,
                "strategy": "standard",
                "timezone_source": source,
                "fallback_used": source == "zip_code_fallback"
            }
        )
    
    def _build_quiet_hours_info(self, rule: QuietHoursRule, current_time: datetime) -> Dict[str, Any]:
        """Build quiet hours information dictionary"""
        return {
            "state": rule.state,
            "timezone": rule.timezone,
            "mon_fri_allowed": f"{rule.mon_fri_window[0].strftime('%H:%M')}-{rule.mon_fri_window[1].strftime('%H:%M')}",
            "sat_allowed": f"{rule.sat_window[0].strftime('%H:%M')}-{rule.sat_window[1].strftime('%H:%M')}",
            "sun_allowed": f"{rule.sun_window[0].strftime('%H:%M')}-{rule.sun_window[1].strftime('%H:%M')}",
            "quiet_hours": rule.quiet_hours_federal_fallback,
            "holidays_notes": rule.holidays_notes,
            "current_day": current_time.strftime("%A"),
            "is_dst": current_time.dst() is not None and current_time.dst().total_seconds() > 0
        }
    
    def get_supported_states(self) -> list:
        """Get list of all supported states"""
        return self.quiet_hours_service.get_all_states()
    
    def validate_area_code(self, area_code: str) -> bool:
        """Check if area code is supported"""
        return self.quiet_hours_service.is_area_code_valid(area_code)


# Global instance for singleton pattern
_compliance_service = None


def get_compliance_service() -> ComplianceService:
    """Get singleton instance of ComplianceService"""
    global _compliance_service
    if _compliance_service is None:
        _compliance_service = ComplianceService()
    return _compliance_service
