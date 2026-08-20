import mobilityRaw from "../../../../contracts/examples/mobility_state.json";
import incidentRaw from "../../../../contracts/examples/incident.json";
import planRaw from "../../../../contracts/examples/candidate_plan.json";
import estimateRaw from "../../../../contracts/examples/plan_estimate.json";
import simulationRaw from "../../../../contracts/examples/simulation_result.json";
import recommendationRaw from "../../../../contracts/examples/recommendation.json";
import type { CandidatePlan, Incident, MobilityState, PlanEstimate, Recommendation, SimulationResult } from "../../../../contracts/types";

export const sharedMocks = {
  mobility: mobilityRaw as MobilityState,
  incident: incidentRaw as Incident,
  plan: planRaw as CandidatePlan,
  estimate: estimateRaw as PlanEstimate,
  simulation: simulationRaw as SimulationResult,
  recommendation: recommendationRaw as Recommendation,
};

const variants = [
  { id:"PLAN_A", level:1, ratio:0.03, delay:1600, queue:29, risk:0.18, feasible:true },
  { id:"PLAN_B", level:5, ratio:0.28, delay:1090, queue:15, risk:0.71, feasible:true },
  { id:"PLAN_C", level:3, ratio:0.08, delay:1420, queue:24, risk:0.08, feasible:true },
  { id:"PLAN_D", level:3, ratio:0.12, delay:1510, queue:27, risk:0.21, feasible:true },
  { id:"PLAN_E", level:4, ratio:0.18, delay:1360, queue:22, risk:0.32, feasible:false },
  { id:"PLAN_F", level:2, ratio:0.06, delay:1480, queue:23, risk:0.09, feasible:true },
];
export const demoPlans: CandidatePlan[] = variants.map(v => ({ ...sharedMocks.plan, plan_id:v.id, intervention_level:v.level, route_guidance:sharedMocks.plan.route_guidance.map(r=>({...r,target_diversion_ratio:v.ratio})) }));
export const demoEstimates: PlanEstimate[] = variants.map(v => ({ ...sharedMocks.estimate, plan_id:v.id, feasible:v.feasible, feasibility_reasons:v.feasible?[]:["Alternate corridor estimated above safe capacity"], predicted:{...sharedMocks.estimate.predicted,person_delay_sec:v.delay,max_queue_vehicles:v.queue,spillback_risk:v.risk}, intervention:{...sharedMocks.estimate.intervention,reroute_ratio:v.ratio}, surrogate_confidence:v.id==="PLAN_D"?0.58:0.88 }));
export const demoResults: SimulationResult[] = ["PLAN_B","PLAN_C","PLAN_F"].flatMap((planId) => ["EXPECTED","STRESS","LOW_COMPLIANCE"].map((future, i) => {
  const harmful = planId === "PLAN_B" && i > 0;
  return { ...sharedMocks.simulation, simulation_id:`SIM_${planId}_${future}`, plan_id:planId, future_type:future as SimulationResult["future_type"], valid:!harmful, metrics:{...sharedMocks.simulation.metrics,total_person_delay_sec:planId==="PLAN_B"?1210:planId==="PLAN_C"?1385:1450,max_link_utilization:harmful?1:planId==="PLAN_B"?0.94:0.88,spillback_events:harmful?2:0}, constraints:{...sharedMocks.simulation.constraints,capacity_safe:!harmful},constraint_violations:harmful?["Alternate corridor spillback under uncertainty"]:[] };
}));
