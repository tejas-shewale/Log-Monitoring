import os # for environment variable configuration
import docker # Docker SDK for Python to read container logs
import re # for regex log classification and normalization
 
from pymysql import OperationalError # for handling DB commit errors and retries
from pymongo.errors import DuplicateKeyError # for handling fingerprint
from database import log_summary_collection # MongoDB collection for log summaries
from database import db
from similarity_service import find_similar_error, compute_error_fingerprint
from datetime import datetime
from time import sleep
import threading
 
# Config flag to choose log source: 'docker', 'loki', or 'victoria'
LOG_SOURCE = os.getenv('LOG_SOURCE', 'docker').lower()


MAX_LOG_MESSAGE_LENGTH = 150000
MAX_CONTEXT_LENGTH = 100000


# This is used to ensure that our log event commits are resilient to transient DB issues, especially under concurrent load when multiple events may be trying to update the same error/warn records.
def safe_commit(db, retries=3, wait=0.1):
    for i in range(retries):
        try:
            db.commit()
            return True
        except OperationalError as e:
            db.rollback()
            print(f"Deadlock/OperationalError committing; retry {i+1}/{retries}: {e}")
            if i < retries - 1:
                sleep(wait * (i + 1))
            else:
                raise
        except Exception:
            db.rollback()
            raise
    return False


# Utility function to truncate log messages and context to prevent excessively large entries from overwhelming the database or UI. 
def truncate_text(text, max_len):
    if not text:
        return text
    if len(text) <= max_len:
        return text
    return text[-max_len:]

client = docker.from_env()

# Buffer to store recent logs per container
log_buffers = {}
# Track last error/warn event id per container to append stack trace lines and collect after-context
container_last_event = {}

# Regex for clear log levels (avoid matching OutOfMemoryError, etc.)
ERROR_PATTERN = re.compile(r'\bERROR\b', re.IGNORECASE)
WARN_PATTERN = re.compile(r'\bWARN(?:ING)?\b', re.IGNORECASE)

# Remove common timestamp and log level prefixes to normalize log text for classification and dedupe.
PREFIX_REMOVE_REGEX = re.compile(
    r'^(?:\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?\s*)'  # timestamp
    r'(?:\[.*?\]\s*)?'  # optional bracketed thread/logger
    r'(?:(?:ERROR|WARN(?:ING)?|INFO|DEBUG|TRACE)\s*[:\-]?\s*)?',
    re.IGNORECASE
)

# Normalizes a log line by stripping whitespace and removing common prefixes like timestamps and log levels.
def _normalize_log_line(line):
    if not line:
        return ''
    stripped = line.strip()
    if not stripped:
        return ''
    return PREFIX_REMOVE_REGEX.sub('', stripped).strip()


# Determine if a log line is an exception header line, which typically indicates the start of a stack trace.
def is_exception_header_line(line):
    stripped = _normalize_log_line(line)
    if not stripped:
        return False

    # Exclude stack trace continuation markers.
    if stripped.startswith(('at ', '\tat ', 'Caused by', 'Caused By', '...')):
        return False

    # Exception header line e.g. 'java.lang.IllegalStateException: ...'
    if re.match(r'^(?:java|javax|org|com)\.[A-Za-z0-9_$.]*(?:Exception|Error)\b', stripped):
        return True

    return False


# Check if a stack trace line is a duplicate of recent lines in the same event to avoid bloating the event with repeated stack frames.
def _is_duplicate_stack_line(event, line):
    normalized = line.strip()
    if not event['lines']:
        return False
    # immediate duplicate
    if event['lines'][-1].strip() == normalized:
        return True
    # repeated inside a short window
    recent = [l.strip() for l in event['lines'][-8:]]
    return normalized in recent



# Determine if a log line is part of a stack trace. This includes lines that start with 'at ' or package paths, but excludes lines that look like exception headers.
def is_stack_trace_line(line):
    stripped = _normalize_log_line(line)
    if not stripped:
        return False
    if stripped.startswith(('at ', '\tat ', 'Caused by', 'Caused By', '...')):
        return True
    # Stack trace 'at com...' lines are usually prefixed with at.
    # For generic package path lines without an exception header, we keep the behavior.
    if re.match(r'^(?:java|javax|org|com)\.[A-Za-z0-9_$.]*', stripped) and not is_exception_header_line(stripped):
        return True
    # If error line contains an exception type but no explicit log level, could be header or message; this is handled by is_exception_header_line.
    return False


