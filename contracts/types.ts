/**
 * AUTO/SHARED CONTRACT REFERENCE
 * MOSAIC-CONTRACT-v1.0
 * Do not edit independently of contracts/schemas.py
 */

export const SCHEMA_VERSION = "1.0" as const;
export type SchemaVersion = typeof SCHEMA_VERSION;

export type IncidentType =
  | "RAILWAY_CLOSURE" | "ACCIDENT" | "ROAD_CLOSURE"
  | "DEMAND_SURGE" | "WEATHER" | "EMERGENCY";
export type IncidentSeverity = "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
export type FutureType = "EXPECTED" | "STRESS" | "LOW_COMPLIANCE";
export type RecommendationStatus =
  | "SAFE_TO_ACT" | "REJECTED" | "NEEDS_REVIEW" | "INSUFFICIENT_CONFIDENCE";
export type OperationalPolicy = "BALANCED" | "TRANSIT_PRIORITY" | "EMERGENCY";
export type WebSocketEventType =
  | "MOBILITY_STATE" | "INCIDENT" | "CANDIDATE_PLAN"
  | "PLAN_ESTIMATE" | "SIMULATION_RESULT" | "RECOMMENDATION";

export interface EdgeState {
  edge_id: string;
  speed_mps: number;
  vehicle_count: number;
  queue_length_vehicles: number;
  capacity_vehicles_per_hour: number;
  occupancy_ratio: number;
  travel_time_sec: number;
}

export interface JunctionState {
  junction_id: string;
  pressure: number;
  signal_phase: string;
  phase_remaining_sec: number;
  max_wait_sec: number;
}

export interface TransitVehicleState {
  vehicle_id: string;
  route_id: string;
  passenger_count_estimate: number;
  delay_sec: number;
}

export interface MobilityState {
  schema_version: SchemaVersion;
  timestamp_sec: number;
  scenario_id: string;
  network: { edges: EdgeState[]; junctions: JunctionState[] };
  transit: TransitVehicleState[];
  state_confidence: number;
}

export interface Incident {
  schema_version: SchemaVersion;
  incident_id: string;
  scenario_id: string;
  type: IncidentType;
  severity: IncidentSeverity;
  location: { edge_id: string | null; junction_id: string | null };
  start_time_sec: number;
  parameters: {
    capacity_reduction_ratio: number;
    expected_duration_sec: number;
    duration_uncertainty_sec: number;
    lanes_blocked: number | null;
    gate_closure_eta_sec: number | null;
    gate_reopen_eta_sec: number | null;
  };
  operational_policy: OperationalPolicy;
}

export interface SignalAction {
  junction_id: string;
  phase: string;
  delta_green_sec: number;
}
export interface RouteGuidanceAction {
  from_edge: string;
  alternate_route_id: string;
  target_diversion_ratio: number;
}
export interface TransitPriorityAction { route_id: string; enabled: boolean }

export interface CandidatePlan {
  schema_version: SchemaVersion;
  plan_id: string;
  incident_id: string;
  intervention_level: number;
  signal_actions: SignalAction[];
  route_guidance: RouteGuidanceAction[];
  transit_priority: TransitPriorityAction[];
}

export interface InterventionSummary {
  reroute_ratio: number;
  signal_change_count: number;
  transit_priority_count: number;
}

export interface PlanEstimate {
  schema_version: SchemaVersion;
  plan_id: string;
  feasible: boolean;
  feasibility_reasons: string[];
  predicted: {
    person_delay_sec: number;
    avg_travel_time_sec: number;
    avg_bus_delay_sec: number;
    max_queue_vehicles: number;
    spillback_risk: number;
    max_link_utilization: number;
  };
  intervention: InterventionSummary;
  surrogate_confidence: number;
}

export interface SimulationResult {
  schema_version: SchemaVersion;
  simulation_id: string;
  plan_id: string;
  future_type: FutureType;
  metrics: {
    total_person_delay_sec: number;
    avg_travel_time_sec: number;
    p95_travel_time_sec: number;
    avg_bus_delay_sec: number;
    max_queue_vehicles: number;
    spillback_events: number;
    network_throughput_vehicles: number;
    recovery_time_sec: number;
    route_guidance_ratio: number;
    max_side_road_wait_sec: number;
    max_link_utilization: number;
  };
  constraints: {
    signal_safe: boolean;
    capacity_safe: boolean;
    max_wait_safe: boolean;
    transit_safe: boolean;
  };
  constraint_violations: string[];
  valid: boolean;
}

export interface Recommendation {
  schema_version: SchemaVersion;
  incident_id: string;
  recommended_plan_id: string | null;
  status: RecommendationStatus;
  operational_policy: OperationalPolicy;
  robustness: { passed_scenarios: number; tested_scenarios: number; score: number };
  expected_improvement: {
    person_delay_percent: number;
    bus_delay_percent: number;
    max_queue_percent: number;
  };
  intervention: InterventionSummary;
  pareto_frontier_plan_ids: string[];
  reasons: string[];
  rejected_plans: Array<{ plan_id: string; reason: string }>;
}

export type WebSocketPayload =
  | MobilityState | Incident | CandidatePlan | PlanEstimate | SimulationResult | Recommendation;

export interface WebSocketEvent<T extends WebSocketPayload = WebSocketPayload> {
  event_type: WebSocketEventType;
  payload: T;
}
