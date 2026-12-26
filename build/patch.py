"""从印度页面的 app.js / index.html 改出埃及版（只需在首次建站时运行）。"""
import re, os
here=os.path.dirname(os.path.abspath(__file__)); out=os.path.dirname(here); src=os.path.join(out,'..','india-history')
def R(s, a, b, n=None):
    c=s.count(a); assert c, ('missing', a[:80]); return s.replace(a,b) if n is None else s.replace(a,b,n)
def cut(s, start, end, new, keep_end=True):
    i=s.index(start); j=s.index(end,i); return s[:i]+new+(s[j:] if keep_end else s[j+len(end):])
a=open(os.path.join(src,'app.js'),encoding='utf-8').read()
a=cut(a,"// 地区\nconst KR = {};","\n// 君主\n",'''// 阶段
const KR = Object.fromEntries(PER.map(d => [d.id, [d.g]]));
const KN = Object.fromEntries(GROUPS.map(g => [g.id, [g.n, (EN.GROUPS || {})[g.id]]]));
const kN = k => T(...KN[k]);
''')
# 互换“总理”“总统”：本页 PM 列表放总统，PRES 列表放总理
for x,y in (('总理','总统'),('Prime ministers','Presidents'),('prime minister','president'),('Prime Minister','President')):
    a=a.replace(x,'\x00').replace(y,x).replace('\x00',y)
