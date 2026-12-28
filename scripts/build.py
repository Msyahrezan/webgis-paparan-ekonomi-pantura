import json,base64,gzip,re
import os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
NIM=['15122120','15122106']
O='data/';N='node_modules/';b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
d=json.load(open(O+'data.json')); L=b('assets/logo_itb.png')
im={k:b(f"{O}img/{k}.{v['t']}") for k,v in d['img'].items()}
css=open(N+'maplibre-gl/dist/maplibre-gl.css').read(); js=open(N+'maplibre-gl/dist/maplibre-gl.js').read().replace('</script','<\\/script'); js=re.sub(r'//# sourceMappingURL.*','',js)
ff=''.join('@font-face{font-family:"Source Sans 3";font-weight:%d;font-display:block;src:url(data:font/woff2;base64,%s) format("woff2")}'%(w,b(N+f'@fontsource/source-sans-3/files/source-sans-3-latin-{w}-normal.woff2')) for w in(400,600,700)); ff+=''.join('@font-face{font-family:"%s";font-weight:%d;src:url(data:font/woff2;base64,%s) format("woff2")}'%('MapSans' if w==400 else 'MapSans Bold',w,b(N+f'@fontsource/source-sans-3/files/source-sans-3-latin-{max(w,600) if w>400 else 400}-normal.woff2')) for w in(400,700))
d['pola']=json.load(open(O+'pola.json'))
gz=base64.b64encode(gzip.compress(json.dumps(d,separators=(',',':'),ensure_ascii=False).encode(),9)).decode()
S=sorted({s for r in d['notes'].values() for v in ([r] if 'c' in r else r.values()) for s in v['s']})
esc=lambda s:s.replace('&','&amp;').replace('<','&lt;')
who=[n+(f' ({q})' if q else '') for n,q in zip(('Muhammad Syahrezan Ismail','Rayhan Fadhil Muhamad'),NIM)]
about=f'''<dialog aria-labelledby=ab><div class=dl><button class=x aria-label=Close></button><h2 id=ab>About this WebGIS</h2><p>Economic Exposure and Potential Loss on the north coast of Java, a student project for Merdeka Belajar Kampus Merdeka, Cadastral System and GIS.</p><div class=who><img src="data:image/png;base64,{L}" alt="Institut Teknologi Bandung logo"><p><b>Prepared by</b><br>{who[0]}<br>{who[1]}<br>Geodesy and Geomatics Engineering, Institut Teknologi Bandung</p></div>
<h3>Using the map</h3><ul><li>Choose a study area at the top, then a theme in the panel.</li><li>Click the map to see what is at that point and a summary of the village.</li><li>Click a legend entry to show or hide it, and a table heading to sort.</li><li>The buttons on the right control layers, 3D columns, measuring, and saving an image.</li></ul>
<h3>Limits</h3><ul><li>All results come from secondary data and have not been checked in the field.</li><li>Asset values and flood scenarios are preliminary. Water levels are assumptions, not tidal data.</li><li>Asset values appear as relative classes. Monetary figures are in the written report.</li><li>Boundaries come from HDX/BPS 2020. They are not cadastral boundaries and not an official BIG reference.</li></ul>
<h3>Map symbols</h3><p>Colors and symbol shapes follow SNI 6502.2:2010 and Head of BIG Regulation No. 3 of 2016 where these define them. The factory symbol and the colors for industry, mangrove, wetland, flood levels, change, and value classes are our own choice, because these two documents do not define them. This is not an official BIG map.</p><h3>Data sources</h3><ul>{''.join('<li>'+esc(s)+'</li>' for s in S)}</ul><p>Processed in UTM zone 49S (EPSG:32749) and displayed in Web Mercator. Map library: MapLibre GL JS.</p><p>Contains data © OpenStreetMap contributors and Overture Maps Foundation (ODbL), © ESA WorldCover project (CC BY 4.0), GLAD (CC BY), modified Copernicus Sentinel data 2026, and data produced using Copernicus WorldDEM-30. See DATA_LICENSES.md in the source repository.</p></div></dialog>'''
app=open('src/app.js').read()
for i,q in enumerate(NIM): app=app.replace("h('span',{},'%NIM_"+str(i+1)+"%')","h('span',{},'"+q+"')")
H=f'''<!DOCTYPE html>
<html lang=en data-m=dark><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Economic Exposure and Potential Loss, North Coast of Java</title><link rel=icon href="data:image/png;base64,{L}"><style>{css}
{ff}
{open('src/app.css').read()}</style></head><body>
<div id=load><img src="data:image/png;base64,{L}" alt=""><b>Economic Exposure and Potential Loss</b><p role=status>Loading map data</p></div>
<header><div class=brand><img src="data:image/png;base64,{L}" alt="Institut Teknologi Bandung"><div><h1>Economic Exposure and Potential Loss</h1><p>North Coast of Java</p></div></div><nav aria-label="Study area"></nav><select id=regsel aria-label="Study area"></select><div class=search><input id=q type=search placeholder="Find a village or place" aria-label="Find a village or place" autocomplete=off><div class=sug id=sug hidden></div></div><button class=ib id=md></button><button class=txt id=about>About</button></header>
<aside><button id=grab aria-label="Expand or collapse panel"></button><div class=tabs role=tablist aria-label=Theme></div><div id=body role=tabpanel></div></aside>
<main><div id=map></div><div id=map2 style="display:none"></div><div id=swipe hidden><button aria-label="Move divider with arrow keys"></button></div><div class=tag id=tl hidden></div><div class=tag id=tr hidden></div><div class=ctl></div><section class=card id=card hidden aria-label="Selected place"></section><section class=card id=lay hidden aria-label=Layers></section><div id=hud aria-label="Key figures"></div><div id=d3cap hidden></div><div id=msg hidden role=status></div><div id=attr></div><div class=status><span id=xy style="white-space:pre"></span><span class=sc><span id=scalet></span><span id=scale></span></span></div></main>
{about}
<script type="text/plain" id=d-data>{gz}</script><script type="text/plain" id=d-tiles>{b(O+'tiles.bin')}</script><script type="application/json" id=d-tx>{open(O+'tiles.json').read()}</script><script type="application/json" id=d-img>{json.dumps(im,separators=(',',':'))}</script>
<script>{js}</script><script>{app}</script></body></html>'''
open('index.html','w',encoding='utf-8').write(H); print(len(H)/1e6,'MB')
assert not re.search(r'miliar|\bRp|IDR|nir_m',json.dumps(d)),'rupiah'
