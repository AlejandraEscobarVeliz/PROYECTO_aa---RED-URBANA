import pandas as pd
import time
from collections import defaultdict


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


class UnionFind:
    def __init__(self, nodos):
        self.parent = {n: n for n in nodos}
        self.rank   = {n: 0  for n in nodos}

    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, x, y):
        rx, ry = self.find(x), self.find(y)
        if rx == ry:
            return False
        if self.rank[rx] < self.rank[ry]:
            self.parent[rx] = ry
        elif self.rank[rx] > self.rank[ry]:
            self.parent[ry] = rx
        else:
            self.parent[ry] = rx
            self.rank[rx]  += 1
        return True


def kruskal_mst(ruta_edges, nodos_gigante):
    edges_df = pd.read_csv(ruta_edges)

    aristas = edges_df[
        edges_df['from_id'].isin(nodos_gigante) &
        edges_df['to_id'].isin(nodos_gigante)
    ][['from_id', 'to_id', 'distance_m']].copy()

    aristas_ordenadas = aristas.sort_values('distance_m').itertuples()

    uf          = UnionFind(nodos_gigante)
    mst_peso    = 0.0
    mst_aristas = 0
    objetivo    = len(nodos_gigante) - 1

    for row in aristas_ordenadas:
        if mst_aristas == objetivo:
            break
        if uf.union(row.from_id, row.to_id):
            mst_peso    += row.distance_m
            mst_aristas += 1

    return mst_peso, mst_aristas


if __name__ == "__main__":
    print("=" * 52)
    print("FASE 4 — Red de Emergencia Mínima (MST)")
    print("Algoritmo: Kruskal + Union-Find")
    print("=" * 52)

    print("\nObteniendo componente gigante...")
    t0 = time.time()
    nodos_gigante = obtener_nodos_gigante(
        "data/edges_clean.csv", "data/nodes_clean.csv"
    )
    print(f"Componente gigante: {len(nodos_gigante):,} nodos  ({time.time()-t0:.1f}s)")

    print("\nEjecutando Kruskal...")
    t1 = time.time()
    mst_metros, mst_aristas = kruskal_mst("data/edges_clean.csv", nodos_gigante)
    t_kruskal = time.time() - t1

    mst_km = mst_metros / 1000.0

    edges_df = pd.read_csv("data/edges_clean.csv")
    aristas_gigante = edges_df[
        edges_df['from_id'].isin(nodos_gigante) &
        edges_df['to_id'].isin(nodos_gigante)
    ]
    total_aristas   = len(aristas_gigante)
    total_km        = aristas_gigante['distance_m'].sum() / 1000.0
    reduccion_pct   = (1 - mst_km / total_km) * 100

    print("\n" + "=" * 52)
    print("RESULTADOS")
    print("=" * 52)
    print(f"Nodos en la gigante:         {len(nodos_gigante):>10,}")
    print(f"Aristas en el MST:           {mst_aristas:>10,}  (= V - 1)")
    print(f"Distancia total MST:         {mst_km:>10,.2f} km")
    print(f"Distancia total red original:{total_km:>10,.2f} km")
    print(f"Reducción lograda:           {reduccion_pct:>9.1f}%")
    print(f"Aristas en red original:     {total_aristas:>10,}")
    print(f"Aristas en MST:              {mst_aristas:>10,}")
    print(f"Aristas eliminadas:          {total_aristas - mst_aristas:>10,}")
    print(f"\nTiempo Kruskal:              {t_kruskal:>9.2f}s")
    print(f"Tiempo total:                {time.time()-t0:>9.1f}s")
    print("\n✓ Red de emergencia minima completada.")
