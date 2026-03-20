from rapidfuzz import fuzz
import re

SIMILARITY_THRESHOLD = 88


def _mask_stock_symbols(message):
    # Replace common stock symbol patterns with a neutral token so symbol differences
    # do not prevent error grouping.
    message = re.sub(r'\b(FUT|NSE|BSE)\s*[:\-]?\s*([A-Z0-9\.\-]{1,20})\b', r'\1 <SYMBOL>', message, flags=re.IGNORECASE)
    message = re.sub(r'\b(symbol|ticker|stock)\s*(?:name)?\s*[:\-]?\s*([A-Z0-9\.\-]{1,20})\b', r'\1 <SYMBOL>', message, flags=re.IGNORECASE)

    # replace uppercase-like tokens that are likely symbols, but avoid special words
    def _replace_token(m):
        token = m.group(0)
        if token.upper() in {
            'ERROR', 'WARN', 'WARNING', 'INFO', 'EXCEPTION', 'FATAL', 'DEBUG',
            'NSE', 'BSE', 'FUT', 'EQ', 'STK'
        }:
            return token
        return '<SYMBOL>'

    message = re.sub(r'\b[A-Z0-9]{2,8}\b', _replace_token, message)
    return message


def _mask_numbers(message):
    # Replace numeric IDs and values that should not change similarity.
    message = re.sub(r'\b\d{1,20}\b', '<NUM>', message)
    message = re.sub(r'\b\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?\b', '<DATETIME>', message)
    return message


def extract_root_error(message):
    if not message:
        return ''
    lines = [l.strip() for l in message.splitlines() if l.strip()]
    for line in lines:
        if line.startswith('at ') or line.startswith('\tat ') or line.startswith('Caused by') or line.startswith('....'):
            continue
        # strip timestamp prefix if any
        cleaned = re.sub(r'^\s*\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?\s*', '', line)
        return cleaned.strip().lower()
    return ''


def normalize_message(message):
    if not message:
        return ''
    # remove leading timestamp-like data e.g. 2026-03-17 10:35:34
    normalized = re.sub(r'^\s*\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?\s*', '', message)

    # strip stack trace lines so only root error and exception are compared
    normalized_lines = []
    for line in normalized.splitlines():
        stripped = line.strip()
        if stripped.startswith('at ') or stripped.startswith('Caused by') or stripped.startswith('....') or stripped.startswith('\tat '):
            continue
        normalized_lines.append(line)
    normalized = '\n'.join(normalized_lines)

    normalized = _mask_stock_symbols(normalized)
    normalized = _mask_numbers(normalized)
    # trim, reduce whitespace
    normalized = re.sub(r'\s+', ' ', normalized).strip()
    return normalized.lower()


def are_similar(msg1, msg2):
    n1 = normalize_message(msg1)
    n2 = normalize_message(msg2)
    score = fuzz.ratio(n1, n2)
    token_score = fuzz.token_sort_ratio(n1, n2)
    partial_score = fuzz.partial_ratio(n1, n2)

    if max(score, token_score) >= SIMILARITY_THRESHOLD or partial_score >= SIMILARITY_THRESHOLD:
        return True

    # fallback: root text equivalence from message lines (covers line-split or truncated differs)
    root1 = extract_root_error(msg1)
    root2 = extract_root_error(msg2)
    if root1 and root2 and (root1 == root2 or root1 in root2 or root2 in root1):
        return True

    return False


def find_similar_error(new_error, existing_errors):
    for err in existing_errors:
        if are_similar(new_error, err.message):
            return err
    return None


def find_similar_errors(reference_message, existing_errors):
    """Return all errors similar to a reference log message."""
    similar = []
    ref = normalize_message(reference_message)
    for err in existing_errors:
        score = fuzz.ratio(ref, normalize_message(err.message))
        if score >= SIMILARITY_THRESHOLD:
            similar.append({
                'id': err.id,
                'message': err.message,
                'count': err.count,
                'context_before': err.context_before,
                'context_after': err.context_after,
                'score': score,
            })
    similar.sort(key=lambda x: x['score'], reverse=True)
    return similar


def _merge_exact_normalized(error_rows):
    """Fast fallback grouping by exact normalized text for large result sets."""
    grouped_map = {}
    for err in error_rows:
        normalized = normalize_message(err.message)
        if normalized in grouped_map:
            entry = grouped_map[normalized]
            entry['count'] += err.count
            entry['context_before'] = entry.get('context_before') or err.context_before
            entry['context_after'] = entry.get('context_after') or err.context_after
            entry['ids'].append(err.id)
        else:
            grouped_map[normalized] = {
                'ids': [err.id],
                'id': err.id,
                'message': err.message,
                'normalized_message': normalized,
                'count': err.count,
                'context_before': err.context_before,
                'context_after': err.context_after,
            }
    return list(grouped_map.values())


def _are_similar_normalized(n1, n2, original1, original2):
    """Compare two already-normalized messages with fallback root error checks."""
    score = fuzz.ratio(n1, n2)
    token_score = fuzz.token_sort_ratio(n1, n2)
    partial_score = fuzz.partial_ratio(n1, n2)

    if max(score, token_score) >= SIMILARITY_THRESHOLD or partial_score >= SIMILARITY_THRESHOLD:
        return True

    root1 = extract_root_error(original1)
    root2 = extract_root_error(original2)
    if root1 and root2 and (root1 == root2 or root1 in root2 or root2 in root1):
        return True

    return False


def merge_similar_error_rows(error_rows):
    # Use fast exact normalized grouping for medium-to-large datasets to avoid
    # quadratic-time fuzzy computation on hundreds of messages.
    if len(error_rows) > 100:
        return _merge_exact_normalized(error_rows)

    grouped = []
    for err in error_rows:
        err_norm = normalize_message(err.message)
        matched = None
        for group in grouped:
            if _are_similar_normalized(err_norm, group['normalized_message'], err.message, group['message']):
                matched = group
                break
        if matched:
            matched['count'] += err.count
            matched['context_before'] = matched.get('context_before') or err.context_before
            matched['context_after'] = matched.get('context_after') or err.context_after
            matched['ids'].append(err.id)
        else:
            grouped.append({
                'ids': [err.id],
                'id': err.id,
                'message': err.message,
                'normalized_message': err_norm,
                'count': err.count,
                'context_before': err.context_before,
                'context_after': err.context_after,
            })
    return grouped

