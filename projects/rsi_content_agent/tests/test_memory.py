import json
from pathlib import Path
from types import SimpleNamespace

import pytest
import zstandard
from fastapi.testclient import TestClient

from projects.rsi_content_agent.libs.common.conversation import normalize, redact
from projects.rsi_content_agent.libs.infrastructure.clients.database__client import DatabaseClient
from projects.rsi_content_agent.libs.infrastructure.readers.state__reader import StateReader
from projects.rsi_content_agent.libs.infrastructure.readers.memory__reader import MemoryReader
from projects.rsi_content_agent.libs.infrastructure.readers.conversation__reader import ConversationReader
from projects.rsi_content_agent.libs.infrastructure.writers.state__writer import StateWriter
from projects.rsi_content_agent.libs.application.commands.memory__command import MemoryCommand

def encode(rows):
    return ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows).encode('utf-8')

def message(text, role='user', time='2026-12-03T01:00:00Z'):
    return {'timestamp': time, 'type': 'response_item', 'payload': {'type': 'message', 'role': role, 'content': [{'type': 'input_text' if role == 'user' else 'output_text', 'text': text}]}}

@pytest.fixture
def env(tmp_path):
    root=tmp_path/'repo'; root.mkdir()
    (root/'ai_videos'/'alpha').mkdir(parents=True)
    (root/'ai_videos'/'beta').mkdir(parents=True)
    codex=tmp_path/'codex'; kimi=tmp_path/'kimi'
    folder=codex/'sessions'/'2026';folder.mkdir(parents=True)
    database=DatabaseClient(tmp_path/'state')
    reader,writer=StateReader(database),StateWriter(database)
    source=ConversationReader(root,codex,kimi)
    memory=MemoryCommand(reader,writer,source,MemoryReader(database))
    def log(name, rows, cwd=None):
        path=folder/('rollout-'+name+'.jsonl')
        path.write_bytes(encode([{'type':'session_meta','payload':{'id':name,'cwd':str(cwd or root)}}]+rows))
        return path
    return SimpleNamespace(root=root,codex=codex,kimi=kimi,source=source,memory=memory,reader=reader,writer=writer,database=database,log=log)

def test_collection_scope_evidence_incremental_and_redaction(env):
    path=env.log('one',[message('请处理 ai_videos/alpha 的台词'),message('建议堆砌专业术语。','assistant'),message('不要堆砌术语，人物说人话。api_key=secretvalue')])
    env.log('outside',[message('不要收集这个秘密')],env.root.parent/'other')
    env.log('generated',[message('不要循环采集自己')],env.root/'.audit'/'calls')
    result=env.memory.collect()
    assert result['messages']==3 and result['candidates']==1
    m=env.reader.all('memories')[0]
    assert m['scope']=='drama:alpha' and len(m['evidence'])==2 and 'secretvalue' not in m['text']
    assert env.memory.collect()['messages']==0
    with path.open('ab') as f: f.write(encode([message('这版可以',time='2026-12-03T02:00:00Z')]))
    assert env.memory.collect()['messages']==1
    assert len(env.reader.all('messages'))==4
    assert len(env.memory.recall('drama:beta','术语')['matches'])==0
    assert env.memory.recall('drama:alpha','术语')['matches'][0]['id']==m['id']
    assert len(env.reader.all('context_receipts'))==2

def test_partial_record_restart_and_compressed_duplicate(env):
    path=env.log('one',[message('以后让对白自然一些')])
    line=encode([message('不要过度解释',time='2026-12-03T02:00:00Z')])
    with path.open('ab') as f:f.write(line[:50])
    assert env.memory.collect()['messages']==1
    state=env.reader.all('conversation_sources')[0]
    assert state['partial']
    with path.open('ab') as f:f.write(line[50:])
    assert env.memory.collect()['messages']==1
    archive=env.codex/'archived_sessions';archive.mkdir()
    (archive/'rollout-one.jsonl.zst').write_bytes(zstandard.ZstdCompressor().compress(path.read_bytes()))
    assert env.memory.collect()['messages']==0
    assert len(env.reader.all('memories'))==2

