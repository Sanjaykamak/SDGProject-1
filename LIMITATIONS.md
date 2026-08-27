# Limitations

AI FloodSafe is a prototype for academic demonstration.

1. **Not official.** Predictions are estimates. They must not replace IMD, SDMA, police, or municipal alerts.
2. **Synthetic training labels.** The Random Forest learns a hydrology-inspired process plus noise. It is not calibrated on surveyed inundation polygons for every Kochi ward.
3. **Demo geography.** Locations, shelters, occupancy, and the road graph are realistic but simplified. They are not a complete OSM extract of Ernakulam.
4. **Routing.** Safer-path search runs on a local node/edge graph. It does not query a live traffic or turn-by-turn engine.
5. **No live sensors by default.** Weather, river, GIS, and routing services are abstracted; empty environment variables select demo data.
6. **Occupancy is static** until a demo scenario is reapplied. Real shelters would need an operator feed.
7. **Explanations are approximate.** Feature-impact bars are not Shapley values and should not be treated as legal or causal proof.
8. **Single-region demo.** The current seed is Kochi / Ernakulam. Other cities need new locations, roads, and preferably observed labels.
9. **No authentication.** The users table exists for future roles; the UI is an open operations console.
10. **Model error is expected.** Extreme cloudbursts, blocked drains, tidal surge, or embankment failure can differ from the learned pattern.

These limits are intentional: the project demonstrates an integrated decision-support workflow that can later be connected to official data.
