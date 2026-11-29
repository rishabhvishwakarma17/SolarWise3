from django.urls import path
from . import views

urlpatterns = [
    path('', views.vendor_list_view, name='vendor_list'),
    path('<int:vendor_id>/', views.vendor_detail_view, name='vendor_detail'),
    path('request-quote/', views.request_quote_view, name='request_quote'),
    path('quote/<int:quote_id>/status/', views.quote_status_view, name='quote_status'),
    path('<int:vendor_id>/review/', views.submit_vendor_review, name='submit_vendor_review'),
]
