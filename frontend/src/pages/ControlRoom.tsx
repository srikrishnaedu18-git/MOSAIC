import { AppHeader } from "../components/layout/AppHeader";
import { ScenarioControls } from "../components/incidents/ScenarioControls";
import { NetworkStatusPanel } from "../components/metrics/NetworkStatusPanel";
import { IncidentPanel } from "../components/incidents/IncidentPanel";
import { MobilityMap } from "../components/map/MobilityMap";
import { ForecastPanel } from "../components/forecast/ForecastPanel";
import { CandidatePlansPanel } from "../components/plans/CandidatePlansPanel";
import { CounterfactualPanel } from "../components/plans/CounterfactualPanel";
import { ParetoPanel } from "../components/plans/ParetoPanel";
import { RecommendationPanel } from "../components/recommendation/RecommendationPanel";
import { MetricsStrip } from "../components/metrics/MetricsStrip";
export function ControlRoom(){return <div className="app-shell"><AppHeader/><ScenarioControls/><main className="control-grid"><div className="left-stack"><NetworkStatusPanel/><IncidentPanel/></div><div className="center-stack"><MobilityMap/><CandidatePlansPanel/></div><div className="right-stack"><ForecastPanel/><RecommendationPanel/></div><div className="decision-row"><CounterfactualPanel/><ParetoPanel/></div></main><MetricsStrip/><footer>We don't just predict traffic. <strong>We predict the consequences of fixing it.</strong></footer></div>}
