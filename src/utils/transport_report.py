import os
import pandas as pd
from typing import Dict, Any


def load_df(path: str, expected_cols: list[str]) -> pd.DataFrame:
    try:
        df = pd.read_csv(path)
        return df
    except FileNotFoundError:
        return pd.DataFrame(columns=expected_cols)


def summarize_transport(data_dir: str) -> Dict[str, Any]:
    rpc_path = os.path.join(data_dir, "mcp_jsonrpc_calls.csv")
    http_path = os.path.join(data_dir, "transport_http_requests.csv")
    ws_path = os.path.join(data_dir, "transport_websocket_sessions.csv")

    rpc = load_df(rpc_path, ["rpc_id", "timestamp", "transport", "method", "params_bytes", "duration_ms", "status_code", "source_agent_type", "target_resource"])
    http = load_df(http_path, ["request_id", "timestamp", "method", "status_code", "bytes_in", "bytes_out"])
    ws = load_df(ws_path, ["session_id", "timestamp", "messages_sent", "messages_received", "bytes_in", "bytes_out"])

    report: Dict[str, Any] = {
        "rpc_calls": int(len(rpc)),
        "rpc_error_rate": None,
        "rpc_p95_ms": None,
        "http_requests": int(len(http)),
        "http_2xx_rate": None,
        "ws_sessions": int(len(ws)),
        "ws_avg_msgs": None,
    }

    if not rpc.empty:
        error_mask = rpc["status_code"].astype(str).str.startswith(("4", "5"))
        report["rpc_error_rate"] = float(error_mask.mean())
        report["rpc_p95_ms"] = float(rpc["duration_ms"].quantile(0.95))

    if not http.empty:
        http_2xx = (http["status_code"] == 200).mean()
        report["http_2xx_rate"] = float(http_2xx)

    if not ws.empty:
        msgs = (ws["messages_sent"] + ws["messages_received"]) / 2.0
        report["ws_avg_msgs"] = float(msgs.mean())

    return report


