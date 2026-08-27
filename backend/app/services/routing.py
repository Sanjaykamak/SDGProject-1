"""Local graph-based routing. Prefer a longer safe path over a short flooded path."""

from __future__ import annotations

import heapq
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.models.entities import Road, RoadNode
from app.utils import haversine_km, risk_rank

RISK_PENALTY = {
    "LOW": 0.15,
    "MODERATE": 0.8,
    "HIGH": 4.0,
    "EXTREME": 12.0,
}


@dataclass
class RouteResult:
    node_ids: list[int]
    coordinates: list[list[float]]
    distance_km: float
    risk_level: str
    flooded_edges: int
    recommendation: str
    score: float
    edge_names: list[str]


class RoutingService:
    def _graph(self, db: Session) -> tuple[dict[int, RoadNode], dict[int, list[tuple[int, Road]]]]:
        nodes = {node.id: node for node in db.query(RoadNode).all()}
        adj: dict[int, list[tuple[int, Road]]] = {node_id: [] for node_id in nodes}
        for road in db.query(Road).all():
            adj.setdefault(road.from_node_id, []).append((road.to_node_id, road))
            adj.setdefault(road.to_node_id, []).append((road.from_node_id, road))
        return nodes, adj

    def nearest_node(self, db: Session, lat: float, lon: float) -> RoadNode | None:
        nodes = db.query(RoadNode).all()
        if not nodes:
            return None
        return min(nodes, key=lambda n: haversine_km(lat, lon, n.latitude, n.longitude))

    def _edge_cost(self, road: Road, prefer_safety: bool) -> float | None:
        if not road.accessible:
            return None
        if road.is_flooded and prefer_safety:
            return None
        penalty = RISK_PENALTY.get(road.risk_level, 1.0)
        if prefer_safety:
            return road.length_km * (1.0 + penalty)
        return road.length_km

    def shortest_path(
        self,
        db: Session,
        start_lat: float,
        start_lon: float,
        end_lat: float,
        end_lon: float,
        prefer_safety: bool = True,
    ) -> RouteResult | None:
        nodes, adj = self._graph(db)
        if not nodes:
            return None
        start = min(nodes.values(), key=lambda n: haversine_km(start_lat, start_lon, n.latitude, n.longitude))
        end = min(nodes.values(), key=lambda n: haversine_km(end_lat, end_lon, n.latitude, n.longitude))
        if start.id == end.id:
            return RouteResult(
                node_ids=[start.id],
                coordinates=[[start.latitude, start.longitude], [end_lat, end_lon]],
                distance_km=round(haversine_km(start_lat, start_lon, end_lat, end_lon), 2),
                risk_level="LOW",
                flooded_edges=0,
                recommendation="SAFER",
                score=0.1,
                edge_names=[],
            )

        dist = {start.id: 0.0}
        prev: dict[int, tuple[int, Road]] = {}
        heap = [(0.0, start.id)]
        visited: set[int] = set()

        while heap:
            cost, node_id = heapq.heappop(heap)
            if node_id in visited:
                continue
            visited.add(node_id)
            if node_id == end.id:
                break
            for nxt, road in adj.get(node_id, []):
                edge_cost = self._edge_cost(road, prefer_safety)
                if edge_cost is None:
                    continue
                new_cost = cost + edge_cost
                if new_cost < dist.get(nxt, float("inf")):
                    dist[nxt] = new_cost
                    prev[nxt] = (node_id, road)
                    heapq.heappush(heap, (new_cost, nxt))

        if end.id not in dist:
            if prefer_safety:
                return self.shortest_path(db, start_lat, start_lon, end_lat, end_lon, prefer_safety=False)
            return None

        path_nodes = [end.id]
        edges: list[Road] = []
        cursor = end.id
        while cursor != start.id:
            parent, road = prev[cursor]
            edges.append(road)
            path_nodes.append(parent)
            cursor = parent
        path_nodes.reverse()
        edges.reverse()

        coords = [[nodes[nid].latitude, nodes[nid].longitude] for nid in path_nodes]
        distance = sum(edge.length_km for edge in edges) or haversine_km(start_lat, start_lon, end_lat, end_lon)
        flooded = sum(1 for edge in edges if edge.is_flooded or edge.risk_level in {"HIGH", "EXTREME"})
        worst = max((risk_rank(edge.risk_level) for edge in edges), default=0)
        risk_name = {0: "LOW", 1: "MODERATE", 2: "HIGH", 3: "EXTREME"}[worst]
        if flooded:
            recommendation = "NOT SAFE"
        elif worst >= 2:
            recommendation = "NOT SAFE"
        else:
            recommendation = "SAFER"
        score = distance * (1.0 + RISK_PENALTY.get(risk_name, 0.2)) + flooded * 5
        return RouteResult(
            node_ids=path_nodes,
            coordinates=coords,
            distance_km=round(distance, 2),
            risk_level=risk_name,
            flooded_edges=flooded,
            recommendation=recommendation,
            score=round(score, 3),
            edge_names=[edge.name for edge in edges],
        )

    def compare_routes(
        self,
        db: Session,
        start_lat: float,
        start_lon: float,
        end_lat: float,
        end_lon: float,
    ) -> list[RouteResult]:
        safe = self.shortest_path(db, start_lat, start_lon, end_lat, end_lon, prefer_safety=True)
        shortest = self.shortest_path(db, start_lat, start_lon, end_lat, end_lon, prefer_safety=False)
        results: list[RouteResult] = []
        seen: set[tuple] = set()
        for route, label in ((shortest, "shortest"), (safe, "safer")):
            if route is None:
                continue
            key = tuple(route.node_ids)
            if key in seen:
                continue
            seen.add(key)
            route.edge_names = [label] + route.edge_names
            results.append(route)
        results.sort(key=lambda r: (0 if r.recommendation == "SAFER" else 1, r.score))
        return results


routing_service = RoutingService()
