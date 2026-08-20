import type { NetworkGeometry } from "../../types/ui";

const line = (edge_id: string, coordinates: number[][]) => ({ type: "Feature" as const, properties: { edge_id }, geometry: { type: "LineString" as const, coordinates } });
export const networkGeometry: NetworkGeometry = {
  roads: { type: "FeatureCollection", features: [
    line("E10", [[77.588,12.972],[77.594,12.972]]), line("E12", [[77.594,12.972],[77.601,12.972]]),
    line("E14", [[77.601,12.972],[77.607,12.976]]), line("E18", [[77.601,12.972],[77.607,12.967]]),
    line("ALT_B", [[77.594,12.972],[77.598,12.978],[77.607,12.976]])
  ] },
  junctions: { type: "FeatureCollection", features: [
    { type:"Feature", properties:{junction_id:"J7"}, geometry:{type:"Point",coordinates:[77.594,12.972]} },
    { type:"Feature", properties:{junction_id:"J8"}, geometry:{type:"Point",coordinates:[77.601,12.972]} },
    { type:"Feature", properties:{junction_id:"J11"}, geometry:{type:"Point",coordinates:[77.607,12.976]} }
  ] },
  busRoute: { type:"FeatureCollection", features:[line("BUS_ROUTE_A",[[77.588,12.972],[77.594,12.972],[77.601,12.972],[77.607,12.976]])] },
  guidance: { type:"FeatureCollection", features:[line("ALT_ROUTE_02",[[77.594,12.972],[77.598,12.978],[77.607,12.976]])] },
};
