import logging
from django.http import HttpResponseForbidden
from django.utils.deprecation import MiddlewareMixin
from django.utils.timezone import now
from ip_tracking.models import RequestLog, BlockedIP
from django.core.cache import cache, cache_page
from django_ip_geolocation.decorators import with_ip_geolocation
from django.utils.decorators import method_decorator


@method_decorator(cache_page(60 * 60 * 24), name='dispatch')
@with_ip_geolocation
class IPTrackingMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # middleware class that logs request details.
        ip_address = self.get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        path = request.path
        # use geolocation API to get country and city
        country = request.geolocation.get('country_name', '') if hasattr(request, 'geolocation') else ''
        city = request.geolocation.get('city_name', '') if hasattr(request, 'geolocation') else ''

        # Log the request details to the database
        RequestLog.objects.create(
            ip_address=ip_address,
            user_agent=user_agent,
            timestamp=now(),
            path=path,
            country=country,
            city=city
        )

        # block requests from IPs in BlockedIP
        if BlockedIP.objects.filter(ip_address=ip_address).exists():
            logging.warning(f"Blocked IP attempt: {ip_address}")
            return HttpResponseForbidden("Forbidden")