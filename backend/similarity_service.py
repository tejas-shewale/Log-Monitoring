from rapidfuzz import fuzz 
import re
import hashlib # For generating deterministic fingerprints of normalized messages

SIMILARITY_THRESHOLD = 85  # Increased threshold for stricter matching


# NORMALIZATION

# Strips leading "2026-03-25 12:36:22 ERROR [logger] (thread) APPNAME - "
_LOG_PREFIX_RE = re.compile(
    r'^\s*'
    r'(?:\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?\s+)?'  # timestamp
    r'(?:ERROR|WARN(?:ING)?|INFO)\s+'                              # log level
    r'(?:\[.*?\]\s*)?'                                                 # [logger]  EG. [com.example.MyClass]
    r'(?:\(.*?\)\s*)?'                                                 # (thread) eg. (main), (http-nio-8080-exec-1)
    r'(?:[A-Z0-9_\-]+\s+-\s+)?',                                      # APPNAME -
    re.IGNORECASE
)

# Strips bare leading timestamp with no level
_TIMESTAMP_ONLY_RE = re.compile(
    r'^\s*\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?\s*'
)

_STACK_LINE_RE = re.compile(
    r'^\s*(?:at\s+\S|\tat\s+\S|Caused\s+[Bb]y\s*:|\.\.\.)'
)

# This regex is used to identify stack trace(eg. at com.example.MyClass.myMethod ) lines so that we can treat them differently during normalization.
def _is_stack_line(line):
    return bool(_STACK_LINE_RE.match(line)) 


def _strip_log_prefix(line):
    """Remove timestamp + level + logger + thread + appname prefix from a single line."""
    result = _LOG_PREFIX_RE.sub('', line)
    if result == line:
        # fallback: strip bare timestamp only
        result = _TIMESTAMP_ONLY_RE.sub('', line)
    return result.strip()


def _mask_datetimes_and_numbers(text):
    """
    Mask in correct order:
      1. Full ISO datetimes  →  <DATETIME>
      2. Remaining numbers   →  <NUM>
    Doing numbers first would break datetime masking.
    """
    # Mask specific pattern like :2442:stock_equity:ONE_MIN:RENKO:AIIL
    text = re.sub(r':\d+:', ':<NUM>:', text)
    text = re.sub(r':\d+$', ':<NUM>', text)
    
    # Mask full datetimes
    text = re.sub(
        r'\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?',
        '<DATETIME>',
        text
    )
    
    # Mask remaining numbers (but preserve Java class names like IndexOutOfBoundsException)
    # Don't mask numbers that are part of class names or method names
    text = re.sub(r'(?<![a-zA-Z_])\b\d+\b(?!\.)', '<NUM>', text)
    return text


def _mask_financial_symbols(text):
    """
    Mask only explicit financial symbol patterns (NSE:INFY, FUT RELIANCE, etc.).
    """
    # "NSE:INFY", "BSE-RELIANCE", "FUT TATAMOTORS" etc.
    text = re.sub(
        r'\b(FUT|NSE|BSE|EQ|STK)\s*[:\-]?\s*[A-Z0-9.\-]{1,20}\b',
        r'\1 <SYMBOL>',
        text,
        flags=re.IGNORECASE
    )
    # Stock symbols like INFY, RELIANCE, etc.
    text = re.sub(
        r'\b[A-Z]{2,6}\s+[A-Z]{2,10}\b',
        '<SYMBOL>',
        text
    )
    return text


def _normalize_exception_name(text):
    """Normalize exception names to generic forms."""
    # Map specific exceptions to their generic types
    exception_map = {
        r'NullPointerException': 'NullPointerException',
        r'IndexOutOfBoundsException': 'IndexOutOfBoundsException',
        r'ArrayIndexOutOfBoundsException': 'ArrayIndexOutOfBoundsException',
        r'IllegalArgumentException': 'IllegalArgumentException',
        r'ArithmeticException': 'ArithmeticException',
        r'TimeoutException': 'TimeoutException',
        r'SQLException': 'SQLException',
        r'LockException': 'LockException',
        r'SQLNonTransientConnectionException': 'SQLConnectionException',
    }
    
    for pattern, replacement in exception_map.items():
        text = re.sub(pattern, replacement, text)
    
    return text



