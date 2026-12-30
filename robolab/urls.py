"""URL-urile robolab.ro (vezi RobolabHostMiddleware). Adresele live din 2025 sunt păstrate."""
from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('cursuri/', views.courses, name='courses'),
    path('cursuri/<slug:slug>', views.course, name='course'),
    path('cursuri/<slug:slug>/inscriere', views.enroll, name='enroll'),
    path('cursuri/<slug:slug>/application-form', views.enroll_legacy),
    path('lectie-demo/', views.demo, name='demo'),
    path('pret', views.price, name='price'),
    path('despre-noi', views.about, name='about'),
    path('locatii/', views.locations, name='locations'),
    path('contact/', views.contact, name='contact'),
    path('confidentialitate/', views.privacy, name='privacy'),
    path('multumim/', views.thanks, name='thanks'),
    path('contacts/contact', RedirectView.as_view(pattern_name='contact', permanent=True)),
    # Blogul nu are încă articole; temporar, nu 301.
    path('blog/', RedirectView.as_view(pattern_name='home')),
    path('robots.txt', views.robots),
    path('sitemap.xml', views.sitemap),
]

handler404 = 'robolab.views.not_found'
