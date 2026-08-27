export function AboutPage() {
  return (
    <div className="space-y-5">
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-xl font-semibold">AI FloodSafe</h2>
        <p className="mt-2 text-sm leading-relaxed text-slate-700">
          An AI-powered hyperlocal flood decision-support system that combines flood-risk prediction,
          explainable AI, geospatial visualization, shelter availability, and risk-aware evacuation
          routing. It does not stop flooding. It helps people and operators interpret local conditions
          and decide what to do next.
        </p>
        <p className="mt-3 rounded-lg bg-amber-50 p-3 text-sm text-amber-950">
          AI FloodSafe is a decision-support prototype. Predictions are estimates and should not
          replace official emergency alerts or instructions from local authorities.
        </p>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="font-semibold">Problem and proposed solution</h2>
        <p className="mt-2 text-sm leading-relaxed text-slate-700">
          City-scale flood warnings often answer “is the district at risk?” but not “is my neighbourhood
          at risk, how severe is it, why, and where should I go?” FloodSafe uses a trained Random Forest
          model, local geography, shelter occupancy, and a graph-based safer-route planner on a Kochi /
          Ernakulam demo region.
        </p>
      </section>

      <section className="grid gap-4 md:grid-cols-3">
        <article className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <p className="text-xs font-semibold uppercase text-cyan-800">SDG 11</p>
          <h3 className="mt-1 font-semibold">Sustainable Cities and Communities</h3>
          <p className="mt-2 text-sm text-slate-600">
            Supports safer urban disaster preparedness by mapping neighbourhood risk, identifying
            available shelters, and helping people avoid flooded roads. It is a planning and early
            assessment aid, not a replacement for municipal emergency services.
          </p>
        </article>
        <article className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <p className="text-xs font-semibold uppercase text-cyan-800">SDG 13</p>
          <h3 className="mt-1 font-semibold">Climate Action</h3>
          <p className="mt-2 text-sm text-slate-600">
            Helps communities interpret climate-related flood hazards using rainfall, river level, and
            historical event patterns. The goal is informed action under increasing extreme-weather
            risk, not climate-hazard elimination.
          </p>
        </article>
        <article className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <p className="text-xs font-semibold uppercase text-cyan-800">SDG 9</p>
          <h3 className="mt-1 font-semibold">Industry, Innovation and Infrastructure</h3>
          <p className="mt-2 text-sm text-slate-600">
            Demonstrates an open, local-first digital infrastructure stack (ML + GIS + routing) that
            cities can later connect to real sensors, weather APIs, and official shelter registries.
          </p>
        </article>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="font-semibold">Novelty</h2>
        <p className="mt-2 text-sm leading-relaxed text-slate-700">
          Flood models and digital maps are not new by themselves. The academic contribution of this
          prototype is the integration of explainable hyperlocal prediction, risk mapping, shelter
          capacity, and risk-aware evacuation routing into one localized decision-support workflow.
        </p>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm text-sm text-slate-700">
        <h2 className="font-semibold">How the AI works</h2>
        <ul className="mt-2 list-disc space-y-1 pl-5">
          <li>Supervised Random Forest trained on a physically motivated synthetic dataset.</li>
          <li>Outputs a flood probability that is classified as LOW / MODERATE / HIGH / EXTREME.</li>
          <li>Each prediction includes feature contributions and a human-readable explanation.</li>
          <li>Evacuation uses capacity, distance, and a Dijkstra router that penalizes high-risk roads.</li>
        </ul>
      </section>
    </div>
  )
}