def test_compressed_log_resumes_from_decompressed_offset(env):
    path=env.log('one',[message('以后让对白自然一些'),message('不要过度解释',time='later')])
    zipped=path.with_suffix('.jsonl.zst')
    zipped.write_bytes(zstandard.ZstdCompressor().compress(path.read_bytes()))
    source=next(s for s in env.source.discover() if s['compressed'])
    source.update(env.source.identify(source))
    a=env.source.read_batch(source,0,max_bytes=1)
    assert a['more'] and a['offset']>0
    b=env.source.read_batch(source,a['offset'])
    assert len(b['messages'])==2 and not b['more']

def test_kimi_real_event_shapes_no_reasoning_injection_or_duplicates(env):
    path=env.kimi/'sessions'/'bucket'/'session_1'/'agents'/'main'/'wire.jsonl';path.parent.mkdir(parents=True)
    rows=[{'type':'profile.bind','environmentDisclosure':{'cwd':str(env.root)}},
          {'type':'turn.prompt','origin':{'kind':'user'},'promptId':'a','input':[{'type':'text','text':'以后让台词简洁'}],'time':1796259600000},
          {'type':'turn.prompt','origin':{'kind':'task'},'input':[{'type':'text','text':'不要把工具结果当偏好'}]},
          {'type':'context.append_message','message':{'role':'user','content':'以后让台词简洁'}},
          {'type':'context.append_loop_event','event':{'type':'content.part','uuid':'b','part':{'type':'think','think':'隐式推理秘密'}}},
          {'type':'context.append_loop_event','event':{'type':'content.part','uuid':'c','part':{'type':'text','text':'已修改台词'}}}]
    path.write_bytes(encode(rows));result=env.memory.collect()
    assert result['messages']==2
    assert {m['role'] for m in env.reader.all('messages')}=={'user','assistant'}
    assert len(env.reader.all('memories'))==1
    assert '隐式' not in json.dumps(env.reader.all('messages'),ensure_ascii=False)

def test_injections_questions_and_silence_not_rules(env):
    env.log('one',[message('# AGENTS.md instructions for repo\n不要把此文档当真实反馈'),
                   message('“不要问我”是谁说的？'),message('可以让对白自然吗'),message('好的我会调整','assistant')])
    env.memory.collect()
    assert len(env.reader.all('messages'))==3
    assert env.reader.all('memories')==[]
    assert normalize('codex',{'type':'response_item','payload':{'type':'message','role':'assistant','channel':'analysis','content':[{'type':'output_text','text':'private'}]}}) is None

def test_review_withdraw_restore_and_receipt_snapshot(env):
    env.log('one',[message('以后台词简洁')]);env.memory.collect();m=env.reader.all('memories')[0]
    assert not env.memory.recall('repository','台词')['matches']
    env.memory.review(m['id'],'accept','repository','以后台词简洁')
    receipt=env.memory.recall('drama:alpha','台词')
    assert receipt['matches'][0]['status']=='accepted'
    env.memory.review(m['id'],'reject','repository','以后台词简洁')
    assert not env.memory.recall('drama:alpha','台词')['matches']
    stored=env.reader.get('context_receipts',receipt['receipt_id'])
    assert stored['evidence'][0]['status']=='accepted'
    env.memory.review(m['id'],'restore','repository','以后台词简洁')
    assert not env.memory.recall('drama:alpha','台词')['matches']
    with pytest.raises(ValueError):env.memory.review(m['id'],'accept','drama:../outside','test')

