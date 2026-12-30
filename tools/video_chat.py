"""Authorize one frozen video review from a real, explicit turn in the current chat."""
from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import video_review as review
from projects.rsi_content_agent.libs.infrastructure.readers.conversation__reader import ConversationReader

BASE = 'http://127.0.0.1:8766'
# Whole utterance only. A quote, rule, conditional, question or partial scope isn't authorization.
COMMAND = re.compile(
    r'(?:(?:好(?:的)?|可以|没问题|确认|同意)[，,。！! ]*)?'
    r'(?:(?:我)?(?:[在再]这里|在对话里|在聊天里)(?:跟你)?(?:说|确认)(?:也算|就算|等于)(?:点击|确认)[，, ]+)?'
    r'(?:请|麻烦)?你?(?:帮我|给我)?'
    r'(?:(?:现在|马上|立即|直接|开始|正式|重新|按清单|按这个版本|按这版|按这批|确认|可以)[，, ]*){0,3}'
    r'出片(?:吧|啊)?[。！! ]*'
)
# An interrupted submission may be continued through a status report or a change
# to the authorization procedure. Never look past a creative change or withdrawal.
FOLLOWUP = re.compile(
    r'(?:点击了?|点过了?)[，, ]*(?:没效果|没反应|没动静|没有反应|无响应)[。！!]?'
    r'|(?:把|将)?(?:出片|授权|确认)?流程改成(?:我|用户)?(?:明确|explicit)?(?:在这里|在对话里|在聊天里)?(?:ask|要求|授权|说出片)'
    r'[，, ]*(?:不用|无需)(?:非|再)?点击(?:button|按钮)[，, ]*(?:但)?必须(?:需要)?(?:我|用户)?(?:明确|explicit|explict)说出片[。！!]?',
    re.I,
)
LINK = re.compile(r'http://127\.0\.0\.1:8766/video-review/(?:episodes/[\w-]+/ep\d+#queue|[a-f0-9]{32})(?![\w/-])')


def active_thread():
    provider, session = ('kimi', os.environ.get('KIMI_CODE_SESSION_ID'))
    if not session:
        provider, session = 'codex', os.environ.get('CODEX_THREAD_ID')
    if not session:
        raise ValueError('没有可核验的当前聊天会话')
    return provider, session


def messages(provider, session):
    if not re.fullmatch(r'[\w-]{1,128}', session):
        raise ValueError('会话编号无效')
    reader = ConversationReader(review.ROOT, Path.home()/'.codex', Path.home()/'.kimi')
    if provider == 'codex':
        area = reader.codex / 'sessions'
        choices = area.rglob('rollout-*-' + session + '.jsonl')
    elif provider == 'kimi':
        area = reader.kimi / 'sessions'
        choices = area.glob('*/session_' + session.removeprefix('session_') + '/agents/main/wire.jsonl')
    else:
        raise ValueError('未知会话来源')
    paths = [p for p in choices if p.resolve().is_relative_to(area.resolve())]
    if len(paths) != 1:
        raise ValueError('未唯一定位当前会话')
    source = reader._descriptor(provider, paths[0])
    meta = reader.identify(source)
    if meta['status'] != 'ready' or meta['native_session'] not in (session, 'session_' + session):
        raise ValueError('不是本项目主会话')
    source.update(meta)
    offset = 0
    while True:
        chunk = reader.read_batch(source, offset)
        if chunk['errors'] or chunk['partial']:
            raise ValueError('会话记录不完整，请等写入完成')
        yield from chunk['messages']
        if not chunk['more']:
            break
        offset = chunk['offset']


# A second, explicit retake instruction can confirm a prior generation order.
# Both turns are required. A generic assent cannot confirm a billable request.
RETAKE = re.compile(r'(?:好(?:的)?[，,。!！ ]*)?(?:请|麻烦)?你?(?:现在|直接|按这批)?重拍(?:吧)?[。!！ ]*')


def retake_order(turn, created):
    if (turn is None or turn['redacted'] or turn['truncated'] or not turn.get('time')
            or not 0 <= (created - datetime.fromisoformat(turn['time'])).total_seconds() <= 3600):
        return None
    text = turn['text'].strip()
    if (len(text) > 160 or text.count('出片') != 1
            or re.search(r'[?？“”「」"：:\n]|取消|暂停|先别|暂不|不出|不要出|别出|等我|等到|先等|如果|假如|再说|之后|是否|怎么|说出片|举例|例如|授权|点击|按钮|确认后|可以吗|不要再|不要重|暂缓|等下|先不|不用|无需|改天|再决定', text)):
        return None
    clauses = re.split('[，,。！!]', text)
    if not any(re.fullmatch(r'(?:请|麻烦)?你?(?:按(?:照)?这(?:个|版|批|份清单))?(?:直接|现在)?(?:再|重新)出片(?:一下|吧)?', part.strip())
               for part in clauses):
        return None
    return dict(message_id=turn['id'], message_time=turn['time'], quote=text, session=turn['session_id'])