def normalize_message(message):
    """
    Normalize a full multi-line error message for similarity comparison.
    Uses FULL error message including stack traces for better matching.
    """
    if not message:
        return ''

    # Keep ALL lines including stack traces for full context
    # This ensures that identical errors with full stack traces match properly
    cleaned_lines = []
    for line in message.splitlines():
        if not line.strip():
            continue
        
        # Remove log prefix but keep the actual error content
        cleaned = _strip_log_prefix(line)
        if cleaned:
            cleaned_lines.append(cleaned)
    
    # Join all lines with newlines to preserve structure
    normalized = '\n'.join(cleaned_lines)
    
    # Normalize exception names
    normalized = _normalize_exception_name(normalized)
    
    # Mask financial symbols
    normalized = _mask_financial_symbols(normalized)
    
    # Mask datetimes and numbers
    normalized = _mask_datetimes_and_numbers(normalized)
    
    # Normalize file paths and line numbers
    normalized = re.sub(r'\([A-Za-z]+\.java:\d+\)', '(ClassName.java:<NUM>)', normalized)
    
    # Collapse multiple spaces
    normalized = re.sub(r'\s+', ' ', normalized).strip()
    
    return normalized.lower()


def compute_error_fingerprint(message):
    """Deterministic fingerprint for normalized messages to avoid duplicate groups."""
    if not message:
        return None

    normalized = normalize_message(message)
    if not normalized:
        return None

    return hashlib.sha256(normalized.encode('utf-8')).hexdigest()


def extract_core_error_signature(message):
    """
    Extract the core error signature (exception type + key message) for fast matching.
    """
    if not message:
        return ''
    
    lines = message.splitlines()
    core_parts = []
    
    for line in lines:
        cleaned = _strip_log_prefix(line)
        if not cleaned:
            continue
        
        # Look for exception type
        if any(x in cleaned for x in ['Exception', 'Error', 'Failed']):
            # Remove stack trace indicators
            if not cleaned.startswith('at ') and not cleaned.startswith('Caused by:'):
                core_parts.append(cleaned)
    
    result = ' '.join(core_parts[:3])  # Take first 3 meaningful lines
    result = _normalize_exception_name(result)
    result = _mask_datetimes_and_numbers(result)
    result = re.sub(r'\s+', ' ', result).strip()
    
    return result.lower()


# ============================================================
# SIMILARITY CHECKS
# ============================================================

def are_similar(msg1, msg2):
    """
    Return True if two error messages are similar enough to be the same error type.
    Uses full error messages for comparison.
    """
    if not msg1 or not msg2:
        return False
    
    # Fast path: check if they're exactly the same after basic cleaning
    n1_full = normalize_message(msg1)
    n2_full = normalize_message(msg2)
    
    if n1_full == n2_full:
        return True
    
    # Check core error signatures first (fast)
    sig1 = extract_core_error_signature(msg1)
    sig2 = extract_core_error_signature(msg2)
    
    if sig1 and sig2 and (sig1 == sig2 or fuzz.ratio(sig1, sig2) >= 90):
        return True
    
    # Full comparison using normalized messages
    score = fuzz.ratio(n1_full, n2_full)
    token_score = fuzz.token_sort_ratio(n1_full, n2_full)
    
    # Higher threshold for full message matching
    if max(score, token_score) >= SIMILARITY_THRESHOLD:
        return True
    
    # For stack traces, also check partial ratio on the exception part
    # Split into exception message and stack trace
    lines1 = n1_full.split('\n')
    lines2 = n2_full.split('\n')
    
    if lines1 and lines2:
        # Compare just the exception message (first non-stack line)
        exc1 = lines1[0] if lines1 else ''
        exc2 = lines2[0] if lines2 else ''
        
        if exc1 and exc2 and fuzz.partial_ratio(exc1, exc2) >= 95:
            return True
    
    return False


def _are_similar_normalized(n1, n2, original1, original2):
    """Same logic as are_similar() but accepts pre-normalized strings."""
    if n1 == n2:
        return True
    
    # Use the original messages for core signature extraction
    sig1 = extract_core_error_signature(original1)
    sig2 = extract_core_error_signature(original2)
    
    if sig1 and sig2 and (sig1 == sig2 or fuzz.ratio(sig1, sig2) >= 90):
        return True
    
    score = fuzz.ratio(n1, n2)
    token_score = fuzz.token_sort_ratio(n1, n2)
    
    if max(score, token_score) >= SIMILARITY_THRESHOLD:
        return True
    
    return False


# ============================================================
# PUBLIC API
# ============================================================

