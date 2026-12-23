# Fact sheet (excluded from DataHub sync)
Print everything below with one paste, from the dataset folder:

```
python3 - <<'E2'
import csv
from collections import Counter,defaultdict
L=lambda n:list(csv.DictReader(open('data/'+n)))
u,s,a,t,c=(L(n+'.csv') for n in ('summary','scores','answers','totals','changes'))
no=lambda q,y:sorted(r['country'] for r in a if r['year']==str(y) and r[q]=='false')
N={(r['question_id'],int(r['year'])):int(r['countries_no']) for r in t}; Y=sorted({y for _,y in N})
print('bank account no:',N['open_a_bank_account',1970],no('open_a_bank_account',1970),'| 2025:',no('open_a_bank_account',2025),'| 2023:',N['open_a_bank_account',2023])
for q in ('domestic_violence_law','sexual_harassment_law','equal_pay_law'):
    f=next(y for y in Y if N[q,y]<190); print(q,{y:190-N[q,y] for y in (1970,1990,2000,2010,2023,2025)},'first',f,[r['country'] for r in a if r['year']==str(f) and r[q]=='true'])
print('no domestic violence law 2025:',no('domestic_violence_law',2025))
f={}
for r in s:
    if r['score']=='100': f.setdefault(r['country'],int(r['year']))
print('first year at 100:',sorted(f.items(),key=lambda x:x[1]),'| at 100 in 2025:',[r['country'] for r in u if r['latest_score']=='100'])
m=defaultdict(list)
for r in s: m[int(r['year'])].append(float(r['score']))
print('average score:',{y:round(sum(m[y])/190,1) for y in (1970,1980,1990,2000,2010,2020,2023,2025)})
print('lower than 1970:',[(r['country'],r['score_1970'],r['latest_score']) for r in u if float(r['change_since_1970'])<0],'lowest:',sorted((float(r['latest_score']),r['country']) for r in u)[:4])
print('largest gains:',sorted(((float(r['change_since_1970']),r['country'],r['score_1970'],r['latest_score']) for r in u),reverse=True)[:3])
x,y=set(no('travel_abroad',1970)),set(no('travel_abroad',2025)); print('travel abroad no:',len(x),len(y),'same:',len(x&y),'out',x-y,'in',y-x,'low',min((N['travel_abroad',k],k) for k in Y),N['travel_abroad',2021],N['travel_abroad',2022])
M=[r['question_id'] for r in L('questions.csv') if 'same way as a man' in r['question'] or 'same rights to remarry' in r['question']]
print(len(M),'same-way questions, no in 1970 and 2025:',{q:(N[q,1970],N[q,2025]) for q in M})
print('changes:',Counter((r['reason'],r['new_answer']) for r in c),'against women, new law:',[(r['country'],r['question_id']) for r in c if r['reason']=='new law' and r['new_answer']=='false'])
k=Counter()
for r in c:
    if r['reason']=='correction': k[r['question_id']]+=1 if r['new_answer']=='true' else -1
print('net effect of corrections on yes counts, charted questions:',{q:k[q] for q in M+['domestic_violence_law','sexual_harassment_law','equal_pay_law'] if k[q]},'Afghanistan corrections:',sum(r['iso3']=='AFG' for r in c))
print('Afghanistan',[(r['year'],r['score']) for r in s if r['iso3']=='AFG'][-3:],'UN members:',sum(r['un_member']=='true' for r in u))
E2
```

- Bank account: 40 in 1970, 6 in 2023, 7 in 2025 (Afghanistan added by correction). Year check: in the panel, a law with a date in its name mostly first shows one or two report years after its own year, so report year minus one is the year described, and many laws show up a year after they were passed (Ireland's 1981 act: report year 1983, `year` 1982). The World Bank says so too: "The data for each report year is current as of the previous calendar year" (panel, About sheet), and World Development Indicators "take the data coverage years instead of reporting years" (metadata of SG.LAW.INDX).
- Domestic violence: 0 in 1970, 165 in 2023, 166 in 2025 (Mali by new law). Sexual harassment at work: 2 (Eritrea, Ethiopia), 151, 152. Equal pay for work of equal value: 2 (Czechia, United Kingdom), 98, 101.
- 100 points in 2025: 14, being Canada and 13 EU members. In 2023 also 14: Iceland left by correction (parental leave), Slovenia joined by new law.
- Average score 45.7 in 1970, 60.6 in 2000, 69.5 in 2010, 77.9 in 2023, 78.3 in 2025.
- Afghanistan 26.25 in 1970, 31.875 in 2023, 3.125 in 2025. All ten of its changes are marked as corrections, not reforms.
- 93 changes from 2023 to 2025: 50 by new law (44 for women, 6 against: UAE three, Angola, Bahrain, Gabon one each) and 43 corrections (17 up, 26 down). The build checks that this list matches every difference between the two files.
- Cross-check: all 10,450 overall scores and 83,600 topic scores are recomputed from the answers and match.
- The 2026 file's About sheet says its data is "current as of October 1, 2026", but the file is dated February 2026 and the same sheet counts reforms up to October 1, 2025. Read here as 1 October 2025.

The 2026 file says "current as of October 1, 2026", but its changes run to 1 October 2025; read here as 2025.
