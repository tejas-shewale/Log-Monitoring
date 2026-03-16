import docker
from models import LogSummary
from database import SessionLocal
from similarity_service import find_similar_error
from datetime import datetime
import threading

client = docker.from_env()

def classify_log(log):
    if "ERROR" in log.upper():
        return "error"
    elif "WARN" in log.upper() or "WARNING" in log.upper():
        return "warn"
    else:
        return "info"

import docker
from models import LogSummary
from database import SessionLocal
from similarity_service import find_similar_error
from datetime import datetime
import threading

client = docker.from_env()

# Buffer to store recent logs per container
log_buffers = {}

def classify_log(log):
    if "ERROR" in log.upper():
        return "error"
    elif "WARN" in log.upper() or "WARNING" in log.upper():
        return "warn"
    else:
        return "info"

def get_context(container_name, current_index):
    buffer = log_buffers.get(container_name, [])
    start = max(0, current_index - 5)
    end = min(len(buffer), current_index + 6)  # +6 to include current and 5 after
    context_lines = buffer[start:end]
    before = context_lines[:current_index - start] if current_index - start > 0 else []
    after = context_lines[current_index - start + 1:] if current_index - start + 1 < len(context_lines) else []
    return '\n'.join(before), '\n'.join(after)

def process_log(container_name, log_line):
    # Add to buffer
    if container_name not in log_buffers:
        log_buffers[container_name] = []
    log_buffers[container_name].append(log_line)
    # Keep only last 20 logs
    if len(log_buffers[container_name]) > 20:
        log_buffers[container_name].pop(0)

    log_type = classify_log(log_line)
    if log_type == "info":
        return  # Ignore INFO logs

    # Get context
    current_index = len(log_buffers[container_name]) - 1
    context_before, context_after = get_context(container_name, current_index)

    db = SessionLocal()
    try:
        app_name = container_name

        if log_type == "error":
            # Check for similar errors
            existing_errors = db.query(LogSummary).filter_by(application=app_name, log_type="error").all()
            similar = find_similar_error(log_line, existing_errors)
            if similar:
                similar.count += 1
                similar.last_seen = datetime.utcnow()
            else:
                new_error = LogSummary(
                    application=app_name,
                    log_type="error",
                    message=log_line,
                    count=1,
                    first_seen=datetime.utcnow(),
                    last_seen=datetime.utcnow(),
                    context_before=context_before,
                    context_after=context_after
                )
                db.add(new_error)
        elif log_type == "warn":
            # For warns, store each one or increment count if same message
            existing_warn = db.query(LogSummary).filter_by(application=app_name, log_type="warn", message=log_line).first()
            if existing_warn:
                existing_warn.count += 1
                existing_warn.last_seen = datetime.utcnow()
            else:
                new_warn = LogSummary(
                    application=app_name,
                    log_type="warn",
                    message=log_line,
                    count=1,
                    first_seen=datetime.utcnow(),
                    last_seen=datetime.utcnow(),
                    context_before=context_before,
                    context_after=context_after
                )
                db.add(new_warn)

        db.commit()
    except Exception as e:
        print(f"Error processing log: {e}")
        db.rollback()
    finally:
        db.close()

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
        thread = threading.Thread(target=read_container_logs, args=(container,), daemon=True)
        thread.start()
        threads.append(thread)
    # Threads are daemon, so they will exit when main process exits