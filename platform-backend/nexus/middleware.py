import uuid
import logging

from django.http import JsonResponse

logger = logging.getLogger('nexus.requests')


class RequestIdMiddleware:
    """Tie errors to a safe request ID without logging paths, bodies or credentials."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.request_id = str(uuid.uuid4())
        response = self.get_response(request)
        response['X-Request-ID'] = request.request_id
        response['Cache-Control'] = 'no-store'
        return response


def server_error(request):
    return JsonResponse({'error': {'code': 'unavailable', 'message': 'The request could not be completed. Try again.'}}, status=503)