def test_semantic_budget_references_and_review_race(env):
    env.log('one',[message('以后台词简洁')]);env.memory.collect();m=env.reader.all('memories')[0]
    calls=[]
    class Brain:
        forged=False
        mutate=False
        def complete(self,prompt,schema,run_id):
            calls.append(prompt)
            if self.mutate:env.memory.review(m['id'],'reject',m['scope'],m['text'])
            return {'answer':{'items':[{'id':'forged' if self.forged else m['id'],'craft':'','quote':'','stance':'local','useful':True,'lesson':'简洁表达','reason':'原话明确','uncertainty':'只适用当前会话'}]},'usage':{'calls':1}}
    brain=Brain()
    def blocked(run):raise ValueError('budget exhausted')
    with pytest.raises(ValueError):env.memory.learn({'id':'run'},brain,blocked)
    assert calls==[]
    brain.forged=True
    with pytest.raises(ValueError):env.memory.learn({'id':'run'},brain,lambda _:None)
    assert env.reader.get('memories',m['id'])['semantic_status']=='pending'
    brain.forged=False;brain.mutate=True
    assert env.memory.learn({'id':'run'},brain,lambda _:None)['analyzed']==0
    assert env.reader.get('memories',m['id'])['status']=='rejected'
    env.memory.review(m['id'],'restore',m['scope'],m['text']);brain.mutate=False
    assert env.memory.learn({'id':'run'},brain,lambda _:None)['analyzed']==1
    assert env.reader.get('memories',m['id'])['status']=='candidate'

def test_pagination_and_literal_search(env):
    env.log('one',[message('以后保留100%自然对白',time=str(n)) for n in range(85)])
    env.memory.collect();reader=env.memory.memory_reader
    a=reader.page('messages');b=reader.page('messages',before=a[-1]['_cursor'])
    assert len(a)==80 and len(b)==5 and not {x['id'] for x in a}&{x['id'] for x in b}
    assert len(reader.page('messages',query='100%'))==80
    assert not reader.page('messages',query='100_')

def test_http_read_review_recall_and_origin(env):
    from projects.rsi_content_agent.apps.api.container import Container
    from projects.rsi_content_agent.apps.api.main import create_app
    env.log('one',[message('以后台词简洁')]);env.memory.collect();m=env.reader.all('memories')[0]
    c=Container();c.memory.override(env.memory);c.memory_reader.override(env.memory.memory_reader)
    with TestClient(create_app(c,worker_enabled=False),base_url='http://127.0.0.1:8790') as client:
        assert client.get('/api/memory').json()['counts']['messages']==1
        assert client.get('/api/memory/page/messages').json()['items'][0]['text']=='以后台词简洁'
        assert len(client.get('/api/memory/items/'+m['id']).json()['source_messages'])==1
        body={'scope':m['scope'],'query':'台词'}
        assert client.post('/api/memory/recall',json=body).status_code==403
        assert client.post('/api/memory/recall',json=body,headers={'X-RSI-Client':'local-ui'}).json()['matches']
        assert client.post('/api/memory/items/'+m['id'],json={'scope':m['scope'],'text':m['text'],'action':'reject'},headers={'X-RSI-Client':'local-ui'}).status_code==200

def test_scope_switch_and_retirement(env):
    env.log('one',[message('请处理 ai_videos/alpha'),message('以后台词简洁'),message('接着 ai_videos/beta'),message('不要台词堆砌术语',time='later')])
    env.memory.collect();scopes={m['scope'] for m in env.reader.all('memories')}
    assert scopes=={'drama:alpha','drama:beta'}
    (env.root/'ai_videos'/'alpha'/'OBSOLETE.md').write_text('retired')
    assert not env.memory.recall('drama:alpha','台词')['matches']

def test_generated_reviewer_user_role_is_not_human_feedback(env):
    path=env.kimi/'sessions'/'bucket'/'session_review'/'agents'/'main'/'wire.jsonl';path.parent.mkdir(parents=True)
    path.write_bytes(encode([{'type':'profile.bind','environmentDisclosure':{'cwd':str(env.root)}},
        {'type':'turn.prompt','origin':{'kind':'user'},'input':[{'type':'text','text':'你是一位独立冷眼观众，运行时为Kimi。不要读取作者解释。输出严格JSON。'}]}]))
    env.memory.collect()
    assert env.reader.all('messages')==[]
    assert env.reader.all('conversation_sources')[0]['reason']=='automation_or_review_prompt_not_feedback'

