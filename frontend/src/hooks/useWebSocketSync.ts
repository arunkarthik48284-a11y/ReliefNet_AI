import { useEffect } from "react";
import { useCommandStore } from "@/store/useCommandStore";

export function resolveWebSocketUrl(): string {
  const envWs = (import.meta.env.VITE_WS_URL as string | undefined)?.trim().replace(/\/+$/, "");
  if (envWs) {
    return envWs.endsWith("/ws/live") ? envWs : `${envWs}/ws/live`;
  }

  const envApi = (import.meta.env.VITE_API_URL as string | undefined)?.trim().replace(/\/+$/, "");
  if (envApi) {
    const wsBase = envApi.replace(/^https:\/\//i, "wss://").replace(/^http:\/\//i, "ws://");
    return `${wsBase}/ws/live`;
  }

  const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
  return `${proto}//${window.location.host}/ws/live`;
}

export function useWebSocketSync() {
  const refreshAll = useCommandStore((s) => s.refreshAll);
  const setWsConnected = useCommandStore((s) => s.setWsConnected);
  const handleWsEvent = useCommandStore((s) => s.handleWsEvent);

  useEffect(() => {
    void refreshAll();

    let ws: WebSocket | null = null;
    let reconnectTimer: ReturnType<typeof setTimeout> | null = null;
    let pingTimer: ReturnType<typeof setInterval> | null = null;
    let disposed = false;

    const connect = () => {
      if (disposed) return;
      const wsUrl = resolveWebSocketUrl();
      ws = new WebSocket(wsUrl);

      ws.onopen = () => {
        setWsConnected(true);
        void refreshAll();
        pingTimer = setInterval(() => {
          if (ws?.readyState === WebSocket.OPEN) {
            ws.send("ping");
          }
        }, 20000);
      };

      ws.onmessage = (evt) => {
        try {
          const parsed = JSON.parse(evt.data);
          handleWsEvent(parsed);
        } catch {
          // ignore malformed messages
        }
      };

      ws.onclose = () => {
        setWsConnected(false);
        if (pingTimer) clearInterval(pingTimer);
        if (!disposed) {
          reconnectTimer = setTimeout(connect, 2500);
        }
      };

      ws.onerror = () => {
        ws?.close();
      };
    };

    connect();

    return () => {
      disposed = true;
      if (reconnectTimer) clearTimeout(reconnectTimer);
      if (pingTimer) clearInterval(pingTimer);
      ws?.close();
    };
  }, [refreshAll, setWsConnected, handleWsEvent]);
}
