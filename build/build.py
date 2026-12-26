"""从 build/ 里的文本源生成 data-*.js、en-*.js、lib/geo.js。用法: python3 build.py <含 Natural Earth geojson 的文件夹（可省略，省略则保留现有 lib/geo.js）>"""
import json, sys, os, math, re, shutil
import maps as M
here=os.path.dirname(os.path.abspath(__file__)); out=os.path.dirname(here)
J=lambda o: json.dumps(o, ensure_ascii=False, separators=(',',':'))
def lines(f): return [l.rstrip('\n') for l in open(os.path.join(here,f),encoding='utf-8') if l.strip()]
def W(name, body): open(os.path.join(out,name),'w',encoding='utf-8').write(body)
def wjs(name, d): W(name, ''.join(f'window.{k}={J(v)};\n' for k,v in d.items()))
def wen(name, d): W(name, 'var EN = window.EN = window.EN || {};\n'+''.join(f'EN.{k}={J(v)};\n' for k,v in d.items()))
num=lambda s: int(s) if s.strip() else None

GROUPS=[('pre','史前与早王朝','Prehistory and early dynasties','#8c6a2f'),('old','古王国与第一中间期','Old Kingdom and First Intermediate','#c2410c'),
 ('mid','中王国与第二中间期','Middle Kingdom and Second Intermediate','#0f766e'),('new','新王国','New Kingdom','#1d4ed8'),('late','第三中间期与后期王朝','Third Intermediate and Late Period','#6b4c9a'),
 ('gr','希腊、罗马与拜占庭','Greek, Roman and Byzantine','#15803d'),('isl','阿拉伯与伊斯兰王朝','Arab and Islamic dynasties','#0e7490'),('mod','近现代','Early modern and modern','#9f1239'),('rep','共和国','The Republic','#b45309')]
# 时期
L=lines('periods.txt'); PER=[]; EP={}
for i in range(0,len(L),5):
    a=L[i].split('|'); assert len(a)==16, a
    pid,g,fl,s,e,n,full,en,enfull,cap,ecap,f,ef,l,el,q=a
    d,de=L[i+1],L[i+2]; h,he=L[i+3].split(';'),L[i+4].split(';'); assert len(h)==len(he),pid
    PER.append(dict(id=pid,n=n,full=full,en=en,s=int(s),e=num(e),approx=int('a' in fl),period=int('p' in fl),g=g,cap=cap,f=f,l=l,d=d,h=h,q=q))
    EP[pid]=dict(n=en,full=enfull,cap=ecap,f=ef,l=el,d=de,h=he)
PIDS={p['id'] for p in PER}
wjs('data-periods.js',{'GROUPS':[dict(id=g,n=z,c=c) for g,z,e,c in GROUPS],'PER':PER}); wen('en-periods.js',{'GROUPS':{g:e for g,z,e,c in GROUPS},'PER':EP})
# 君主
RUL={}; ER={}; p=None
for l in lines('rulers.txt'):
    if l[0]=='@': p=l[1:]; assert p in PIDS,p; continue
    a=l.split('|'); t,en,s,e,z,en_note=a[:6]; ap=0; b=dd=None
    for x in a[6:]:
        if x=='a': ap=1
        elif x.startswith('b'): b=int(x[1:])
        elif x.startswith('d'): dd=int(x[1:])
    s=int(s); e=num(e)
    if e is None and p!='sisi': e=None
    RUL.setdefault(p,[]).append([t,en,s,e,z,ap,t.split('（')[0].split('·')[0],b,dd]); ER.setdefault(p,[]).append([en,en_note])
wjs('data-rulers.js',{'RUL':RUL}); wen('en-rulers.js',{'RUL':ER})
# 总统（PM 结构）与总理（PRES 结构）
PARTIES={'mil':('军方／解放大会','Military / Liberation Rally','#57534e'),'asu':('阿拉伯社会主义联盟','Arab Socialist Union','#b91c1c'),'ndp':('民族民主党','National Democratic Party','#1d4ed8'),'fjp':('自由与正义党（兄弟会）','Freedom and Justice (Brotherhood)','#15803d'),'ind':('无党派','Independent','#b7791f')}
PM=[]; EPM=[]
for l in lines('presidents.txt'):
    no,n,en,pt,terms,b,dd,z,ze=l.split('|')
    PM.append([num(no),n,en,pt,[[x.split('~')[0], x.split('~')[1] or None] for x in terms.split(',')],num(b),num(dd),z,n.split('（')[0]]); EPM.append(ze)
PRES=[]; EPR=[]
for k,l in enumerate(lines('pms.txt')):
    n,en,a,b,born,dd,z,ze=l.split('|')
    PRES.append([k+1,n,en,a,b or None,num(born),num(dd),z,n]); EPR.append(ze)
wjs('data-pms.js',{'PARTIES':{k:dict(n=v[0],c=v[2]) for k,v in PARTIES.items()},'PM':PM,'PRES':PRES}); wen('en-rulers.js',{'RUL':ER,'PM':EPM,'PRES':EPR,'PARTIES':{k:v[1] for k,v in PARTIES.items()}})
# 大事与地点
LOC={}
for l in lines('loc.txt'):
    k,z,lon,lat=l.split('|'); LOC[k]=[z,float(lon),float(lat)]
