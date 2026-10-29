from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('how-it-works/', views.how_it_works_view, name='how_it_works'),
    path('estimate/', views.solar_calculator_view, name='solar_estimate'),
    path('estimate/ajax/parse-bill/', views.parse_bill_ajax_view, name='parse_bill_ajax'),
    path('results/<int:calculation_id>/', views.calculation_result_view, name='calculation_result'),
]
