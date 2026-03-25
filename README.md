# Log Monitoring Application

A comprehensive log monitoring and reporting system with real-time ingestion, analysis, and email notifications.

## Overview

This application monitors Docker container logs, processes and categorizes log entries (errors, warnings, info), stores them in a MongoDB database, and provides a React-based dashboard for viewing and reporting issues. It supports multiple log sources (Docker, Loki, VictoriaMetrics) and includes automated email reporting.

## Architecture

### Backend (FastAPI)
- **Location**: `backend/`
- **Purpose**: Log ingestion, processing, storage, and API serving
- **Key Components**:
  - `main.py`: FastAPI app with endpoints for applications, errors, reports
  - `docker_service.py`: Log ingestion from Docker/Loki/Victoria
  - `models.py`: Schema definitions for log entries and reports
  - `database.py`: MongoDB connection and collection management
  - `similarity_service.py`: Fuzzy matching for similar errors
  - `scheduler.py`: Background tasks for log reading and cleanup

### Frontend (React + Vite)
- **Location**: `frontend/`
- **Purpose**: User interface for dashboard and reporting
- **Key Components**:
  - `src/App.jsx`: Routing
  - `src/pages/Dashboard.jsx`: Main dashboard
  - `src/pages/ApplicationDetails.jsx`: Detailed error view
  - `src/pages/Report.jsx`: Report submission page
  - `src/components/LogsTable.jsx`: Applications table with filters
  - `src/components/ReportModal.jsx`: Report form
  - `src/services/api.js`: Axios API client

### Log Simulator
- **Location**: `log-simulator/`
- **Purpose**: Generates sample logs for testing
- **Components**: Python scripts to simulate various log types

## Technology Stack

### Backend
- **Python**: 3.8+ (core language)
- **FastAPI**: Modern, fast web framework for APIs
  - Why: Async support, auto-generated OpenAPI docs, type validation
- **MongoDB**: NoSQL database for log storage
  - Why: Flexible schema, high performance for time-series data, easy scaling
- **Motor**: Async MongoDB driver for Python
  - Why: Async operations, seamless integration with FastAPI
- **PyMongo**: MongoDB driver for synchronous operations
- **Docker SDK**: Container log access
  - Why: Direct integration with Docker daemon for live log streaming
- **APScheduler**: Background job scheduling
  - Why: Reliable cron-like tasks for log cleanup and ingestion
- **python-multipart**: Form data handling (FastAPI dependency)
- **email**: Standard library for SMTP email sending
- **rapidfuzz**: Fuzzy string matching for error deduplication

### Frontend
- **React**: 19.2.4 - UI library
  - Why: Component-based, declarative, large ecosystem
- **Vite**: 8.0.0 - Build tool and dev server
  - Why: Fast HMR, optimized builds, modern ES modules
- **React Router**: 7.13.1 - Client-side routing
  - Why: Declarative routing, nested routes, history management
- **Axios**: 1.13.6 - HTTP client
  - Why: Promise-based, interceptors, automatic JSON handling
- **Tailwind CSS**: 4.2.1 - Utility-first CSS framework
  - Why: Rapid styling, responsive design, small bundle size

### Development Tools
- **ESLint**: Code linting for JavaScript
- **PostCSS**: CSS processing with Autoprefixer
- **Python threading**: Concurrent log processing

## Installation and Setup

### Prerequisites
- Python 3.8+
- Node.js 18+
- MongoDB 4.0+
- Docker (for log sources)

### Backend Setup
1. Install Python dependencies:
   ```bash
   cd backend
   pip install fastapi uvicorn motor pymongo docker apscheduler python-multipart rapidfuzz
   ```

2. Set up MongoDB database:
   - Install and start MongoDB
   - Default connection: `mongodb://localhost:27017/`
   - Database name: `log_monitoring`

3. Configure environment variables (optional):
   ```bash
   export LOG_SOURCE=docker  # or loki, victoria
   export MONGODB_URL=mongodb://localhost:27017/
   export DATABASE_NAME=log_monitoring
   export SMTP_HOST=localhost
   export SMTP_PORT=25
   export SMTP_USER=
   export SMTP_PASSWORD=
   export SMTP_FROM=noreply@example.com
   export MAIN_REPORT_EMAIL=main-dev@example.com
   export LOKI_URL=http://localhost:3100
   ```

