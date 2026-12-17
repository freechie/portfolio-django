from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponse

from django_portion import views as django_portion_views
from rest_framework.routers import DefaultRouter
from django_portion.views import ProjectViewSet

# Wagtail URLs
from wagtail.admin import urls as wagtailadmin_urls
from wagtail import urls as wagtail_urls
from wagtail.documents import urls as wagtaildocs_urls

# API Router setup
router = DefaultRouter()
router.register(r'projects', ProjectViewSet)

urlpatterns = [
    # Home Page
    path('', django_portion_views.index, name='index'),
    
    # Silence service-worker.js 404s
    path('service-worker.js', lambda r: HttpResponse("", content_type="application/javascript")),

    # SEO: robots.txt and sitemap.xml
    path(
        'robots.txt',
        lambda r: HttpResponse(
            "User-agent: *\nAllow: /\nSitemap: https://johnmolina.vercel.app/sitemap.xml\n",
            content_type="text/plain",
        ),
    ),
    path(
        'sitemap.xml',
        lambda r: HttpResponse(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(
                f"  <url><loc>https://johnmolina.vercel.app{p}</loc></url>\n"
                for p in ("/", "/projects/", "/blog/", "/contact/", "/devtools/", "/algorithms/")
            )
            + "</urlset>\n",
            content_type="application/xml",
        ),
    ),

    # Wagtail admin
    path(settings.WAGTAIL_ADMIN_URL, include(wagtailadmin_urls)),
    
    # Wagtail documents
    path('documents/', include(wagtaildocs_urls)),
    
    # React Frontend
    path('frontend/', include('frontend.urls')),
    
    # Portfolio views
    path('projects/', include('django_portion.urls')),
    path('about/', django_portion_views.about_me, name='about_me'),
    path('skills/', django_portion_views.skills_index, name='skills_index'),
    path('resume/', django_portion_views.resume, name='resume'),
    path('contact/', django_portion_views.contact, name='contact'),
    path('devtools/', django_portion_views.devtools, name='devtools'),
    path('algorithms/', django_portion_views.algorithms, name='algorithms'),
    
    # API and Third Party
    path('api/', include(router.urls)),
    path("captcha/", include("captcha.urls")),
    # Django Admin
    path(settings.DJANGO_ADMIN_URL, admin.site.urls),
]

# Media and Static files for development
if settings.DEBUG:
    urlpatterns += [path("__reload__/", include("django_browser_reload.urls"))]
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Wagtail's page router must remain last because it is a catch-all. A
# BlogIndexPage with the slug "blog" is therefore served at /blog/.
urlpatterns += [path('', include(wagtail_urls))]
