import json

with open('data.json') as f:
    data = json.load(f)

VME_COLORS = {
    "Nephtheidae medow":       "#FF6B6B",
    "Softbottom coral garden": "#FF9F43",
    "Cold water sponge":       "#54A0FF",
    "Hardbottom coral garden": "#FF4757",
    "Seapen fields":           "#A29BFE",
    "Hardbottom sponge garden":"#00D2D3",
    "Softbottom sponge garden":"#1DD1A1",
    "Umbellula fields":        "#F368E0",
}

# Build compact JS array: [lat, lon, antall, indicatorIndex, date, source, cruise, noIndicator]
# indicatorIndex maps to VME_COLORS keys
indicators = list(VME_COLORS.keys())
indicator_idx = {k: i for i, k in enumerate(indicators)}

points = []
for r in data:
    lat = r.get('breddegrad')
    lon = r.get('lengdegrad')
    if lat is None or lon is None:
        continue
    ind_en = r.get('indicatorVME', '')
    idx = indicator_idx.get(ind_en, 0)
    points.append([
        round(lat, 6),
        round(lon, 6),
        r.get('antall', 0),
        idx,
        r.get('dato', ''),
        r.get('opphav', ''),
        r.get('toktNummer', ''),
        r.get('indikatorVME', ''),
    ])

colors_js = json.dumps(list(VME_COLORS.values()))
indicators_js = json.dumps(indicators)
points_js = json.dumps(points)

