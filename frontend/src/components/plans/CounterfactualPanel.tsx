import { Check, Clock3, X } from "lucide-react";
import { useMosaic } from "../../state/MosaicContext";
import { resultsFor, robustness } from "../../data/adapters/domain";

const futures = ["EXPECTED", "STRESS", "LOW_COMPLIANCE"] as const;

export function CounterfactualPanel() {
  const { state } = useMosaic();
  const ids = ["PLAN_B", "PLAN_C", "PLAN_F"];
  return <section className="panel counterfactual-panel">
    <div className="panel-heading"><span>Counterfactual validation</span><small>SUMO DIGITAL-TWIN RESULT</small></div>
    {state.incident ? <div className="counter-grid">
      {ids.map((id) => {
        const rows = resultsFor(state.results, id);
        const robust = robustness(rows);
        return <article key={id} className={id === "PLAN_B" ? "harmful" : ""}>
          <div className="counter-head"><strong>{id}</strong><span>{robust.passed}/{robust.tested} ROBUST</span></div>
          {futures.map((future) => {
            const result = rows.find((row) => row.future_type === future);
            return <div className="future" key={future}>
              <span>{future.replace("_", " ")}</span>
              {state.phase === "SIMULATING" && !result
                ? <span className="queued"><Clock3 /> queued</span>
                : result?.valid ? <b className="pass"><Check />PASS</b> : <b className="fail"><X />FAIL</b>}
            </div>;
          })}
          {id === "PLAN_B" && <div className="harm-callout"><strong>REJECTED</strong><span>Local improvement creates downstream congestion.</span></div>}
        </article>;
      })}
    </div> : <p className="empty-copy">Expected, stress, and low-compliance tests will appear here.</p>}
  </section>;
}
