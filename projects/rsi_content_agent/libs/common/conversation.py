"""Visible-message normalization. Never deserialize a stored tool call into execution."""
import hashlib
import re
from datetime import datetime, timezone

def digest(value: str) -> str:
    return hashlib.sha256(value.encode('utf-8')).hexdigest()[:24]

def stamp(value) -> str:
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value / 1000 if value > 1e11 else value, timezone.utc).isoformat()
    return str(value or '')

def visible_text(parts) -> str:
    if isinstance(parts, str):
        return parts
    if not isinstance(parts, list):
        return ''
    return '\n'.join(p.get('text', '') for p in parts if isinstance(p, dict) and p.get('type') in ('text', 'input_text', 'output_text') and isinstance(p.get('text'), str))

def automated_prompt(text: str) -> bool:
    return bool(re.search(r'请严格读取并执行\s+\S+/_internal/reviews/\S+\s+中的独立审稿任务|你已经读完所需材料和媒体|继续你作为同一位独立冷眼观众|你是一位独立冷眼观众|你是[^\n]{0,60}独立[^\n]{0,40}(审稿|审核|reviewer)', text)) or (
        bool(re.search(r'_internal[/\\]reviews[/\\]|\.audit[/\\](?:adhoc_agents|qc_reviews)', text)) and
        bool(re.search(r'独立审稿任务|严格\s*JSON|输出\s*JSON|审查派单', text)))

def clean_user(text: str) -> str:
    if text.lstrip().startswith(('# AGENTS.md instructions for ', '<environment_context>', '<permissions instructions>', '<skills_instructions>', '<system-reminder>', '<task-notification>', '<subagent_notification>')):
        return ''
    if automated_prompt(text):
        return ''
    text = re.sub(r'<(?:environment_context|system-reminder|INSTRUCTIONS|turn_aborted)>[\s\S]*?</(?:environment_context|system-reminder|INSTRUCTIONS|turn_aborted)>', '', text)
    return text.strip()

def redact(text: str) -> str:
    text = re.sub(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----[\s\S]*?-----END (?:RSA |EC |OPENSSH )?PRIVATE KEY-----', '[REDACTED PRIVATE KEY]', text)
    text = re.sub(r'(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+', 'Bearer [REDACTED]', text)
    text = re.sub(r'\bsk-[A-Za-z0-9_-]{16,}', '[REDACTED]', text)
    text = re.sub(r'''(?i)((?:["']?)(?:api[_-]?key|access[_-]?token|refresh[_-]?token|password|secret|authorization|cookie|密码|密钥)["']?\s*[=:：]\s*)(["'])([^\n]*?)\2''', lambda m: m[1] + m[2] + '[REDACTED]' + m[2], text)
    text = re.sub(r'(?i)((?:api[_-]?key|access[_-]?token|refresh[_-]?token|password|secret|authorization|cookie|密码|密钥)\s*[=:：]\s*)[^\s,;，；]+', r'\1[REDACTED]', text)
    text = re.sub(r'(?i)([?&](?:token|key|signature|sig)=)[^&\s]+', r'\1[REDACTED]', text)
    return text

def normalize(provider: str, record: dict) -> dict | None:
    if not isinstance(record, dict):
        return None
    role, text, native_id = '', '', ''
    if provider == 'codex':
        p = record.get('payload', {})
        if not isinstance(p, dict):
            return None
        if record.get('type') != 'response_item' or p.get('type') != 'message':
            return None
        role = p.get('role')
        if role not in ('user', 'assistant') or p.get('channel') in ('analysis', 'summary'):
            return None
        text = visible_text(p.get('content'))
        native_id = p.get('id') or ''
    else:
        if record.get('type') == 'turn.prompt' and record.get('origin', {}).get('kind') == 'user':
            role, text = 'user', visible_text(record.get('input'))
            native_id = record.get('promptId') or ''
        elif record.get('type') == 'context.append_loop_event':
            event = record.get('event', {})
            if event.get('type') != 'content.part':
                return None
            role, text = 'assistant', visible_text([event.get('part', {})])
            native_id = event.get('uuid') or ''
        else:
            return None
    if role == 'user':
        text = clean_user(text)
    if not text.strip():
        return None
    original_hash = hashlib.sha256(text.encode('utf-8')).hexdigest()
    clean = redact(text)
    return {'role': role, 'text': clean[:24000], 'truncated': len(clean) > 24000, 'redacted': clean != text,
            'original_sha256': original_hash, 'time': stamp(record.get('timestamp', record.get('time'))), 'native_id': native_id}