MAPBOX_URL = "https://api.mapbox.com/styles/v1/maw624/clslvsyrz01qs01qsf9693vun/tiles/256/{z}/{x}/{y}@2x" # TODO: add token

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>VME Observations — ODP Dataset 5e12dad0</title>

  <!-- Leaflet -->
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

  <!-- MarkerCluster -->
  <link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css"/>
  <link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css"/>
  <script src="https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js"></script>

  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #0a0e1a; color: #e0e6f0; height: 100vh; display: flex; flex-direction: column; }}

    #header {{
      background: #0d1220;
      border-bottom: 1px solid #1e2d45;
      padding: 12px 20px;
      display: flex;
      align-items: center;
      gap: 16px;
      flex-shrink: 0;
    }}
    #header h1 {{ font-size: 16px; font-weight: 600; color: #7eb8ff; letter-spacing: 0.3px; }}
    #header span {{ font-size: 12px; color: #6b7fa0; }}
    #counter {{ margin-left: auto; background: #1a2640; border: 1px solid #2a3d5e; border-radius: 6px; padding: 4px 12px; font-size: 12px; color: #7eb8ff; }}

    #main {{ display: flex; flex: 1; overflow: hidden; }}

    #sidebar {{
      width: 260px;
      background: #0d1220;
      border-right: 1px solid #1e2d45;
      display: flex;
      flex-direction: column;
      overflow-y: auto;
      flex-shrink: 0;
    }}

    .sidebar-section {{
      padding: 16px;
      border-bottom: 1px solid #1a2535;
    }}
    .sidebar-section h3 {{
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 1px;
      text-transform: uppercase;
      color: #4a6080;
      margin-bottom: 12px;
    }}

    .filter-item {{
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 5px 0;
      cursor: pointer;
    }}
    .filter-item input[type=checkbox] {{ width: 14px; height: 14px; cursor: pointer; accent-color: #7eb8ff; }}
    .filter-swatch {{
      width: 12px; height: 12px;
      border-radius: 50%;
      flex-shrink: 0;
    }}
    .filter-label {{ font-size: 12px; color: #c0ccdd; flex: 1; }}
    .filter-count {{ font-size: 11px; color: #4a6080; }}

    #info-panel {{
      margin: 16px;
      background: #111926;
      border: 1px solid #1e2d45;
      border-radius: 8px;
      padding: 14px;
      font-size: 12px;
      min-height: 80px;
      color: #8090a8;
    }}
    #info-panel.active {{ color: #d0dbe8; }}
    #info-panel h4 {{ font-size: 13px; font-weight: 600; color: #7eb8ff; margin-bottom: 8px; }}
    #info-panel .info-row {{ display: flex; gap: 6px; margin-bottom: 4px; }}
    #info-panel .info-key {{ color: #4a6080; min-width: 80px; }}

    #map {{ flex: 1; }}

    .cluster-icon {{
      background: rgba(126, 184, 255, 0.15);
      border: 2px solid rgba(126, 184, 255, 0.5);
      border-radius: 50%;
      color: #7eb8ff;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 700;
      font-size: 12px;
    }}

    .leaflet-popup-content-wrapper {{
      background: #0d1220;
      color: #d0dbe8;
      border: 1px solid #1e2d45;
      border-radius: 8px;
      box-shadow: 0 4px 20px rgba(0,0,0,0.5);
    }}
    .leaflet-popup-tip-container {{ display: none; }}
    .leaflet-popup-content {{ margin: 12px 14px; font-size: 12px; line-height: 1.6; }}
    .popup-title {{ font-size: 13px; font-weight: 600; color: #7eb8ff; margin-bottom: 6px; }}
    .popup-row {{ display: flex; gap: 6px; }}
    .popup-key {{ color: #4a6080; min-width: 70px; }}
    .leaflet-popup-close-button {{ color: #4a6080 !important; top: 8px !important; right: 8px !important; }}

    #zoom-hint {{
      position: absolute;
      bottom: 30px;
      left: 50%;
      transform: translateX(-50%);
      background: rgba(13,18,32,0.85);
      border: 1px solid #1e2d45;
      border-radius: 20px;
      padding: 6px 16px;
      font-size: 11px;
      color: #6b7fa0;
      pointer-events: none;
      z-index: 1000;
      transition: opacity 0.5s;
    }}
  </style>
</head>
<body>

<div id="header">
  <h1>VME Observations — Norwegian Waters</h1>
  <span>ODP · 5e12dad0-8163-4c52-b469-93c2f70d6382</span>
  <div id="counter">Loading…</div>
</div>

<div id="main">
  <div id="sidebar">
    <div class="sidebar-section">
      <h3>About</h3>
      <p style="font-size:11px;color:#6b7fa0;line-height:1.6;">Vulnerable Marine Ecosystem (VME) observation points collected via the Institute of Marine Research (Havforskningsinstituttet). Each point represents a trawl survey sample.</p>
    </div>

    <div class="sidebar-section">
      <h3>Filter by VME Type</h3>
      <div id="filters"></div>
      <button id="select-all" style="margin-top:10px;background:#1a2640;border:1px solid #2a3d5e;color:#7eb8ff;padding:4px 10px;border-radius:4px;font-size:11px;cursor:pointer;">Select All</button>
      <button id="clear-all" style="margin-top:2px;background:#1a2640;border:1px solid #2a3d5e;color:#ff6b6b;padding:4px 10px;border-radius:4px;font-size:11px;cursor:pointer;">Clear All</button>
    </div>

    <div class="sidebar-section">
      <h3>Selected Point</h3>
      <div id="info-panel">Click a point on the map to see details.</div>
    </div>
  </div>

  <div style="position:relative;flex:1;display:flex;">
    <div id="map"></div>
    <div id="zoom-hint">Zoom in to see individual observations</div>
  </div>
</div>

<script>
const COLORS = {colors_js};
const INDICATORS = {indicators_js};
const RAW = {points_js};

// Count per indicator
const counts = new Array(INDICATORS.length).fill(0);
RAW.forEach(p => counts[p[3]]++);

// Map init — centre on Norwegian waters
const map = L.map('map', {{
  center: [68, 14],
  zoom: 5,
  zoomControl: true,
}});

L.tileLayer(
  MAPBOX_URL,
  {{
    attribution: '© <a href="https://www.mapbox.com/">Mapbox</a> | ODP / Havforskningsinstituttet',
    tileSize: 256,
    maxZoom: 20,
  }}
).addTo(map);

// Cluster group
function makeClusterGroup() {{
  return L.markerClusterGroup({{
    maxClusterRadius: 50,
    spiderfyOnMaxZoom: true,
    showCoverageOnHover: false,
    iconCreateFunction(cluster) {{
      const n = cluster.getChildCount();
      const size = n > 1000 ? 48 : n > 100 ? 38 : 30;
      return L.divIcon({{
        html: `<div class="cluster-icon" style="width:${{size}}px;height:${{size}}px;">${{n}}</div>`,
        className: '',
        iconSize: [size, size],
        iconAnchor: [size/2, size/2],
      }});
    }},
  }});
}}

let clusterGroup = makeClusterGroup();
map.addLayer(clusterGroup);

// Marker factory
function makeMarker(pt) {{
  const [lat, lon, antall, idx, date, source, cruise, indNO] = pt;
  const color = COLORS[idx];
  const r = Math.max(4, Math.min(12, 4 + Math.sqrt(antall) * 1.5));
  const m = L.circleMarker([lat, lon], {{
    radius: r,
    fillColor: color,
    color: 'rgba(0,0,0,0.4)',
    weight: 1,
    fillOpacity: 0.85,
  }});
  m.bindPopup(`
    <div class="popup-title" style="border-left:3px solid ${{color}};padding-left:8px;">${{INDICATORS[idx]}}</div>
    <div class="popup-row"><span class="popup-key">Norwegian:</span><span>${{indNO}}</span></div>
    <div class="popup-row"><span class="popup-key">Date:</span><span>${{date}}</span></div>
    <div class="popup-row"><span class="popup-key">Count:</span><span>${{antall}}</span></div>
    <div class="popup-row"><span class="popup-key">Cruise:</span><span>${{cruise}}</span></div>
    <div class="popup-row"><span class="popup-key">Source:</span><span>${{source}}</span></div>
    <div class="popup-row"><span class="popup-key">Lat/Lon:</span><span>${{lat.toFixed(4)}}, ${{lon.toFixed(4)}}</span></div>
  `);
  m.on('click', () => {{
    const panel = document.getElementById('info-panel');
    panel.className = 'active';
    panel.innerHTML = `
      <h4 style="border-left:3px solid ${{color}};padding-left:8px;">${{INDICATORS[idx]}}</h4>
      <div class="info-row"><span class="info-key">Norwegian</span><span>${{indNO}}</span></div>
      <div class="info-row"><span class="info-key">Date</span><span>${{date}}</span></div>
      <div class="info-row"><span class="info-key">Count</span><span>${{antall}}</span></div>
      <div class="info-row"><span class="info-key">Cruise</span><span>${{cruise}}</span></div>
      <div class="info-row"><span class="info-key">Source</span><span>${{source}}</span></div>
      <div class="info-row"><span class="info-key">Lat/Lon</span><span>${{lat.toFixed(4)}}, ${{lon.toFixed(4)}}</span></div>
    `;
  }});
  return m;
}}

// Checkbox state
const active = new Set(INDICATORS.map((_, i) => i));

// Build filters
const filtersDiv = document.getElementById('filters');
INDICATORS.forEach((name, i) => {{
  const item = document.createElement('div');
  item.className = 'filter-item';
  item.innerHTML = `
    <input type="checkbox" id="cb_${{i}}" checked data-idx="${{i}}">
    <div class="filter-swatch" style="background:${{COLORS[i]}}"></div>
    <span class="filter-label">${{name}}</span>
    <span class="filter-count">${{counts[i].toLocaleString()}}</span>
  `;
  item.querySelector('input').addEventListener('change', (e) => {{
    if (e.target.checked) active.add(i); else active.delete(i);
    rebuildMarkers();
  }});
  filtersDiv.appendChild(item);
}});

document.getElementById('select-all').addEventListener('click', () => {{
  document.querySelectorAll('#filters input[type=checkbox]').forEach(cb => {{
    cb.checked = true;
    active.add(parseInt(cb.dataset.idx));
  }});
  rebuildMarkers();
}});

document.getElementById('clear-all').addEventListener('click', () => {{
  document.querySelectorAll('#filters input[type=checkbox]').forEach(cb => {{
    cb.checked = false;
    active.delete(parseInt(cb.dataset.idx));
  }});
  rebuildMarkers();
}});

function rebuildMarkers() {{
  clusterGroup.clearLayers();
  const markers = [];
  RAW.forEach(pt => {{
    if (active.has(pt[3])) markers.push(makeMarker(pt));
  }});
  clusterGroup.addLayers(markers);
  document.getElementById('counter').textContent = markers.length.toLocaleString() + ' observations';
}}

// Initial load
rebuildMarkers();

// Zoom hint
map.on('zoomend', () => {{
  const hint = document.getElementById('zoom-hint');
  hint.style.opacity = map.getZoom() >= 9 ? '0' : '1';
}});
</script>
</body>
</html>"""

with open("north_sea_vme.html", "w", encoding="utf-8") as f:
    f.write(html)

print(f"Generated north_sea_vme.html ({len(html):,} bytes)")