# Classify log line into 'error', 'warn', 'stacktrace', or 'info' based on content and patterns.
def classify_log(log):
    if WARN_PATTERN.search(log):
        return 'warn'
    if ERROR_PATTERN.search(log):
        return 'error'
    if is_exception_header_line(log):
        return 'error'
    if is_stack_trace_line(log):
        return 'stacktrace'
    return 'info'


def is_new_event_line(line):
    # A new event line is any non-stack trace line; this could be INFO/WARN/ERROR log line.
    return not is_stack_trace_line(line)


# Format a log event's lines into a single text block for storage and fingerprinting.
def format_log_event(event):
    return "\n".join(event.get("lines", []))


# Append a new log event's text to existing context, separated by a delimiter, and keep only the most recent events up to max_events.
def append_log_event_context(existing_context, event_text, max_events=5):
    if not existing_context:
        return event_text
    separator = "\n\n---\n\n"
    events = existing_context.split(separator)
    events.append(event_text)
    if len(events) > max_events:
        events = events[-max_events:]
    return separator.join(events)


# Retrieve context logs around a specific event index for a container, deduplicating by log text to avoid repeated stack frames or messages. Returns separate before and after context strings.
def get_context_logs(container_name, index):
    events = log_buffers.get(container_name, [])
    # Include 5 previous and 5 subsequent events, but deduplicate by event text
    before_events = events[max(0, index - 5): index]
    after_events = events[index + 1: index + 6]

    seen_texts = set()
    deduped_before = []
    for e in before_events:
        text = format_log_event(e)
        if text not in seen_texts:
            seen_texts.add(text)
            deduped_before.append(e)

    deduped_after = []
    for e in after_events:
        text = format_log_event(e)
        if text not in seen_texts:
            seen_texts.add(text)
            deduped_after.append(e)

    before_text = "\n\n---\n\n".join(format_log_event(e) for e in deduped_before[-5:])  # Keep last 5
    after_text = "\n\n---\n\n".join(format_log_event(e) for e in deduped_after[:5])   # Keep first 5
    return before_text, after_text


