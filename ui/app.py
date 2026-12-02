
import sys
from pathlib import Path
from datetime import datetime

import streamlit as st


# ============================================================
# PROJECT PATH CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================
# PROJECT MODULE IMPORTS
# ============================================================

from tools.incident_reader import read_incident
from tools.log_reader import read_logs
from tools.metrics_reader import read_metrics
from tools.runbook_reader import read_runbook
from tools.additional_evidence_reader import read_additional_evidence


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Enterprise AI Incident Copilot",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# PROJECT DATA CONFIGURATION
# ============================================================

INCIDENT_DIRECTORY = (
    PROJECT_ROOT / "data" / "incidents" / "active"
)

LOG_FILE = "payment_api.log"
METRICS_FILE = "payment_api_metrics.txt"
RUNBOOK_FILE = "payment_database_runbook.txt"

ADDITIONAL_EVIDENCE_FILES = [
    "database_connections.txt",
    "slow_queries.txt"
]

NAVIGATION_OPTIONS = [
    "Overview",
    "Incident Details",
    "AI Investigation",
    "Human Review",
    "Evaluation & Monitoring"
]


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown("""
<style>

.main-title {
    font-size: 30px;
    font-weight: 700;
}

.subtitle {
    color: #9CA3AF;
    font-size: 14px;
}

.section-title {
    font-size: 21px;
    font-weight: 650;
}

.evidence-card {
    padding: 15px;
    border-radius: 10px;
    border: 1px solid rgba(128, 128, 128, 0.3);
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_available_incidents():

    """
    Discover incident IDs from the active incident directory.
    """

    if not INCIDENT_DIRECTORY.exists():
        return []

    incident_ids = []

    for file_path in sorted(
        INCIDENT_DIRECTORY.glob("incident_*.txt")
    ):

        incident_number = file_path.stem.replace(
            "incident_", ""
        )

        incident_ids.append(
            f"INC-{incident_number}"
        )

    return incident_ids


def parse_incident_metadata(raw_text):

    """
    Extract key-value metadata from incident text.

    Also supports multiline Description and Impact sections.
    Original incident text is preserved separately.
    """

    metadata = {}

    current_section = None
    section_lines = {}

    for line in raw_text.splitlines():

        stripped = line.strip()

        if not stripped:
            continue

        if ":" in stripped:

            key, value = stripped.split(":", 1)

            normalized_key = (
                key.strip()
                .lower()
                .replace(" ", "_")
            )

            metadata[normalized_key] = value.strip()

            current_section = normalized_key

            if normalized_key not in section_lines:
                section_lines[normalized_key] = []

        elif current_section:

            section_lines.setdefault(
                current_section, []
            ).append(stripped)

    for section, lines in section_lines.items():

        if lines:

            metadata[section] = "\n".join(
                lines
            )

    return metadata


def get_incident_description(metadata):

    """
    Find the best available incident description.
    """

    description_fields = [
        "description",
        "impact",
        "business_impact",
        "symptoms",
        "summary"
    ]

    for field in description_fields:

        value = metadata.get(field)

        if value:
            return value

    return "See original incident record for details."


def get_reported_time(metadata):

    """
    Extract the incident reporting timestamp.
    """

    reported_fields = [
        "reported_at",
        "reported",
        "reported_time",
        "created_at",
        "timestamp"
    ]

    for field in reported_fields:

        value = metadata.get(field)

        if value:
            return value

    return "Not available"


def format_metric_name(name):

    return name.replace("_", " ").title()


def display_raw_evidence(title, raw_text):

    st.markdown(f"**{title}**")

    if raw_text:
        st.text(raw_text)
    else:
        st.info("No evidence available.")


# ============================================================
# STREAMLIT CALLBACKS
# ============================================================

def open_incident_details(incident_id):

    """
    Navigate to Incident Details before Streamlit
    recreates the sidebar navigation widget.
    """

    st.session_state["selected_incident"] = incident_id

    st.session_state["navigation"] = "Incident Details"


# ============================================================
# DATA LOADING
# ============================================================

@st.cache_data(ttl=30, show_spinner=False)
def load_incident(incident_id):

    return read_incident(incident_id)


@st.cache_data(ttl=30, show_spinner=False)
def load_logs():

    return read_logs(LOG_FILE)


@st.cache_data(ttl=30, show_spinner=False)
def load_metrics():

    return read_metrics(METRICS_FILE)


@st.cache_data(ttl=30, show_spinner=False)
def load_runbook():

    return read_runbook(RUNBOOK_FILE)


@st.cache_data(ttl=30, show_spinner=False)
def load_additional_evidence(file_name):

    return read_additional_evidence(file_name)


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:

    st.title("🚨 Incident Copilot")

    st.caption(
        "Enterprise AI Investigation Platform"
    )

    st.divider()

    page = st.radio(
        "Navigation",
        NAVIGATION_OPTIONS,
        key="navigation"
    )

    st.divider()

    st.caption("SYSTEM STATUS")

    st.success("Dashboard Online")

    st.info("Configured LLM: Ollama (Qwen3)")

    st.caption(
        f"Updated: {datetime.now().strftime('%H:%M:%S')}"
    )


# ============================================================
# OVERVIEW PAGE
# ============================================================

def render_overview():

    st.markdown(
        '<div class="main-title">'
        'Incident Management Overview'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Monitor active incidents and AI-powered investigations.'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    incident_ids = get_available_incidents()

    if not incident_ids:

        st.warning(
            "No active incident files were found."
        )

        return

    incidents = []

    for incident_id in incident_ids:

        try:

            incident_data = load_incident(
                incident_id
            )

            raw_text = incident_data.get(
                "raw_text", ""
            )

            metadata = parse_incident_metadata(
                raw_text
            )

            incidents.append({
                "id": incident_id,
                "raw_text": raw_text,
                "metadata": metadata
            })

        except Exception as error:

            st.error(
                f"Unable to load {incident_id}: {error}"
            )

    if not incidents:

        st.warning(
            "No incidents could be loaded."
        )

        return

    # --------------------------------------------------------
    # CALCULATE DASHBOARD METRICS
    # --------------------------------------------------------

    total_incidents = len(incidents)

    critical_incidents = sum(
        item["metadata"].get(
            "severity", ""
        ).lower() == "critical"
        for item in incidents
    )

    high_incidents = sum(
        item["metadata"].get(
            "severity", ""
        ).lower() == "high"
        for item in incidents
    )

    active_incidents = sum(
        item["metadata"].get(
            "status", "Active"
        ).lower() not in [
            "resolved",
            "closed"
        ]
        for item in incidents
    )

    resolved_incidents = total_incidents - active_incidents

    # --------------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Incidents",
        total_incidents
    )

    col2.metric(
        "Active Incidents",
        active_incidents
    )

    col3.metric(
        "Critical Incidents",
        critical_incidents
    )

    col4.metric(
        "Resolved Incidents",
        resolved_incidents
    )

    st.divider()

    # --------------------------------------------------------
    # INCIDENT TABLE
    # --------------------------------------------------------

    st.subheader("Active Incidents")

    for incident in incidents:

        metadata = incident["metadata"]

        incident_id = incident["id"]

        service = metadata.get(
            "service",
            "Unknown Service"
        )

        severity = metadata.get(
            "severity",
            "Unknown"
        )

        status = metadata.get(
            "status",
            "Active"
        )

        description = get_incident_description(
            metadata
        )

        reported = get_reported_time(
            metadata
        )

        with st.container(border=True):

            col1, col2, col3, col4 = st.columns(
                [1.3, 1.2, 1.3, 1.5]
            )

            with col1:

                st.markdown(
                    f"**{incident_id}**"
                )

                st.caption(service)

            with col2:

                if severity.lower() == "critical":

                    st.error(severity)

                elif severity.lower() == "high":

                    st.warning(severity)

                else:

                    st.info(severity)

            with col3:

                st.write(status)

            with col4:

                st.caption(reported)

            st.write(description)

            st.button(
                "View Details",
                key=f"view_{incident_id}",
                on_click=open_incident_details,
                args=(incident_id,)
            )


# ============================================================
# INCIDENT DETAILS PAGE
# ============================================================

def render_incident_details():

    st.markdown(
        '<div class="main-title">'
        'Incident Details'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Inspect incident information and collected operational evidence.'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    incident_ids = get_available_incidents()

    if not incident_ids:

        st.warning(
            "No active incidents are available."
        )

        return

    default_incident = st.session_state.get(
        "selected_incident",
        incident_ids[0]
    )

    if default_incident not in incident_ids:

        default_incident = incident_ids[0]

    selected_incident = st.selectbox(
        "Select Incident",
        incident_ids,
        index=incident_ids.index(default_incident),
        key="incident_selector"
    )

    st.session_state["selected_incident"] = (
        selected_incident
    )

    st.divider()

    # --------------------------------------------------------
    # LOAD INCIDENT INFORMATION
    # --------------------------------------------------------

    try:

        with st.spinner(
            "Loading incident information..."
        ):

            incident = load_incident(
                selected_incident
            )

        raw_incident = incident.get(
            "raw_text", ""
        )

        metadata = parse_incident_metadata(
            raw_incident
        )

    except Exception as error:

        st.error(
            f"Incident loading failed: {error}"
        )

        return

    # --------------------------------------------------------
    # INCIDENT HEADER
    # --------------------------------------------------------

    service = metadata.get(
        "service",
        "Unknown Service"
    )

    severity = metadata.get(
        "severity",
        "Unknown"
    )

    status = metadata.get(
        "status",
        "Active"
    )

    st.subheader(
        f"{selected_incident} — {service}"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Service",
        service
    )

    col2.metric(
        "Severity",
        severity
    )

    col3.metric(
        "Status",
        status
    )

    st.divider()

    # --------------------------------------------------------
    # INCIDENT INFORMATION
    # --------------------------------------------------------

    st.subheader("Incident Information")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Reported At**")

        st.write(
            get_reported_time(metadata)
        )

    with col2:

        st.markdown("**Incident Description**")

        st.write(
            get_incident_description(metadata)
        )

    with st.expander(
        "View Original Incident Record",
        expanded=False
    ):

        display_raw_evidence(
            "Original Incident Record",
            raw_incident
        )

    st.divider()

    # --------------------------------------------------------
    # OPERATIONAL EVIDENCE
    # --------------------------------------------------------

    st.subheader("Operational Evidence")

    try:

        with st.spinner(
            "Collecting logs, metrics and runbook..."
        ):

            logs = load_logs()

            metrics = load_metrics()

            runbook = load_runbook()

        # ----------------------------------------------------
        # APPLICATION LOGS
        # ----------------------------------------------------

        st.markdown("### Application Logs")

        log_tab1, log_tab2, log_tab3 = st.tabs([
            "All Logs",
            "Errors",
            "Warnings"
        ])

        with log_tab1:

            raw_logs = logs.get(
                "raw_logs", []
            )

            if raw_logs:

                st.code(
                    "\n".join(raw_logs),
                    language="text"
                )

            else:

                st.info("No logs available.")

        with log_tab2:

            error_logs = logs.get(
                "error_logs", []
            )

            if error_logs:

                st.code(
                    "\n".join(error_logs),
                    language="text"
                )

            else:

                st.info("No error logs found.")

        with log_tab3:

            warning_logs = logs.get(
                "warning_logs", []
            )

            if warning_logs:

                st.code(
                    "\n".join(warning_logs),
                    language="text"
                )

            else:

                st.info("No warning logs found.")

        st.divider()

        # ----------------------------------------------------
        # SYSTEM METRICS
        # ----------------------------------------------------

        st.markdown("### System Metrics")

        metric_values = metrics.get(
            "metrics", {}
        )

        abnormal_metrics = metrics.get(
            "abnormal_metrics", {}
        )

        if metric_values:

            metric_items = list(
                metric_values.items()
            )

            metric_columns = st.columns(3)

            for index, (name, value) in enumerate(
                metric_items
            ):

                with metric_columns[index % 3]:

                    st.metric(
                        format_metric_name(name),
                        value
                    )

        else:

            st.info("No metrics available.")

        if abnormal_metrics:

            st.warning(
                "Abnormal metrics detected"
            )

            st.json(abnormal_metrics)

        else:

            st.success(
                "No abnormal metrics reported by the metrics reader."
            )

        st.divider()

        # ----------------------------------------------------
        # RUNBOOK
        # ----------------------------------------------------

        st.markdown("### Operational Runbook")

        with st.expander(
            "View Payment Database Runbook",
            expanded=False
        ):

            display_raw_evidence(
                "Runbook Content",
                runbook.get("raw_text", "")
            )

        st.divider()

        # ----------------------------------------------------
        # ADDITIONAL DIAGNOSTICS
        # ----------------------------------------------------

        st.markdown("### Additional Diagnostics")

        diagnostic_tabs = st.tabs([
            "Database Connections",
            "Slow Queries"
        ])

        diagnostic_results = {}

        for file_name in ADDITIONAL_EVIDENCE_FILES:

            try:

                diagnostic_results[file_name] = (
                    load_additional_evidence(
                        file_name
                    )
                )

            except Exception as error:

                diagnostic_results[file_name] = {
                    "status": "error",
                    "raw_text": str(error)
                }

        with diagnostic_tabs[0]:

            database_result = diagnostic_results.get(
                "database_connections.txt",
                {}
            )

            display_raw_evidence(
                "Database Connection Diagnostics",
                database_result.get("raw_text", "")
            )

        with diagnostic_tabs[1]:

            query_result = diagnostic_results.get(
                "slow_queries.txt",
                {}
            )

            display_raw_evidence(
                "Slow Query Diagnostics",
                query_result.get("raw_text", "")
            )

    except Exception as error:

        st.error(
            f"Unable to load operational evidence: {error}"
        )

    st.divider()

    st.caption(
        f"Incident: {selected_incident} | "
        "Evidence loaded from local project files."
    )


# ============================================================
# PLACEHOLDER PAGES
# ============================================================

def render_placeholder(page_name):

    st.title(page_name)

    st.info(
        f"The {page_name} module will be implemented "
        "in the next development phase."
    )


# ============================================================
# APPLICATION ROUTING
# ============================================================

if page == "Overview":

    render_overview()

elif page == "Incident Details":

    render_incident_details()

elif page == "AI Investigation":

    render_placeholder(
        "AI Investigation"
    )

elif page == "Human Review":

    render_placeholder(
        "Human Review"
    )

elif page == "Evaluation & Monitoring":

    render_placeholder(
        "Evaluation & Monitoring"
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Enterprise AI Incident Investigation Copilot | "
    f"Last render: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
)
