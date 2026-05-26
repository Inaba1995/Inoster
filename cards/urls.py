from django.urls import path
from . import views

urlpatterns = [
    path("", views.CardListView.as_view(), name="card-list"),
    path("create/", views.CardCreateView.as_view(), name="card-create"),
    path("<int:pk>/edit/", views.CardEditView.as_view(), name="card-edit"),
    path("<int:pk>/delete/", views.CardDeleteView.as_view(), name="card-delete"),
    path("review/", views.ReviewView.as_view(), name="review"),
    path("test/", views.TestView.as_view(), name="test"),
    path("progress/", views.ProgressView.as_view(), name="progress"),
]
