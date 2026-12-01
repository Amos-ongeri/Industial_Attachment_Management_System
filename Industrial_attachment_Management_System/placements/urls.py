from django.urls import path

from . import views

app_name = 'placements'

urlpatterns = [
    path('', views.organization_list, name='organization_list'),
    path(
        'organizations/<int:organization_id>/apply/',
        views.apply_to_organization,
        name='apply',
    ),
    path('applications/status/', views.track_application, name='track_application'),
]
