# WebGIS: Economic Exposure and Potential Loss, North Coast of Java

An interactive map of land use, economic assets, flood scenarios, and 20 years of coastal change in Demak, Semarang, Pekalongan, and Indramayu, with the Giant Sea Wall plan as context.

WebGIS interaktif tentang paparan ekonomi pesisir Pantura. Proyek mahasiswa MBKM, Teknik Geodesi dan Geomatika, Institut Teknologi Bandung.

![Screenshot](assets/screenshot.png)

## Open the map

Download `index.html` and open it in a browser. It is one file of about 24 MB and works offline. Only the satellite and street basemaps need an internet connection.

## Features

- Land use, asset inventory, relative asset value, flood scenarios (+0.5, +1.0, +1.5 m), and change from 2000 to 2026
- Village summaries, search, sortable tables, and CSV download
- Swipe comparison of imagery from 2007, 2015, and 2026
- 3D columns by village, distance and area measurement, and image export
- Colors and symbols based on SNI 6502.2:2010 and Head of BIG Regulation No. 3 of 2016

## Build

Requires Node.js and Python 3.12 or newer.

```
npm install
npm run build
```

This combines `src/` and `data/` into `index.html`. `scripts/prepare_data.py` and `scripts/prepare_patterns.py` show how `data/` was made; the raw GIS files are not included.

## Limits

- All results come from secondary data and have not been checked in the field.
- Flood levels are assumptions, not tidal data. Asset values are shown as relative classes only.
- Boundaries are not cadastral boundaries. This is not an official BIG map.

## Authors

Muhammad Syahrezan Ismail and Rayhan Fadhil Muhamad

## License

Code: [MIT](LICENSE). Data: see [DATA_LICENSES.md](DATA_LICENSES.md).
