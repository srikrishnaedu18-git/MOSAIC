import { describe, expect, it } from "vitest";
import { buildForecast, disposition, isAnalysisContextEvent, isValidEvent, isWorkflowEvent, robustness } from "../src/data/adapters/domain";
import { demoEstimates, demoPlans, demoResults, sharedMocks } from "../src/data/mock/contracts";

describe("contract adapters", () => {
  it("renders all six frozen contract fixtures", () => {
    expect(sharedMocks.mobility.schema_version).toBe("1.0");
    expect(sharedMocks.incident.incident_id).toBeTruthy();
    expect(sharedMocks.plan.plan_id).toBeTruthy();
    expect(sharedMocks.estimate.predicted.person_delay_sec).toBeGreaterThan(0);
    expect(sharedMocks.simulation.future_type).toBe("EXPECTED");
    expect(sharedMocks.recommendation.status).toBe("SAFE_TO_ACT");
  });
  it("builds 5/10/15 minute forecast views", () => expect(buildForecast(sharedMocks.mobility, true).map(x=>x.horizonMin)).toEqual([0,5,10,15]));
  it("marks infeasible, uncertain and shortlisted plans", () => {
    const state = Object.fromEntries(demoPlans.map(p=>[p.plan_id, disposition(p,demoEstimates.find(e=>e.plan_id===p.plan_id),["PLAN_B","PLAN_C","PLAN_F"].includes(p.plan_id))]));
    expect(state.PLAN_E).toBe("INFEASIBLE"); expect(state.PLAN_D).toBe("UNCERTAIN"); expect(state.PLAN_C).toBe("SHORTLISTED");
  });
  it("shows harmful Plan B as non-robust", () => { const b=robustness(demoResults.filter(r=>r.plan_id==="PLAN_B")); expect(b).toEqual({passed:1,tested:3}); });
  it("ignores malformed websocket messages", () => { expect(isValidEvent({event_type:"INCIDENT",payload:{}})).toBe(false); expect(isValidEvent({event_type:"INCIDENT",payload:sharedMocks.incident})).toBe(true); });
  it("accepts typed backend workflow progress without treating it as a domain object", () => {
    expect(isWorkflowEvent({event_type:"WORKFLOW_STATUS",payload:{run_id:"RUN_1",state:"ANALYZING",message:"Working"}})).toBe(true);
    expect(isValidEvent({event_type:"WORKFLOW_STATUS",payload:{state:"ANALYZING"}})).toBe(false);
  });
  it("validates live analysis context before accepting it", () => {
    expect(isAnalysisContextEvent({event_type:"ANALYSIS_CONTEXT",payload:{forecasts:[],impact_edge_ids:["E12"],impact_junction_ids:["J7"],impact_severity:.9}})).toBe(true);
    expect(isAnalysisContextEvent({event_type:"ANALYSIS_CONTEXT",payload:{forecasts:[]}})).toBe(false);
  });
});
