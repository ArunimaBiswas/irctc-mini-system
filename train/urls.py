from django.urls import path
from .views import AdminTrainUpsertView, TrainSearchView

urlpatterns = [
    path('search/', TrainSearchView.as_view(), name='train-search'),
    path('admin/', AdminTrainUpsertView.as_view(), name='admin-train-upsert'),
]