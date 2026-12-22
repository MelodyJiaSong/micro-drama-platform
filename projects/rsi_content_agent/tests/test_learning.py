import json
import time
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from projects.rsi_content_agent.tests.test_runtime import workspace
from projects.rsi_content_agent.libs.application.commands.memory__command import MemoryCommand
from projects.rsi_content_agent.libs.application.queries.workspace__query import WorkspaceQuery
from projects.rsi_content_agent.libs.domain.entities.learning__entity import BASE

S = 'repository'


def proposal(plan):
    return {'baseline': '原方案：' + plan['goal'], 'candidate': '反例：' + plan['goal'],
            'approach': plan['approach'] or '先提出反例，再找证据', 'hypothesis': '反例可能引发好奇',
            'counterexample': '信息不足时反例容易误导'}


def pair(c, topic='观众如何理解人物', method='', holdout=False):
    plan = c.learning.plan(S, topic, method, holdout)
    pid = c.learning.commit(plan, proposal(plan), {'origin':'import'})['pair_id']
    return c.reader.get('learning_pairs', pid)


def support(c, p):
    c.learning.vote(S, p['id'], p['candidate_side'], '')


def adopt(c):
    first = pair(c)
    support(c, first)
    mid = first['method']
    second = pair(c, '另一部剧的角色怎样登场', mid, True)
    support(c, second)
    return c.learning.change(S, mid, 'adopt', BASE), second


@pytest.mark.parametrize('choice', ['a','b','both','neither','unsure'])
def test_blind_choices_are_single_and_neutral(workspace, choice):
    c = workspace
    p = pair(c)
    view = c.learning.view(S)
    assert not view['methods'] and len(view['pending']) == 1
    assert set(view['pending'][0]) == {'a','b','id','created','goal','holdout'}
    assert c.learning.view(S)['pending'] == view['pending']
    v = c.learning.vote(S, p['id'], choice, '')
    assert (v['winner'] is None) == (choice not in ('a','b'))
    with pytest.raises(ValueError):
        support(c, p)
    view = c.learning.view(S)
    assert view['selected'] is None and view['today']['votes'] == 1
    assert view['methods'][0]['wins'] == int(choice == p['candidate_side'])
    assert not view['pending']
    c.learning.withdraw(S,p['id'])
    assert not c.learning.view(S)['closed']
    with pytest.raises(ValueError):
        support(c, p)


def test_new_topic_gate_adoption_memory_and_rollback(workspace):
    c = workspace
    p = pair(c)
    mid = p['method']
    support(c,p)
    with pytest.raises(ValueError):
        c.learning.change(S, mid,'adopt',BASE)
    with pytest.raises(ValueError):
        c.learning.plan(S,' 观众如何理解人物？',mid,True)
    plan = c.learning.plan(S,'新问题',mid,True)
    assert plan['observations'] == plan['preferences'] == plan['confirmed'] == []
    p2 = pair(c, '另一个新问题',mid,True)
    support(c,p2)
    version = c.learning.change(S,mid,'adopt',BASE)
    assert c.learning.adopted(S)['id'] == mid
    assert c.learning.adopted('drama:demo') is None
    mem = MemoryCommand(c.reader,c.writer,SimpleNamespace(root=c.sources.root),None)
    assert mem.recall(S,'观众')['research_preference']['id'] == mid
    c.enqueue('think','人物观众')
    c.process_next()
    assert c.reader.all('decisions')[0]['adopted_method']['id'] == mid
    assert '先提出反例' in c.brain.calls[-1]
    with pytest.raises(ValueError):
        c.learning.change(S,BASE,'restore',BASE)
    back = c.learning.change(S,BASE,'restore',version['id'])
    assert c.learning.adopted(S) is None
    c.learning.change(S,mid,'restore',back['id'])
    c.learning.withdraw(S,p2['id'])
    assert c.learning.adopted(S) is None
    assert c.learning.view(S)['active'] == BASE