a=R(a,"'in-lang'","'eg-lang'"); a=R(a,"'in-theme'","'eg-theme'"); a=R(a,"'modi'","'sisi'")
a=R(a,"T('印度历代全史', 'A Complete History of India')","T('埃及历代全史', 'A Complete History of Egypt')")
a=cut(a,"const LINE = [","\nconst drawOverview","const LINE = ['naqada', 'early', 'd4', 'd6', 'fip', 'd12', 'hyksos', 'd18', 'd19', 'd20', 'd22', 'd26', 'd27', 'ptol', 'roman', 'byz', 'caliph', 'fatimid', 'ayyubid', 'bahri', 'burji', 'ottoman', 'ali', 'british', 'kingdom', 'nasser', 'sadat', 'mubarak', 'sisi'];")
a=R(a,"'位君主与总督', 'rulers & governors'","'位法老与君主', 'pharaohs & rulers'")
a=cut(a,"  const curP = PMS.find(p => p.cur)","  $('groups').innerHTML",'''  const curP = PMS.find(p => p.cur), curM = PR.find(p => p.cur);
  $('today').innerHTML = `<h3>${T('今日埃及', 'Egypt today')}</h3><div class="facts">
<div><span>${T('国名', 'Country')}</span>${NB('阿拉伯埃及共和国', 'Arab Republic of Egypt')}</div><div><span>${T('首都', 'Capital')}</span>${NB('开罗（政府迁往新行政首都）', 'Cairo (government moving to the New Capital)')}</div>
<div><span>${T('总统', 'President')}</span><button type="button" class="lnk" data-p="${curP.i}">${NB(curP.n, curP.en)}</button>（${T('2014年起', 'since 2014')}）</div>
<div><span>${T('总理', 'Prime Minister')}</span><button type="button" class="lnk" data-n="${curM.i}">${NB(curM.n, curM.en)}</button>（${T('2018年起', 'since 2018')}）</div>
<div><span>${T('众议院议长', 'Speaker of the House')}</span>${NB('希沙姆·巴达维', 'Hisham Badawi')}</div><div><span>${T('行政区划', 'Divisions')}</span>${T('27个省', '27 governorates')}</div></div>
<p class="small">${T('现任职务核对于2026年12月。', 'Office-holders checked December 2026.')}</p>`;
''')
a=cut(a,"const SEG = [","\nconst Y = y =>","const SEG = [[-9000, -5300, .02], [-5300, -3100, .09], [-3100, -664, .42], [-664, 641, .5], [641, 1517, .65], [1517, 1805, .6], [1805, 1953, 2.2], [1953, NOW + 1, 4]];")
a=cut(a,"const REG = [","\nconst LANES","const REG = [[['埃及各王朝与时期（并立政权并排）', 'Egypt: rivals side by side'], PER.map(d => d.id).join(' ')]];")
a=cut(a,"const TICKS = [","\nconst drawGantt","const TICKS = [-9000, -5300, -3100, -2686, -2181, -1550, -1069, -664, -332, -30, 395, 641, 969, 1250, 1517, 1805, 1882, 1953, 2011];")
a=R(a,"  $('vptable').tBodies","  if (0) $('x').tBodies") if False else a
a=cut(a,"  $('vptable').tBodies[0].innerHTML","\n};\nconst pRow","",True)
a=R(a,"const OFF = ['company', 'raj', 'europe'];","const OFF = [];")
a=R(a,"r.p === 'mughal1' || r.p === 'mughal2'","r.p === 'd18'")
a=cut(a,"const MODERN = [","\nconst LAND","const MODERN = [['开罗', 'Cairo', 31.24, 30.04], ['亚历山大', 'Alexandria', 29.92, 31.2], ['卢克索', 'Luxor', 32.64, 25.69], ['阿斯旺', 'Aswan', 32.9, 24.09], ['苏伊士', 'Suez', 32.55, 29.97], ['耶路撒冷', 'Jerusalem', 35.21, 31.77], ['大马士革', 'Damascus', 36.29, 33.51], ['喀土穆', 'Khartoum', 32.53, 15.6], ['的黎波里', 'Tripoli', 13.19, 32.89]];")
a=R(a,"k === 'India' ? ' in' : ''","k === 'Egypt' ? ' in' : ''")
a=R(a,"let mapI = MAPS.length - 1, showModern = true, showBorder = true, vb = [0, 0, GEO.w, GEO.h];",
"""let mapI = MAPS.length - 1, showModern = true, showBorder = true;
const homeVb = () => { if (MAPS[mapI].wide) return [0, 0, GEO.w, GEO.h]; const w = 21 * GEO.k * 30, h = w * GEO.h / GEO.w; return [(20.5 - GEO.minLon) * GEO.k * 30, (GEO.maxLat - 34.5) * 30, w, h]; };
let vb = homeVb();""")
a=R(a,"mapI = +b.dataset.mi; drawMap(); };","mapI = +b.dataset.mi; vb = homeVb(); drawMap(); };")
a=R(a,"$('zReset').onclick = () => { vb = [0, 0, GEO.w, GEO.h]; drawMap(); };","$('zReset').onclick = () => { vb = homeVb(); drawMap(); };")
a=R(a,"mapI = +g.dataset.mapgo;","mapI = +g.dataset.mapgo; vb = homeVb();")
a=R(a,"印度大事","埃及大事"); a=R(a,"Indian events","Egyptian events"); a=R(a,"T('印度', 'India')","T('埃及', 'Egypt')")
a=R(a,"$('wg').value || 'mug'","$('wg').value || 'new'")
a=R(a,"君主与总督', 'Rulers'","法老与君主', 'Rulers'")
a=R(a,"T('全部地区', 'All regions')","T('全部阶段', 'All eras')"); a=R(a,"T('地区', 'Region')","T('阶段', 'Era')")
# 外部链接
a,n=re.subn(r", `<a class=\"alt\" href=\"https://www\.pmindia\.gov\.in/en/\".*?↗</a>`\)",")",a); assert n==1,n
a,n=re.subn(r", `<a class=\"alt\" href=\"https://prime ministerofindia\.gov\.in/\".*?↗</a>`\)",")",a); assert n==1,n
a,n=re.subn(r", l\.y >= 1836 \? `<a class=\"alt\" href=\"https://www\.indiacode\.nic\.in/\".*?` : ''\)",")",a); assert n==1,n
SRC='''// ===== 资料 =====
const SRC = [
  ['埃及国家信息服务局', 'State Information Service (sis.gov.eg)', 'https://sis.gov.eg/en/'],
  ['金字塔与考古：Digital Egypt for Universities（伦敦大学学院）', 'Digital Egypt for Universities (UCL)', 'https://www.ucl.ac.uk/museums-static/digitalegypt/'],
  ['英文维基百科：埃及历史', 'Wikipedia: History of Egypt', 'https://en.wikipedia.org/wiki/History_of_Egypt'],
  ['英文维基百科：法老列表', 'Wikipedia: List of pharaohs', 'https://en.wikipedia.org/wiki/List_of_pharaohs'],
  ['英文维基百科：2026年的埃及', 'Wikipedia: 2026 in Egypt', 'https://en.wikipedia.org/wiki/2026_in_Egypt'],
  ['中文维基百科：埃及历史', 'Chinese Wikipedia: History of Egypt', wikiUrl('zh', '埃及历史')],
  ['大英百科全书：埃及历史', 'Britannica: History of Egypt', 'https://www.britannica.com/search?query=history+of+Egypt'],
  ['联合国教科文组织：埃及世界遗产', 'UNESCO World Heritage: Egypt', 'https://whc.unesco.org/en/statesparties/eg'],
  ['Natural Earth（地图底图，公共领域）', 'Natural Earth (base map, public domain)', 'https://www.naturalearthdata.com/']
];
const drawSources = () => {
  const rows = [['时期与王朝', 'Periods & dynasties', PER.length, '从史前到今天', 'Prehistory to today'],
    ['法老与君主', 'Pharaohs & rulers', RL.length, '新王国、后期王朝、阿尤布、马穆鲁克、阿里王朝基本收全；早期王朝、中间期、罗马、拜占庭、哈里发总督、奥斯曼总督只收代表人物', 'Near complete for the New Kingdom, Late Period, Ayyubids, Mamluks and the Muhammad Ali line; representative for early, intermediate, Roman, Byzantine, caliphal and Ottoman times'],
    ['总统与总理', 'Presidents & PMs', PMS.length + ' + ' + PR.length, '1952年以来（含代理）', 'Since 1952, incl. acting'],
    ['大事 / 故事 / 关系图', 'Events / stories / charts', `${EV.length} / ${ST.length} / ${GR.length}`, '传说故事已标明', 'Legends are marked'],
    ['法律 / 人物 / 同期世界', 'Laws / people / world', `${LW.length} / ${PP.length} / ${WD.length}`, '人物不含君主与总统', 'People exclude rulers and presidents'],
    ['古今地名 / 时代地图', 'Place names / maps', `${PL.length} / ${MAPS.length}`, '地图范围为手绘示意', 'Map extents are approximate'],
    ['视频', 'Videos', MD.length, '链接与标题来自2026年12月的网页搜索，未逐个播放试看', 'From a December 2026 web search; not watched']];
  const table = `<div class="scroll"><table><thead><tr><th>${T('内容', 'Content')}</th><th>${T('数量', 'Count')}</th><th>${T('说明', 'Notes')}</th></tr></thead><tbody>${rows.map(r => `<tr><td>${esc(T(r[0], r[1]))}</td><td>${r[2]}</td><td>${esc(T(r[3], r[4]))}</td></tr>`).join('')}</tbody></table></div>`;
  const zh = `<div class="note"><b>核对情况与较薄弱的部分：</b><br>
· 2025—2026年的时事查过网页来源（英文维基百科“2026年的埃及”、金字塔报、埃及国家信息服务局等）。<br>
· 更早的年代、君主年份、人物简介、故事和地名依据通行历史知识整理，没有逐条与来源核对。<br>
· 古埃及年代在学者之间有几年到几十年的差别；本页多用“约”。<br>
· 传说故事（如奥西里斯、拉神之眼、冈比西斯失踪大军）已标明，不等于史实。<br>
· 页内维基阅读、维基图片和视频播放需要联网，在 Claude 预览里会被拦截；装成手机应用需要网页版。</div>`;
  const en = `<div class="note"><b>How it was checked:</b> 2025–26 events were checked against web sources (Wikipedia “2026 in Egypt”, Ahram Online, the State Information Service). Older dates, reign years, biographies, stories and place names follow standard accounts and were not each checked. Ancient Egyptian dates differ between scholars by years or decades. Legends are marked. The in-page Wikipedia reader, pictures and videos are blocked inside the Claude preview.</div>`;
  $('srcBody').innerHTML = `<h3>${T('本页收录范围', 'What this page covers')}</h3>${table}${LANG === 'en' ? en : zh}<h3>${T('资料链接', 'Sources')}</h3><ul class="srcs">${SRC.map(([z, e, u]) => `<li><a href="${u}" target="_blank" rel="noopener">${esc(T(z, e))}</a></li>`).join('')}</ul>`;
};

'''
a=cut(a,"// ===== 资料 =====","// ===== 弹窗 =====",SRC)
a=a.replace('1947','1953')
a=R(a,"[1953, 1970, 1990, 2010]","[1953, 1970, 1990, 2010]")
a=a.replace('本页的 GitHub 网页版','本页的网页版').replace('使用本页的 GitHub 网页版','使用本页的网页版').replace('use the GitHub version of this page','use a hosted web version of this page').replace('or the GitHub version of this page','or a hosted web version of this page')
open(os.path.join(out,'app.js'),'w',encoding='utf-8').write(a)

