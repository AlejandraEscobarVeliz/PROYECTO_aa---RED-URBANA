import pandas as pd
import heapq
from collections import defaultdict
import time


def construir_grafos(ruta_edges, nodos_gigante):
    edges_df = pd.read_csv(ruta_edges)
    aristas  = edges_df[
        edges_df['from_id'].isin(nodos_gigante) &
        edges_df['to_id'].isin(nodos_gigante)
    ]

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

    graph_dist = defaultdict(list)
    graph_time = defaultdict(list)

    for row in aristas.itertuples():
        u      = row.from_id
        v      = row.to_id
        dist   = row.distance_m
        fclass = row.fclass
        oneway = row.oneway
        mspeed = row.maxspeed

        vel    = mspeed if mspeed > 0 else VELOCIDAD_DEFAULT.get(fclass, 30)
        tiempo = (dist / 1000.0) / vel * 60.0

        graph_dist[u].append((v, dist))
        graph_time[u].append((v, tiempo))

        if oneway == 0:
            graph_dist[v].append((u, dist))
            graph_time[v].append((u, tiempo))

    return graph_dist, graph_time


def dijkstra_con_ruta(graph, origen, destino):
    dist = {origen: 0.0}
    prev = {origen: None}
    heap = [(0.0, origen)]

    while heap:
        d, u = heapq.heappop(heap)

        if u == destino:
            break

        if d > dist.get(u, float('inf')):
            continue

        for v, peso in graph[u]:
            nueva = d + peso
            if nueva < dist.get(v, float('inf')):
                dist[v] = nueva
                prev[v] = u
                heapq.heappush(heap, (nueva, v))

    if destino not in dist:
        return None, None, None

    ruta = []
    nodo = destino
    while nodo is not None:
        ruta.append(nodo)
        nodo = prev.get(nodo)
    ruta.reverse()

    return dist[destino], ruta, dist


def calcular_stats_ruta(ruta, graph_dist, graph_time):
    dist_total = 0.0
    tiempo_total = 0.0

    d_idx = {u: {v: w for v, w in vecinos} for u, vecinos in graph_dist.items()}
    t_idx = {u: {v: w for v, w in vecinos} for u, vecinos in graph_time.items()}

    for i in range(len(ruta) - 1):
        u, v = ruta[i], ruta[i+1]
        dist_total   += d_idx.get(u, {}).get(v, 0)
        tiempo_total += t_idx.get(u, {}).get(v, 0)

    return dist_total, tiempo_total


def obtener_nodos_gigante(ruta_edges, ruta_nodes):
    edges_df = pd.read_csv(ruta_edges)
    nodes_df = pd.read_csv(ruta_nodes)
    todos    = set(nodes_df['node_id'].astype(int))

    graph     = defaultdict(list)
    graph_inv = defaultdict(list)
    for row in edges_df.itertuples():
        u, v = row.from_id, row.to_id
        graph[u].append(v)
        graph_inv[v].append(u)
        if row.oneway == 0:
            graph[v].append(u)
            graph_inv[u].append(v)

    visitado = set()
    pila = []
    def dfs1(inicio):
        stack = [(inicio, 0)]
        while stack:
            n, idx = stack.pop()
            if idx == 0:
                if n in visitado: continue
                visitado.add(n)
                stack.append((n, 1))
                for nb in graph[n]:
                    if nb not in visitado:
                        stack.append((nb, 0))
            else:
                pila.append(n)
    for n in todos:
        if n not in visitado:
            dfs1(n)

    visitado2 = set()
    def dfs2(inicio):
        comp = []
        stack = [inicio]
        while stack:
            n = stack.pop()
            if n in visitado2: continue
            visitado2.add(n)
            comp.append(n)
            for nb in graph_inv[n]:
                if nb not in visitado2:
                    stack.append(nb)
        return comp

    sccs = []
    while pila:
        n = pila.pop()
        if n not in visitado2:
            sccs.append(dfs2(n))

    return set(max(sccs, key=len))


