from django.urls import path
from . import views as v

urlpatterns = [
    path("divisions/", v.DivisionListView.as_view()),
    path("districts/", v.DistrictListView.as_view()),
    path("upazilas/", v.UpazilaListView.as_view()),
    path("unions/", v.UnionListView.as_view()),
    path("me/", v.MyLocationView.as_view()),
]