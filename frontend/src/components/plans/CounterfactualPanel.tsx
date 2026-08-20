import { Check, Clock3, X } from "lucide-react";
import { useMosaic } from "../../state/MosaicContext";
import { resultsFor, robustness } from "../../data/adapters/domain";

const futures = ["EXPECTED", "STRESS", "LOW_COMPLIANCE"] as const;

export function CounterfactualPanel() {
  const { state } = useMosaic();
  const ids = (state.finalistPlanIds.length ? state.finalistPlanIds : [...new Set(state.results.map((result) => result.plan_id))]).slice(0, 3);
  return <section className="panel counterfactual-panel">
    <div className="panel-heading"><span>Counterfactual validation</span><small>SUMO DIGITAL-TWIN RESULT</small></div>
    {state.incident ? <div className="counter-grid">
      {ids.map((id) => {
        const rows = resultsFor(state.results, id);
        const robust = robustness(rows);
        const rejected = state.recommendation?.rejected_plans.some((item) => item.plan_id === id)
          || rows.some((row) => !row.valid || row.constraint_violations.length > 0);
        return <article key={id} className={rejected ? "harmful" : ""}>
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
          {rejected && <div className="harm-callout"><strong>REJECTED</strong><span>{state.recommendation?.rejected_plans.find((item) => item.plan_id === id)?.reason ?? "A hard safety or robustness check failed."}</span></div>}
        </article>;
      })}
    </div> : <p className="empty-copy">Expected, stress, and low-compliance tests will appear here.</p>}
  </section>;
}
