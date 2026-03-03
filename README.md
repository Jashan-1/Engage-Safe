# TCPA Compliance API

A FastAPI-based service for checking TCPA quiet hours compliance for US phone numbers. This API helps businesses ensure they're calling/texting customers during allowed hours based on state-specific regulations.

## Features

- ✅ **Quiet Hours Checking**: Real-time compliance checking based on state regulations
- 🌍 **ZIP Code Priority**: Uses ZIP code as authoritative source for timezone determination
- 🔄 **Intelligent Fallback**: Smart timezone-based state inference when area codes fail
- 🔐 **API Key Authentication**: Secure key-based access with rate limiting
- 📊 **Usage Tracking**: Monitor API usage and statistics per API key
- 🚀 **High Performance**: O(1) lookups for quiet hours data
- 📱 **Streamlit Dashboard**: Interactive testing and monitoring interface
- 🔄 **Rate Limiting**: Configurable rate limits per API key (default: 100 req/min)

## TCPA Compliance Strategy

### Timezone Priority Logic

The API uses a **ZIP code-first approach** with intelligent fallback to ensure TCPA compliance:

1. **ZIP Code (Source of Truth)**: Most accurate indicator of current location
2. **Area Code**: User-provided area code (fallback if ZIP unavailable)
3. **Phone Number Area Code**: Least reliable due to number portability

### Conflict Resolution Strategy

When timezone conflicts are detected (e.g., NY area code with CA ZIP code), the API **prioritizes ZIP code** as the authoritative source:

#### Example: NY Area Code (202) + UT ZIP Code (84001)
- **ZIP Code 84001**: Maps to America/Denver (Mountain Time) → Utah regulations
- **Area Code 202**: Maps to America/New_York (Eastern Time) → DC regulations  
- **Result**: Uses Mountain Time with Utah quiet hours (8:00 AM - 9:00 PM MST)

#### Why This Approach

With mobile number portability since 2003, area codes no longer reliably indicate location. A person with a 202 (DC) area code might live in Utah. Using ZIP code as the source of truth ensures compliance with the **actual location** rather than the phone number's origin.

### Intelligent Fallback System

When the provided area code doesn't have quiet hours data, the system:

1. **Primary**: Uses area code → state mapping
2. **Fallback**: Finds states in the same timezone as the ZIP code
3. **Result**: Applies appropriate quiet hours for the timezone

#### Example Fallback
- **Input**: ZIP 84001 (America/Denver) + Area Code 202 (no quiet hours data)
- **Process**: Finds Colorado/Utah in Mountain Time zone
- **Result**: Uses Colorado quiet hours (8:00 AM - 9:00 PM MST)

### Real-World Example

#### Scenario: Conflicting Timezone Data
**Input**: Phone +1 (650) 383-6666, ZIP 84001, Area Code 202

**Analysis**:
- **ZIP Code 84001**: Utah → America/Denver (Mountain Time)
- **Area Code 202**: Washington DC → America/New_York (Eastern Time)  
- **Conflict**: Person with DC area code living in Utah

**Resolution**:
1. ✅ **Uses ZIP code** as authoritative source (Mountain Time)
2. ✅ **Finds compatible state** (Colorado) in same timezone
3. ✅ **Applies correct quiet hours** (8:00 AM - 9:00 PM MST)
4. ✅ **Returns compliance result** for actual location

**Response**:
```json
{
  "status": "allowed",
  "timezone": "America/Denver",
  "state": "Colorado",
  "message": "Allowed calling/texting hours",
  "details": {
    "strategy": "standard",
    "timezone_source": "zip_code",
    "fallback_used": false
  }
}
```

This ensures compliance with the person's **actual location** rather than their phone number's origin.

## Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd engage-safe/backend

# Install dependencies
pip install -r requirements.txt
```

### 2. Start the API Server

```bash
# Start API server only
python run.py

# Start with custom host/port
python run.py --host 127.0.0.1 --port 8080

# Start in development mode with auto-reload
python run.py --reload
```

### 3. Start the Dashboard

```bash
# Start dashboard only
python run.py --dashboard

# Start both API server and dashboard
python run.py --both
```

### 4. Access the Services

- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/api/v1/health
- **Streamlit Dashboard**: http://localhost:8501

## API Usage

### Authentication

Include your API key in the `X-API-Key` header or as a query parameter:

```bash
# Using header
curl -X POST "http://localhost:8000/api/v1/check-compliance" \
  -H "X-API-Key: demo_key_123" \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "2125551234",
    "zip_code": "10001",
    "area_code": "212"
  }'

