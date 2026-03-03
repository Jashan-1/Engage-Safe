import time
import threading
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict, deque
from dataclasses import dataclass, field


@dataclass
class ApiKeyStats:
    """Statistics for an API key"""
    api_key: str
    total_requests: int = 0
    requests_today: int = 0
    requests_this_hour: int = 0
    last_request_time: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)
    status_counts: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    endpoint_counts: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    recent_requests: deque = field(default_factory=lambda: deque(maxlen=100))  # Last 100 requests
    hourly_buckets: Dict[int, int] = field(default_factory=lambda: defaultdict(int))  # Hour -> count
    
    def add_request(self, status: str = "success", endpoint: str = "unknown"):
        """Add a request to the statistics"""
        now = datetime.now()
        
        self.total_requests += 1
        self.last_request_time = now
        self.status_counts[status] += 1
        self.endpoint_counts[endpoint] += 1
        
        # Add to recent requests
        self.recent_requests.append((now, status, endpoint))
        
        # Update hourly buckets
        hour_key = now.hour
        self.hourly_buckets[hour_key] += 1
        
        # Reset daily counter if new day
        if self.requests_today == 0 or (now.date() != self.last_request_time.date() if self.last_request_time else True):
            self.requests_today = 1
        else:
            self.requests_today += 1
        
        # Reset hourly counter if new hour
        if self.requests_this_hour == 0 or (now.hour != self.last_request_time.hour if self.last_request_time else True):
            self.requests_this_hour = 1
        else:
            self.requests_this_hour += 1
    
    def get_average_requests_per_minute(self) -> float:
        """Calculate average requests per minute over the last hour"""
        now = datetime.now()
        one_hour_ago = now - timedelta(hours=1)
        
        # Count requests in the last hour
        recent_hour_requests = sum(1 for req_time, _, _ in self.recent_requests if req_time >= one_hour_ago)
        
        return recent_hour_requests / 60.0
    
    def get_requests_last_hour(self) -> int:
        """Get number of requests in the last hour"""
        now = datetime.now()
        one_hour_ago = now - timedelta(hours=1)
        
        return sum(1 for req_time, _, _ in self.recent_requests if req_time >= one_hour_ago)


class UsageTracker:
    """Thread-safe usage tracking for API keys"""
    
    def __init__(self):
        self._stats: Dict[str, ApiKeyStats] = {}
        self._lock = threading.Lock()
        self._rate_limits: Dict[str, int] = {}  # api_key -> requests_per_minute
        self._rate_limit_buckets: Dict[str, deque] = {}  # api_key -> timestamps of recent requests
    
    def register_api_key(self, api_key: str, rate_limit: int = 100):
        """Register an API key with rate limit"""
        with self._lock:
            if api_key not in self._stats:
                self._stats[api_key] = ApiKeyStats(api_key=api_key)
            self._rate_limits[api_key] = rate_limit
            self._rate_limit_buckets[api_key] = deque(maxlen=rate_limit * 2)  # Keep extra for cleanup
    
    def is_rate_limited(self, api_key: str) -> bool:
        """Check if API key is rate limited"""
        with self._lock:
            if api_key not in self._rate_limits:
                return True  # Unknown API key
            
            rate_limit = self._rate_limits[api_key]
            bucket = self._rate_limit_buckets.get(api_key, deque(maxlen=rate_limit * 2))
            
            now = time.time()
            one_minute_ago = now - 60
            
            # Remove old requests
            while bucket and bucket[0] < one_minute_ago:
                bucket.popleft()
            
            # Check if under rate limit
            return len(bucket) >= rate_limit
    
    def record_request(self, api_key: str, status: str = "success", endpoint: str = "unknown"):
        """Record a request for an API key"""
        with self._lock:
            if api_key not in self._stats:
                self.register_api_key(api_key)
            
            # Update statistics
            self._stats[api_key].add_request(status, endpoint)
            
            # Add to rate limit bucket
            if api_key in self._rate_limit_buckets:
                self._rate_limit_buckets[api_key].append(time.time())
    
    def get_stats(self, api_key: str) -> Optional[ApiKeyStats]:
        """Get statistics for an API key"""
        with self._lock:
            return self._stats.get(api_key)
    
    def get_all_stats(self) -> Dict[str, ApiKeyStats]:
        """Get statistics for all API keys"""
        with self._lock:
            return self._stats.copy()
    
    def get_top_api_keys(self, limit: int = 10) -> List[ApiKeyStats]:
        """Get top API keys by request count"""
        with self._lock:
            sorted_stats = sorted(self._stats.values(), key=lambda x: x.total_requests, reverse=True)
            return sorted_stats[:limit]
    
    def cleanup_old_data(self, max_age_days: int = 30):
        """Clean up old data to prevent memory leaks"""
        with self._lock:
            cutoff_time = datetime.now() - timedelta(days=max_age_days)
            
            # Clean up old stats
            keys_to_remove = []
            for api_key, stats in self._stats.items():
                if stats.last_request_time and stats.last_request_time < cutoff_time:
                    keys_to_remove.append(api_key)
            
            for api_key in keys_to_remove:
                del self._stats[api_key]
                if api_key in self._rate_limits:
                    del self._rate_limits[api_key]
                if api_key in self._rate_limit_buckets:
                    del self._rate_limit_buckets[api_key]
            
            # Clean up old requests in recent_requests
            for stats in self._stats.values():
                cutoff = datetime.now() - timedelta(days=1)
                # Keep only requests from last 24 hours
                filtered_requests = deque(
                    [(req_time, status, endpoint) for req_time, status, endpoint in stats.recent_requests if req_time >= cutoff],
                    maxlen=100
                )
                stats.recent_requests = filtered_requests
    
    def get_rate_limit_info(self, api_key: str) -> Dict[str, any]:
        """Get rate limit information for an API key"""
        with self._lock:
            if api_key not in self._rate_limits:
                return {"rate_limit": 0, "current_usage": 0, "remaining": 0}
            
            rate_limit = self._rate_limits[api_key]
            bucket = self._rate_limit_buckets.get(api_key, deque())
            
            now = time.time()
            one_minute_ago = now - 60
            
            # Count requests in last minute
            recent_requests = sum(1 for timestamp in bucket if timestamp >= one_minute_ago)
            
            return {
                "rate_limit": rate_limit,
                "current_usage": recent_requests,
                "remaining": max(0, rate_limit - recent_requests),
                "reset_time": datetime.fromtimestamp(one_minute_ago + 60).isoformat()
            }


# Global instance for singleton pattern
_usage_tracker = None


def get_usage_tracker() -> UsageTracker:
    """Get singleton instance of UsageTracker"""
    global _usage_tracker
    if _usage_tracker is None:
        _usage_tracker = UsageTracker()
        
        # Register some default API keys for testing
        _usage_tracker.register_api_key("demo_key_123", rate_limit=100)
        _usage_tracker.register_api_key("test_key_456", rate_limit=50)
        _usage_tracker.register_api_key("beta_key_789", rate_limit=200)
    
    return _usage_tracker
