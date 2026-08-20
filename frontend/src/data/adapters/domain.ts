import type { CandidatePlan, Incident, MobilityState, PlanEstimate, Recommendation, SimulationResult, WebSocketEventType } from "../../../../contracts/types";
import type { ForecastView, PlanDisposition, PropagationStep } from "../../types/ui";

export const formatSeconds = (seconds: number) => seconds < 120 ? `${Math.round(seconds)} sec` : `${(seconds / 60).toFixed(1)} min`;
export const percent = (ratio: number) => `${Math.round(ratio * 100)}%`;
export const getEdgeStatus = (state: MobilityState, edgeId: string) => {
  const edge = state.network.edges.find(e => e.edge_id === edgeId);
  if (!edge) return "unknown";
  if (edge.occupancy_ratio >= .85 || edge.queue_length_vehicles >= 30) return "severe";
  if (edge.occupancy_ratio >= .65 || edge.queue_length_vehicles >= 18) return "congested";
  if (edge.occupancy_ratio >= .4 || edge.queue_length_vehicles >= 8) return "moderate";
  return "normal";
};
export const buildForecast = (state: MobilityState, active: boolean): ForecastView[] => [0,5,10,15].map((h, i) => ({ horizonMin:h as 0|5|10|15, junction:["J7","J8","J11","Bus A"][i], queue:active ? Math.round((state.network.edges[0]?.queue_length_vehicles ?? 0) + i*7) : 2+i, risk:(!active?"Low":["Critical","High","High","Moderate"][i]) as ForecastView["risk"] }));
export const buildPropagation = (active: boolean): PropagationStep[] => active ? [
  {location:"J7",etaMin:0,severity:"Critical",note:"Crossing queue"},
  {location:"J8",etaMin:4,severity:"High",note:"Predicted spillover"},
  {location:"J11",etaMin:7,severity:"Moderate",note:"Downstream pressure"},
  {location:"Bus A",etaMin:9,severity:"Moderate",note:"+5.2 min passenger delay"},
] : [];
export const disposition = (plan: CandidatePlan, estimate?: PlanEstimate): PlanDisposition => {
  if (!estimate?.feasible) return "INFEASIBLE";
  if (estimate.surrogate_confidence < .65) return "UNCERTAIN";
  if (["PLAN_B","PLAN_C","PLAN_F"].includes(plan.plan_id)) return "SHORTLISTED";
  return "DOMINATED";
};
export const resultsFor = (results: SimulationResult[], planId: string) => results.filter(r=>r.plan_id===planId);
export const robustness = (results: SimulationResult[]) => ({ passed:results.filter(r=>r.valid).length, tested:results.length });
export const incidentTitle = (incident?: Incident) => !incident ? "No active incident" : incident.type === "RAILWAY_CLOSURE" ? "Railway crossing closure" : "Accident / capacity loss";
export const isValidEvent = (value: unknown): value is {event_type:WebSocketEventType,payload:Record<string,unknown>} => {
  if (!value || typeof value !== "object") return false;
  const event = value as Record<string,unknown>;
  return typeof event.event_type === "string" && !!event.payload && typeof event.payload === "object" && (event.payload as Record<string,unknown>).schema_version === "1.0";
};
export const isWorkflowEvent = (value: unknown): value is {event_type:"WORKFLOW_STATUS";payload:{run_id:string|null;state:string;message:string}} => {
  if (!value || typeof value !== "object") return false;
  const event=value as Record<string,unknown>; const payload=event.payload as Record<string,unknown>|undefined;
  return event.event_type==="WORKFLOW_STATUS" && !!payload && typeof payload.state==="string" && typeof payload.message==="string";
};
export const expectedStatusCopy = (recommendation?: Recommendation) => recommendation?.status.replaceAll("_", " ") ?? "AWAITING DECISION";