if __name__ == "__main__":
    print("=" * 58)
    print("BONUS — Comparación Distancia vs Tiempo")
    print("Algoritmo: Dijkstra × 2 con pesos distintos")
    print("=" * 58)

    print("\nObteniendo componente gigante...")
    t0 = time.time()
    nodos_gigante = obtener_nodos_gigante(
        "data/edges_clean.csv", "data/nodes_clean.csv"
    )
    print(f"Componente gigante: {len(nodos_gigante):,} nodos  ({time.time()-t0:.1f}s)")

    print("\nConstruyendo grafos de distancia y tiempo...")
    graph_dist, graph_time = construir_grafos("data/edges_clean.csv", nodos_gigante)
    print("Grafos listos.")

    pares = [
        ("Par diámetro (extremos de la red)",  244683, 431256),
        ("Par cercano (nodo central → aleatorio)", 185133, 19058),
    ]

    for nombre, origen, destino in pares:
        print(f"\n{'='*58}")
        print(f"PAR: {nombre}")
        print(f"Origen: {origen}   Destino: {destino}")
        print("=" * 58)

        t = time.time()
        dist_d, ruta_d, _ = dijkstra_con_ruta(graph_dist, origen, destino)
        t_dist = time.time() - t

        t = time.time()
        dist_t, ruta_t, _ = dijkstra_con_ruta(graph_time, origen, destino)
        t_time = time.time() - t

        if dist_d is None or dist_t is None:
            print("  No hay ruta entre estos nodos.")
            continue

        km_ruta_d, min_ruta_d = calcular_stats_ruta(ruta_d, graph_dist, graph_time)
        km_ruta_t, min_ruta_t = calcular_stats_ruta(ruta_t, graph_dist, graph_time)

        nodos_comunes = len(set(ruta_d) & set(ruta_t))
        pct_comun = nodos_comunes / max(len(ruta_d), len(ruta_t)) * 100

        print(f"\n  RUTA MÁS CORTA (por distancia):")
        print(f"    Distancia recorrida:   {km_ruta_d/1000:>10.2f} km")
        print(f"    Tiempo estimado:       {min_ruta_d:>10.1f} min  ({min_ruta_d/60:.2f} horas)")
        print(f"    Nodos en la ruta:      {len(ruta_d):>10,}")
        print(f"    Tiempo Dijkstra:       {t_dist:>10.3f}s")

        print(f"\n  RUTA MÁS RÁPIDA (por tiempo):")
        print(f"    Distancia recorrida:   {km_ruta_t/1000:>10.2f} km")
        print(f"    Tiempo estimado:       {min_ruta_t:>10.1f} min  ({min_ruta_t/60:.2f} horas)")
        print(f"    Nodos en la ruta:      {len(ruta_t):>10,}")
        print(f"    Tiempo Dijkstra:       {t_time:>10.3f}s")

        print(f"\n  DIFERENCIAS:")
        dif_km  = (km_ruta_t - km_ruta_d) / 1000
        dif_min = min_ruta_d - min_ruta_t
        print(f"    La ruta más rápida es {abs(dif_km):.2f} km {'más larga' if dif_km > 0 else 'más corta'}")
        print(f"    La ruta más rápida ahorra {abs(dif_min):.1f} minutos")
        print(f"    Nodos en común:        {nodos_comunes:,} ({pct_comun:.1f}% de la ruta más larga)")

        if set(ruta_d) == set(ruta_t):
            print(f"    Conclusión: ambas rutas son idénticas para este par")
        elif dif_min > 0:
            print(f"    Conclusión: vale la pena tomar la ruta más larga — es {abs(dif_min):.1f} min más rápida")
        else:
            print(f"    Conclusión: la ruta más corta también es la más rápida para este par")

    print(f"\nTiempo total: {time.time()-t0:.1f}s")
    print("\n✓  Ruta por tipo de horario completado.")
