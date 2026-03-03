import csv
import os
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import time


@dataclass
class QuietHoursRule:
    """Data class representing quiet hours rules for a state"""
    state: str
    area_codes: List[str]
    timezone: str
    mon_fri_window: Tuple[time, time]
    sat_window: Tuple[time, time]
    sun_window: Tuple[time, time]
    holidays_notes: str
    quiet_hours_federal_fallback: str


class QuietHoursService:
    """Service for loading and accessing quiet hours data with O(1) lookups"""
    
    def __init__(self, csv_path: str = None):
        self.quiet_hours_dict: Dict[str, QuietHoursRule] = {}
        self.area_code_to_state: Dict[str, str] = {}
        self._load_data(csv_path)
    
    def _load_data(self, csv_path: str = None):
        """Load quiet hours data from CSV into memory dictionaries"""
        if csv_path is None:
            # Default path relative to the backend directory
            csv_path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "quiet_hours.csv")
        
        try:
            with open(csv_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if not row['state'] or row['state'].strip() == '':
                        continue
                    
                    # Parse time windows
                    mon_fri_window = self._parse_time_window(row['mon_fri_window'])
                    sat_window = self._parse_time_window(row['sat_window'])
                    sun_window = self._parse_time_window(row['sun_window'])
                    
                    # Parse area codes
                    area_codes = [ac.strip() for ac in row['area_codes'].split('|') if ac.strip()]
                    
                    # Create rule
                    rule = QuietHoursRule(
                        state=row['state'].strip(),
                        area_codes=area_codes,
                        timezone=row['time_zone'].strip(),
                        mon_fri_window=mon_fri_window,
                        sat_window=sat_window,
                        sun_window=sun_window,
                        holidays_notes=row['holidays_notes'].strip(),
                        quiet_hours_federal_fallback=row['quiet_hours_federal_fallback'].strip()
                    )
                    
                    # Store in dictionary with state name as key
                    state_key = row['state'].strip().upper()
                    self.quiet_hours_dict[state_key] = rule
                    
                    # Create area code to state mapping for reverse lookup
                    for area_code in area_codes:
                        self.area_code_to_state[area_code] = state_key
                        
        except FileNotFoundError:
            raise FileNotFoundError(f"Quiet hours CSV file not found at: {csv_path}")
        except Exception as e:
            raise Exception(f"Error loading quiet hours data: {str(e)}")
    
    def _parse_time_window(self, time_window_str: str) -> Tuple[time, time]:
        """Parse time window string like '08:00-21:00' into tuple of time objects"""
        try:
            start_str, end_str = time_window_str.split('-')
            start_time = time.fromisoformat(start_str.strip())
            end_time = time.fromisoformat(end_str.strip())
            return (start_time, end_time)
        except Exception:
            # Default to 8:00-21:00 if parsing fails
            return (time(8, 0), time(21, 0))
    
    def get_rule_by_state(self, state: str) -> Optional[QuietHoursRule]:
        """Get quiet hours rule by state name (O(1) lookup)"""
        return self.quiet_hours_dict.get(state.upper())
    
    def get_state_by_area_code(self, area_code: str) -> Optional[str]:
        """Get state name by area code (O(1) lookup)"""
        return self.area_code_to_state.get(area_code)
    
    def get_rule_by_area_code(self, area_code: str) -> Optional[QuietHoursRule]:
        """Get quiet hours rule by area code"""
        state = self.get_state_by_area_code(area_code)
        if state:
            return self.get_rule_by_state(state)
        return None
    
    def get_all_states(self) -> List[str]:
        """Get list of all available states"""
        return list(self.quiet_hours_dict.keys())
    
    def is_area_code_valid(self, area_code: str) -> bool:
        """Check if area code exists in our data"""
        return area_code in self.area_code_to_state


# Global instance for singleton pattern
_quiet_hours_service = None


def get_quiet_hours_service() -> QuietHoursService:
    """Get singleton instance of QuietHoursService"""
    global _quiet_hours_service
    if _quiet_hours_service is None:
        _quiet_hours_service = QuietHoursService()
    return _quiet_hours_service