def test_contradictions_suspend_and_audience_does_not_vote(workspace):
    c = workspace
    version, p = adopt(c)
    metric = dict(scope=S, pair=p['id'], side='a', source='发布编号', window='7日', views=1, metrics={'ctr':100}, note='')
    c.learning.audience(**metric)
    with pytest.raises(ValueError):
        c.learning.audience(**metric)
    assert c.learning.view(S)['methods'][0]['wins'] == 2
    challenge = pair(c,'反证题',version['method'])
    c.learning.vote(S, challenge['id'], 'neither', '')
    assert c.learning.view(S)['methods'][0]['state'] == 'challenged'
    assert c.learning.adopted(S) is None


def test_stale_pair_and_cross_scope_rejected(workspace):
    c = workspace
    p = pair(c)
    with pytest.raises(ValueError):
        c.learning.vote('drama:demo',p['id'],'a','')
    with c.database.connect(True) as db:
        c.writer.put('learning_pairs',{**p,'b':'changed'},db)
    with pytest.raises(ValueError):
        support(c,p)


def test_daily_schedule_keeps_budget_and_idempotency(workspace):
    c = workspace
    c.learning.observe(S, '观众兴趣', '缺少悬念', 'direct')
    c.configure(False,0)
    with c.database.connect(True) as db:
        c.writer.put('schedules',dict(id='explore',enabled=True,next_due=1,interval=86400),db)
    c.tick()
    c.tick()
    assert sum(r['kind']=='explore' for r in c.reader.all('runs')) == 1
    c.process_next()
    assert c.reader.all('runs')[-1]['status']=='skipped' and not c.brain.calls
    due=c.reader.get('schedules','explore')['next_due']
    c.initialize()
    assert due == c.reader.get('schedules','explore')['next_due'] and due>time.time()


def test_feedback_bootstraps_scheduled_generation_and_invalid_citations_block(workspace):
    c = workspace
    c.enqueue('think','观众与短剧')
    c.process_next()
    decision = c.reader.all('decisions')[0]
    c.feedback(decision['id'],-1,'不够吸引人')
    assert c.learning.view(S)['observations'][0]['source'].startswith('feedback:')
    seen=[]
    def complete(prompt,schema,run_id):
        payload=json.loads(prompt.split('\n',1)[1])
        seen.append(payload)
        return {'answer':{**proposal(payload),'sources':['forged' if len(seen)==1 else payload['evidence'][0]['id']]},'usage':{}}
    c.brain.complete=complete
    for key in ('one','two'):
        c.enqueue('explore','',key)
        c.process_next()
    assert c.reader.all('runs')[-2]['status']=='failed'
    assert seen[-1]['observations'][0]['text']=='不够吸引人'
    assert seen[-1]['prior_work'][0]['id'] == decision['id']
    assert len(c.learning.view(S)['pending'])==1 and c.reader.all('usage')[-1]['calls']==3


def test_local_api_no_mapping_until_choice(workspace):
    from projects.rsi_content_agent.apps.api.container import Container
    from projects.rsi_content_agent.apps.api.main import create_app
    c=Container()
    c.workspace.override(workspace)
    c.query.override(WorkspaceQuery(workspace.reader,workspace.sources,workspace.brain))
    with TestClient(create_app(c,worker_enabled=False),base_url='http://127.0.0.1:8790') as client:
        headers={'X-RSI-Client':'local-ui'}
        data={**proposal(dict(goal='问题',approach='')),'source':'author','topic':'问题'}
        assert client.post('/api/learning/import',json=data).status_code==403
        r=client.post('/api/learning/import',json=data,headers=headers)
        assert r.status_code==200, r.text
        pid=r.json()['pair_id']
        before=client.get('/api/learning').json()
        assert 'candidate_side' not in json.dumps(before)
        assert 'candidate_side' not in client.get('/api/state').text
        url='/api/learning/pairs/'+pid
        assert client.post(url+'/vote',json={'choice':'a','winner':'x'},headers=headers).status_code==422
        assert client.post(url+'/vote',json={'choice':'a'},headers=headers).status_code==200
        assert client.post(url+'/vote',json={'choice':'b'},headers=headers).status_code==400
        assert client.get('/api/learning').json()['closed'][0]['candidate_side'] in ('a','b')
        assert client.post(url+'/audience',json=dict(side='a',source='report',window='24h',views=2,metrics={'ctr':101}),headers=headers).status_code==422
