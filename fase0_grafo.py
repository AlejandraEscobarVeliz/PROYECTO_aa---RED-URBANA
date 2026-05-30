import pandas as pd
from collections import defaultdict

VELOCIDAD_DEFAULT = {
    'motorway': 100, 'trunk': 90, 'trunk_link': 70,
    'primary': 60,   'primary_link': 50,
    'secondary': 50, 'secondary_link': 40,
    'tertiary': 40,  'unclassified': 30,
    'residential': 30, 'service': 20,
    'track': 20, 'track_grade1': 20, 'track_grade2': 15,
    'track_grade3': 15, 'track_grade4': 10, 'track_grade5': 10,
    'path': 10, 'footway': 10, 'steps': 5,
    'cycleway': 20, 'pedestrian': 10, 'living_street': 20,
}
VELOCIDAD_FALLBACK = 30


def calcular_tiempo_min(distancia_m, fclass, maxspeed):
    vel = maxspeed if maxspeed > 0 else VELOCIDAD_DEFAULT.get(fclass, VELOCIDAD_FALLBACK)
    return (distancia_m / 1000.0) / vel * 60.0


def construir_grafo(ruta_edges, ruta_nodes):
    edges_df = pd.read_csv(ruta_edges)
    nodes_df = pd.read_csv(ruta_nodes)

    graph_dist = defaultdict(list)
    graph_time = defaultdict(list)

    for row in edges_df.itertuples():
        u      = row.from_id
        v      = row.to_id
        dist   = row.distance_m
        fclass = row.fclass
        oneway = row.oneway
        mspeed = row.maxspeed

        tiempo = calcular_tiempo_min(dist, fclass, mspeed)

        graph_dist[u].append((v, dist))
        graph_time[u].append((v, tiempo))

        if oneway == 0:
            graph_dist[v].append((u, dist))
            graph_time[v].append((u, tiempo))

    todos_nodos = set(nodes_df['node_id'].astype(int))
    return graph_dist, graph_time, todos_nodos


if __name__ == "__main__":
    import time
    t = time.time()
    gd, gt, nodos = construir_grafo("data/edges_clean.csv", "data/nodes_clean.csv")
    print(f"Nodos:    {len(nodos):,}")
    print(f"Entradas: {sum(len(v) for v in gd.values()):,}")
    print(f"Tiempo:   {time.time()-t:.1f}s")
    print("Grafo construido correctamente.")
