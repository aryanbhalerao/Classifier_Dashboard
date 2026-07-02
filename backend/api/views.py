"""REST API endpoints for the Component Classifier dashboard."""
from __future__ import annotations

import json

from django.http import HttpResponse
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .charts import CHART_BUILDERS
from .classifier import classify_readings, compute_metrics, readings_to_records
from .data_store import load_classified, save_raw_readings


@api_view(["GET"])
def dashboard(request):
    """Return classified readings + summary metrics for the active dataset."""
    df = load_classified()
    return Response(
        {
            "readings": readings_to_records(df),
            "metrics": compute_metrics(df),
        }
    )


@api_view(["GET"])
def chart(request, name: str):
    """Render a Seaborn chart as a PNG image.

    ``name`` is one of: result-distribution, faults-by-type, fault-trend.
    """
    builder = CHART_BUILDERS.get(name)
    if builder is None:
        return Response(
            {"detail": f"Unknown chart '{name}'."},
            status=status.HTTP_404_NOT_FOUND,
        )
    png = builder(load_classified())
    response = HttpResponse(png, content_type="image/png")
    response["Cache-Control"] = "no-cache"
    return response


@api_view(["POST"])
def upload(request):
    """Replace the active dataset with an uploaded readings JSON file."""
    uploaded = request.FILES.get("file")
    try:
        if uploaded is not None:
            raw = json.loads(uploaded.read().decode("utf-8"))
        else:
            raw = request.data.get("readings", request.data)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        return Response(
            {"detail": f"Invalid JSON: {exc}"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if not isinstance(raw, list):
        return Response(
            {"detail": "Expected a JSON array of readings."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    save_raw_readings(raw)
    df = classify_readings(raw)
    return Response(
        {
            "readings": readings_to_records(df),
            "metrics": compute_metrics(df),
        }
    )
