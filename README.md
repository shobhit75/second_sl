# AgentSphere — Streamlit

A generic, interactive AI-agent operations dashboard built with Streamlit. It uses sample data in the browser session and does not require API keys or external services.

## Features

- Fleet overview with active-agent, run-volume, success-rate, and time-saved metrics
- Search and status filters for agents
- Run/pause controls and expandable agent descriptions
- Create-agent form with role and model choices
- Recent activity feed and weekly activity chart
- Responsive two-column dashboard layout

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

The demo agents and activity are initialized from in-app sample data. Changes are held in Streamlit session state and reset when the session ends.