CATS=['政治','战争','宗教','文化','科技','经济','对外交流']; ECATS=['Politics','War','Religion','Culture','Science & Technology','Economy','Foreign Contacts']
EVT=[]; EE=[]
for l in lines('events.txt'):
    s,e,p,c,pl,t,te,d,de=l.split('|'); assert p in PIDS,p; assert not pl or pl in LOC,pl
    EVT.append([int(s),num(e),t,p,CATS[int(c)],d,t.strip('《》'),pl]); EE.append([te,de])
wjs('data-events.js',{'CATS':CATS,'EVT':EVT}); wjs('data-loc.js',{'LOC':LOC})
LAWCATS=['王权与宪政','神庙与赋役特权','宗教','司法','土地与经济','教育与语言','条约与对外']
ELC=['Crown & constitution','Temple privileges','Religion','Justice','Land & economy','Education & language','Treaties']
LAWS=[]; EL=[]
for l in lines('laws.txt'):
    y,t,en,c,p,d,de=l.split('|'); assert p in PIDS,p
    LAWS.append([int(y),t,en,LAWCATS[int(c)],p,d,t.strip('《》')]); EL.append(de)
wjs('data-laws.js',{'LAWCATS':LAWCATS,'LAWS':LAWS}); wen('en-events.js',{'CATS':dict(zip(CATS,ECATS)),'LAWCATS':dict(zip(LAWCATS,ELC)),'EVT':EE,'LAWS':EL})
PCATS=['宗教与哲人','科学与学者','建筑与工程','作家与史家','艺术与娱乐','改革者与实业家','王后与将领','政治与外交','体育','外来观察者与考古者']
EPC=['Religion & philosophy','Science & scholarship','Architecture & engineering','Writers & historians','Arts & entertainment','Reformers & business','Queens & commanders','Politics & diplomacy','Sport','Visitors & archaeologists']
PEOPLE=[]; EPE=[]
for l in lines('people.txt'):
    n,en,b,dd,c,p,d,de=l.split('|'); assert p in PIDS,p
    PEOPLE.append([n,en,num(b),num(dd),PCATS[int(c)],p,d,n]); EPE.append(de)
o=sorted(range(len(PEOPLE)),key=lambda i:(PEOPLE[i][2] if PEOPLE[i][2] is not None else (PEOPLE[i][3]-50 if PEOPLE[i][3] is not None else next(x['s'] for x in PER if x['id']==PEOPLE[i][5])),i))
wjs('data-people.js',{'PCATS':PCATS,'PEOPLE':[PEOPLE[i] for i in o]}); wen('en-people.js',{'PCATS':dict(zip(PCATS,EPC)),'PEOPLE':[EPE[i] for i in o]})
# 地名与地图
PL=[]; EPL=[]
for l in lines('places.txt'):
    old,orig,today,etoday,lon,lat,ids,d,de=l.split('|'); assert set(ids.split(','))<=PIDS,ids
    PL.append([old,orig,today,etoday,float(lon),float(lat),ids,d]); EPL.append([orig,etoday,de])
LINES={k:dict(n=v[0],c=v[2],pts=v[3]) for k,v in M.LINES.items()}
WIDE={'m_200','m_117','m_1050','m_1300','m_1840'}
MAPS=[]; EM={}
for mid,n,t,per,year,d,de,areas,marks,ln,pts in M.MAPS:
    assert per in PIDS and set(pts.split(','))<=PIDS, mid
    MAPS.append(dict(id=mid,n=n,t=t,per=per,year=year,d=d,areas=[a for a in areas],marks=marks,lines=ln,pts=pts,wide=int(mid in WIDE)))
EMN={'m_3100':('c. 3100 BC','Union of the Two Lands'),'m_2500':('c. 2500 BC','Old Kingdom: the pyramid age'),'m_1850':('c. 1850 BC','Middle Kingdom and Nubian forts'),'m_1450':('c. 1450 BC','New Kingdom empire'),'m_700':('c. 700 BC','Kushite rule over the Nile'),'m_200':('c. 250 BC','The Ptolemaic Kingdom'),'m_117':('AD 117','Roman Egypt'),'m_1050':('c. 1050','Fatimid Caliphate'),'m_1300':('c. 1300','Mamluk Sultanate'),'m_1840':('c. 1838',"Muhammad Ali's expansion"),'m_now':('Today','Egypt and its neighbours')}
for m,(row) in zip(MAPS,M.MAPS): EM[m['id']]=dict(n=EMN[m['id']][0],t=EMN[m['id']][1],d=row[6])
wjs('data-places.js',{'PL':PL,'LINES':LINES,'MAPS':MAPS}); wen('en-places.js',{'PL':EPL,'LINES':{k:v[1] for k,v in M.LINES.items()},'MAPS':EM})
WREG=['中国','东南亚','亚洲其他','欧洲','中东与非洲','美洲','全球']; EWR=['China','Southeast Asia','Rest of Asia','Europe','Middle East & Africa','Americas','Global']
WORLD=[]; EWD=[]
for l in lines('world.txt'):
    y,r,t,q,te=l.split('|'); WORLD.append([int(y),WREG[int(r)],t,q]); EWD.append(te)
