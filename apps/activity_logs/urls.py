from apps.activity_logs.views import (
    FileToolActivityLogDetailAPIViewSet,
    FileToolActivityLogListAPIViewSet,
)
from apps.common.router import AppSimpleRouter

APP_URL_PREFIX = "activity-logs"
router = AppSimpleRouter()

router.register(
    f"{APP_URL_PREFIX}/file-tool-activity/list",
    FileToolActivityLogListAPIViewSet,
    basename="file-tool-activity-list",
)
router.register(
    f"{APP_URL_PREFIX}/file-tool-activity/detail",
    FileToolActivityLogDetailAPIViewSet,
    basename="file-tool-activity-detail",
)

urlpatterns = router.urls