# Using query parameter
curl -X POST "http://localhost:8000/api/v1/check-compliance?api_key=demo_key_123" \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "2125551234",
    "zip_code": "10001",
    "area_code": "212"
  }'
```

### Example Response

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

## API Endpoints

### Main Endpoints

- `POST /api/v1/check-compliance` - Check compliance for a phone number
- `GET /api/v1/usage-stats` - Get usage statistics for your API key
- `GET /api/v1/health` - Health check endpoint
- `GET /api/v1/supported-states` - List all supported states
- `POST /api/v1/validate-area-code` - Validate an area code

### Rate Limits

- **Demo Keys**: 100 requests per minute
- **Test Keys**: 50 requests per minute  
- **Beta Keys**: 200 requests per minute
- **Production Keys**: 1000+ requests per minute

## Demo API Keys

For testing and development, these API keys are available:

| API Key | Name | Rate Limit | Description |
|---------|------|------------|-------------|
| `demo_key_123` | Demo Key | 100/min | General demo key |
| `test_key_456` | Test Key | 50/min | Testing with lower limit |
| `beta_key_789` | Beta Key | 200/min | Beta testing |
| `prod_key_abc` | Production Key | 1000/min | Production usage |

## Architecture

### Core Components

1. **Quiet Hours Service**: Loads state regulations into memory for O(1) lookups
2. **Timezone Service**: ZIP code to timezone mapping with DST handling
3. **Compliance Service**: Main logic for checking compliance
4. **Usage Tracker**: Rate limiting and usage statistics
5. **API Layer**: FastAPI endpoints with authentication

### Data Sources

- **Quiet Hours Data**: Loaded from `data/quiet_hours.csv` (50 US states)
- **ZIP-Timezone Mapping**: Generated automatically in `data/zip_timezone.json`
- **API Keys**: Configured in `app/utils/config.py`

### Performance Features

- **In-memory Data**: Quiet hours rules loaded as Python dictionary
- **O(1) Lookups**: Constant time state and area code lookups
- **Zoneinfo**: Built-in Python timezone handling with automatic DST
- **Rate Limiting**: Memory-based rate limiting per API key

## Configuration

### Environment Variables

```bash
# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=false

# Rate Limiting
DEFAULT_RATE_LIMIT=100
MAX_RATE_LIMIT=1000

# CORS
CORS_ORIGINS=*

# Logging
LOG_LEVEL=INFO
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

## Development

### Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── models.py            # Pydantic models
│   ├── services/            # Business logic
│   │   ├── quiet_hours.py   # Quiet hours data
│   │   ├── timezone.py      # Timezone service
│   │   └── compliance.py    # Main compliance logic
│   ├── api/                 # API layer
│   │   ├── endpoints.py     # API routes
│   │   └── middleware.py    # Auth & rate limiting
│   └── utils/               # Utilities
│       ├── config.py        # Configuration
│       └── usage_tracker.py # Usage statistics
├── data/
│   ├── quiet_hours.csv     # State regulations
│   └── zip_timezone.json   # ZIP to timezone mapping
├── dashboard/
│   └── streamlit_app.py     # Monitoring dashboard
├── requirements.txt
└── run.py                  # Application entry point
```

### Running Tests

```bash
# Check dependencies
python run.py --check-deps

# Run with development settings
CONFIG=development python run.py --reload
```

## Production Deployment

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["python", "run.py"]
```

### Environment Setup

1. Set `CONFIG=production` environment variable
2. Configure proper CORS origins
3. Use secure API key storage
4. Set up proper logging
5. Configure reverse proxy (nginx)

## Monitoring

### Streamlit Dashboard

The included Streamlit dashboard provides:

- 📊 Real-time usage statistics
- 🧪 Interactive API testing
- 📈 Request history and analytics
- 🔍 Area code validation tool
- 📋 API key information

### Health Monitoring

- `/api/v1/health` - Service health status
- `/api/v1/usage-stats` - Usage statistics
- Rate limiting headers in all responses

## Future Enhancements

- 🚫 **DNC Integration**: Do Not Call registry checking
- 📊 **Advanced Analytics**: Historical usage trends
- 🔔 **Alerts**: Rate limit and error notifications
- 🌐 **Multi-region**: Geographic distribution
- 📱 **Mobile App**: Native mobile applications

## Support

For issues and questions:

1. Check the API documentation at `/docs`
2. Review the Streamlit dashboard for testing
3. Check logs for error details
4. Verify API key and rate limits

## License

This project is licensed under the MIT License.
