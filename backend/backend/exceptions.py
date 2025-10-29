from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status as drf_status

def custom_exception_handler(exc, context):

    resp = exception_handler(exc, context)
    if resp is None:
        # Unhandled -> generic 500
        return Response(
            {"detail": "Internal server error."},
            status=drf_status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    data = resp.data
    # If DRF gave us a dict of field errors, put it under "errors"
    if isinstance(data, dict) and any(k for k in data.keys() if k != "detail"):
        wrapped = {"detail": data.get("detail", "Request failed."), "errors": data}
    else:
        wrapped = {"detail": data if isinstance(data, str) else data.get("detail", "Request failed.")}

    return Response(wrapped, status=resp.status_code)
