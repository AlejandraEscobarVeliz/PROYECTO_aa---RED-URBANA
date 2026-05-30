import pandas as pd

edges = pd.read_csv("data/edges.csv")
nodes = pd.read_csv("data/nodes.csv")

print(f"edges original:  {len(edges):,} filas")
print(f"nodes original:  {len(nodes):,} filas")

reporte = {}

mask_loop = edges['from_id'] == edges['to_id']
reporte['autoloops'] = mask_loop.sum()
edges = edges[~mask_loop].copy()
print(f"Paso 1 — Autoloops eliminados:           {reporte['autoloops']:>6,}")

antes = len(edges)
edges = edges.sort_values('distance_m').drop_duplicates(
    subset=['from_id', 'to_id'], keep='first'
)
reporte['duplicados'] = antes - len(edges)
print(f"Paso 2 — Duplicados eliminados:          {reporte['duplicados']:>6,}")

mask_corta = edges['distance_m'] < 0.5
reporte['dist_corta'] = mask_corta.sum()
edges = edges[~mask_corta].copy()
print(f"Paso 3 — Distancias < 0.5 m eliminadas: {reporte['dist_corta']:>6,}")

VELOCIDAD_DEFAULT = {
    'motorway': 100, 'trunk': 90, 'trunk_link': 70,
    'primary': 60, 'primary_link': 50,
    'secondary': 50, 'secondary_link': 40,
    'tertiary': 40, 'unclassified': 30,
    'residential': 30, 'service': 20,
    'track': 20, 'track_grade1': 20, 'track_grade2': 15,
    'track_grade3': 15, 'track_grade4': 10, 'track_grade5': 10,
    'path': 10, 'footway': 10, 'steps': 5,
    'cycleway': 20, 'pedestrian': 10, 'living_street': 20,
}
FALLBACK = 30

mask_speed = edges['maxspeed'] > 200
reporte['maxspeed_corregidos'] = mask_speed.sum()
if mask_speed.sum() > 0:
    edges.loc[mask_speed, 'maxspeed'] = edges.loc[mask_speed, 'fclass'].map(
        lambda f: VELOCIDAD_DEFAULT.get(f, FALLBACK)
    )
print(f"Paso 4 — maxspeed imposibles corregidos: {reporte['maxspeed_corregidos']:>6,}")

nodos_activos = set(edges['from_id']).union(set(edges['to_id']))
antes_nodes = len(nodes)
nodes = nodes[nodes['node_id'].isin(nodos_activos)].copy()
reporte['nodos_eliminados'] = antes_nodes - len(nodes)
print(f"Paso 5 — Nodos huérfanos eliminados:     {reporte['nodos_eliminados']:>6,}")

edges.to_csv("data/edges_clean.csv", index=False)
nodes.to_csv("data/nodes_clean.csv", index=False)

print()
print("=" * 46)
print(f"edges limpias:  {len(edges):,}")
print(f"nodes limpios:  {len(nodes):,}")
print("Archivos guardados en data/")
