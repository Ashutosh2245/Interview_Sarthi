import os
import streamlit.components.v1 as components

_COMPONENT_DIR = os.path.join(os.path.dirname(__file__), "react_bg_component")
_sarthi_react_bg = components.declare_component("sarthi_react_bg", path=_COMPONENT_DIR)


def render_react_background(total_questions: int = 650, coding_count: int = 20, bg_mode: str = "neural"):
    """Renders the React 19 full-viewport heavy animated canvas background and telemetry bar."""
    return _sarthi_react_bg(
        totalQuestions=int(total_questions),
        codingCount=int(coding_count),
        bgMode=bg_mode,
        key="sarthi_react_bg_hud",
        default=None,
    )