h=open(os.path.join(src,'index.html'),encoding='utf-8').read()
h=cut(h,'<meta name="claude:search"','<link rel="preconnect"','''<meta name="claude:search" content="一个中英文切换的埃及通史网页，从史前尼罗河、法老王朝、希腊罗马、伊斯兰王朝到2026年，有时间轴、法老与君主、总统总理、大事、故事、人物关系图、古今地图、法律、名人和同期中国与世界等标签页。点开任何条目都有弹窗详情和资料链接。明亮的青金石蓝配色，适合手机阅读。">
<meta name="description" content="埃及历代全史：从史前到2026年的时期、法老与君主、总统总理、大事、故事、关系图、古今地图，中英文对照。A complete bilingual history of Egypt.">
''')
h=h.replace('印度历代全史','埃及历代全史').replace('content="印度史"','content="埃及史"').replace('A Complete History of India','A Complete History of Egypt')
h=h.replace('#8a3b12','#14456b').replace('border-bottom:5px solid #138808','border-bottom:5px solid #d4a017')
h=R(h,'data-en="Indus Valley to today · dynasties, rulers, leaders, events">从印度河文明到今天 · 王朝、君主、总理总统、大事一览','data-en="The Nile to today · dynasties, pharaohs, leaders, events">从尼罗河史前到今天 · 王朝、法老、总统总理、大事一览')
h=R(h,'data-en="Rulers">君主','data-en="Pharaohs & rulers">法老君主'); h=R(h,'data-en="PMs & presidents">总理总统','data-en="Presidents & PMs">总统总理')
h=R(h,'data-en="Nine thousand years, all on one line">九千年印度，一条线串起来','data-en="Seven thousand years along the Nile">尼罗河七千年，一条线串起来')
h=R(h,'data-en="Seven eras">七大历史阶段','data-en="Nine eras">九大历史阶段')
h=R(h,'data-en="Arranged in seven eras. Tap a card to read more.">按七个历史阶段排列','data-en="Arranged in nine eras. Tap a card to read more.">按九个历史阶段排列')
h=R(h,'data-en="Time runs from top to bottom; states that existed at the same time sit side by side by region.','data-en="Time runs from top to bottom; rival states sit side by side.')
h=R(h,'同一时期并存的政权按地区并排显示','同一时期并存的政权并排显示')
h=R(h,'data-en="Rulers, sultans, emperors and viceroys">历代君主、苏丹、皇帝与总督','data-en="Pharaohs, kings, caliphs and sultans">历代法老、国王、哈里发与苏丹')
h=R(h,'data-en="Filter by region or search by name (e.g. Ashoka, Akbar, 泰米尔). Viceroys and Governors-General are under the colonial periods.">可按地区筛选，或搜索中英文名字（例如“阿育王”“Akbar”“蒙巴顿”）。总督与副王在殖民时代各组里。','data-en="Filter by era or search by name (e.g. Tutankhamun, Cleopatra, 拉美西斯).">可按历史阶段筛选，或搜索中英文名字（例如“图坦卡蒙”“Cleopatra”“拉美西斯”）。')
h=R(h,'aria-label="地区"','aria-label="阶段"')
h=R(h,'data-en="Prime ministers and presidents since 1947">1947年以来的总理与总统','data-en="Presidents and prime ministers since 1952">1952年以来的总统与总理')
h=R(h,'data-en="Each stripe is one term of a prime minister, coloured by party. Tap a stripe or a name for details.">下面每一段色条代表一届总理任期','data-en="Each stripe is one presidential term since 1953, coloured by party. Tap a stripe or a name for details.">下面每一段色条代表一位总统（或代理元首）的任期')
h=R(h,'placeholder="搜索总理" data-ph-en="Search prime ministers" aria-label="搜索总理"','placeholder="搜索总统" data-ph-en="Search presidents" aria-label="搜索总统"')
h=R(h,'<h3 data-en="Presidents">历任总统','<h3 data-en="Prime ministers since 1952">1952年以来的总理')
h=R(h,'<h3 data-en="Table of prime ministers">总理总表','<h3 data-en="Table of presidents">总统总表')
h=cut(h,'    <h3 data-en="Vice presidents">','  </section>\n  <section class="view" id="v-events">','')
h=R(h,'data-ph-en="Search, e.g. Ashoka, Partition"','data-ph-en="Search, e.g. pyramid, canal"'); h=R(h,'搜索事件，例如“阿育王”“分治”','搜索事件，例如“金字塔”“运河”')
h=R(h,'data-en="Stories of Indian history">印度历史故事','data-en="Stories from Egyptian history">埃及历史故事')
h=R(h,'视频链接与标题于2026年12月查证，没有逐个播放试看。','视频链接与标题来自2026年12月的网页搜索，没有逐个播放试看。')
h=R(h,'data-en="Video links and titles were checked in December 2026; not every video was watched."','data-en="Video links and titles come from a December 2026 web search; they were not watched."')
h=R(h,'用几张图把复杂的师承、亲属与继位关系理清楚。金框是君主或领导人','用几张图把复杂的亲属与继位关系理清楚。金框是君主')
h=R(h,'data-en="Sages, scientists, poets, artists, fighters for freedom, reformers and more (rulers and prime ministers have their own tabs).">哲人、科学家、诗人、艺术家、独立运动人物、改革者等（君主与总理另见各自标签）。','data-en="Thinkers, scientists, writers, artists, queens, reformers and more (rulers and presidents have their own tabs).">哲人、科学家、作家、艺术家、王后、改革者等（君主与总统另见各自标签）。')
h=R(h,'data-en="From Ashoka’s edicts','data-en="From Ashoka’s edicts') if 'Ashoka’s edicts' in h else h
h,n=re.subn(r'data-en="From Ashoka\'s edicts[^"]*">[^<]*','data-en="From the ancient idea of Maat to the 2019 constitutional amendments.">从古埃及的“玛阿特”到2019年修宪。',h); assert n==1
h=R(h,'data-en="India, China and the world">同期印度、中国与世界','data-en="Egypt, China and the world">同期埃及、中国与世界')
h=R(h,'data-en="Indian events mixed in date order with what was happening in China and the rest of the world.">把印度大事','data-en="Egyptian events mixed in date order with what was happening in China and the rest of the world.">把埃及大事')
h=R(h,'data-en="Each Indian period and the Chinese dynasties of its time">印度各时期对应的中国朝代','data-en="Each Egyptian period and the Chinese dynasties of its time">埃及各时期对应的中国朝代')
h=R(h,'<th data-en="India">印度</th>','<th data-en="Egypt">埃及</th>')
h=R(h,'data-en="Prime ministers by time in office (years)">历任总理任期（年）','data-en="Presidents by time in office (years)">历任总统任期（年）')
h=R(h,'data-en="Years in power by party since 1947">1947年以来各政党执政年数','data-en="Years in power by party since 1953">1953年以来各政党执政年数')
h=R(h,'data-en="Reigns of the Mughal emperors (years)">莫卧儿皇帝在位年数','data-en="Reigns in the 18th Dynasty (years)">第十八王朝法老在位年数')
h=R(h,'footer{padding-right:64px}','footer{padding-right:72px;padding-bottom:56px}')
open(os.path.join(out,'index.html'),'w',encoding='utf-8').write(h)
left=[l for l in (h+a).split('\n') if re.search('印度(?!洋|河)|India(?!n Ocean)|莫卧儿|Mughal|阿育王',l)]
print('leftover lines:',len(left)); [print(' ',x[:160]) for x in left]
