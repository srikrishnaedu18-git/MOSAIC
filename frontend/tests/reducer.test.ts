import { describe, expect, it } from "vitest";
import { initialState, reducer } from "../src/state/reducer";
import { sharedMocks } from "../src/data/mock/contracts";

describe("scenario and decision state", () => {
  it("runs railway and accident triggers and reset", () => {
    const railway=reducer(initialState("mock"),{type:"TRIGGER",scenario:"RAILWAY"}); expect(railway.incident?.type).toBe("RAILWAY_CLOSURE");
    const accident=reducer(railway,{type:"TRIGGER",scenario:"ACCIDENT"}); expect(accident.incident?.parameters.lanes_blocked).toBe(2);
    expect(reducer(accident,{type:"RESET"}).scenario).toBe("NORMAL");
  });
  it.each(["SAFE_TO_ACT","REJECTED","NEEDS_REVIEW","INSUFFICIENT_CONFIDENCE"] as const)("accepts %s recommendation events", (status) => {
    const recommendation={...sharedMocks.recommendation,status,recommended_plan_id:status==="SAFE_TO_ACT"?"PLAN_C":null};
    const next=reducer(initialState("live"),{type:"EVENT",event:{event_type:"RECOMMENDATION",payload:recommendation}});
    expect(next.recommendation?.status).toBe(status); expect(next.phase).toBe("RECOMMENDATION");
  });
  it("retains last state during reconnect", () => { const before=reducer(initialState("mock"),{type:"TRIGGER",scenario:"RAILWAY"});const after=reducer(before,{type:"CONNECTION",connection:"RECONNECTING"});expect(after.incident).toEqual(before.incident); });
  it("tracks backend run and workflow progress", () => {
    const started=reducer(initialState("live"),{type:"RUN_STARTED",runId:"RUN_1"});
    const progressed=reducer(started,{type:"EVENT",event:{event_type:"WORKFLOW_STATUS",payload:{run_id:"RUN_1",state:"SIMULATING",message:"3 sent to digital twin",finalist_plan_ids:["INC_1_L0","INC_1_L1","INC_1_L2"]}}});
    expect(progressed.runId).toBe("RUN_1"); expect(progressed.workflowStatus).toBe("SIMULATING"); expect(progressed.finalistPlanIds).toHaveLength(3);
  });
  it("selects the live recommendation and stores forecast context", () => {
    const context={forecasts:[],impact_edge_ids:["E12"],impact_junction_ids:["J7"],impact_severity:.9};
    const analyzed=reducer(initialState("live"),{type:"EVENT",event:{event_type:"ANALYSIS_CONTEXT",payload:context}});
    const recommended=reducer(analyzed,{type:"EVENT",event:{event_type:"RECOMMENDATION",payload:{...sharedMocks.recommendation,recommended_plan_id:"INC_1_L2"}}});
    expect(recommended.analysisContext).toEqual(context); expect(recommended.selectedPlanId).toBe("INC_1_L2");
  });
});
