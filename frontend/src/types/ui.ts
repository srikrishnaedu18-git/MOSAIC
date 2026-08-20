import type { FeatureCollection, LineString, Point, Polygon } from "geojson";

export type PresentationPhase = "NORMAL" | "INCIDENT" | "FORECASTING" | "PLANS_GENERATED" | "SIMULATING" | "RECOMMENDATION" | "RELEASE_WAVE";
export type ConnectionState = "CONNECTED" | "RECONNECTING" | "OFFLINE";
export type ScenarioKind = "NORMAL" | "RAILWAY" | "ACCIDENT";
export type PlanDisposition = "SHORTLISTED" | "DOMINATED" | "INFEASIBLE" | "UNCERTAIN";

export interface ForecastView { horizonMin: 0 | 5 | 10 | 15; junction: string; queue: number; risk: "Low" | "Moderate" | "High" | "Critical" }
export interface PropagationStep { location: string; etaMin: number; severity: string; note: string }
export interface ImpactZoneView { affectedEdgeIds: string[]; geometry?: FeatureCollection<Polygon> }
export interface NetworkGeometry { roads: FeatureCollection<LineString>; junctions: FeatureCollection<Point>; busRoute: FeatureCollection<LineString>; guidance: FeatureCollection<LineString> }
