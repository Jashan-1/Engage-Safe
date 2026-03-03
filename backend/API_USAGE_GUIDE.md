# TCPA Compliance API - Usage Guide

## 🚀 Quick Start

### 1. Start the API Server

```bash
# Navigate to backend directory
cd backend

# Use the quick start script
./quick_start.sh

# Or start manually
source venv/bin/activate
python run.py
```

### 2. Access the Services

- **API Documentation**: http://localhost:8000/docs
- **Streamlit Dashboard**: http://localhost:8501
- **Health Check**: http://localhost:8000/api/v1/health

## 🔑 API Keys

Use these demo keys for testing:

| API Key | Rate Limit | Description |
|---------|------------|-------------|
| `demo_key_123` | 100/min | General demo key |
| `test_key_456` | 50/min | Testing with lower limit |
| `beta_key_789` | 200/min | Beta testing |
| `prod_key_abc` | 1000/min | Production usage |

## 📡 API Endpoints

### Main Compliance Check

**Endpoint**: `POST /api/v1/check-compliance`

**Headers**: `X-API-Key: your_api_key`

**Request Body**:
```json
{
  "phone_number": "2125551234",
  "zip_code": "10001", 
  "area_code": "212"
}
```

**Response**:
```json
{
  "status": "allowed",
  "recommendation": "call_text_allowed",
  "timezone": "America/New_York",
  "quiet_hours": {
    "state": "NEW YORK",
    "timezone": "EST/EDT",
    "mon_fri_allowed": "08:00-21:00",
    "sat_allowed": "08:00-21:00", 
    "sun_allowed": "08:00-21:00",
    "quiet_hours": "21:00-08:00 daily",
    "holidays_notes": "None specified",
    "current_day": "Monday",
    "is_dst": false
  },
  "current_local_time": "2024-01-15T14:30:00-05:00",
  "next_allowed_time": null,
  "state": "NEW YORK",
  "message": "Allowed calling/texting hours",
  "details": {
    "phone_number": "2125551234",
    "zip_code": "10001",
    "area_code": "212",
    "rule_timezone": "EST/EDT",
    "holidays_notes": "None specified",
    "is_dst": false
  }
}
```

### Usage Statistics

**Endpoint**: `GET /api/v1/usage-stats`

Get usage statistics for your API key.

### Health Check

**Endpoint**: `GET /api/v1/health`

Check API service status.

### Supported States

**Endpoint**: `GET /api/v1/supported-states`

List all supported states.

### Area Code Validation

**Endpoint**: `POST /api/v1/validate-area-code`

Validate if an area code is supported.

## 🧪 Example API Calls

### Using curl

```bash
# Check compliance
curl -X POST "http://localhost:8000/api/v1/check-compliance" \
  -H "X-API-Key: demo_key_123" \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "2125551234",
    "zip_code": "10001",
    "area_code": "212"
  }'

# Get usage stats
curl -X GET "http://localhost:8000/api/v1/usage-stats" \
  -H "X-API-Key: demo_key_123"

# Health check
curl -X GET "http://localhost:8000/api/v1/health"

# Validate area code
curl -X POST "http://localhost:8000/api/v1/validate-area-code?area_code=212" \
  -H "X-API-Key: demo_key_123"
```

### Using Python

```python
import requests

# Configuration
BASE_URL = "http://localhost:8000"
API_KEY = "demo_key_123"
HEADERS = {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json"
}

# Check compliance
response = requests.post(
    f"{BASE_URL}/api/v1/check-compliance",
    headers=HEADERS,
    json={
        "phone_number": "2125551234",
        "zip_code": "10001",
        "area_code": "212"
    }
)

if response.status_code == 200:
    result = response.json()
    print(f"Status: {result['status']}")
    print(f"Message: {result['message']}")
    print(f"Timezone: {result['timezone']}")
else:
    print(f"Error: {response.status_code} - {response.text}")
```

## 📊 Streamlit Dashboard

Start the dashboard to test the API visually:

```bash
# Start dashboard only
python run.py --dashboard

# Or start both API and dashboard
python run.py --both
```

Dashboard features:
- 📊 Real-time usage statistics
- 🧪 Interactive API testing
- 📈 Request history and analytics
- 🔍 Area code validation tool
- 📋 API key information

## 🔍 Testing Examples

### Test Different Locations

```bash
# New York, NY (should be allowed during business hours)
curl -X POST "http://localhost:8000/api/v1/check-compliance" \
  -H "X-API-Key: demo_key_123" \
  -H "Content-Type: application/json" \
  -d '{"phone_number": "2125551234", "zip_code": "10001", "area_code": "212"}'

# Los Angeles, CA (different timezone)
curl -X POST "http://localhost:8000/api/v1/check-compliance" \
  -H "X-API-Key: demo_key_123" \
  -H "Content-Type: application/json" \
  -d '{"phone_number": "3105555678", "zip_code": "90210", "area_code": "310"}'

# Chicago, IL (Central time)
curl -X POST "http://localhost:8000/api/v1/check-compliance" \
  -H "X-API-Key: demo_key_123" \
  -H "Content-Type: application/json" \
  -d '{"phone_number": "3125559012", "zip_code": "60601", "area_code": "312"}'
```

### Test Edge Cases

