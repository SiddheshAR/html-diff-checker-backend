from django.urls import path
from .views import (
    CaptureView, 
    CompareView, 
    SnapshotListView,
    VisualCompareView,    # NEW
    HybridCompareView     # NEW
)

urlpatterns = [
    path('api/capture/', CaptureView.as_view()),
    path('api/compare/<path:url>/', CompareView.as_view()),
    path('api/compare-visual/<path:url>/', VisualCompareView.as_view()),  # NEW
    path('api/compare-hybrid/<path:url>/', HybridCompareView.as_view()),  # NEW
    path('api/snapshots/', SnapshotListView.as_view()),
]