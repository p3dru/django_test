from rest_framework.routers import DefaultRouter
from .views import ProjectViewSet, DatasetViewSet

router = DefaultRouter()
router.register(r"projects", ProjectViewSet, basename="project")
router.register(r"datasets", DatasetViewSet, basename="dataset")

urlpatterns = router.urls