4. Run the backend:
   ```bash
   python -m uvicorn backend.main:app --host 127.0.0.1 --port 8004
   ```

### Frontend Setup
1. Install Node dependencies:
   ```bash
   cd frontend
   npm install
   ```

2. Start development server:
   ```bash
   npm run dev
   ```
   (Runs on http://localhost:5174 by default)

### Log Simulator (Optional)
1. Run simulator to generate test logs:
   ```bash
   cd log-simulator
   python dauto.py  # or other scripts
   ```

## Application Flow

### Log Ingestion
1. **Source Selection**: `LOG_SOURCE` env var determines log source (default: docker)
2. **Docker Mode**:
   - Connect to Docker daemon via SDK
   - Stream logs from all running containers
   - Process each log line in real-time
3. **Loki/Victoria Mode**: Placeholder for external log sources (requires implementation)

### Log Processing (`docker_service.py`)
1. **Line Normalization**: Strip timestamps, log levels, prefixes using regex
2. **Classification**: Categorize as error/warn/info/stacktrace
3. **Event Buffering**: Group related log lines (e.g., stack traces with exceptions)
4. **Deduplication**: Use fuzzy matching to merge similar errors
5. **Database Storage**: Store processed logs with metadata (timestamps, context)

### API Endpoints
- `GET /applications`: List apps with summary stats (filtered by date)
- `GET /applications/{app}`: App details
- `GET /applications/{app}/errors`: Error list with context
- `GET /applications/{app}/errors/{id}/similar`: Similar errors
- `POST /reports`: Submit error report with email notification

### Frontend Flow
1. **Dashboard**: Display applications table with real-time stats
2. **Filtering**: Date/time range filters applied to API calls
3. **Details View**: Drill down to specific app errors
4. **Reporting**: Submit reports with developer/CC selection

### Email Reporting
1. **SMTP Configuration**: Use environment variables for mail server
2. **Report Generation**: Include app name, error summary, custom message
3. **Recipient Handling**: To: selected developers, Cc: selected CC + main email
4. **From Address**: Configurable sender address

## Code Logic Details

### Log Classification
- **Error Detection**: Regex for "ERROR" + exception patterns
- **Warning Detection**: Regex for "WARN" variants
- **Stack Trace**: Lines starting with "at ", "Caused by", etc.
- **Normalization**: Remove common prefixes for better matching

### Similarity Matching (`similarity_service.py`)
- **Fuzzy Logic**: Compare normalized messages using difflib
- **Threshold**: Configurable similarity ratio (default 0.8)
- **Merging**: Combine similar errors, sum counts, preserve context

### Database Schema
- **log_summary collection**: 
  - `_id`: ObjectId (auto-generated)
  - `application`: String (container name)
  - `log_type`: String ('error' or 'warn')
  - `message`: String (log message)
  - `count`: Number (occurrence count)
  - `first_seen`: DateTime
  - `last_seen`: DateTime
  - `context_before`: String (lines before error)
  - `context_after`: String (lines after error)
  - `status`: String ('Not Open', 'Open', 'Report')
- **reports collection**:
  - `_id`: ObjectId (auto-generated)
  - `application`: String
  - `reporter`: String
  - `subject`: String
  - `message`: String
  - `developers`: Array of strings
  - `cc`: Array of strings
  - `error_summary`: String
  - `created_at`: DateTime
  - `email_sent`: Boolean

### Event Processing
- **Buffering**: Maintain per-container event queues
- **Context Capture**: Store 5 lines before/after each event
- **Commit Strategy**: Defer DB writes until event completion (non-stack lines)
- **Cleanup**: Remove old logs (>24h) via scheduled job

### Frontend State Management
- **React Hooks**: useState for form data, useEffect for initialization
- **API Integration**: Axios for REST calls with error handling
- **Routing**: React Router for navigation between views

## Configuration

### Environment Variables
- `LOG_SOURCE`: Log ingestion source (docker/loki/victoria)
- `MONGODB_URL`: MongoDB connection string (default: mongodb://localhost:27017/)
- `DATABASE_NAME`: MongoDB database name (default: log_monitoring)
- `SMTP_*`: Email server configuration
- `LOKI_URL`: Loki endpoint (if using Loki)
- `MAIN_REPORT_EMAIL`: Default CC for reports

### Database Configuration
- Uses MongoDB collections with flexible document structure
- Indexes on application, log_type, last_seen for query performance
- Aggregation pipelines for complex analytics queries

## Development Notes

### Adding New Log Sources
1. Implement reader function in `docker_service.py`
2. Add to `read_logs()` dispatcher
3. Ensure log format normalization

### Extending Reports
- Add fields to `Report` model
- Update API payload validation
- Modify email template

### Performance Considerations
- Log buffering limits (35 events per container)
- Similarity checking for high-volume apps
- Database indexing for time-based queries

## Troubleshooting

### Common Issues
- **Date filtering not working**: Check timezone handling, ensure ISO format
- **Logs not appearing**: Verify Docker connectivity, container names
- **Email not sending**: Check SMTP credentials, firewall rules
- **High memory usage**: Monitor log buffer sizes, adjust limits

### Logs and Debugging
- Backend prints to console for ingestion status
- Frontend console shows API errors
- Database queries logged via SQLAlchemy

## Future Enhancements

- Implement Loki/Victoria ingestion
- Add alerting rules
- Dashboard charts and metrics
- User authentication
- Log archiving and compression

## Database Schema

### log_summary Collection Document Structure
```json
{
  "_id": "ObjectId(...)",
  "application": "my-app-container",
  "log_type": "error",
  "message": "NullPointerException: Cannot read property 'x' of null",
  "count": 5,
  "first_seen": "2024-01-15T10:30:00Z",
  "last_seen": "2024-01-15T14:45:00Z",
  "context_before": "2024-01-15 10:29:55 INFO Starting transaction\n2024-01-15 10:29:56 DEBUG Processing user request",
  "context_after": "2024-01-15 10:30:01 ERROR Transaction rolled back\n2024-01-15 10:30:02 WARN Retrying operation",
  "status": "Not Open"
}
```

### reports Collection Document Structure
```json
{
  "_id": "ObjectId(...)",
  "application": "my-app-container",
  "reporter": "john.doe@company.com",
  "subject": "Critical Error in Payment Processing",
  "message": "Please investigate the NullPointerException occurring in payment service",
  "developers": ["dev1@company.com", "dev2@company.com"],
  "cc": ["manager@company.com"],
  "error_summary": "NullPointerException: Cannot read property 'x' of null (5 occurrences)",
  "created_at": "2024-01-15T15:00:00Z",
  "email_sent": true
}
```

## Usage

1. Ensure Docker containers are running
2. Start the backend server (port 8004)
3. Start the frontend server (port 5174)
4. Open the dashboard in your browser at http://localhost:5174
5. Select applications to view their error details

## Current Status

✅ **Database Migration**: Successfully migrated from MySQL to MongoDB  
✅ **API Endpoints**: All endpoints functional with MongoDB queries  
✅ **Frontend Integration**: React app connects to FastAPI backend  
✅ **Email Reporting**: SMTP integration with Office 365  
✅ **Time Filtering**: Date range filtering in dashboard and details  
✅ **Error Similarity**: Fuzzy matching for error deduplication  
✅ **Warning Support**: Separate handling for warnings vs errors  
✅ **Status Management**: Application status tracking (Not Open → Open → Report)  

## Quick Start

```bash
# Terminal 1: Start backend
cd log-monitoring
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8004

# Terminal 2: Start frontend
cd log-monitoring/frontend
npm run dev

# Terminal 3: Generate test logs (optional)
cd log-monitoring/log-simulator
python dauto.py
```

Then open http://localhost:5174 in your browser.

## Configuration

- **Similarity Threshold**: Set in `similarity_service.py` (default: 85%)
- **Retention Period**: Set in `scheduler.py` (default: 4 days)
- **Log Reading Interval**: Currently runs continuously in background thread