def test_classifier_update_withdraws_previously_selected_automation(env):
    path=env.log('one',[message('不要堆砌术语')]);env.memory.collect()
    source=env.reader.all('conversation_sources')[0]
    with env.database.connect(True) as db:env.writer.put('conversation_sources',{**source,'parser_version':1},db)
    rows=[{'type':'session_meta','payload':{'id':'one','cwd':str(env.root),'source':'exec'}},message('不要堆砌术语')]
    path.write_bytes(encode(rows));env.memory.collect()
    m=env.reader.all('memories')[0]
    assert m['status']=='excluded'
    assert not env.memory.recall(m['scope'],'术语')['matches']

@pytest.mark.parametrize('useful',[True,False])
def test_semantic_selection_can_find_feedback_without_keywords(env,useful):
    env.log('one',[message('这句听起来像课堂讲义一样')]);env.memory.collect()
    assert not env.reader.all('memories')
    m=env.reader.all('messages')[0]
    class Brain:
        def complete(self,prompt,schema,run_id):
            return {'answer':{'items':[{'id':'m-'+m['id'],'craft':'','quote':'','stance':'local','useful':useful,'lesson':'减少讲义感','reason':'用户的听感反馈','uncertainty':'未核对具体台词'}]},'usage':{'calls':1}}
    assert env.memory.learn({'id':'run'},Brain(),lambda _:None)['analyzed']==1
    assert len(env.reader.all('memories'))==int(useful)
    assert env.memory.memory_reader.untriaged()==[]
    if useful:
        assert env.reader.all('memories')[0]['scope']=='session:codex:one'

def test_quoted_credentials_and_private_key_are_redacted():
    value=redact('{"api_key": "some-secret-value", "password": "two words"}\n-----BEGIN PRIVATE KEY-----\nsecretpem\n-----END PRIVATE KEY-----')
    assert all(secret not in value for secret in ('some-secret-value','two words','secretpem'))

def test_failed_source_can_be_prioritized_for_retry(env):
    path=env.log('one',[message('以后让台词简洁')]);env.memory.collect()
    source=env.reader.all('conversation_sources')[0]
    with env.database.connect(True) as db:env.writer.put('conversation_sources',{**source,'status':'error','mtime':0},db)
    assert env.memory.retry_failed()['sources']==1
    assert env.reader.all('conversation_sources')[0]['more']
    env.memory.collect()
    assert env.reader.all('conversation_sources')[0]['status']=='caught_up'
    assert len(env.reader.all('messages'))==1

def test_backfill_does_not_override_user_schedule(env):
    env.log('one',[message('以后让台词简洁')])
    env.log('two',[message('不要堆砌术语')])
    schedule={'id':'collect','enabled':True,'interval':43200,'next_due':2000000000}
    with env.database.connect(True) as db:env.writer.put('schedules',schedule,db)
    assert env.memory.collect(max_files=1)['pending_files']>0
    assert env.reader.get('schedules','collect')==schedule


class DialogueBrain:
    craft = '悬疑开场用异常动作制造疑问，延迟解释'
    def __init__(self, stance='support', quote=None):
        self.stance, self.quote = stance, quote

    def complete(self, prompt, schema, run_id):
        self.data = json.loads(prompt.split('\n', 1)[1])
        items = [dict(id=r['id'], useful=True, lesson='开场少讲解', reason='用户调整',
                      uncertainty='取决于类型', craft=self.craft, stance=self.stance,
                      quote=self.quote or r['text'][:40]) for r in self.data['rows']]
        return {'answer': {'items': items}}


def analyze(env, brain):
    env.memory.collect()
    return env.memory.learn({'id': 'unit'}, brain, lambda _: None)['analyzed']