def find_approval(batch, record, turns, *, resume=False):
    created = datetime.fromisoformat(record['created'])
    allowed = {BASE + '/video-review/' + batch}
    if 'episode' in record:
        allowed.add(BASE + '/video-review/episodes/' + '/'.join(record['episode']['key']) + '#queue')
    shown = approval = previous = order = None
    for turn in turns:
        if not turn.get('time') or datetime.fromisoformat(turn['time']) <= created:
            if turn['role'] == 'user':
                previous = turn
            elif turn['role'] == 'assistant' and LINK.search(turn['text']):
                previous = None
            continue
        text = turn['text'].strip()
        if turn['role'] == 'assistant':
            links = set(LINK.findall(text))
            if links or '/video-review/' in text:
                if not links or not links <= allowed or turn['truncated']:
                    shown = approval = previous = order = None
                else:
                    shown = turn['id']
                    if ('episode' in record and not resume and not turn['redacted']
                            and BASE + '/video-review/' + batch in links):
                        order = retake_order(previous, created)
                    previous = None
            continue
        if turn['role'] != 'user':
            continue
        previous = None
        paired = (order and order['session'] == turn['session_id'] and RETAKE.fullmatch(text)
                  and 0 <= (datetime.fromisoformat(turn['time']) - created).total_seconds() <= 3600)
        if not shown or turn['redacted'] or turn['truncated']:
            shown = approval = None
        elif COMMAND.fullmatch(text) or paired:
            approval = dict(channel='chat', session=turn['session_id'], message_id=turn['id'],
                            message_time=turn['time'], quote=text, shown=shown,
                            batch=batch, digest=review.fingerprint(record))
            if paired:
                approval['order'] = order
        elif not resume or not FOLLOWUP.fullmatch(text):
            approval = None
        order = None
    if not approval:
        raise ValueError('当前清单未在本会话展示，或没有明确的「出片」指令。不能凭同意、提问、历史授权或流程讨论提交。')
    return approval


def check(batch, provider, session, resume=False):
    from tools.scene_review import active
    record = review.load(batch)
    folder = review.QUEUE / batch
    if resume and (not (folder/'clicked.json').is_file() or (folder/'recovery.json').exists()):
        raise ValueError('本批不满足上传恢复条件')
    if not resume and (folder/'clicked.json').exists():
        raise FileExistsError('已确认，只查回执')
    if review.needs_usage(record['plan']):
        raise ValueError('旧清单只读，请核准素材用途后重新送审')
    if not review.current(batch, record['plan']) or (not resume and not active(batch, record)):
        raise ValueError('清单已过期')
    proof = find_approval(batch, record, messages(provider, session), resume=resume)
    proof['resume'] = resume
    return proof


def issue(batch, approval):
    nonce = secrets.token_hex(32)
    path = review.QUEUE / batch / ('chat-' + review.fingerprint(nonce) + '.tmp')
    with path.open('x', encoding='utf8') as f:
        json.dump(dict(expires=time.time()+90, approval=approval), f, ensure_ascii=False)
    return nonce, path


def accept(batch, nonce):
    if not re.fullmatch('[a-f0-9]{32}', batch) or not re.fullmatch('[a-f0-9]{64}', nonce):
        raise ValueError('授权格式无效')
    path = review.QUEUE / batch / ('chat-' + review.fingerprint(nonce) + '.tmp')
    item = json.loads(path.read_bytes())
    path.unlink()
    if item['expires'] < time.time():
        raise ValueError('授权已失效')
    approval = item['approval']
    if not isinstance(approval.get('session'), str) or ':' not in approval['session']:
        raise ValueError('聊天会话来源无效')
    if approval != check(batch, *approval['session'].split(':', 1), resume=approval['resume']):
        raise ValueError('聊天授权或清单发生变化')
    return approval


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('batch')
    parser.add_argument('--submit', action='store_true', help='只提交当前会话已明确授权的该批清单')
    parser.add_argument('--resume-upload', action='store_true', help='仅限核实过的上传失败，原批次只恢复一次')
    args = parser.parse_args()
    batch = args.batch
    receipt = BASE + '/video-review/' + batch
    try:
        approval = check(batch, *active_thread(), resume=args.resume_upload)
    except FileExistsError:
        print('已确认，请核对原批回执', receipt)
        return
    print('已核对', approval['message_time'], approval['quote'], approval['digest'][:12])
    if not args.submit:
        print('仅检查，未提交')
        return
    nonce, path = issue(batch, approval)
    try:
        req = urllib.request.Request(BASE+'/api/video-review/chat/'+batch, data=nonce.encode('ascii'),
                                     headers={'Origin':BASE,'Content-Type':'text/plain'})
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=120) as response:
            print(response.status, response.read().decode(),receipt)
    finally:
        path.unlink(missing_ok=True)


if __name__ == '__main__':
    main()

