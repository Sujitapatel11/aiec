from django.urls import include, path

from accounts import views
from tenants.views import (AvailabilityView, SiteDraftView, WorkspaceOverviewView, PublicAvailabilityView,
                           TemplateCatalogueView, SitePreviewView, SitePublishView, PublicSiteView,
                           PublicSitesIndexView, health, public_site_page)
from django.urls import re_path

api_patterns = [
    path('slug-availability', PublicAvailabilityView.as_view()),
    path('auth/register', views.RegisterView.as_view()),
    path('auth/sign-in', views.SignInView.as_view()),
    path('auth/sign-out', views.LogoutView.as_view()),
    path('auth/verify-email', views.VerifyEmailView.as_view()),
    path('auth/recovery', views.RecoveryView.as_view()),
    path('auth/reset-password', views.PasswordResetView.as_view()),
    path('auth/resend-verification', views.ResendVerificationView.as_view()),
    path('auth/local-action-link', views.ActionLinkView.as_view()),
    path('auth/local-reset-session', views.LocalSignInView.as_view()),
    path('account', views.AccountView.as_view()),
    path('templates', TemplateCatalogueView.as_view()),
    path('workspaces', views.WorkspaceView.as_view()),
    path('workspaces/<str:workspace_id>', WorkspaceOverviewView.as_view()),
    path('workspaces/<str:workspace_id>/site', SiteDraftView.as_view()),
    path('workspaces/<str:workspace_id>/site/preview', SitePreviewView.as_view()),
    path('workspaces/<str:workspace_id>/site/publish', SitePublishView.as_view()),
    path('workspaces/<str:workspace_id>/availability', AvailabilityView.as_view()),
    path('public/sites', PublicSitesIndexView.as_view()),
    path('public/sites/<str:slug>', PublicSiteView.as_view()),
]
urlpatterns = [path('api/', include((api_patterns, 'api'))), path('', health)]
urlpatterns.append(re_path(r'^sites/(?P<slug>[a-z0-9-]+)/?$', public_site_page, name='public-site-page'))
