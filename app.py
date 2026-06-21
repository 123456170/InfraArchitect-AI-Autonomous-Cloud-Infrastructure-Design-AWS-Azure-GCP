import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import plotly.express as px

st.set_page_config(
    page_title="InfraWatch",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ InfraWatch")
st.subheader("AIOps Infrastructure Monitoring Agent")

st.markdown("""
Upload infrastructure monitoring data.

Required columns:

- timestamp
- hostname
- service
- cpu_percent
- memory_percent
- disk_percent
- latency_ms
- error_rate
- network_mbps
""")

uploaded_file = st.file_uploader(
    "Upload CSV or Excel",
    type=["csv", "xlsx"]
)


def calculate_severity(cpu, mem, disk, latency, errors):

    score = 0

    if cpu > 90:
        score += 1

    if mem > 90:
        score += 1

    if disk > 90:
        score += 1

    if latency > 1000:
        score += 1

    if errors > 5:
        score += 1

    if score >= 4:
        return "P1"

    if score == 3:
        return "P2"

    if score == 2:
        return "P3"

    return "P4"


def detect_issue(row):

    issues = []

    if row["cpu_percent"] > 90:
        issues.append("CPU Saturation")

    if row["memory_percent"] > 90:
        issues.append("Memory Pressure")

    if row["disk_percent"] > 90:
        issues.append("Disk Capacity Risk")

    if row["latency_ms"] > 1000:
        issues.append("High Latency")

    if row["error_rate"] > 5:
        issues.append("Application Errors")

    if len(issues) == 0:
        return "Healthy"

    return ", ".join(issues)


def generate_rca(issue):

    if "CPU" in issue:
        return """
Root Cause Analysis:
1. CPU usage exceeded threshold.
2. Increased workload detected.
3. Resource contention observed.
4. Application response slowed.
5. User impact occurred.
"""

    if "Memory" in issue:
        return """
Root Cause Analysis:
1. Memory consumption increased.
2. Available RAM reduced.
3. Swapping likely initiated.
4. Application performance degraded.
5. Potential memory leak.
"""

    if "Disk" in issue:
        return """
Root Cause Analysis:
1. Disk utilization exceeded threshold.
2. Log accumulation increased.
3. Storage nearly exhausted.
4. Writes slowed.
5. Service stability at risk.
"""

    return """
Root Cause Analysis:
1. Infrastructure anomaly detected.
2. Service degradation observed.
3. Resource bottleneck identified.
4. User experience affected.
5. Escalation likely without intervention.
"""


def remediation_commands(issue):

    if "CPU" in issue:
        return """
# Linux

top
htop
ps aux --sort=-%cpu | head
systemctl restart service_name

# Windows

Get-Process | Sort CPU -Descending | Select -First 10
Restart-Service service_name
"""

    if "Memory" in issue:
        return """
# Linux

free -h
ps aux --sort=-%mem | head
sync && echo 3 > /proc/sys/vm/drop_caches

# Windows

Get-Process | Sort WS -Descending
Restart-Service service_name
"""

    if "Disk" in issue:
        return """
# Linux

df -h
du -sh /*
journalctl --vacuum-size=500M

# Windows

Get-PSDrive
cleanmgr
"""

    return """
systemctl status service_name
journalctl -xe
"""


def predict_risk(row):

    if row["disk_percent"] > 95:
        return "Disk Full Risk < 24 Hours"

    if row["cpu_percent"] > 95:
        return "CPU Exhaustion Risk"

    if row["memory_percent"] > 95:
        return "Memory Exhaustion Risk"

    return "Stable"


if uploaded_file:

    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    st.success("Monitoring Data Loaded")

    latest = df.iloc[-1]

    severity = calculate_severity(
        latest["cpu_percent"],
        latest["memory_percent"],
        latest["disk_percent"],
        latest["latency_ms"],
        latest["error_rate"]
    )

    issue = detect_issue(latest)

    risk = predict_risk(latest)

    st.header("Infrastructure Event Report")

    report = pd.DataFrame({
        "Field": [
            "Affected System",
            "Alert Time",
            "Severity",
            "Business Impact"
        ],
        "Value": [
            latest["hostname"],
            latest["timestamp"],
            severity,
            issue
        ]
    })

    st.table(report)

    st.header("Current Metrics")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("CPU %", latest["cpu_percent"])
    c2.metric("Memory %", latest["memory_percent"])
    c3.metric("Disk %", latest["disk_percent"])
    c4.metric("Latency ms", latest["latency_ms"])

    st.header("Root Cause Analysis")

    st.code(generate_rca(issue))

    st.header("Immediate Actions (Next 15 Minutes)")

    st.code(remediation_commands(issue))

    st.header("Prediction")

    st.warning(risk)

    st.header("Long-Term Recommendations")

    recommendations = [
        "Implement Auto Scaling",
        "Enable Predictive Capacity Planning",
        "Deploy High Availability Architecture",
        "Create Alert Correlation Rules",
        "Remove Single Points of Failure",
        "Introduce SLO/SLI Monitoring",
        "Enable Automated Remediation Workflows"
    ]

    for item in recommendations:
        st.write("✅", item)

    st.header("Metrics Trend")

    fig = px.line(
        df,
        x="timestamp",
        y=["cpu_percent", "memory_percent", "disk_percent"]
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.header("Alert Summary")

    df["issue"] = df.apply(
        detect_issue,
        axis=1
    )

    st.dataframe(
        df[
            [
                "timestamp",
                "hostname",
                "issue"
            ]
        ]
    )

    export_csv = df.to_csv(index=False)

    st.download_button(
        "Download Analysis",
        export_csv,
        file_name="infrawatch_report.csv",
        mime="text/csv"
    )

else:
    st.info("Upload monitoring data to begin analysis.")