```bash
# Invalid phone number
curl -X POST "http://localhost:8000/api/v1/check-compliance" \
  -H "X-API-Key: demo_key_123" \
  -H "Content-Type: application/json" \
  -d '{"phone_number": "123", "zip_code": "10001", "area_code": "212"}'

# Invalid ZIP code
curl -X POST "http://localhost:8000/api/v1/check-compliance" \
  -H "X-API-Key: demo_key_123" \
  -H "Content-Type: application/json" \
  -d '{"phone_number": "2125551234", "zip_code": "123", "area_code": "212"}'

# Invalid API key
curl -X POST "http://localhost:8000/api/v1/check-compliance" \
  -H "X-API-Key: invalid_key" \
  -H "Content-Type: application/json" \
  -d '{"phone_number": "2125551234", "zip_code": "10001", "area_code": "212"}'
```

## 📈 Rate Limiting

The API implements rate limiting per API key:

- **Headers included in responses**:
  - `X-RateLimit-Limit`: Your rate limit
  - `X-RateLimit-Remaining`: Remaining requests
  - `X-RateLimit-Reset`: When limit resets

- **Rate limit exceeded response**:
  ```json
  {
    "error": "rate_limit_exceeded",
    "message": "Rate limit exceeded for API key",
    "rate_limit": 100,
    "current_usage": 101,
    "reset_time": "2024-01-15T14:31:00Z"
  }
  ```

## 🚨 Error Handling

### Common Error Responses

**401 Unauthorized**:
```json
{
  "error": "http_error",
  "message": "API key required",
  "status_code": 401
}
```

**400 Bad Request**:
```json
{
  "error": "validation_error",
  "message": "Phone number must be 10 digits",
  "timestamp": "2024-01-15T14:30:00Z"
}
```

**429 Too Many Requests**:
```json
{
  "error": "rate_limit_exceeded",
  "message": "Rate limit exceeded for API key",
  "timestamp": "2024-01-15T14:30:00Z"
}
```

## 🔧 Configuration

### Environment Variables

```bash
# Server settings
export HOST=0.0.0.0
export PORT=8000
export DEBUG=false

# Rate limiting
export DEFAULT_RATE_LIMIT=100
export MAX_RATE_LIMIT=1000

# CORS
export CORS_ORIGINS="*"

# Logging
export LOG_LEVEL=INFO
```

### Custom API Keys

Add new API keys in `app/utils/config.py`:

```python
API_KEYS = {
    "your_custom_key": {
        "name": "Your Key",
        "rate_limit": 500,
        "description": "Custom API key"
    }
}
```

## 📚 Advanced Usage

### Batch Processing

```python
import requests
import json

def check_compliance_batch(phone_numbers, zip_codes, area_codes, api_key):
    """Check compliance for multiple numbers"""
    base_url = "http://localhost:8000"
    headers = {"X-API-Key": api_key, "Content-Type": "application/json"}
    
    results = []
    for phone, zip_code, area_code in zip(phone_numbers, zip_codes, area_codes):
        response = requests.post(
            f"{base_url}/api/v1/check-compliance",
            headers=headers,
            json={
                "phone_number": phone,
                "zip_code": zip_code,
                "area_code": area_code
            }
        )
        
        if response.status_code == 200:
            results.append(response.json())
        else:
            results.append({"error": response.text, "phone": phone})
    
    return results

# Example usage
phones = ["2125551234", "3105555678", "3125559012"]
zips = ["10001", "90210", "60601"]
areas = ["212", "310", "312"]

results = check_compliance_batch(phones, zips, areas, "demo_key_123")
print(json.dumps(results, indent=2))
```

### Integration with Existing Systems

```python
class TCPAComplianceChecker:
    def __init__(self, api_base_url, api_key):
        self.api_base_url = api_base_url
        self.api_key = api_key
        self.headers = {
            "X-API-Key": api_key,
            "Content-Type": "application/json"
        }
    
    def can_call_text(self, phone_number, zip_code, area_code):
        """Check if calling/texting is allowed"""
        try:
            response = requests.post(
                f"{self.api_base_url}/api/v1/check-compliance",
                headers=self.headers,
                json={
                    "phone_number": phone_number,
                    "zip_code": zip_code,
                    "area_code": area_code
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                return result["status"] == "allowed", result
            else:
                return False, {"error": response.text}
                
        except Exception as e:
            return False, {"error": str(e)}
    
    def get_usage_stats(self):
        """Get usage statistics"""
        response = requests.get(
            f"{self.api_base_url}/api/v1/usage-stats",
            headers=self.headers
        )
        return response.json() if response.status_code == 200 else None

# Usage
checker = TCPAComplianceChecker("http://localhost:8000", "demo_key_123")
can_call, result = checker.can_call_text("2125551234", "10001", "212")

if can_call:
    print("✅ Safe to call/text")
else:
    print(f"❌ Do not call/text: {result['message']}")
```

## 🎯 Production Tips

1. **Use HTTPS** in production
2. **Restrict CORS origins** to your domain
3. **Use secure API key storage** (not in code)
4. **Monitor rate limits** and usage
5. **Set up logging** and monitoring
6. **Use environment variables** for configuration
7. **Implement retry logic** for rate limit errors
8. **Cache results** when appropriate

## 🆘 Troubleshooting

### Common Issues

1. **"API key required"** - Add X-API-Key header or api_key parameter
2. **"Invalid phone number"** - Use 10-digit US format
3. **"Rate limit exceeded"** - Wait or upgrade API key
4. **"Could not determine timezone"** - Check ZIP/area code validity
5. **Connection refused** - Ensure API server is running

### Debug Mode

Enable debug mode for detailed error messages:

```bash
DEBUG=true python run.py --reload
```

### Health Check

Always check health endpoint first:

```bash
curl http://localhost:8000/api/v1/health
```

## 📞 Support

For issues:

1. Check API documentation: http://localhost:8000/docs
2. Review this guide
3. Test with the Streamlit dashboard
4. Check server logs for errors
