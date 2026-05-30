import pandas as pd
from collections import defaultdict
import time
import sys

def construir_grafos(ruta_edges):
    edges_df = pd.read_csv(ruta_edges)
    
    graph = defaultdict(list)
    graph_inv = defaultdict(list)
    
    for row in edges_df.itertuples():
        u = row.from_id
        v = row.to_id
        graph[u].append(v)
        graph_inv[v].append(u)
        if row.oneway == 0:
            graph[v].append(u)
            graph_inv[u].append(v)
    
    return graph, graph_inv


def dfs_orden(graph, nodo_inicio, visitado, pila):
    stack = [(nodo_inicio, 0)]
    while stack:
        nodo, idx = stack.pop()
        if idx == 0:
            if nodo in visitado:
                continue
            visitado.add(nodo)
            stack.append((nodo, 1))
            for vecino in graph[nodo]:
                if vecino not in visitado:
                    stack.append((vecino, 0))
        else:
            pila.append(nodo)


def dfs_recolectar(graph_inv, nodo_inicio, visitado):
    componente = []
    stack = [nodo_inicio]
    while stack:
        nodo = stack.pop()
        if nodo in visitado:
            continue
        visitado.add(nodo)
        componente.append(nodo)
        for vecino in graph_inv[nodo]:
            if vecino not in visitado:
                stack.append(vecino)
    return componente


def kosaraju(graph, graph_inv, todos_nodos):
    visitado = set()
    pila = []
    
    print("  DFS 1 — calculando orden de finalización...")
    t = time.time()
    for nodo in todos_nodos:
        if nodo not in visitado:
            dfs_orden(graph, nodo, visitado, pila)
    print(f"  DFS 1 completado en {time.time()-t:.1f}s · nodos en pila: {len(pila):,}")

    visitado = set()
    sccs = []
    
    print("  DFS 2 — recolectando SCCs desde grafo invertido...")
    t = time.time()
    while pila:
        nodo = pila.pop()
        if nodo not in visitado:
            componente = dfs_recolectar(graph_inv, nodo, visitado)
            sccs.append(componente)
    print(f"  DFS 2 completado en {time.time()-t:.1f}s · SCCs encontrados: {len(sccs):,}")
    
    return sccs


if __name__ == "__main__":
    print("=" * 50)
    print("FASE 1 — Componentes Fuertemente Conectados (SCC)")
    print("Algoritmo: Kosaraju")
    print("=" * 50)

    print("\nCargando grafo...")
    t0 = time.time()
    nodes_df = pd.read_csv("data/nodes_clean.csv")
    todos_nodos = set(nodes_df['node_id'].astype(int))
    graph, graph_inv = construir_grafos("data/edges_clean.csv")
    print(f"Grafo cargado en {time.time()-t0:.1f}s")

    print("\nEjecutando Kosaraju...")
    sccs = kosaraju(graph, graph_inv, todos_nodos)

    sccs_ordenados = sorted(sccs, key=len, reverse=True)
    gigante = sccs_ordenados[0]

    print("\n" + "=" * 50)
    print("RESULTADOS")
    print("=" * 50)
    print(f"Total de SCCs encontrados:       {len(sccs):>10,}")
    print(f"Nodos en componente gigante:     {len(gigante):>10,}")
    pct = len(gigante) / len(todos_nodos) * 100
    print(f"% de la red en gigante:          {pct:>9.2f}%")

    sccs_tam1 = sum(1 for s in sccs if len(s) == 1)
    sccs_tam2_10 = sum(1 for s in sccs if 2 <= len(s) <= 10)
    sccs_grandes = sum(1 for s in sccs if len(s) > 10)
    print(f"\nSCCs de tamaño 1 (aislados):     {sccs_tam1:>10,}")
    print(f"SCCs de tamaño 2-10:             {sccs_tam2_10:>10,}")
    print(f"SCCs de tamaño > 10:             {sccs_grandes:>10,}")

    print(f"\nTop 5 SCCs más grandes:")
    for i, scc in enumerate(sccs_ordenados[:5]):
        print(f"  SCC {i+1}: {len(scc):,} nodos")

    nodos_gigante = set(gigante)
    edges_df = pd.read_csv("data/edges_clean.csv")
    aristas_gigante = edges_df[
        edges_df['from_id'].isin(nodos_gigante) & 
        edges_df['to_id'].isin(nodos_gigante)
    ]
    print(f"\nAristas dentro de la gigante:    {len(aristas_gigante):>10,}")
    print(f"\nTiempo total: {time.time()-t0:.1f}s")
    print("\n✓ Fase 1 completada.")
