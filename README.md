# Nymbis EC2 Health Check API

Python-based Flask API for monitoring AWS EC2 instance health with API-key
authentication and structured audit logging. Built using clean architecture
principles for maintainability and testability.

## Architecture

The project follows clean architecture patterns with clear separation of concerns:

```
app/
├── domain/              # Core business logic (entities, exceptions)
├── application/         # Use cases and services
│   └── services/        # Health check service
├── infrastructure/      # External dependencies (AWS, logging)
│   ├── aws/            # EC2 client adapter
│   └── logging/        # Audit logging
├── api/                # HTTP layer (Flask routes)
├── config.py           # Configuration management
└── main.py             # Application factory
```

## Features

- **REST API Endpoint**: `GET /api/health/<instance_id>` for health checks
- **API Key Authentication**: X-API-Key header validation
- **AWS EC2 Integration**: Real-time instance state and status checks via boto3
- **Structured Audit Logging**: All requests and results logged to `logs/api.log`
- **Comprehensive Tests**: Unit and integration tests with >70% code coverage
- **Clean Code**: PEP 8 compliant, well-documented, production-ready

## Requirements

- Python 3.8+
- AWS credentials configured (via environment variables or AWS config files)
- Dependencies listed in `requirements.txt`

## Setup

### 1. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy `.env.example` to `.env` and update values:
```bash
cp .env.example .env
```

Then edit `.env`:
```
VALID_API_KEYS=your-key-1,your-key-2
AWS_REGION=us-east-1
LOG_FILE=logs/api.log
```

Or export directly:
```bash
export VALID_API_KEYS=your-key-1,your-key-2
export AWS_REGION=us-east-1
export LOG_FILE=logs/api.log
```

### 4. Configure AWS Credentials

The app uses boto3's standard credential resolution chain:
1. Environment variables: `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`
2. AWS credential files: `~/.aws/credentials` and `~/.aws/config`
3. IAM role (if running on EC2)

Example with environment variables:
```bash
export AWS_ACCESS_KEY_ID=your-access-key
export AWS_SECRET_ACCESS_KEY=your-secret-key
export AWS_REGION=us-east-1
```

## Running the API

```bash
python app/main.py
```

The API will start on `http://localhost:5000`

## API Usage

### Health Check Request
```bash
curl -H "X-API-Key: your-key-1" \
  http://localhost:5000/api/health/i-0123456789abcdef0
```

### Success Response (HTTP 200)
```json
{
  "instance_id": "i-0123456789abcdef0",
  "state": "running",
  "status_code": "ok",
  "health": "healthy",
  "timestamp": "2024-01-15T10:30:45Z"
}
```

### Error Response (HTTP 401)
```json
{
  "error": "Unauthorized"
}
```

### Error Response (HTTP 404)
```json
{
  "error": "Instance not found"
}
```

### Error Response (HTTP 500)
```json
{
  "error": "AWS API failure"
}
```

## Health Status Values

The API returns one of these health status values:
- **healthy**: Instance is running with all status checks passing
- **unhealthy**: Instance is running but status checks are failing
- **initializing**: Instance is running but status checks are still initializing
- **stopped**: Instance is in stopped state
- **terminated**: Instance is in terminated state

## Running Tests

### Run All Tests
```bash
pytest
```

### Run with Coverage Report
```bash
pytest --cov=app --cov-report=term-missing
```

### Run Specific Test Categories
```bash
pytest tests/unit/          # Unit tests only
pytest tests/integration/   # Integration tests only
pytest -v                   # Verbose output
```

## Logging

All API requests are logged to `logs/api.log` with the following format:
```
2024-01-15 10:30:45 | GET /api/health/i-012345 | Key: abc123def | Status: 200 | Result: healthy
2024-01-15 10:31:12 | GET /api/health/i-invalid | Key: abc123def | Status: 404 | Error: Instance not found
```

**Note**: API keys are truncated to the first 10 characters for security.

## Code Quality

The codebase follows PEP 8 style guidelines:
- 4-space indentation
- Line length ≤ 79 characters
- Descriptive function and variable names
- Complete docstrings for all functions
- Type hints where applicable

## Git Workflow

Follow a feature-branch workflow:

```bash
# Create a feature branch
git checkout -b feature/my-feature

# Make small, focused commits
git add <file>
git commit -m "Add API authentication"

# Push and create pull request
git push origin feature/my-feature
```

Example commit messages:
- ✅ "Add API key validation middleware"
- ✅ "Implement EC2 health check service"
- ❌ "fix stuff"
- ❌ "update code"

## Known Limitations

- Currently supports AWS EC2 only (Azure/GCP support can be added)
- Health status is derived from EC2 state and status checks
- No request rate limiting (can be added)
- No caching of instance state (always queries AWS)

## Future Improvements

- Support for Azure VM and GCP Compute Engine
- Request caching with TTL
- Rate limiting and throttling
- WebSocket support for real-time updates
- Dashboard UI for monitoring
- Integration with alerting systems (PagerDuty, etc.)

## Troubleshooting

### "InvalidInstanceID.NotFound" Error
The provided instance ID doesn't exist in the configured AWS region.
Check the instance ID and AWS_REGION setting.

### "Access Denied" Error
AWS credentials are missing or invalid. Verify:
1. AWS access key and secret key are correct
2. IAM user/role has EC2 describe permissions
3. AWS_REGION is set correctly

### Missing Log File
Ensure the `logs/` directory exists and is writable.
The app will attempt to create it automatically.

## Support

For issues or questions:
1. Check the logs in `logs/api.log`
2. Review error response messages
3. Verify AWS credentials and permissions
4. Ensure all environment variables are set correctly
