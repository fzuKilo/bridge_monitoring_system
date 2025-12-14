from django.urls import path
from rest_framework import routers
from django.conf import settings
from django.conf.urls.static import static
# 视图集导入
from dvadmin.system.views.api_white_list import ApiWhiteListViewSet
from dvadmin.system.views.area import AreaViewSet
from dvadmin.system.views.clause import PrivacyView, TermsServiceView
from dvadmin.system.views.dept import DeptViewSet
from dvadmin.system.views.dictionary import DictionaryViewSet
from dvadmin.system.views.file_list import FileViewSet
from dvadmin.system.views.login_log import LoginLogViewSet
from dvadmin.system.views.menu import MenuViewSet
from dvadmin.system.views.menu_button import MenuButtonViewSet
from dvadmin.system.views.message_center import MessageCenterViewSet
from dvadmin.system.views.operation_log import OperationLogViewSet
from dvadmin.system.views.role import RoleViewSet
from dvadmin.system.views.role_menu import RoleMenuPermissionViewSet
from dvadmin.system.views.role_menu_button_permission import RoleMenuButtonPermissionViewSet
from dvadmin.system.views.system_config import SystemConfigViewSet
from dvadmin.system.views.user import UserViewSet
from dvadmin.system.views.menu_field import MenuFieldViewSet
from dvadmin.system.views.download_center import DownloadCenterViewSet
from dvadmin.system.views.threshold import ThresholdViewSet
from dvadmin.system.views.sensortype import SensorTypeViewSet
from dvadmin.system.views.sensor import SensorViewSet
from dvadmin.system.views.project import ProjectViewSet
from dvadmin.system.views.ProjectArchives import ProjectArchiveViewSet
from dvadmin.system.views.Statisticalreport import StatisticalreportViewSet
from dvadmin.system.views.monitoring import (
    VideoDisplacementViewSet,
    StrainSensorViewSet,
    SmartCableViewSet
)
# 创建路由器实例
system_url = routers.SimpleRouter()

# 注册资源式路由
system_url.register(r'menu', MenuViewSet)
system_url.register(r'menu_button', MenuButtonViewSet)
system_url.register(r'role', RoleViewSet)
system_url.register(r'dept', DeptViewSet)
system_url.register(r'user', UserViewSet)
system_url.register(r'operation_log', OperationLogViewSet)
system_url.register(r'dictionary', DictionaryViewSet)
system_url.register(r'area', AreaViewSet)
system_url.register(r'file', FileViewSet)
system_url.register(r'api_white_list', ApiWhiteListViewSet)
system_url.register(r'system_config', SystemConfigViewSet)
system_url.register(r'message_center', MessageCenterViewSet)
system_url.register(r'role_menu_button_permission', RoleMenuButtonPermissionViewSet)
system_url.register(r'role_menu_permission', RoleMenuPermissionViewSet)
system_url.register(r'column', MenuFieldViewSet)
system_url.register(r'login_log', LoginLogViewSet)
system_url.register(r'download_center', DownloadCenterViewSet)
system_url.register(r'threshold', ThresholdViewSet)
system_url.register(r'sensortype', SensorTypeViewSet)
system_url.register(r'sensor', SensorViewSet)
system_url.register(r'project', ProjectViewSet)
system_url.register(r'ProjectArchives', ProjectArchiveViewSet)
system_url.register(r'Statisticalreport', StatisticalreportViewSet)
system_url.register(r'monitoring/video_displacement', VideoDisplacementViewSet, basename='monitoring-video-displacement')
system_url.register(r'monitoring/strain_sensor', StrainSensorViewSet, basename='monitoring-strain-sensor')
system_url.register(r'monitoring/smart_cable', SmartCableViewSet, basename='monitoring-smart-cable')
# 定义非资源式路由
urlpatterns = [
    # 用户相关
    path('user/export/', UserViewSet.as_view({'post': 'export_data'})),
    path('user/import/', UserViewSet.as_view({'get': 'import_data', 'post': 'import_data'})),

    # 系统配置相关
    path('system_config/save_content/', SystemConfigViewSet.as_view({'put': 'save_content'})),
    path('system_config/get_association_table/', SystemConfigViewSet.as_view({'get': 'get_association_table'})),
    path('system_config/get_table_data/<int:pk>/', SystemConfigViewSet.as_view({'get': 'get_table_data'})),
    path('system_config/get_relation_info/', SystemConfigViewSet.as_view({'get': 'get_relation_info'})),

    # 部门相关
    path('dept_lazy_tree/', DeptViewSet.as_view({'get': 'dept_lazy_tree'})),

    # 条款页面
    path('clause/privacy.html', PrivacyView.as_view()),
    path('clause/terms_service.html', TermsServiceView.as_view()),

    path('project_archives/upload/', ProjectArchiveViewSet.as_view({'post': 'create'})),
]

# 合并路由
urlpatterns += system_url.urls