# Commit a log event to the database, handling deduplication for errors and warnings, and updating context for related events. This is called when an error/warn event is closed by a subsequent non-stack trace line or when finalizing on container stop.
def commit_log_event(container_name, event):
    if not event or event.get('type') not in ('error', 'warn'):
        return

    app_name = container_name
    event_text = format_log_event(event)

    try:
        if event['type'] == 'error':
            fingerprint = compute_error_fingerprint(event_text)
            now = datetime.utcnow()

            if fingerprint:
                existing_error = log_summary_collection.find_one_and_update(
                    {"application": app_name, "log_type": "error", "fingerprint": fingerprint},
                    {
                        "$inc": {"count": 1},
                        "$set": {"last_seen": now, "fingerprint": fingerprint}
                    },
                    return_document=True
                )

                if existing_error:
                    event['db_id'] = str(existing_error["_id"])
                    event['finished'] = True
                    container_last_event[container_name] = {'id': str(existing_error["_id"]), 'after_count': 0}
                    return

            # Fuzzy fallback when fingerprint not found
            existing_errors = list(log_summary_collection.find({"application": app_name, "log_type": "error"}))
            similar = find_similar_error(event_text, existing_errors)
            if similar:
                log_summary_collection.update_one(
                    {"_id": similar["_id"]},
                    {
                        "$inc": {"count": 1},
                        "$set": {"last_seen": now, "fingerprint": fingerprint or similar.get('fingerprint', None)}
                    }
                )
                event['db_id'] = str(similar["_id"])
                event['finished'] = True
                container_last_event[container_name] = {'id': str(similar["_id"]), 'after_count': 0}
                return

            # Create new error with fingerprint and retry on duplicate key if race condition
            new_error = {
                "application": app_name,
                "log_type": "error",
                "message": truncate_text(event_text, MAX_LOG_MESSAGE_LENGTH),
                "count": 1,
                "first_seen": now,
                "last_seen": now,
                "context_before": truncate_text(event.get('context_before', ''), MAX_CONTEXT_LENGTH),
                "context_after": truncate_text(event.get('context_after', ''), MAX_CONTEXT_LENGTH),
                "status": "Not Open",
                "fingerprint": fingerprint
            }

            try:
                result = log_summary_collection.insert_one(new_error)
                event['db_id'] = str(result.inserted_id)
                event['finished'] = True
                container_last_event[container_name] = {'id': str(result.inserted_id), 'after_count': 0}
                return
            except DuplicateKeyError:
                # Another process inserted a matching fingerprint in the race window
                existing_error = log_summary_collection.find_one_and_update(
                    {"application": app_name, "log_type": "error", "fingerprint": fingerprint},
                    {
                        "$inc": {"count": 1},
                        "$set": {"last_seen": now}
                    },
                    return_document=True
                )
                if existing_error:
                    event['db_id'] = str(existing_error["_id"])
                    event['finished'] = True
                    container_last_event[container_name] = {'id': str(existing_error["_id"]), 'after_count': 0}
                    return

        if event['type'] == 'warn':
            fingerprint = compute_error_fingerprint(event_text)
            now = datetime.utcnow()

            if fingerprint:
                existing_warn = log_summary_collection.find_one_and_update(
                    {"application": app_name, "log_type": "warn", "fingerprint": fingerprint},
                    {
                        "$inc": {"count": 1},
                        "$set": {"last_seen": now, "fingerprint": fingerprint}
                    },
                    return_document=True
                )

                if existing_warn:
                    event['db_id'] = str(existing_warn["_id"])
                    event['finished'] = True
                    container_last_event[container_name] = {'id': str(existing_warn["_id"]), 'after_count': 0}
                    return

            existing_warns = list(log_summary_collection.find({"application": app_name, "log_type": "warn"}))
            similar_warn = find_similar_error(event_text, existing_warns)
            if similar_warn:
                log_summary_collection.update_one(
                    {"_id": similar_warn["_id"]},
                    {
                        "$inc": {"count": 1},
                        "$set": {"last_seen": now, "fingerprint": fingerprint or similar_warn.get('fingerprint', None)}
                    }
                )
                event['db_id'] = str(similar_warn["_id"])
                event['finished'] = True
                container_last_event[container_name] = {'id': str(similar_warn["_id"]), 'after_count': 0}
                return

            new_warn = {
                "application": app_name,
                "log_type": "warn",
                "message": truncate_text(event_text, MAX_LOG_MESSAGE_LENGTH),
                "count": 1,
                "first_seen": now,
                "last_seen": now,
                "status": "Not Open",
                "fingerprint": fingerprint
            }

            try:
                result = log_summary_collection.insert_one(new_warn)
                event['db_id'] = str(result.inserted_id)
                event['finished'] = True
                container_last_event[container_name] = {'id': str(result.inserted_id), 'after_count': 0}
                return
            except DuplicateKeyError:
                existing_warn = log_summary_collection.find_one_and_update(
                    {"application": app_name, "log_type": "warn", "fingerprint": fingerprint},
                    {
                        "$inc": {"count": 1},
                        "$set": {"last_seen": now}
                    },
                    return_document=True
                )
                if existing_warn:
                    event['db_id'] = str(existing_warn["_id"])
                    event['finished'] = True
                    container_last_event[container_name] = {'id': str(existing_warn["_id"]), 'after_count': 0}
                    return

    except Exception as e:
        print(f"Error committing log event: {e}")


def finalize_container_event(container_name):
    events = log_buffers.get(container_name, [])
    if not events:
        return

    last_event = events[-1]
    if last_event['type'] in ('error', 'warn') and not last_event.get('finished', False):
        commit_log_event(container_name, last_event)


