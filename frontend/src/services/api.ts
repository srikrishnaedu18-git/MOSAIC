import type { CandidatePlan, Incident, MobilityState, PlanEstimate, Recommendation, SimulationResult } from "../../../contracts/types";

const baseUrl = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${baseUrl}${path}`, { headers:{"Content-Type":"application/json"}, ...init });
  if (!response.ok) throw new Error(`MOSAIC API ${response.status}: ${path}`);
  return response.json() as Promise<T>;
}
export const api = {
  health: () => request<{status:string}>("/api/v1/health"),
  contractVersion: () => request<{contract_version:string;schema_version:string}>("/api/v1/contracts/version"),
  validateIncident: (incident: Incident) => request<Incident>("/api/v1/contracts/validate/incident", {method:"POST",body:JSON.stringify(incident)}),
  validateCandidatePlan: (plan: CandidatePlan) => request<CandidatePlan>("/api/v1/contracts/validate/candidate-plan", {method:"POST",body:JSON.stringify(plan)}),
  setIncident: (incident: Incident) => request<Incident>("/api/v1/scenarios/incident", {method:"POST",body:JSON.stringify(incident)}),
  setMobilityState: (state: MobilityState) => request<MobilityState>("/api/v1/mobility-state", {method:"POST",body:JSON.stringify(state)}),
  analyze: () => request<{run_id:string;workflow_state:string}>("/api/v1/analysis/start", {method:"POST"}),
  submitSimulationResults: (results: SimulationResult[]) => request<Recommendation>("/api/v1/simulation-results", {method:"POST",body:JSON.stringify(results)}),
  state: () => request<Record<string,unknown>>("/api/v1/state"),
  recommendation: () => request<Recommendation|null>("/api/v1/recommendation"),
  approve: (run_id:string, plan_id:string, operator_note?:string) => request<Record<string,unknown>>("/api/v1/control/approve", {method:"POST",body:JSON.stringify({run_id,plan_id,operator_note})}),
  reject: (run_id:string, operator_note?:string) => request<Record<string,unknown>>("/api/v1/control/reject", {method:"POST",body:JSON.stringify({run_id,operator_note})}),
  reset: () => request<{status:string}>("/api/v1/scenarios/reset", {method:"POST"}),
};
