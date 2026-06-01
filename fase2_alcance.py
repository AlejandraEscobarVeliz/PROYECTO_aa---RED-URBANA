import pandas as pd
import heapq
from collections import defaultdict
import time
import random

def construir_grafo_gigante(ruta_edges, nodos_gigante):
    edges_df = pd.read_csv(ruta_edges)
    
    aristas_gigante = edges_df[
        edges_df['from_id'].isin(nodos_gigante) &
        edges_df['to_id'].isin(nodos_gigante)
    ]
    
    graph = defaultdict(list)
    for row in aristas_gigante.itertuples():
        u    = row.from_id
        v    = row.to_id
        dist = row.distance_m
        graph[u].append((v, dist))
        if row.oneway == 0:
            graph[v].append((u, dist))
    
    return graph


def dijkstra_alcance(graph, origen, limite_m=5000):
    dist = {origen: 0.0}
    heap = [(0.0, origen)]
    alcanzables = 0

    while heap:
        d, u = heapq.heappop(heap)

        if d > limite_m:
            break

        if d > dist.get(u, float('inf')):
            continue

        alcanzables += 1

        for v, peso in graph[u]:
            nueva_dist = d + peso
            if nueva_dist < dist.get(v, float('inf')):
                dist[v] = nueva_dist
                heapq.heappush(heap, (nueva_dist, v))

    return alcanzables, dist


def obtener_sccs_gigante(ruta_edges, ruta_nodes):
    from collections import defaultdict

    edges_df = pd.read_csv(ruta_edges)
    nodes_df = pd.read_csv(ruta_nodes)
    todos_nodos = set(nodes_df['node_id'].astype(int))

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

    for n in todos_nodos:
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

    gigante = max(sccs, key=len)
    return set(gigante)


if __name__ == "__main__":
    print("=" * 55)
    print("FASE 2 — Alcance Vehicular (Dijkstra con límite 5 km)")
    print("=" * 55)

    print("\nObteniendo componente gigante (Kosaraju)...")
    t0 = time.time()
    nodos_gigante = obtener_sccs_gigante("data/edges_clean.csv", "data/nodes_clean.csv")
    print(f"Componente gigante: {len(nodos_gigante):,} nodos  ({time.time()-t0:.1f}s)")

    print("\nConstruyendo subgrafo de la gigante...")
    graph = construir_grafo_gigante("data/edges_clean.csv", nodos_gigante)
    print(f"Subgrafo listo.")

    nodes_df  = pd.read_csv("data/nodes_clean.csv")
    nodes_df  = nodes_df[nodes_df['node_id'].isin(nodos_gigante)].copy()

    lista_nodos = list(nodos_gigante)
    random.seed(42)

    n_centro = nodes_df.loc[
        ((nodes_df['lat'] - nodes_df['lat'].mean()).abs() +
         (nodes_df['lon'] - nodes_df['lon'].mean()).abs()).idxmin(),
        'node_id'
    ]

    origenes = {
        "Nodo aleatorio 1" : random.choice(lista_nodos),
        "Nodo aleatorio 2" : random.choice(lista_nodos),
        "Nodo central"     : int(n_centro),
    }

    print("\n" + "=" * 55)
    print("RESULTADOS — Alcance desde distintos orígenes")
    print("=" * 55)

    for nombre, origen in origenes.items():
        t = time.time()
        alcanzables, distancias = dijkstra_alcance(graph, origen, limite_m=5000)
        elapsed = time.time() - t

        max_dist = max(distancias.values())
        nodos_3km = sum(1 for d in distancias.values() if d <= 3000)
        nodos_5km = sum(1 for d in distancias.values() if d <= 5000)

        print(f"\n  [{nombre}]  nodo_id = {origen}")
        print(f"  Nodos alcanzables (≤ 5 km):  {alcanzables:>8,}")
        print(f"  Nodos alcanzables (≤ 3 km):  {nodos_3km:>8,}")
        print(f"  Distancia máxima alcanzada:  {max_dist/1000:>7.2f} km")
        print(f"  Tiempo Dijkstra:             {elapsed:.3f}s")

    print(f"\nTiempo total: {time.time()-t0:.1f}s")
    print("\n✓ Alcance Vehicular completado.")