def process_log(container_name, log_line):
    if container_name not in log_buffers:
        log_buffers[container_name] = []

    events = log_buffers[container_name]

    # handle continuation lines for an open error/warn event.
    # This includes explicit stack trace lines and exception header lines that follow an error message.
    if events and events[-1]['type'] in ('error', 'warn') and not events[-1].get('finished', False):
        if is_stack_trace_line(log_line) or is_exception_header_line(log_line):
            current_event = events[-1]
            # avoid direct duplicate stack traces/include repeated headers in event body
            if _is_duplicate_stack_line(current_event, log_line):
                return

            current_event['lines'].append(log_line)
            return

    # ignore orphan stack trace lines that are not attached to an existing error/warn event
    if is_stack_trace_line(log_line) and not is_exception_header_line(log_line):
        return

    # Ensure previous error/warn is committed (closed) before starting a new event
    if events:
        last_event = events[-1]
        if last_event['type'] in ('error', 'warn') and not last_event.get('finished', False):
            commit_log_event(container_name, last_event)

    # New event (or info message treated as new event context)
    previous_event = events[-1] if events else None
    if previous_event and container_last_event.get(container_name) and container_last_event[container_name].get('id') is not None:
        prev_track = container_last_event[container_name]
        if prev_track.get('after_count', 0) < 5:
            prev_event_text = format_log_event(previous_event)
            try:
                from bson import ObjectId
                record = log_summary_collection.find_one({"_id": ObjectId(prev_track['id'])})
                if record:
                    combined_after = append_log_event_context(record.get('context_after', ''), prev_event_text, max_events=5)
                    log_summary_collection.update_one(
                        {"_id": ObjectId(prev_track['id'])},
                        {
                            "$set": {
                                "context_after": truncate_text(combined_after, MAX_CONTEXT_LENGTH),
                                "last_seen": datetime.utcnow()
                            }
                        }
                    )
                prev_track['after_count'] = prev_track.get('after_count', 0) + 1
                container_last_event[container_name] = prev_track
            except Exception as e:
                print(f"Error appending event context_after: {e}")

    # Add new event to buffer
    event = {
        'lines': [log_line],
        'type': classify_log(log_line),
        'db_id': None,
        'finished': False,
        'context_before': '',
        'context_after': ''
    }
    events.append(event)
    if len(events) > 35:
        events.pop(0)

    # Build context_before from the prior 5 events for this event
    current_index = len(events) - 1
    event['context_before'], _ = get_context_logs(container_name, current_index)

    if event['type'] in ['info', 'stacktrace']:
        container_last_event[container_name] = {'id': None, 'after_count': 0}
        return

    # For error/warn events, we defer DB commit until the event is closed by a later non-stack trace line
    return

# Main function to read logs from the selected source and process them. For Docker, we read logs in live tail mode from all running containers and spawn a thread for each container to handle its logs concurrently.
def read_docker_logs():
  
    containers = client.containers.list()
    threads = []
    for container in containers:
        def read_container_logs(cont):
            try:
                for log in cont.logs(stream=True, follow=True):
                    line = log.decode('utf-8').strip()
                    if line:
                        process_log(cont.name, line)
            except Exception as e:
                print(f"Error reading logs from {cont.name}: {e}")
            finally:
                finalize_container_event(cont.name)

        thread = threading.Thread(target=read_container_logs, args=(container,), daemon=True)
        thread.start()
        threads.append(thread)
    # Threads are daemon, so they will exit when main process exits


# Placeholder to read logs from Loki. This is where you integrate with Loki's HTTP API / query. Keep existing Docker implementation. Replace or augment it for production.
def read_loki_logs():

    # TODO: add Loki host/URL/auth config and query loop.
    # Example:
    # loki_url = os.getenv('LOKI_URL', 'http://localhost:3100')
    # query = '{job="your-app"}'
    # while True:
    #     response = requests.get(f"{loki_url}/loki/api/v1/query_range", params={...})
    #     parse the JSON stream, then for each `stream` + `values` entry do:
    #     process_log(app_name, line)
    # Here we keep the function signature for future usage.
    raise NotImplementedError('Loki ingestion is not implemented yet')


def read_victoria_logs():
    """Placeholder to read logs from VictoriaMetrics (or similarly structured DB)."""
    # TODO: implement reading from VictoriaMetrics or a similar observability DB.
    # Could be via Prometheus query language (PromQL), or direct SQL, depending on storage.
    # On each batch, map each log event to `process_log(app_name, line)`.
    raise NotImplementedError('Victoria log ingestion is not implemented yet')


def read_logs():
    """Dispatch log read by selected source. Default is Docker."""
    if LOG_SOURCE == 'docker':
        return read_docker_logs()
    elif LOG_SOURCE == 'loki':
        return read_loki_logs()
    elif LOG_SOURCE == 'victoria':
        return read_victoria_logs()
    else:
        raise ValueError(f"Unsupported log source: {LOG_SOURCE}")


