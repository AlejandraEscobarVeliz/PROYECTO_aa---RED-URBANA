import pandas as pd
import heapq
from collections import defaultdict
import time
import random

def construir_grafo_gigante(ruta_edges, nodos_gigante):
    edges_df = pd.read_csv(ruta_edges)
    aristas = edges_df[
        edges_df['from_id'].isin(nodos_gigante) &
        edges_df['to_id'].isin(nodos_gigante)
    ]
    graph = defaultdict(list)
    for row in aristas.itertuples():
        u, v, d = row.from_id, row.to_id, row.distance_m
        graph[u].append((v, d))
        if row.oneway == 0:
            graph[v].append((u, d))
    return graph


def dijkstra_completo(graph, origen, nodos):
    dist = {origen: 0.0}
    heap = [(0.0, origen)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist.get(u, float('inf')):
            continue
        for v, peso in graph[u]:
            nd = d + peso
            if nd < dist.get(v, float('inf')):
                dist[v] = nd
                heapq.heappush(heap, (nd, v))
    return dist


def nodo_mas_lejano(dist):
    return max(dist, key=dist.get)


def pseudodiametro(graph, nodos_gigante, k=10):
    lista = list(nodos_gigante)
    random.seed(42)

    mejor_dist   = 0
    mejor_par    = (None, None)
    mejor_camino = {}

    semillas = random.sample(lista, min(k, len(lista)))

    for i, s in enumerate(semillas):
        print(f"  Iteración {i+1}/{len(semillas)} — semilla {s}")

        dist_s = dijkstra_completo(graph, s, nodos_gigante)
        u = nodo_mas_lejano(dist_s)

        dist_u = dijkstra_completo(graph, u, nodos_gigante)
        v = nodo_mas_lejano(dist_u)

        diametro_iter = dist_u[v]

        if diametro_iter > mejor_dist:
            mejor_dist   = diametro_iter
            mejor_par    = (u, v)
            mejor_camino = dist_u

    return mejor_dist, mejor_par, mejor_camino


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
    print("=" * 52)
    print("FASE 3 — Diámetro Vial (Pseudodiámetro)")
    print("Algoritmo: Dijkstra doble iterativo")
    print("=" * 52)

    print("\nObteniendo componente gigante...")
    t0 = time.time()
    nodos_gigante = obtener_nodos_gigante(
        "data/edges_clean.csv", "data/nodes_clean.csv"
    )
    print(f"Componente gigante: {len(nodos_gigante):,} nodos  ({time.time()-t0:.1f}s)")

    print("\nConstruyendo subgrafo...")
    graph = construir_grafo_gigante("data/edges_clean.csv", nodos_gigante)
    print("Subgrafo listo.")

    print("\nCalculando pseudodiámetro (10 iteraciones)...")
    t1 = time.time()
    diametro_m, (nodo_u, nodo_v), dist_final = pseudodiametro(
        graph, nodos_gigante, k=10
    )
    t_total = time.time() - t1

    nodos_dentro = sum(1 for d in dist_final.values() if d <= diametro_m)

    print("\n" + "=" * 52)
    print("RESULTADOS")
    print("=" * 52)
    print(f"Diámetro estimado:         {diametro_m/1000:>10.2f} km")
    print(f"Diámetro estimado:         {diametro_m:>10.0f} m")
    print(f"Nodo extremo U:            {nodo_u:>10,}")
    print(f"Nodo extremo V:            {nodo_v:>10,}")
    print(f"Iteraciones ejecutadas:    {10:>10}")
    print(f"Dijkstras ejecutados:      {20:>10}  (2 por iteración)")
    print(f"Tiempo de cálculo:         {t_total:>9.1f}s")
    print(f"\nDistribución de distancias desde nodo U:")

    rangos = [10000, 25000, 50000, 100000, 200000, float('inf')]
    etiq   = ["≤ 10 km","≤ 25 km","≤ 50 km","≤ 100 km","≤ 200 km","> 200 km"]
    prev   = 0
    for lim, etq in zip(rangos, etiq):
        cnt = sum(1 for d in dist_final.values() if prev < d <= lim)
        print(f"  {etq:<12} {cnt:>8,} nodos")
        prev = lim

    print(f"\nTiempo total: {time.time()-t0:.1f}s")
    print("\n✓ Diametro vial completado.")
