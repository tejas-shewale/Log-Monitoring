# Docker Log Monitoring System

A real-time log monitoring system that reads logs from Docker containers, classifies them (INFO/WARN/ERROR), detects similar errors, and provides a web dashboard.

## Features

- **Real-time Log Reading**: Continuously reads logs from all running Docker containers
- **Log Classification**: Automatically classifies logs as INFO, WARN, or ERROR
- **Error Similarity Detection**: Groups similar errors using fuzzy matching
- **Data Retention**: Automatically cleans up logs older than 4 days
- **Web Dashboard**: React-based UI showing application summaries and error details
- **REST API**: FastAPI backend with endpoints for applications and errors

## Architecture

```
Applications (zone, dauto, momentum, scanner2server)
                 │
                 ▼
           Docker Containers
                 │
                 ▼
          docker logs stream
                 │
                 ▼
           Log Processor
     (classification + similarity)
                 │
                 ▼
         Store ERROR + WARN
           (3–4 days only)
                 │
                 ▼
          FastAPI APIs
                 │
                 ▼
            React UI
```

## Backend Setup

### Prerequisites
- Python 3.8+
- MySQL database
- Docker (for reading container logs)

### Installation

1. Clone the repository and navigate to backend directory:
   ```bash
   cd backend
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure database in `database.py`:
   ```python
   DATABASE_URL = "mysql+pymysql://username:password@localhost:3306/log_monitoring"
   ```

4. Run the backend:
   ```bash
   uvicorn main:app --reload
   ```

The backend will start on `http://127.0.0.1:8000`

## Frontend Setup

### Prerequisites
- Node.js 16+
- npm

### Installation

1. Navigate to frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start development server:
   ```bash
   npm run dev
   ```

The frontend will start on `http://localhost:5173`

## API Endpoints

- `GET /` - Health check
- `GET /applications` - Get applications summary
- `GET /applications/{app}/errors` - Get error details for an application

## Database Schema

```sql
CREATE TABLE log_summary (
    id INT AUTO_INCREMENT PRIMARY KEY,
    application VARCHAR(100),
    log_type VARCHAR(20),  -- 'error' or 'warn'
    message TEXT,
    count INT DEFAULT 1,
    first_seen DATETIME,
    last_seen DATETIME
);
```

## Usage

1. Ensure Docker containers are running
2. Start the backend server
3. Start the frontend server
4. Open the dashboard in your browser
5. Select applications to view their error details

## Configuration

- **Similarity Threshold**: Set in `similarity_service.py` (default: 85%)
- **Retention Period**: Set in `scheduler.py` (default: 4 days)
- **Log Reading Interval**: Currently runs continuously in background thread