from django.http import HttpResponse
from django.views import View


class RobotsTxtView(View):
    """
    Serve robots.txt file for web crawlers.
    """

    def get(self, request):
        content = """User-agent: *
Allow: /
Disallow: /login
Disallow: /signup
Disallow: /api/
Disallow: /forgot-password
Disallow: /auth/
Disallow: /administration
Disallow: /administration/
Disallow: /admin
Disallow: /admin/

# Sitemap
Sitemap: https://easy-file.in/sitemap.xml
"""
        response = HttpResponse(content, content_type="text/plain")
        return response
