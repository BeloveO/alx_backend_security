# celery task to run hourly to flag IPs exceeding 100 requests/hour or accessing sensitive paths
from celery import shared_task
from django.utils.timezone import now, timedelta
from ip_tracking.models import RequestLog, SuspiciousIP
import django.db.models as models

@shared_task
def flag_suspicious_ips():
    one_hour_ago = now() - timedelta(hours=1)
    # Flag IPs with more than 100 requests in the last hour
    suspicious_ips = (
        RequestLog.objects.filter(timestamp__gte=one_hour_ago)
        .values("ip_address")
        .annotate(request_count=models.Count("id"))
        .filter(request_count__gt=100)
    )
    for ip in suspicious_ips:
        SuspiciousIP.objects.get_or_create(ip_address=ip["ip_address"], reason="Excessive requests")
    # Flag IPs accessing sensitive paths
    sensitive_paths = ["/admin/", "/login/", "/register/"]
    sensitive_access_ips = (
        RequestLog.objects.filter(path__in=sensitive_paths, timestamp__gte=one_hour_ago)
        .values("ip_address")
        .distinct()
    )
    for ip in sensitive_access_ips:
        SuspiciousIP.objects.get_or_create(ip_address=ip["ip_address"], reason="Accessed sensitive path")
    return f"Flagged {suspicious_ips.count() + sensitive_access_ips.count()} suspicious IPs."