"""Streamlit DevOps Monitoring Dashboard."""
import os
import time
import requests
import pandas as pd
import streamlit as st

API_BASE = os.getenv("API_BASE", "http://localhost:8000")
API_KEY = os.getenv("API_KEY", "dev-secret-key")
AUTH_HEADERS = {"X-API-Key": API_KEY}

st.set_page_config(page_title="DevOps Monitor", layout="wide")
st.title("DevOps Monitoring Dashboard")

tab_metrics, tab_servers = st.tabs(["Metrics", "Servers"])


# ── Tab 1: Metrics ────────────────────────────────────────────────────────────

@st.cache_data(ttl=2)
def fetch_metrics() -> dict:
    """Fetch current system metrics from the API."""
    try:
        r = requests.get(f"{API_BASE}/metrics", timeout=3)
        r.raise_for_status()
        return r.json()
    except Exception:
        return {}


with tab_metrics:
    if "history" not in st.session_state:
        st.session_state.history = []

    placeholder = st.empty()

    data = fetch_metrics()
    if data:
        st.session_state.history.append(
            {
                "CPU %": data.get("cpu_percent", 0),
                "Memory %": data.get("memory_percent", 0),
            }
        )
        # Keep only the last 60 points
        st.session_state.history = st.session_state.history[-60:]

    with placeholder.container():
        c1, c2, c3 = st.columns(3)
        c1.metric("CPU %", f"{data.get('cpu_percent', 'N/A')} %")
        c2.metric(
            "Memory %",
            f"{data.get('memory_percent', 'N/A')} %",
            f"{data.get('memory_used_gb', '?')} / {data.get('memory_total_gb', '?')} GB",
        )
        c3.metric("Disk %", f"{data.get('disk_percent', 'N/A')} %")

        if st.session_state.history:
            st.line_chart(pd.DataFrame(st.session_state.history))

    time.sleep(2)
    st.rerun()


# ── Tab 2: Servers ────────────────────────────────────────────────────────────

@st.cache_data(ttl=5)
def fetch_servers() -> list[dict]:
    """Fetch all registered servers from the API."""
    try:
        r = requests.get(f"{API_BASE}/servers", timeout=3)
        r.raise_for_status()
        return r.json()
    except Exception:
        return []


def _colour_status(val: str) -> str:
    colours = {"UP": "background-color: #d4edda", "DEGRADED": "background-color: #fff3cd", "DOWN": "background-color: #f8d7da"}
    return colours.get(val, "")


with tab_servers:
    servers = fetch_servers()

    if servers:
        df = pd.DataFrame(servers)
        st.dataframe(
            df.style.applymap(_colour_status, subset=["status"]),
            use_container_width=True,
        )
    else:
        st.info("No servers registered yet.")

    st.subheader("Register a server")
    with st.form("add_server"):
        name = st.text_input("Name")
        host = st.text_input("Host", value="localhost")
        port = st.number_input("Port", min_value=1, max_value=65535, value=8080)
        submitted = st.form_submit_button("Add")

    if submitted and name:
        try:
            r = requests.post(
                f"{API_BASE}/servers",
                json={"name": name, "host": host, "port": int(port)},
                headers=AUTH_HEADERS,
                timeout=3,
            )
            if r.status_code == 201:
                st.success(f"Server '{name}' registered.")
                fetch_servers.clear()
                st.rerun()
            else:
                st.error(f"Error {r.status_code}: {r.text}")
        except Exception as exc:
            st.error(str(exc))

    if servers:
        st.subheader("Trigger health check")
        options = {s["name"]: s["id"] for s in servers}
        selected_name = st.selectbox("Server", list(options.keys()))
        if st.button("Check now"):
            server_id = options[selected_name]
            try:
                r = requests.post(f"{API_BASE}/servers/{server_id}/check", timeout=5)
                result = r.json()
                st.info(f"Status after check: **{result.get('status')}**")
                fetch_servers.clear()
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
