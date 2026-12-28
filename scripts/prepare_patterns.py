# Poligon kelas penggunaan lahan yang memakai pola SNI (tambak, mangrove, rawa, vegetasi). Bidang < 1 ha dilewati; warnanya tetap dari raster.
import json,rasterio,geopandas as gpd,numpy as np
from rasterio.features import shapes,sieve
from shapely.geometry import shape,mapping
import shapely
import os
D=os.environ.get('GIS_DATA','raw/')+'raster/'; F=[]
for r in('demak','semarang','pekalongan','indramayu'):
    with rasterio.open(D+r+'_penggunaan_lahan_10m.tif') as s: a=s.read(1); t=s.transform; crs=s.crs
    for c in(3,5,6,7):
        m=sieve((a==c).astype('uint8'),100,connectivity=4)
        g=[shape(q) for q,v in shapes(m,mask=m==1,transform=t)]
        if not g: continue
        g=gpd.GeoSeries(g,crs=crs).simplify(9); g=g[g.area>8000].to_crs(4326); u=shapely.set_precision(shapely.union_all(g.values),1e-5)
        F.append({'type':'Feature','properties':{'reg':r,'c':c},'geometry':mapping(u)}); print(r,c,len(g))
json.dump({'type':'FeatureCollection','features':F},open('data/pola.json','w'),separators=(',',':'))
