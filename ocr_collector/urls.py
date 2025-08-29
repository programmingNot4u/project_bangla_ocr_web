# ocr_collector/urls.py

from django.urls import path
from . import views

urlpatterns = [
     path('', views.index_view, name='index'),
    
    # Public API paths
    path('api/get-prompt/', views.get_random_prompt, name='get_prompt'),
    path('api/submit-sample/', views.submit_sample, name='submit_sample'),
    path('api/get-stats/', views.get_stats, name='get_stats'),

    # Admin-only secure paths
    path('media/protected/<uuid:sample_id>/', views.serve_protected_image, name='serve_protected_image'),
    path('media/download/<uuid:sample_id>/', views.download_single_image, name='download_single_image'),
    path('api/get-all-ids/', views.get_all_sample_ids, name='get_all_sample_ids'),
]