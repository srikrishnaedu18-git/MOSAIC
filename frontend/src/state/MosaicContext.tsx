import { createContext, useContext, useEffect, useMemo, useReducer, type ReactNode } from "react";
import { MosaicSocket } from "../services/websocket";
import { api } from "../services/api";
import { initialState, reducer, type Action, type MosaicState } from "./reducer";

const mode = import.meta.env.VITE_MOSAIC_MODE === "live" ? "live" : "mock";
const Context=createContext<{state:MosaicState;dispatch:React.Dispatch<Action>}|null>(null);
export function MosaicProvider({children}:{children:ReactNode}){
  const [state,dispatch]=useReducer(reducer,mode,initialState);
  useEffect(()=>{if(mode!=="live")return;void api.health().catch(()=>dispatch({type:"CONNECTION",connection:"OFFLINE"}));const socket=new MosaicSocket(import.meta.env.VITE_WS_URL??"ws://127.0.0.1:8000/ws",{onEvent:event=>dispatch({type:"EVENT",event}),onConnection:connection=>dispatch({type:"CONNECTION",connection}),onMalformed:value=>{if(import.meta.env.DEV)console.warn("Ignored malformed MOSAIC event",value)}});socket.connect();return()=>socket.close()},[]);
  return <Context.Provider value={useMemo(()=>({state,dispatch}),[state])}>{children}</Context.Provider>;
}
export function useMosaic(){const value=useContext(Context);if(!value)throw new Error("useMosaic must be used within MosaicProvider");return value;}
