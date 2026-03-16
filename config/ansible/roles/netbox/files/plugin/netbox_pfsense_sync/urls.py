"""URL patterns for the pfSense sync plugin."""

from django.urls import path

from netbox_pfsense_sync.views import SyncStatusView

urlpatterns = [
    path("status/", SyncStatusView.as_view(), name="sync_status"),
]
