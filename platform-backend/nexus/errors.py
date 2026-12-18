import logging

from django.http import JsonResponse
from rest_framework import exceptions
from rest_framework.views import exception_handler

logger = logging.getLogger('nexus.api')


def api_exception_handler(exc, context):
    """Keep API failures predictable, without reflecting input or internal exception text."""
    response = exception_handler(exc, context)
    if response is None:
        request_id = getattr(context.get('request'), 'request_id', None)
        logger.exception('Unhandled API error request_id=%s', request_id or '-')
        return JsonResponse({'error': {'code': 'unavailable', 'message': 'The request could not be completed. Try again.'}}, status=503)
    if response.status_code >= 500:
        logger.error('Server failure status=%s request_id=%s', response.status_code,
                     getattr(context.get('request'), 'request_id', '-'))
        response.data = {'error': {'code': 'unavailable', 'message': 'The request could not be completed. Try again.'}}
    elif isinstance(exc, exceptions.Throttled):
        response['Retry-After'] = str(max(1, int(exc.wait or 1)))
        response.data = {'error': {'code': 'throttled', 'message': 'Too many attempts. Wait a moment, then try again.'}}
    elif isinstance(exc, (exceptions.PermissionDenied, exceptions.NotAuthenticated)):
        response.data = {'error': {'code': 'not_allowed', 'message': 'This action is not available for this account.'}}
    elif response.status_code == 404:
        response.data = {'error': {'code': 'not_found', 'message': 'The requested resource is not available.'}}
    elif isinstance(exc, exceptions.ValidationError):
        fields = {}
        if isinstance(exc.detail, dict):
            for key, value in exc.detail.items():
                if key in {'email', 'password', 'name', 'display_name', 'slug', 'timezone', 'token', 'new_password', 'request_key', 'version', 'brand_name', 'headline', 'summary'}:
                    fields[key] = ['Check this field.']
        response.data = {'error': {'code': 'invalid_input', 'message': 'Check the highlighted fields.',
                                    **({'fields': fields} if fields else {})}}
    else:
        response.data = {'error': {'code': 'invalid_request', 'message': 'The request could not be accepted.'}}
    return response
