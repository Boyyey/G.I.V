from typing import Callable, Dict, Tuple

from .views import (
    render_overview,
    render_map,
    render_policy_simulator,
    render_predictions,
    render_uploads,
    render_correlation_explorer,
    render_report,
)


PAGES: Dict[str, Tuple[str, Callable[[], None]]] = {
    "Overview": ("Overview", render_overview),
    "World Map": ("Interactive Inequality Map", render_map),
    "Policy Simulator": ("Policy Simulator (Game Mode)", render_policy_simulator),
    "Predictions": ("AI-Driven Predictions", render_predictions),
    "Uploads": ("Community Data Uploads", render_uploads),
    "Correlation": ("Correlation Explorer", render_correlation_explorer),
    "Report": ("Presentation Mode — Report", render_report),
}


