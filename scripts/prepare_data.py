# Mengolah data GIS mentah menjadi berkas di folder data/. Data mentahnya tidak ada di repo ini,
# jadi skrip ini disertakan sebagai dokumentasi metode. Atur lokasi masukan lewat variabel lingkungan.
import os
import geopandas as gpd,pandas as pd,numpy as np,json,shapely,rasterio,io,subprocess,sqlite3,struct,os,re
from rasterio.warp import reproject,Resampling,calculate_default_transform,transform_bounds
from rasterio.features import rasterize
from PIL import Image
D=os.environ.get('GIS_DATA','raw/');V3=os.environ.get('GIS_RASTER','raw/raster20/');O='data/'
R=['demak','semarang','pekalongan','indramayu']
Z={'demak':'Data_Spasial_Sayung/Data_Spasial_Sayung','semarang':'Data_Spasial_Pesisir_Semarang/Data_Spasial_Pesisir_Semarang','pekalongan':'Data_Spasial_Pesisir_Pekalongan/Data_Spasial_Pesisir_Pekalongan','indramayu':'Data_Spasial_Pesisir_Indramayu/Data_Spasial_Pesisir_Indramayu'}
S20=json.load(open(D+'stat20.json'));ST=json.load(open(D+'stat.json'));ISI=json.load(open(D+'isi_peta.json'))
def gj(g,nd=5):
    g=g.to_crs(4326); g=g.set_geometry(shapely.set_precision(g.geometry.values,10**-nd)); g=g[~g.geometry.is_empty]
    d=json.loads(g.to_json(drop_id=True)); 
    def rr(c): return [rr(x) for x in c] if isinstance(c[0],list) else [round(c[0],nd),round(c[1],nd)]
    for f in d['features']:
        q=f['geometry']; q['coordinates']=rr(q['coordinates']); f['properties']={k:v for k,v in f['properties'].items() if v is not None and v==v}
    d.pop('crs',None); return d
