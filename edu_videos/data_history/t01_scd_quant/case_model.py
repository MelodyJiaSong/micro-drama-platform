from copy import deepcopy

BUSINESS_FIELDS = ('employee_id', 'name', 'dept', 'city', 'status')
INITIAL_ROWS = [
    {'employee_id':'E001','name':'Lin','dept':'Sales','city':'Beijing','status':'Active'},
    {'employee_id':'E002','name':'Chen','dept':'Sales','city':'Beijing','status':'Active'},
    {'employee_id':'E003','name':'Wang','dept':'Finance','city':'Shanghai','status':'Active'},
]
EVENTS = [
    {'event_id':f'e{i+1}','employee_id':row['employee_id'],'op':'SNAPSHOT','source_seq':i+1,
     'effective_at':'2026-01-01','recorded_at':'2026-01-01 09:00','payload':row}
    for i,row in enumerate(INITIAL_ROWS)
] + [
    {'event_id':'e4','employee_id':'E002','op':'PATCH','source_seq':4,
     'effective_at':'2026-01-20','recorded_at':'2026-01-20 09:00','payload':{'city':'Shenzhen'}},
    {'event_id':'e5','employee_id':'E001','op':'PATCH','source_seq':5,
     'effective_at':'2026-02-01','recorded_at':'2026-02-05 10:00',
     'payload':{'dept':'Engineering','city':'Shanghai'}},
]
FACTS = [
    {'employee_id':'E001','work_date':'2026-01-10','recorded_at':'2026-01-10 18:00','hours':8},
    {'employee_id':'E001','work_date':'2026-02-03','recorded_at':'2026-02-03 18:00','hours':8},
    {'employee_id':'E002','work_date':'2026-02-03','recorded_at':'2026-02-03 18:00','hours':8},
]


def unique(events):
    result = {}
    for event in events:
        if event['event_id'] in result:
            assert result[event['event_id']] == event
        result[event['event_id']] = event
    return sorted(result.values(), key=lambda event:event['source_seq'])


def apply(state, event):
    assert event['op'] in ('SNAPSHOT','PATCH')
    result = deepcopy(event['payload']) if event['op']=='SNAPSHOT' else dict(state) | event['payload']
    assert set(result)==set(BUSINESS_FIELDS) and result['employee_id']==event['employee_id']
    return result


def visible(system, events=EVENTS):
    return unique([event for event in events if event['recorded_at']<=system])


def current_states(system, events=EVENTS):
    states = {}
    for event in visible(system,events):
        states[event['employee_id']] = apply(states.get(event['employee_id'],{}),event)
    return states


def current(employee_id, system, events=EVENTS):
    return current_states(system,events)[employee_id]


def effective_versions(employee_id, system, events=EVENTS):
    state, result = {}, []
    selected = [event for event in visible(system,events) if event['employee_id']==employee_id]
    for event in sorted(selected,key=lambda event:(event['effective_at'],event['source_seq'])):
        state=apply(state,event)
        if result:
            result[-1]['valid_to']=event['effective_at']
        result.append(dict(state,version_key=int(employee_id[1:])*100+len(result)+1,
                           valid_from=event['effective_at'],valid_to=None))
    return result


def contains(start,end,value):
    return start<=value and (end is None or value<end)


SCD1 = [current_states('2026-02-06 09:00')[employee_id] for employee_id in ('E001','E002','E003')]
SCD2 = [row for employee_id in ('E001','E002','E003')
        for row in effective_versions(employee_id,'2026-02-06 09:00')]
BITEMPORAL = []
for employee_id,prefix in [('E001','L'),('E002','C'),('E003','W')]:
    cutoffs = sorted({event['recorded_at'] for event in EVENTS if event['employee_id']==employee_id})
    for i,cutoff in enumerate(cutoffs):
        for version in effective_versions(employee_id,cutoff):
            BITEMPORAL.append(version | {'record_key':f'{prefix}{len([r for r in BITEMPORAL if r["employee_id"]==employee_id])+1}',
                'system_from':cutoff,'system_to':cutoffs[i+1] if i+1<len(cutoffs) else None})


def asof(employee_id,valid,system):
    return [row for row in BITEMPORAL if row['employee_id']==employee_id
            and contains(row['valid_from'],row['valid_to'],valid)
            and contains(row['system_from'],row['system_to'],system)]


