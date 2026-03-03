import json
import os
from typing import Optional, Dict
from zoneinfo import ZoneInfo
from datetime import datetime, timezone


class TimezoneService:
    """Service for ZIP code to timezone mapping with DST handling"""
    
    def __init__(self, json_path: str = None):
        self.zip_to_timezone: Dict[str, str] = {}
        self._load_zip_timezone_data(json_path)
    
    def _load_zip_timezone_data(self, json_path: str = None):
        """Load ZIP code to timezone mapping data"""
        if json_path is None:
            # Create a basic mapping file if it doesn't exist
            json_path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "zip_timezone.json")
        
        if not os.path.exists(json_path):
            # Create a comprehensive ZIP to timezone mapping
            self._create_zip_timezone_mapping(json_path)
        
        try:
            with open(json_path, 'r', encoding='utf-8') as file:
                self.zip_to_timezone = json.load(file)
        except Exception as e:
            print(f"Warning: Could not load ZIP timezone data: {e}")
            # Fallback to basic mapping
            self.zip_to_timezone = self._get_basic_mapping()
    
    def _create_zip_timezone_mapping(self, json_path: str):
        """Create a comprehensive ZIP to timezone mapping file"""
        # This is a simplified version - in production you'd want a complete dataset
        zip_mapping = {
            # Eastern Time Zone (EST/EDT)
            **{f"{i:05d}": "America/New_York" for i in range(10001, 15000)},  # NY, NJ, CT, PA, etc.
            **{f"{i:05d}": "America/New_York" for i in range(20001, 25000)},  # DC, MD, DE, VA, WV
            **{f"{i:05d}": "America/New_York" for i in range(30001, 35000)},  # GA, SC, NC, TN
            **{f"{i:05d}": "America/New_York" for i in range(39001, 40000)},  # OH, KY, IN
            **{f"{i:05d}": "America/New_York" for i in range(44001, 48000)},  # MA, RI, VT, NH, ME
            **{f"{i:05d}": "America/New_York" for i in range(50001, 53000)},  # IA, WI, IL, MN
            **{f"{i:05d}": "America/New_York" for i in range(60001, 63000)},  # MI
            **{f"{i:05d}": "America/New_York" for i in range(70001, 74000)},  # CT (overlap)
            
            # Central Time Zone (CST/CDT)
            **{f"{i:05d}": "America/Chicago" for i in range(55001, 58000)},  # WI, MN, IA, IL
            **{f"{i:05d}": "America/Chicago" for i in range(63001, 68000)},  # MO, AR, LA, MS, AL, TN, KY
            **{f"{i:05d}": "America/Chicago" for i in range(70001, 73000)},  # TX, OK, KS, NE, SD, ND
            **{f"{i:05d}": "America/Chicago" for i in range(75001, 80000)},  # TX
            
            # Mountain Time Zone (MST/MDT)
            **{f"{i:05d}": "America/Denver" for i in range(80001, 82000)},  # CO, WY, MT, ID, UT
            **{f"{i:05d}": "America/Denver" for i in range(83001, 85000)},  # WY, NE, SD, UT (including 84001)
            **{f"{i:05d}": "America/Denver" for i in range(87001, 89000)},  # NM, AZ (most)
            
            # Pacific Time Zone (PST/PDT)
            **{f"{i:05d}": "America/Los_Angeles" for i in range(90001, 97000)},  # CA, WA, OR, NV
            **{f"{i:05d}": "America/Los_Angeles" for i in range(97001, 98000)},  # OR, WA
            
            # Alaska Time Zone (AKST/AKDT)
            **{f"{i:05d}": "America/Anchorage" for i in range(99501, 99950)},  # AK
            
            # Hawaii Time Zone (HST)
            **{f"{i:05d}": "Pacific/Honolulu" for i in range(96701, 96998)},  # HI
            
            # Arizona (most of AZ doesn't observe DST)
            **{f"{i:05d}": "America/Phoenix" for i in range(85001, 87000)},  # AZ (Phoenix area)
        }
        
        try:
            with open(json_path, 'w', encoding='utf-8') as file:
                json.dump(zip_mapping, file, indent=2)
        except Exception as e:
            print(f"Warning: Could not create ZIP timezone mapping: {e}")
    
    def _get_basic_mapping(self) -> Dict[str, str]:
        """Fallback basic mapping for common ZIP codes"""
        return {
            "10001": "America/New_York",  # New York, NY
            "90210": "America/Los_Angeles",  # Beverly Hills, CA
            "60601": "America/Chicago",  # Chicago, IL
            "80201": "America/Denver",  # Denver, CO
            "33101": "America/New_York",  # Miami, FL
            "98101": "America/Los_Angeles",  # Seattle, WA
            "02101": "America/New_York",  # Boston, MA
            "77001": "America/Chicago",  # Houston, TX
            "85001": "America/Phoenix",  # Phoenix, AZ
            "99501": "America/Anchorage",  # Anchorage, AK
            "96801": "Pacific/Honolulu",  # Honolulu, HI
        }
    
    def get_timezone_by_zip(self, zip_code: str) -> Optional[str]:
        """Get timezone string by ZIP code"""
        # Clean ZIP code input
        zip_clean = zip_code.strip().zfill(5)
        
        # Direct lookup
        if zip_clean in self.zip_to_timezone:
            return self.zip_to_timezone[zip_clean]
        
        # Try to find by ZIP code prefix (first 3 digits)
        zip_prefix = zip_clean[:3]
        for zip_key, tz in self.zip_to_timezone.items():
            if zip_key.startswith(zip_prefix):
                return tz
        
        return None
    
    def get_timezone_by_area_code(self, area_code: str) -> Optional[str]:
        """Get timezone by area code (fallback method)"""
        # Area code to timezone mapping (less accurate than ZIP)
        area_code_timezone_map = {
            # Eastern Time
            "202": "America/New_York", "203": "America/New_York", "205": "America/New_York",
            "212": "America/New_York", "213": "America/Los_Angeles", "215": "America/New_York",
            "216": "America/New_York", "224": "America/New_York", "225": "America/Chicago",
            "228": "America/Chicago", "229": "America/New_York", "231": "America/New_York",
            "234": "America/New_York", "239": "America/New_York", "240": "America/New_York",
            "251": "America/Chicago", "252": "America/New_York", "253": "America/Los_Angeles",
            "254": "America/Chicago", "256": "America/Chicago", "262": "America/Chicago",
            "267": "America/New_York", "269": "America/New_York", "270": "America/Chicago",
            "272": "America/New_York", "276": "America/New_York", "279": "America/Los_Angeles",
            "281": "America/Chicago", "283": "America/New_York", "301": "America/New_York",
            "302": "America/New_York", "303": "America/Denver", "304": "America/New_York",
            "305": "America/New_York", "307": "America/Denver", "308": "America/Chicago",
            "309": "America/Chicago", "310": "America/Los_Angeles", "312": "America/Chicago",
            "313": "America/New_York", "314": "America/Chicago", "315": "America/New_York",
            "316": "America/Chicago", "317": "America/New_York", "318": "America/Chicago",
            "319": "America/Chicago", "320": "America/Chicago", "321": "America/New_York",
            "323": "America/Los_Angeles", "325": "America/Chicago", "330": "America/New_York",
            "331": "America/New_York", "334": "America/Chicago", "336": "America/New_York",
            "337": "America/Chicago", "339": "America/New_York", "341": "America/New_York",
            "347": "America/New_York", "351": "America/New_York", "352": "America/New_York",
            "360": "America/Los_Angeles", "361": "America/Chicago", "364": "America/Chicago",
            "369": "America/Los_Angeles", "380": "America/New_York", "385": "America/Denver",
            "386": "America/New_York", "401": "America/New_York", "402": "America/Chicago",
            "404": "America/New_York", "405": "America/Chicago", "406": "America/Denver",
            "407": "America/New_York", "408": "America/Los_Angeles", "409": "America/Chicago",
            "410": "America/New_York", "412": "America/New_York", "413": "America/New_York",
            "414": "America/Chicago", "415": "America/Los_Angeles", "417": "America/Chicago",
            "419": "America/New_York", "423": "America/New_York", "424": "America/Los_Angeles",
            "425": "America/Los_Angeles", "430": "America/Chicago", "432": "America/Chicago",
            "434": "America/New_York", "435": "America/Denver", "440": "America/New_York",
            "442": "America/Los_Angeles", "443": "America/New_York", "445": "America/New_York",
            "447": "America/New_York", "448": "America/New_York", "458": "America/Los_Angeles",
            "463": "America/New_York", "464": "America/Chicago", "469": "America/Chicago",
            "470": "America/New_York", "475": "America/New_York", "478": "America/New_York",
            "479": "America/Chicago", "480": "America/Phoenix", "484": "America/New_York",
            "501": "America/Chicago", "502": "America/New_York", "503": "America/Los_Angeles",
            "504": "America/Chicago", "505": "America/Denver", "507": "America/Chicago",
            "508": "America/New_York", "509": "America/Los_Angeles", "510": "America/Los_Angeles",
            "512": "America/Chicago", "513": "America/New_York", "515": "America/Chicago",
            "516": "America/New_York", "517": "America/New_York", "518": "America/New_York",
            "520": "America/Phoenix", "530": "America/Los_Angeles", "531": "America/Chicago",
            "539": "America/Chicago", "540": "America/New_York", "541": "America/Los_Angeles",
            "551": "America/New_York", "557": "America/Chicago", "559": "America/Los_Angeles",
            "561": "America/New_York", "562": "America/Los_Angeles", "563": "America/Chicago",
            "567": "America/New_York", "570": "America/New_York", "571": "America/New_York",
            "573": "America/Chicago", "574": "America/New_York", "575": "America/Denver",
            "580": "America/Chicago", "585": "America/New_York", "586": "America/New_York",
            "601": "America/Chicago", "602": "America/Phoenix", "603": "America/New_York",
            "605": "America/Chicago", "606": "America/Chicago", "607": "America/New_York",
            "608": "America/Chicago", "609": "America/New_York", "610": "America/New_York",
            "612": "America/Chicago", "614": "America/New_York", "615": "America/New_York",
            "616": "America/New_York", "617": "America/New_York", "618": "America/Chicago",
            "619": "America/Los_Angeles", "620": "America/Chicago", "623": "America/Phoenix",
            "626": "America/Los_Angeles", "628": "America/Chicago", "630": "America/Chicago",
            "631": "America/New_York", "636": "America/Chicago", "641": "America/Chicago",
            "646": "America/New_York", "650": "America/Los_Angeles", "651": "America/Chicago",
            "657": "America/Los_Angeles", "660": "America/Chicago", "661": "America/Los_Angeles",
            "662": "America/Chicago", "667": "America/New_York", "669": "America/Los_Angeles",
            "678": "America/New_York", "679": "America/Chicago", "681": "America/New_York",
            "682": "America/Chicago", "689": "America/New_York", "701": "America/Chicago",
            "702": "America/Los_Angeles", "703": "America/New_York", "704": "America/New_York",
            "706": "America/New_York", "707": "America/Los_Angeles", "708": "America/Chicago",
            "712": "America/Chicago", "713": "America/Chicago", "714": "America/Los_Angeles",
            "715": "America/Chicago", "716": "America/New_York", "717": "America/New_York",
            "718": "America/New_York", "719": "America/Denver", "720": "America/Chicago",
            "724": "America/New_York", "725": "America/Los_Angeles", "727": "America/New_York",
            "730": "America/Chicago", "731": "America/New_York", "732": "America/New_York",
            "734": "America/New_York", "737": "America/Chicago", "740": "America/New_York",
            "747": "America/Chicago", "754": "America/New_York", "757": "America/New_York",
            "760": "America/Los_Angeles", "762": "America/New_York", "763": "America/Chicago",
            "764": "America/Chicago", "769": "America/Chicago", "770": "America/Chicago",
            "772": "America/New_York", "773": "America/Chicago", "774": "America/New_York",
            "775": "America/Los_Angeles", "779": "America/Chicago", "781": "America/New_York",
            "785": "America/Chicago", "786": "America/New_York", "801": "America/Denver",
            "802": "America/New_York", "803": "America/New_York", "804": "America/New_York",
            "805": "America/Los_Angeles", "808": "Pacific/Honolulu", "810": "America/New_York",
            "812": "America/New_York", "813": "America/New_York", "814": "America/New_York",
            "815": "America/Chicago", "816": "America/Chicago", "817": "America/Chicago",
            "818": "America/Los_Angeles", "828": "America/New_York", "830": "America/Chicago",
            "831": "America/Los_Angeles", "832": "America/Chicago", "835": "America/Chicago",
            "843": "America/New_York", "845": "America/New_York", "847": "America/Chicago",
            "848": "America/New_York", "850": "America/New_York", "856": "America/New_York",
            "857": "America/New_York", "858": "America/Los_Angeles", "859": "America/New_York",
            "860": "America/New_York", "862": "America/New_York", "863": "America/New_York",
            "864": "America/New_York", "865": "America/New_York", "870": "America/Chicago",
            "872": "America/Chicago", "878": "America/New_York", "903": "America/Chicago",
            "904": "America/New_York", "906": "America/New_York", "907": "America/Anchorage",
            "908": "America/New_York", "909": "America/Los_Angeles", "910": "America/New_York",
            "912": "America/New_York", "913": "America/Chicago", "914": "America/New_York",
            "915": "America/Chicago", "916": "America/Los_Angeles", "917": "America/New_York",
            "918": "America/Chicago", "919": "America/New_York", "920": "America/Chicago",
            "925": "America/Los_Angeles", "927": "America/Los_Angeles", "928": "America/Phoenix",
            "929": "America/New_York", "931": "America/New_York", "934": "America/New_York",
            "935": "America/Los_Angeles", "936": "America/Chicago", "937": "America/New_York",
            "938": "America/New_York", "940": "America/Chicago", "941": "America/Los_Angeles",
            "947": "America/New_York", "949": "America/Los_Angeles", "951": "America/Los_Angeles",
            "952": "America/Chicago", "954": "America/New_York", "956": "America/Chicago",
            "959": "America/New_York", "970": "America/Denver", "971": "America/Los_Angeles",
            "972": "America/Chicago", "973": "America/New_York", "975": "America/New_York",
            "978": "America/New_York", "979": "America/Chicago", "980": "America/New_York",
            "984": "America/New_York", "985": "America/Chicago", "986": "America/Denver",
            "989": "America/New_York",
        }
        
        return area_code_timezone_map.get(area_code)
    
    def get_current_time_in_timezone(self, timezone_str: str) -> datetime:
        """Get current time in specified timezone with DST handling"""
        try:
            tz = ZoneInfo(timezone_str)
            return datetime.now(tz)
        except Exception:
            # Fallback to UTC if timezone is invalid
            return datetime.now(timezone.utc)
    
    def is_valid_timezone(self, timezone_str: str) -> bool:
        """Check if timezone string is valid"""
        try:
            ZoneInfo(timezone_str)
            return True
        except Exception:
            return False


# Global instance for singleton pattern
_timezone_service = None


def get_timezone_service() -> TimezoneService:
    """Get singleton instance of TimezoneService"""
    global _timezone_service
    if _timezone_service is None:
        _timezone_service = TimezoneService()
    return _timezone_service
