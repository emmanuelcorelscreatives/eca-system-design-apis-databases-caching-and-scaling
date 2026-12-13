"""Static document/data checks only. Never executes API, SQL, fault or load."""
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
REQUIRED=['README','brief','architecture','api','data','estimates','reliability','validation','defense','review']


def inspect_case(case):
    problems=[]
    if case['kind']!='DESIGNED_NOT_EXECUTED': problems.append('evidence-kind')
    if case['ids']!={'listing':'L7','slot':'S42','customer':'C8','hold':'H9','booking':'B12','attempt':'P5','providerRef':'PAY4'}: problems.append('ids')
    expected=[('search',200,None,None,None),('hold',201,None,'HELD',None),('confirmation',202,'PENDING_PAYMENT','PENDING_PAYMENT','UNKNOWN'),('reconciliation',200,'CONFIRMED','CONFIRMED','SUCCEEDED'),('cancellation',200,'CANCELLED',None,'SUCCEEDED')]
    if [(r['name'],r['status'],r['booking'],r['claim'],r['payment']) for r in case['journeys']]!=expected:problems.append('journey-state')
    if any(r['execution']!='unrun' or r['artifact'] is not None for r in case['journeys']):problems.append('fabricated-execution')
    if case['actualScore'] is not None or case['reviewer'] is not None or any(v is not None for v in case['evidence'].values()) or any(v is not None for v in case['cost'].values()):problems.append('fabricated-evidence')
    if case['rubric']!=[15,20,25,20,20]:problems.append('rubric')
    if case['cases']!={'l67':{'average':[30,3,1,2],'peak':[150,25,10,12],'growth':[1500,250,100,120],'burstExtraHolds':80},'l70':{'search':400,'holds':40,'confirmations':8,'hit':'0.90','originLimit':100,'writerLimit':30},'l71':{'search':120,'holds':12,'proposedP95Ms':500}}:problems.append('source-case-variant')
    return problems


def check():
    sol=HERE/'booking-design';case=json.loads((sol/'case.json').read_text())
    assert not inspect_case(case),inspect_case(case)
    for name in REQUIRED:
        assert 'capstone-example-v1' in (sol/(name+'.md')).read_text()
    adrs=sorted((sol/'decisions').glob('*.md'));assert len(adrs)==4
    for path in adrs:
        text=path.read_text()
        assert all('## '+h in text for h in ('Context','Alternatives','Decision','Consequences','Revisit condition'))
    sources=json.loads((HERE/'source-map.json').read_text());assert [x['lesson'] for x in sources]==list(range(67,73))
    for row in sources:
        for item in row['sources']:
            assert hashlib.sha256((REPO/item['path']).read_bytes()).hexdigest()==item['sha256']
    extracts=json.loads((HERE/'diagram-extracts.json').read_text());assert len(extracts)==7
    for e in extracts:
        data=(REPO/e['asset']).read_bytes(); assert hashlib.sha256(data).hexdigest()==e['sha256']
        assert data.decode().rstrip() in (REPO/e['source']).read_text()
    links=0
    for path in HERE.rglob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)',path.read_text()):
            assert (path.parent/link.split('#')[0]).exists(),(path,link)
            links+=1
    # Verify archive membership/integrity in RAM only, not a delivered ZIP.
    buff=io.BytesIO()
    with zipfile.ZipFile(buff,'w') as z:
        for path in sorted(sol.rglob('*')):
            if path.is_file():z.writestr(str(path.relative_to(HERE)),path.read_bytes())
    with zipfile.ZipFile(buff) as z:
        assert z.testzip() is None
        assert all('booking-design/'+name+'.md' in z.namelist() for name in REQUIRED)
        members=len(z.namelist())
    a=case['cases']['l70'];origin=Decimal(a['search'])*(1-Decimal(a['hit']))
    return {'status':'STATIC_OK_UNRUN','relativeLinks':links,'inMemoryArchiveMembers':members,
            'modeledL70':{'normalOrigin':int(origin),'outageRefused':a['search']-a['originLimit'],
                          'holdsAdmitted':a['writerLimit']-a['confirmations'],'holdsRefused':a['holds']-(a['writerLimit']-a['confirmations'])},
            'L67HotSlotHolds':[case['cases']['l67'][n][1]+case['cases']['l67']['burstExtraHolds'] for n in ('peak','growth')]}

if __name__=='__main__':print(json.dumps(check(),indent=2))