def attributed_hours(system):
    result = []
    for fact in FACTS:
        if fact['recorded_at']>system:
            continue
        for row in asof(fact['employee_id'],fact['work_date'],system):
            result.append(dict(fact,dept=row['dept'],city=row['city']))
    return result


def scd1_hours():
    states = {row['employee_id']:row for row in SCD1}
    return [dict(fact,dept=states[fact['employee_id']]['dept'],city=states[fact['employee_id']]['city']) for fact in FACTS]


assert len(EVENTS)==5 and len(SCD1)==3 and len(SCD2)==5 and len(BITEMPORAL)==7
assert SCD1==[
    {'employee_id':'E001','name':'Lin','dept':'Engineering','city':'Shanghai','status':'Active'},
    {'employee_id':'E002','name':'Chen','dept':'Sales','city':'Shenzhen','status':'Active'},
    {'employee_id':'E003','name':'Wang','dept':'Finance','city':'Shanghai','status':'Active'},
]
assert current_states('2026-02-06 09:00',EVENTS+[deepcopy(EVENTS[-1])])==current_states('2026-02-06 09:00')
assert apply(SCD1[0],EVENTS[-1] | {'payload':{'city':None}})['city'] is None
assert [(r['work_date'],r['dept'],r['city']) for r in scd1_hours()[:2]]==[
    ('2026-01-10','Engineering','Shanghai'),('2026-02-03','Engineering','Shanghai')]
assert [(r['employee_id'],r['work_date'],r['dept'],r['city'],r['hours']) for r in attributed_hours('2026-02-03 23:00')]==[
    ('E001','2026-01-10','Sales','Beijing',8),
    ('E001','2026-02-03','Sales','Beijing',8),
    ('E002','2026-02-03','Sales','Shenzhen',8)]
assert [(r['employee_id'],r['work_date'],r['dept'],r['city'],r['hours']) for r in attributed_hours('2026-02-06 09:00')]==[
    ('E001','2026-01-10','Sales','Beijing',8),
    ('E001','2026-02-03','Engineering','Shanghai',8),
    ('E002','2026-02-03','Sales','Shenzhen',8)]
assert attributed_hours('2026-02-03 17:00')==[attributed_hours('2026-02-03 23:00')[0]]
assert asof('E001','2026-02-03','2026-02-03 23:00')[0]['dept']=='Sales'
assert asof('E001','2026-02-03','2026-02-06 09:00')[0]['dept']=='Engineering'
assert asof('E002','2026-02-03','2026-02-03 23:00')[0]['city']=='Shenzhen'
lin = [row for row in BITEMPORAL if row['employee_id']=='E001']
assert [row['record_key'] for row in lin]==['L1','L2','L3']
assert lin[0]['valid_to'] is None and lin[0]['system_to']=='2026-02-05 10:00'
assert SCD2[0]['valid_to']==SCD2[1]['valid_from']=='2026-02-01'
for employee_id,start in [('E001','2026-01-01'),('E002','2026-01-01'),('E003','2026-01-01')]:
    for valid in ['2026-01-01','2026-01-10','2026-01-20','2026-02-01','2026-02-03','2026-02-06']:
        for system in ['2026-01-01 09:00','2026-02-03 23:00','2026-02-05 10:00','2026-02-06 09:00']:
            assert len(asof(employee_id,valid,system))==1
        assert asof(employee_id,valid,'2025-12-31 23:59')==[]

for change in ['2026-02-01','2026-02-04']:
    assert ('Sales' if '2026-01-01'<change else 'Engineering')=='Sales'
    assert ('Sales' if '2026-02-05'<change else 'Engineering')=='Engineering'
assert ('2026-02-03'<'2026-02-01') != ('2026-02-03'<'2026-02-04')

DATA = {'business_fields':BUSINESS_FIELDS,'events':EVENTS,'facts':FACTS,
        'scd1':SCD1,'scd2':SCD2,'bitemporal':BITEMPORAL,
        'source_variants':{
            'business_patch':EVENTS[-1],
            'cdc_example':{'op':'u','source_position':5,'committed_at':'2026-02-05 10:00',
                           'before':INITIAL_ROWS[0],'after':SCD1[0],
                           'business_effective_at_from_source':'2026-02-01'},
            'snapshots_without_effective_date':[{'observed_at':'2026-01-01','state':INITIAL_ROWS[0]},
                                                {'observed_at':'2026-02-05','state':SCD1[0]}]}}