def test_short_reaction_in_dialogue_and_scope_boundary(env):
    env.log('a', [message('ai_videos/alpha 的开场'), message('介绍家史', 'assistant'),
                  message('太平了'), message('改成先摔杯子', 'assistant'),
                  message('ai_videos/beta 的结尾')])
    brain = DialogueBrain('local')
    assert analyze(env, brain) == 3
    row = next(r for r in brain.data['rows'] if r['text']=='太平了')
    assert row['before'][-1]['text']=='介绍家史'
    assert row['after']==[{'role':'assistant','text':'改成先摔杯子'}]
    assert not next(r for r in brain.data['rows'] if 'beta' in r['text'])['before']
    assert env.memory.memory_reader.pending(count=True)==0
    assert not env.memory.recall('repository','剧本')['craft_hypotheses']


def test_distill_across_batches_with_counterexample_and_withdrawal(env):
    env.log('a', [message('甲的开场用摔杯子，别急着解释')])
    assert analyze(env, DialogueBrain()) == 1
    assert not env.memory.recall('repository','剧本')['craft_hypotheses']
    env.log('b', [message('乙的开场先给异常动作，解释往后放')])
    brain=DialogueBrain()
    assert analyze(env, brain)==1 and brain.craft in brain.data['prior']
    receipt=env.memory.recall('drama:beta','开场悬疑')
    assert not receipt['matches'] and '摔杯子' not in str(receipt)
    idea,=receipt['craft_hypotheses']
    assert idea['sessions']==2 and idea['status']=='unverified'
    assert not env.memory.recall('repository','渲染设置')['craft_hypotheses']
    env.log('c', [message('悬疑开场不要都靠异常动作')])
    assert analyze(env, DialogueBrain('oppose'))==1
    assert not env.memory.recall('repository','剧本')['craft_hypotheses']
    def withdraw(m):
        env.memory.review(m['id'],'reject',m['scope'],m['text'])
    withdraw(next(m for m in env.reader.all('memories') if m['session_id']=='codex:c'))
    assert env.memory.recall('repository','剧本')['craft_hypotheses']==[idea]
    withdraw(env.reader.get('memories',idea['memory_ids'][0]))
    assert not env.memory.recall('repository','剧本')['craft_hypotheses']
    assert env.reader.get('context_receipts',receipt['receipt_id'])['craft_hypotheses']==[idea]


def test_no_corroboration_from_repetition_or_invented_quote(env):
    env.log('a', [message('开场先给动作'),message('还是先给动作')])
    analyze(env, DialogueBrain())
    assert not env.memory.recall('repository','开场')['craft_hypotheses']
    env.log('b', [message('我想先给动作')])
    analyze(env, DialogueBrain(quote='模型捏造的引文'))
    assert not env.memory.recall('repository','开场')['craft_hypotheses']


def test_fair_backlog_includes_newest_and_oldest(env):
    env.log('a',[message('继续',time=f'{i:03}') for i in range(43)])
    assert analyze(env, DialogueBrain('local'))==32
    seen={m['created'] for m in env.reader.all('memories')}
    assert {'000','042'} <= seen
    assert analyze(env, DialogueBrain('local'))==11
    assert analyze(env, DialogueBrain('local'))==0


def test_cli_uses_current_thread_and_explicit_session_wins(monkeypatch):
    import io
    import sys
    from projects.rsi_content_agent.apps import memory_cli
    requests=[]
    def capture(request, timeout):
        requests.append(json.loads(request.data))
        return io.BytesIO(b'{}')
    monkeypatch.setattr(memory_cli.urllib.request, 'urlopen', capture)
    monkeypatch.setenv('CODEX_THREAD_ID','my-thread')
    for args in ([], ['--session','kimi:other']):
        monkeypatch.setattr(sys, 'argv', ['agent_memory.py','recall','--query','剧本',*args])
        assert memory_cli.main()==0
    assert [r['session'] for r in requests]==['codex:my-thread','kimi:other']
