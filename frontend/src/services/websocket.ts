import type { WebSocketEvent } from "../../../contracts/types";
import type { ConnectionState } from "../types/ui";
import { isValidEvent } from "../data/adapters/domain";
import { isAnalysisContextEvent, isWorkflowEvent } from "../data/adapters/domain";
import type { AnalysisContextView } from "../types/ui";

export type TransportEvent = WebSocketEvent | {event_type:"WORKFLOW_STATUS";payload:{run_id:string|null;state:string;message:string;finalist_plan_ids?:string[]}} | {event_type:"ANALYSIS_CONTEXT";payload:AnalysisContextView};

export interface SocketHandlers { onEvent:(event:TransportEvent)=>void; onConnection:(state:ConnectionState)=>void; onMalformed?:(value:unknown)=>void }
export class MosaicSocket {
  private socket?: WebSocket; private retry?: number; private attempts=0; private stopped=false;
  constructor(private url:string, private handlers:SocketHandlers) {}
  connect() {
    this.stopped=false; this.handlers.onConnection(this.attempts?"RECONNECTING":"OFFLINE");
    try {
      this.socket=new WebSocket(this.url);
      this.socket.onopen=()=>{this.attempts=0;this.handlers.onConnection("CONNECTED")};
      this.socket.onmessage=(message)=>{try{const value=JSON.parse(message.data);isWorkflowEvent(value)||isAnalysisContextEvent(value)?this.handlers.onEvent(value):isValidEvent(value)?this.handlers.onEvent(value as unknown as WebSocketEvent):this.handlers.onMalformed?.(value)}catch{this.handlers.onMalformed?.(message.data)}};
      this.socket.onclose=()=>this.scheduleReconnect(); this.socket.onerror=()=>this.socket?.close();
    } catch { this.scheduleReconnect(); }
  }
  private scheduleReconnect(){if(this.stopped)return;this.handlers.onConnection("RECONNECTING");this.attempts+=1;this.retry=window.setTimeout(()=>this.connect(),Math.min(1000*2**this.attempts,10000));}
  close(){this.stopped=true;if(this.retry)window.clearTimeout(this.retry);this.socket?.close();this.handlers.onConnection("OFFLINE");}
}
