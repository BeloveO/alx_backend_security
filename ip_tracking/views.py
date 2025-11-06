from django.shortcuts import render
from django_ratelimit.decorators import ratelimit
from django.views.decorators.http import require_http_methods

# Create your views here.
# configure rate limits for authenticated and anonymous users

class IPTrackingView:
    @ratelimit(key='user_or_ip', rate='10/m', block=True)
    def authenticated_view(self, request):
        return render(request, html_template= f"""<h1>Authenticated User</h1>
<p>Your IP address is: {request.META['REMOTE_ADDR']}</p>
<p>You have accessed this page {request.user.profile.access_count} times.</p>
""")

    @ratelimit(key='ip', rate='50/h', block=True)
    def anonymous_view(self, request):
        return render(request, html_template= f"""<h1>Anonymous User</h1>
<p>Your IP address is: {request.META['REMOTE_ADDR']}</p>
""")
    
    def rate_limited_view(self, request):
        return render(request, html_template= "<h1>Rate Limit Exceeded</h1><p>You have exceeded your request limit. Please try again later.</p>")
    
    @require_http_methods(["GET", "POST"])
    def autehnticated_login_view(self, request):
        if ratelimit(request, key='user_or_ip', rate='10/m', block=True):
            return self.rate_limited_view(request)
        # Handle login logic here
        return render(request, html_template= "<h1>Login Page</h1>")
    
    @require_http_methods(["GET", "POST"])
    def anonymous_signup_view(self, request):
        if ratelimit(request, key='ip', rate='5/m', block=True):
            return self.rate_limited_view(request)
        # Handle signup logic here
        return render(request, html_template= "<h1>Signup Page</h1>")