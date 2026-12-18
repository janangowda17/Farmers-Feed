from django.urls import path
from . import views

urlpatterns = [
    path('', views.feed, name='home'),
    path('post/new/', views.create_post, name='create_post'),
    path('post/<int:pk>/', views.post_detail, name='post_detail'),
    path("post/<int:pk>/order/", views.place_order, name="place_order"),
    path("orders/", views.orders, name="orders"),
    path("order/<int:order_id>/cancel/", views.cancel_order, name="cancel_order"),
    path("order/<int:order_id>/complete/", views.complete_order, name="complete_order"),
    path("my-listings/", views.my_listings, name="my_listings"),
    path("post/<int:pk>/edit/", views.edit_post, name="edit_post"),
    path("post/<int:pk>/delete/", views.delete_post, name="delete_post"),
]