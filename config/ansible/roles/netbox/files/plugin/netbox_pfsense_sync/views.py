"""NetBox views for pfSense sync status."""

import os

from django.http import JsonResponse
from django.views import View


class SyncStatusView(View):
    """Return the configured pfSense instance (without the key)."""

    def get(self, request):
        name = os.environ.get("PFSENSE_NAME", "")
        host = os.environ.get("PFSENSE_HOST", "")
        if name and host:
            return JsonResponse({"instance": {"name": name, "host": host}})
        return JsonResponse({"instance": None})