wjs('data-world.js',{'WREG':WREG,'WORLD':WORLD}); wen('en-world.js',{'WREG':dict(zip(WREG,EWR)),'WORLD':EWD})
# 故事
L=lines('stories.txt'); ST=[]; i=0
while i<len(L):
    a=L[i].split('|'); sid,p,y,leg,zh,en,ppl,q,qen=a; i+=1
    body=[]
    while i<len(L) and L[i][0]!='=': body.append(L[i]); i+=1
    assert len(body)==4 and p in PIDS, sid
    ST.append(dict(id=sid[1:],p=p,y=int(y),zh=zh,en=en,tzh='\n\n'.join(body[:2]),ten='\n\n'.join(body[2:]),legend=leg=='1',people=[x for x in ppl.split(',') if x],q=q,qen=qen))
wjs('data-stories.js',{'STORIES':ST})
G=[]
for gid,zh,en,dzh,den,nodes,edges in M.GRAPHS:
    ids={n[0] for n in nodes}; assert all(a in ids and b in ids for a,b,*_ in edges),gid
    G.append(dict(id=gid,zh=zh,en=en,dzh=dzh,den=den,nodes=[dict(id=n[0],x=n[1],y=n[2],zh=n[3],en=n[4],szh=n[5],sen=n[6],k='m' if n[7] else 'p') for n in nodes],edges=[dict(a=a,b=b,t=t,zh=z,en=e) for a,b,t,z,e in edges]))
wjs('data-graphs.js',{'GRAPHS':G})
assert all(m[0] in PIDS for m in M.MEDIA)
wjs('data-media.js',{'MEDIA':[list(m) for m in M.MEDIA]})
shutil.copy(os.path.join(out,'..','india-history','data-china.js'), os.path.join(out,'data-china.js'))
# 底图
if len(sys.argv)>1:
    src=sys.argv[1]; MINLON,MAXLON,MINLAT,MAXLAT,K=9,46,4,38,0.89
    PX=lambda lon,lat: (round((lon-MINLON)*K*30), round((MAXLAT-lat)*30))
    def clip(ring):
        for ax,v,keep in ((0,MINLON,1),(0,MAXLON,-1),(1,MINLAT,1),(1,MAXLAT,-1)):
            res=[]
            for i,cur in enumerate(ring):
                prv=ring[i-1]; ci=(cur[ax]-v)*keep>=0; pi=(prv[ax]-v)*keep>=0
                if ci!=pi:
                    t=(v-prv[ax])/(cur[ax]-prv[ax]); res.append([prv[0]+t*(cur[0]-prv[0]), prv[1]+t*(cur[1]-prv[1])])
                if ci: res.append(cur)
            ring=res
            if not ring: break
        return ring
    def path(pts, close):
        q=[]
        for p in pts:
            x=PX(*p)
            if not q or abs(x[0]-q[-1][0])+abs(x[1]-q[-1][1])>1: q.append(x)
        if len(q)<(3 if close else 2): return ''
        return 'M'+' '.join(f'{x},{y}' for x,y in q)+('Z' if close else '')
    load=lambda n: json.load(open(os.path.join(src,n+'.geojson'),encoding='utf-8'))['features']
    P={}
    for f in load('ne_50m_admin_0_countries'):
        g=f['geometry']; polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
        d=''.join(path(clip(poly[0]),True) for poly in polys)
        if d: P[f['properties']['NAME']]=d
    riv=''
    for f in load('ne_50m_rivers_lake_centerlines'):
        n=(f['properties'].get('name') or '')
        if not re.search(r'Nile|Nil |Atbara|Euphrates|Tigris|Jordan|Bahr|Sobat',n): continue
        g=f['geometry']; ls=g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]
        for ln in ls:
            seg=[c for c in ln if MINLON<=c[0]<=MAXLON and MINLAT<=c[1]<=MAXLAT]
            riv+=path(seg,False)
    disputed=path([(34.1,22),(36.9,22),(35.6,23.15),(34.1,22)],True)+path([(33.2,22),(34.1,22),(33.6,21.75),(33.2,21.75)],True)
    os.makedirs(os.path.join(out,'lib'),exist_ok=True)
    W('lib/geo.js','// 底图：Natural Earth 1:50m 国家与河流（公有领域）；经度乘0.89，每度30像素。国界按原样，不代表任何立场\nwindow.GEO='+J(dict(k=K,w=PX(MAXLON,MAXLAT)[0],h=PX(MINLON,MINLAT)[1],minLon=MINLON,maxLat=MAXLAT,p=P,rivers=riv,disputed=disputed))+';\n')
print('periods',len(PER),'rulers',sum(map(len,RUL.values())),'presidents',len(PM),'pms',len(PRES),'events',len(EVT),'laws',len(LAWS),'people',len(PEOPLE),'places',len(PL),'maps',len(MAPS),'world',len(WORLD),'stories',len(ST),'graphs',len(G),'videos',len(M.MEDIA))
