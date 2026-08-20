import { ErrorBoundary } from "./components/layout/ErrorBoundary";
import { MosaicProvider } from "./state/MosaicContext";
import { ControlRoom } from "./pages/ControlRoom";

export default function App() {
  return <ErrorBoundary><MosaicProvider><ControlRoom /></MosaicProvider></ErrorBoundary>;
}
