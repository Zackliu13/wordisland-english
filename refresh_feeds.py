import urllib.request, xml.etree.ElementTree as ET, json, datetime, email.utils, concurrent.futures
from pathlib import Path
feeds=[
 ('VOA · 科技','B1','https://learningenglish.voanews.com/api/zmg_pl-vomx-tpeymtm'),
 ('VOA · 生活','B1','https://learningenglish.voanews.com/api/zmmpql-vomx-tpey-_q'),
 ('VOA · 语法','A2–B1','https://learningenglish.voanews.com/api/zoroqql-vomx-tpeptpqq'),
 ('BBC · 世界','B2–C1','https://feeds.bbci.co.uk/news/rss.xml'),
 ('BBC · 科技','B2–C1','https://feeds.bbci.co.uk/news/technology/rss.xml'),
 ('NASA · 宇宙','B2','https://www.nasa.gov/feed/'),
 ('MIT Technology Review','B2–C1','https://www.technologyreview.com/feed/')]
def pull(f):
 name,level,url=f
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'WordIsland educational RSS reader'}),timeout=20) as r: root=ET.fromstring(r.read())
  rows=[]
  for x in root.findall('.//item')[:8]:
   title=x.findtext('title','').strip();link=x.findtext('link','').strip();dt=x.findtext('pubDate','')
   if not title or not link.startswith('https://'):continue
   try: date=email.utils.parsedate_to_datetime(dt).astimezone(datetime.timezone.utc).isoformat()
   except Exception:date=''
   rows.append(dict(source=name,level=level,title=title,url=link,date=date))
  return rows,None
 except Exception as e:return [],{'source':name,'error':str(e)[:120]}
with concurrent.futures.ThreadPoolExecutor(max_workers=7) as ex: results=list(ex.map(pull,feeds))
items=[i for r,e in results for i in r]; errors=[e for r,e in results if e]; unique={i['url']:i for i in items}
out=dict(updated=datetime.datetime.now(datetime.timezone.utc).isoformat(),items=sorted(unique.values(),key=lambda x:x['date'],reverse=True),errors=errors)
if not out['items']:raise SystemExit('All news feeds failed; preserving existing snapshot.')
root=Path(__file__).resolve().parent
(root/'latest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print('Feed items:',len(out['items']),'errors:',errors)
