
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from dvadmin.system.models import SensorType
from dvadmin.utils.json_response import DetailResponse, SuccessResponse, ErrorResponse
from dvadmin.utils.serializers import CustomModelSerializer
from dvadmin.utils.viewset import CustomModelViewSet

class SensorTypeSerializer(CustomModelSerializer):
    """
    传感器类型-序列化器
    """
    class Meta:
        model = SensorType
        fields = '__all__'
        read_only_fields = ["id"]

class SensorTypeImportSerializer(CustomModelSerializer):
    """
    传感器类型-导入-序列化器
    """
    class Meta:
        model = SensorType
        fields = '__all__'
        read_only_fields = ["id"]

class SensorTypeCreateUpdateSerializer(CustomModelSerializer):
    """
    传感器类型管理 创建/更新时的列化器
    """
    class Meta:
        model = SensorType
        fields = '__all__'

class SensorTypeViewSet(CustomModelViewSet):
    """
    传感器类型管理接口
    list:查询
    create:新增
    update:修改
    retrieve:单例
    destroy:删除
    """
    queryset = SensorType.objects.all()
    serializer_class = SensorTypeSerializer
    create_serializer_class = SensorTypeCreateUpdateSerializer
    update_serializer_class = SensorTypeCreateUpdateSerializer
    filter_fields = ['name', 'point', 'transmission']
    search_fields = ['name', 'point']
    import_serializer_class = SensorTypeImportSerializer
    import_field_dict = {
        "name": "传感器类型",
        "point": "类型编码",
        "up": "测量阈值上限",
        "down": "测量阈值下限",
        "unit": "单位",
        "transmission": "传输方式",
        "maintenance": "维护单位",
        # "parameter": "产品参数"
    }

    @action(methods=["GET"], detail=False, permission_classes=[IsAuthenticated])
    def all_sensortype(self, request):
        """
        获取所有传感器类型
        """
        queryset = self.filter_queryset(self.get_queryset())
        data = queryset.order_by('point').values('name', 'point')
        return DetailResponse(data=data, msg="获取成功")

    @action(methods=["POST"], detail=False, permission_classes=[IsAuthenticated])
    def export_template(self, request):
        """
        导出导入模板
        """
        template_fields = self.import_field_dict
        return SuccessResponse(template_fields)

    def list(self, request, *args, **kwargs):
        # 重写list方法保证排序
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True, request=request)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True, request=request)
        return SuccessResponse(data=serializer.data, msg="获取成功")