def cov(g,t): g=g.copy(); g['geometry']=shapely.coverage_simplify(g.geometry.values,t); return g
OUT={'img':{},'reg':{}}
TI={k:[] for k in('b','fp','r','w','p','u','f')}
VC=[];KC=[];vid=0
LV={'demak':('nir_maks_2017',[1e5,6e5,1e6,1.2e6]),'pekalongan':('nilai_ganti_miliar',[2000,3000]),'indramayu':('garam_ha',[15,50,200,400])}
for r in R:
    f=D+r+'.gpkg'; d=gpd.read_file(f,layer='batas_desa'); k=gpd.read_file(f,layer='batas_kecamatan'); b=gpd.read_file(f,layer='bangunan'); j=gpd.read_file(f,layer='jalan_rel'); fa=gpd.read_file(f,layer='fasilitas')
    d['id']=range(vid,vid+len(d)); vid+=len(d); d['reg']=r
    if r=='semarang': nv=k.set_index('kecamatan').nir_min; d['cls']=d.kecamatan.map(lambda x:None if nv[x]!=nv[x] else (1 if nv[x]<6e5 else 2))
    else:
        c,br=LV[r]; d['cls']=[None if v!=v else 1+sum(v>=q for q in br) for v in d[c]]
        if r=='indramayu': d['salt']=d[c]
        else: d=d.drop(columns=[c])
    # bangunan per desa
    b['key']=b.desa.str.replace(r' \(.*\)','',regex=True)+'|'+b.kecamatan; d['key']=d.desa+'|'+d.kecamatan
    assert set(b.key)<=set(d.key),set(b.key)-set(d.key)
    b['v']=b.key.map(d.set_index('key').id); b['skenario']=b.skenario.astype(int)
    d['roof']=d.id.map(b.groupby('v').luas_m2.sum()/1e4).fillna(0).round(1)
    for s in(1,2,3):
        q=b[(b.skenario>0)&(b.skenario<=s)]; d['fb%d'%s]=d.id.map(q.groupby('v').size()).fillna(0).astype(int); d['fr%d'%s]=d.id.map(q.groupby('v').luas_m2.sum()/1e4).fillna(0).round(2)
        print(r,s,'bangunan',d['fb%d'%s].sum(),ST[r]['sk'][str(s)]['bangunan'],'atap',d['fr%d'%s].sum().round(1),ST[r]['sk'][str(s)]['atap_ha'],'ha',d['genangan_s%d_ha'%s].sum().round(1),ST[r]['sk'][str(s)]['genangan_darat_ha'])
    q=gpd.sjoin(fa,d[['id','geometry']].rename(columns={'id':'v'}),predicate='within'); d['fac']=d.id.map(q.groupby('v').size()).fillna(0).astype(int)
    fa['v']=q[~q.index.duplicated()].v
    o=gpd.overlay(j[j.kategori!='Rel kereta'][['geometry']],d[['id','geometry']],how='intersection',keep_geom_type=True); d['road']=d.id.map(o.length.groupby(o.id).sum()/1e3).fillna(0).round(1)
    # perubahan
    T={(x[0],x[1]):x for x in S20[r]['desa']}
    for n,i in(('w07',3),('w15',4),('w26',5),('lw',6),('wl',7),('bu05',8),('bu20',9)): d[n]=[T[(a,c)][i] for a,c in zip(d.desa,d.kecamatan)]
    d=d.rename(columns={'desa':'n','kecamatan':'k','kabupaten':'kab','luas_ha':'ha','terbangun_ha':'l1','industri_ha':'l2','tambak_osm_ha':'l3','pertanian_ha':'l4','mangrove_ha':'l5','air_ha':'l9','jml_bangunan':'bld','genangan_s1_ha':'f1','genangan_s2_ha':'f2','genangan_s3_ha':'f3','daratan_ha':'land','penduduk_2024':'pop'})
    keep=['id','reg','n','k','kab','ha','land','l1','l2','l3','l4','l5','l9','bld','roof','fac','road','f1','f2','f3','fb1','fb2','fb3','fr1','fr2','fr3','w07','w15','w26','lw','wl','bu05','bu20','cls','salt','pop']
    d=d[[c for c in keep if c in d]+['geometry']]; print(d.isna().sum()[lambda x:x>0].to_dict(), 'coverage',shapely.coverage_is_valid(d.geometry.values))
    VC.append(cov(d,6)); k['reg']=r; KC.append(cov(k[['kecamatan','kabupaten','reg','geometry']],6))
    e=k.to_crs(4326).total_bounds; OUT['reg'][r]={'b':[round(float(x),4) for x in e]}
    b['g']=R.index(r); j['g']=R.index(r); b['s']=b.skenario; b['a']=b.luas_m2.round().astype(int); b['c']=b.kelas
    TI['b'].append(b[['g','s','a','c','v','sumber','geometry']].rename(columns={'sumber':'o'}))
    q=b[b.skenario>0][['g','s','a','v','geometry']].copy(); q['geometry']=q.representative_point(); TI['fp'].append(q)
    K={'Jalan tol':1,'Jalan arteri':2,'Jalan kolektor':3,'Rel kereta':4,'Jalan lokal':5}
    j['t']=j.kategori.map(K); j['n']=j.nama; TI['r'].append(j[['g','t','n','geometry']])
    w=gpd.read_file(f,layer='sungai_saluran'); w['g']=R.index(r); w['n']=w.nama; TI['w'].append(w[['g','n','kelas','geometry']].rename(columns={'kelas':'c'}))
    w=gpd.read_file(f,layer='jaringan_listrik'); w['g']=R.index(r); w['n']=w.nama; TI['p'].append(w[['g','n','geometry']])
    w=gpd.read_file(f,layer='guna_lahan_osm'); w['g']=R.index(r); w['n']=w.nama; w['t']=w.jenis.map({'industri':1,'tambak':2,'lahan basah (belum dirinci)':3,'mangrove':4,'sawah/ladang':5,'permukiman':6}); w['a']=w.luas_ha; assert w.t.notna().all(); TI['u'].append(w[['g','t','n','a','geometry']])
    G={'Pendidikan':1,'Kesehatan':2,'Peribadatan':3,'Pemerintahan':4,'Pasar':5,'Industri/pabrik':6}
    fa['t']=fa.kelompok.map(G); fa['n']=fa.nama; fa['c']=fa.kategori.str.replace('_',' '); fa['reg']=r; TI['f'].append(fa[['t','n','c','v','reg','geometry']])
    # raster
    def warp(src,name,rs,mask=False,kind='png',fn=None,bands=1):
        with rasterio.open(src) as s:
            t,w_,h=calculate_default_transform(s.crs,'EPSG:3857',s.width,s.height,*s.bounds)
            a=s.read() if bands>1 else s.read([1]); a=a.astype('f4') if rs!=Resampling.nearest else a
            o=np.zeros((a.shape[0],h,w_),a.dtype); reproject(a,o,src_transform=s.transform,src_crs=s.crs,dst_transform=t,dst_crs='EPSG:3857',resampling=rs)
        M=rasterize([(x,1) for x in k.to_crs(3857).geometry],(h,w_),transform=t)==1
        if mask: 
            ys,xs=np.where(M); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; o=o[:,y0:y1,x0:x1]; M=M[y0:y1,x0:x1]; t=t*rasterio.Affine.translation(x0,y0); h,w_=M.shape
        bb=transform_bounds('EPSG:3857','EPSG:4326',*rasterio.transform.array_bounds(h,w_,t),densify_pts=2)
        im=fn(o,M); p=f'{O}img/{name}.{kind}'
        Image.fromarray(im).save(p,**({'quality':82,'method':6} if kind=='webp' else {'optimize':True}))
        OUT['img'][name]={'b':[round(x,6) for x in bb],'w':w_,'h':h,'t':kind}; print(name,w_,h,os.path.getsize(p)//1024,'KB')
    cl=lambda m:(lambda o,M:np.where(M,o[0]*m,0).astype('u1'))
    N=Resampling.nearest
    warp(D+f'raster/{r}_penggunaan_lahan_10m.tif',r+'_lu',N,True,fn=cl(20)); warp(D+f'raster/{r}_skenario_genangan_10m.tif',r+'_fl',N,True,fn=cl(20)); warp(V3+f'{r}_perubahan_2007_2026_30m.tif',r+'_ch',N,True,fn=cl(20))
    for y in(2000,2005,2010,2015,2020): warp(V3+f'{r}_tutupan_lahan_{y}_30m.tif',f'{r}_gl{y}',N,True,fn=cl(20))
    p=D+'spasial/'+Z[r]+'/raster/'
    warp(p+'copernicus_dem_30m.tif',r+'_dem',Resampling.bilinear,True,fn=lambda o,M:np.where(M,np.clip(np.round((o[0]+5)*10)+1,1,255),0).astype('u1'))
    warp(p+'jrc_occurrence.tif',r+'_jrc',N,True,fn=lambda o,M:np.where(M&(o[0]<=100),o[0]*2,0).astype('u1'))
    for y in(2007,2015,2026):
        for nm,bd,hi in(('sw',(4,3,1),(3500,4000,2000)),('tc',(2,1,0),(2000,2000,2000))):
            if nm=='tc' : 
                pass
            warp(V3+f'{r}_komposit_{y}_30m.tif',f'{r}_{nm}{y}',Resampling.nearest,False,'webp',lambda o,M:np.dstack([np.clip(o[i]/h*255,0,255).astype('u1') for i,h in zip(bd,hi)]+[np.where((o>0).all(0),255,0).astype('u1')]),5)
cat=lambda l:gpd.GeoDataFrame(pd.concat(l,ignore_index=True),crs=l[0].crs)
V=cat(VC); OUT['villages']=gj(V); OUT['districts']=gj(cat(KC))
K=D+'konteks_pantura.gpkg'; L=lambda n:gpd.read_file(K,layer=n)
def nm(s):
    s=str(s); 
    if 'Jakarta Utara' in s: return 'North Jakarta'
    return s[5:]+' City' if s.startswith('Kota ') else s.replace('Kabupaten ','')
g=L('gsw_kabkota_rencana'); g['n']=g.kabkota.map(nm); g['s']=g.status.map(lambda x:1 if x.startswith('Prioritas') else 2 if x.startswith('Diusul') else 3)
g['seg']=g.segmen.map(lambda x:{'belum dirinci':'Not detailed','3 (mulai dari Babelan)':'3 (from Babelan)'}.get(x,x.replace('disimpulkan','inferred'))); g['sn']=g.nama_segmen.map(lambda x:{'belum dirinci':'','Nama segmen belum dirinci':'','Teluk Jakarta':'Jakarta Bay','Teluk Jakarta, sebagian wilayah':'Jakarta Bay, part of the regency'}.get(x,x)); g['p']=g.provinsi.map({'Banten':'Banten','DKI Jakarta':'Jakarta','Jawa Barat':'West Java','Jawa Tengah':'Central Java','Jawa Timur':'East Java'})
g['c']=L('garis_pantai').set_index('kabkota').panjang_disederhanakan_km.reindex(g.kabkota).values
OUT['gsw']=gj(cov(g[['n','s','seg','sn','p','c','wilayah_gsw','geometry']].rename(columns={'wilayah_gsw':'z'}),60),4)
q=L('gsw_wilayah_kerja_laut'); q['geometry']=q.simplify(100); OUT['sea']=gj(q[['wilayah','luas_km2','geometry']],4)
q=L('garis_pantai'); q['geometry']=q.simplify(25); OUT['coast']=gj(q[['geometry']],4)
OUT['toll']=gj(L('tol_semarang_demak')[['geometry']])
q=L('daratan_jawa_kabkota'); q['n']=q.kabkota.map(nm); OUT['java']=gj(cov(q[['n','geometry']],60),4)
q=L('kecamatan_sekitar'); q=q[q.kajian=='tidak'].drop_duplicates(['kecamatan','kabkota']); q['geometry']=q.simplify(10); OUT['near']=gj(q[['kecamatan','geometry']].rename(columns={'kecamatan':'n'}))
q=gpd.read_file(D+'Kecamatan_Pesisir_Pantura.gpkg'); q['geometry']=q.simplify(40); q=q.rename(columns={'district':'n','regency':'g','luas_ha':'ha','lahan_tanaman':'crop','terbangun':'built','air':'water','lahan_basah':'wet','mangrove':'mang'}); q['veg']=(q.pohon+q.semak+q.rumput).round(1); q['g']=q.g.map(nm); print('pantura provs',q.province.unique())
q['p']=q.province.map(lambda x:{'Dki Jakarta':'Jakarta','Jawa Barat':'West Java','Jawa Tengah':'Central Java','Jawa Timur':'East Java'}.get(x,x)); OUT['coastal']=gj(q[['n','g','p','ha','crop','built','water','wet','mang','veg','terbuka','geometry']].rename(columns={'terbuka':'bare'}),4)
OUT['fac']=gj(cat(TI['f']))
OUT['stat']={r:{'lu':ST[r]['lahan_ha'],'sk':ST[r]['sk'],'road':ST[r]['jalan_km'],'fac':ST[r]['fasilitas'],'osm':ST[r]['osm_ha'],'bld':ST[r]['bangunan'],'roof':ST[r]['atap_ha'],'glc':S20[r]['glc'],'ch':S20[r]['ubah'],'air':S20[r]['air'],'tot':S20[r]['luas']} for r in R}
OUT['notes']={r:{k:{'c':v['catatan'],'s':v['sumber']} for k,v in ISI[r].items()} for r in R}; OUT['notes']['pantura']={'c':ISI['pantura']['catatan'],'s':ISI['pantura']['sumber']}
json.dump(OUT,open(O+'data.json','w'),separators=(',',':'))
for k in OUT: print(k,len(json.dumps(OUT[k],separators=(',',':')))//1024,'KB')
a=[]
for k,z0 in(('b',13),('fp',8),('r',9),('w',10),('p',9),('u',10)):
    g=cat(TI[k]).to_crs(4326); g=g.explode(index_parts=False) if k!='fp' else g
    p=O+k+'.ndjson'
    with open(p,'w') as h:
        for ft in g.iterfeatures(na='drop',drop_id=True):
            z=z0
            if k=='r': z={1:8,2:8,3:10,4:9,5:12}[ft['properties']['t']]
            ft['tippecanoe']={'minzoom':z}; h.write(json.dumps(ft)+'\n')
    a+=['-L',f'{k}:{p}']
subprocess.run(['tippecanoe','-q','-f','-o',O+'t.mbtiles','-Z8','-z14','-r1','-pf','-pk','-pd','--drop-rate=0','--no-tiny-polygon-reduction','--simplification=2','-P']+a,check=True)
c=sqlite3.connect(O+'t.mbtiles'); ix={};bl=b''; tot={}
for z,x,y,t in c.execute('select zoom_level,tile_column,tile_row,tile_data from tiles order by 1,2,3'):
    ix[f'{z}/{x}/{2**z-1-y}']=[len(bl),len(t)]; bl+=t; tot[z]=tot.get(z,0)+len(t)
open(O+'tiles.bin','wb').write(bl); json.dump(ix,open(O+'tiles.json','w'),separators=(',',':')); print('tiles',len(ix),len(bl)//1024,'KB',tot)
