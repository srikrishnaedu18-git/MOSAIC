import type { CandidatePlan, Incident, MobilityState, PlanEstimate, Recommendation, SimulationResult, WebSocketEvent } from "../../../contracts/types";
import type { ConnectionState, PresentationPhase, ScenarioKind } from "../types/ui";
import { demoEstimates, demoPlans, demoResults, sharedMocks } from "../data/mock/contracts";
import type { TransportEvent } from "../services/websocket";
import type { AnalysisContextView } from "../types/ui";

export interface MosaicState { mobility:MobilityState; receivedMobility:boolean; incident?:Incident; plans:CandidatePlan[]; estimates:PlanEstimate[]; results:SimulationResult[]; recommendation?:Recommendation; connection:ConnectionState; phase:PresentationPhase; scenario:ScenarioKind; selectedPlanId?:string; runId?:string; workflowStatus?:string; workflowMessage?:string; finalistPlanIds:string[]; analysisContext?:AnalysisContextView; mode:"mock"|"live" }
export type Action = {type:"RESET"}|{type:"TRIGGER";scenario:ScenarioKind}|{type:"PHASE";phase:PresentationPhase}|{type:"SELECT_PLAN";planId:string}|{type:"CONNECTION";connection:ConnectionState}|{type:"RUN_STARTED";runId:string}|{type:"EVENT";event:TransportEvent};
export const initialState = (mode:"mock"|"live"):MosaicState => ({mobility:sharedMocks.mobility,receivedMobility:mode==="mock",plans:mode==="mock"?demoPlans:[],estimates:mode==="mock"?demoEstimates:[],results:mode==="mock"?demoResults:[],recommendation:mode==="mock"?sharedMocks.recommendation:undefined,connection:mode==="mock"?"CONNECTED":"OFFLINE",phase:"NORMAL",scenario:"NORMAL",selectedPlanId:mode==="mock"?"PLAN_C":undefined,runId:mode==="mock"?"MOCK_RUN":undefined,finalistPlanIds:mode==="mock"?["PLAN_B","PLAN_C","PLAN_F"]:[],mode});
export function reducer(state:MosaicState,action:Action):MosaicState {
  if(action.type==="RESET") return initialState(state.mode);
  if(action.type==="TRIGGER") return {...state,scenario:action.scenario,incident:action.scenario==="NORMAL"?undefined:{...sharedMocks.incident,type:action.scenario==="ACCIDENT"?"ACCIDENT":"RAILWAY_CLOSURE",severity:"HIGH",parameters:action.scenario==="ACCIDENT"?{capacity_reduction_ratio:.6,expected_duration_sec:1800,duration_uncertainty_sec:600,lanes_blocked:2,gate_closure_eta_sec:null,gate_reopen_eta_sec:null}:sharedMocks.incident.parameters},phase:action.scenario==="NORMAL"?"NORMAL":"INCIDENT"};
  if(action.type==="PHASE") return {...state,phase:action.phase};
  if(action.type==="SELECT_PLAN") return {...state,selectedPlanId:action.planId};
  if(action.type==="CONNECTION") return {...state,connection:action.connection};
  if(action.type==="RUN_STARTED") return {...state,runId:action.runId,workflowStatus:"ANALYZING"};
  const {event}=action; const p=event.payload;
  if(event.event_type==="WORKFLOW_STATUS") return {...state,runId:event.payload.run_id??state.runId,workflowStatus:event.payload.state,workflowMessage:event.payload.message,finalistPlanIds:event.payload.finalist_plan_ids?.length?event.payload.finalist_plan_ids:state.finalistPlanIds};
  if(event.event_type==="ANALYSIS_CONTEXT") return {...state,analysisContext:event.payload};
  switch(event.event_type){case"MOBILITY_STATE":return{...state,mobility:p as MobilityState,receivedMobility:true};case"INCIDENT":return{...state,incident:p as Incident,scenario:(p as Incident).type==="ACCIDENT"?"ACCIDENT":"RAILWAY",phase:"INCIDENT"};case"CANDIDATE_PLAN":return{...state,plans:[...state.plans.filter(x=>x.plan_id!==(p as CandidatePlan).plan_id),p as CandidatePlan]};case"PLAN_ESTIMATE":return{...state,estimates:[...state.estimates.filter(x=>x.plan_id!==(p as PlanEstimate).plan_id),p as PlanEstimate]};case"SIMULATION_RESULT":return{...state,results:[...state.results.filter(x=>x.simulation_id!==(p as SimulationResult).simulation_id),p as SimulationResult]};case"RECOMMENDATION":return{...state,recommendation:p as Recommendation,selectedPlanId:(p as Recommendation).recommended_plan_id??state.selectedPlanId,phase:"RECOMMENDATION"};default:return state;}
}
