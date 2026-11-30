from django.urls import path
from . import views

urlpatterns = [
    path("my-requests/", views.my_requests, name="my_requests"),
    path("requests/", views.request_list, name="request_list"),
    path("requests/<int:pk>/", views.request_detail, name="request_detail"),
    path('', views.index, name='index'),
    path('person/<int:pk>/', views.person_detail, name='person_detail'),
    path('event/<int:pk>/', views.event_detail, name='event_detail'),
    path('admin-info/', views.admin_info, name='admin_info'),
    path('contact/', views.contact, name='contact'),
    path('contact/success/', views.contact_success, name='contact_success'),
]