def find_similar_error(new_error, existing_errors):
    """
    Find the first existing error document similar to new_error.
    Called at write time to decide increment vs. new insert.
    """
    if not new_error or not existing_errors:
        return None

    new_norm = normalize_message(new_error)
    new_sig = extract_core_error_signature(new_error)

    for err in existing_errors:
        existing_msg = err.get('message', '')
        existing_norm = normalize_message(existing_msg)

        # Strong exact normalized match first
        if new_norm and existing_norm and new_norm == existing_norm:
            return err

        # Core signature match
        existing_sig = extract_core_error_signature(existing_msg)
        if new_sig and existing_sig:
            if new_sig == existing_sig or fuzz.ratio(new_sig, existing_sig) >= 90:
                return err

        # Fallback to fuzzy similarity using normalized string logic
        if _are_similar_normalized(new_norm, existing_norm, new_error, existing_msg):
            return err

    return None


def find_similar_errors(reference_message, existing_errors):
    """
    Return all error documents similar to reference_message, sorted by score desc.
    """
    ref_norm = normalize_message(reference_message)
    similar = []
    
    for err in existing_errors:
        msg = err.get('message', '')
        if are_similar(reference_message, msg):
            score = fuzz.ratio(ref_norm, normalize_message(msg))
            similar.append({
                'id': str(err['_id']),
                'message': msg,
                'count': err.get('count', 0),
                'context_before': err.get('context_before', ''),
                'context_after': err.get('context_after', ''),
                'score': score,
            })
    
    similar.sort(key=lambda x: x['score'], reverse=True)
    return similar


# ============================================================
# MERGE HELPERS
# ============================================================

def _merge_exact_normalized(error_rows):
    """Fast O(n) grouping by exact normalized text."""
    grouped_map = {}
    for err in error_rows:
        normalized = normalize_message(err.get('message', ''))
        if normalized in grouped_map:
            entry = grouped_map[normalized]
            entry['count'] += err.get('count', 1)
            entry['ids'].append(str(err['_id']))
        else:
            grouped_map[normalized] = {
                'ids': [str(err['_id'])],
                'id': str(err['_id']),
                'message': err.get('message', ''),
                'normalized_message': normalized,
                'count': err.get('count', 1),
                'context_before': err.get('context_before', ''),
                'context_after': err.get('context_after', ''),
            }
    return list(grouped_map.values())


def merge_similar_error_rows(error_rows):
    """
    Group error rows by similarity.
    If errors are similar, they are merged into a single type with accumulated count.
    """
    if len(error_rows) > 100:
        return _merge_exact_normalized(error_rows)
    
    grouped = []
    for err in error_rows:
        err_norm = normalize_message(err.get('message', ''))
        err_count = err.get('count', 1)
        matched = None
        
        for group in grouped:
            if _are_similar_normalized(
                err_norm,
                group['normalized_message'],
                err.get('message', ''),
                group['message']
            ):
                matched = group
                break
        
        if matched:
            # CRITICAL FIX: Increment count, don't create new type
            matched['count'] += err_count
            matched['ids'].append(str(err['_id']))
        else:
            # Create new type only when no similar error found
            grouped.append({
                'ids': [str(err['_id'])],
                'id': str(err['_id']),
                'message': err.get('message', ''),
                'normalized_message': err_norm,
                'count': err_count,
                'context_before': err.get('context_before', ''),
                'context_after': err.get('context_after', ''),
            })
    
    return grouped


def merge_new_error_into_groups(new_error, existing_groups):
    """
    Merge a single new error into existing groups, properly incrementing counts.
    This should be called when inserting/updating errors.
    """
    if not existing_groups:
        return [{
            'ids': [str(new_error.get('_id', ''))],
            'id': str(new_error.get('_id', '')),
            'message': new_error.get('message', ''),
            'normalized_message': normalize_message(new_error.get('message', '')),
            'count': new_error.get('count', 1),
            'context_before': new_error.get('context_before', ''),
            'context_after': new_error.get('context_after', ''),
        }]
    
    new_norm = normalize_message(new_error.get('message', ''))
    new_count = new_error.get('count', 1)
    
    for group in existing_groups:
        if _are_similar_normalized(
            new_norm,
            group['normalized_message'],
            new_error.get('message', ''),
            group['message']
        ):
            # Found similar error - increment count
            group['count'] += new_count
            group['ids'].append(str(new_error.get('_id', '')))
            return existing_groups
    
    # No similar error found - add as new type
    existing_groups.append({
        'ids': [str(new_error.get('_id', ''))],
        'id': str(new_error.get('_id', '')),
        'message': new_error.get('message', ''),
        'normalized_message': new_norm,
        'count': new_count,
        'context_before': new_error.get('context_before', ''),
        'context_after': new_error.get('context_after', ''),
    })
    
    return existing_groups