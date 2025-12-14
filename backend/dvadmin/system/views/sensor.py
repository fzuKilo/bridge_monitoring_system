# sensor.py
from django_restql.fields import DynamicSerializerMethodField
from rest_framework import serializers
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from dvadmin.utils.json_response import ErrorResponse, DetailResponse, SuccessResponse
from dvadmin.utils.serializers import CustomModelSerializer
from dvadmin.utils.validator import CustomUniqueValidator
from dvadmin.utils.viewset import CustomModelViewSet
from dvadmin.system.models import sensor, SensorType  # 假设已存在SensorType模型


class SensorTypeSerializer(CustomModelSerializer):
    """传感器类型序列化器"""

    class Meta:
        model = SensorType
        fields = "__all__"


class SensorSerializer(CustomModelSerializer):
    """
    传感器信息-序列化器
    """
    # 关联传感器类型信息，调用 get_sensortype_info 方法来获取数据
    sensortype_info = DynamicSerializerMethodField()
    # 使用 source 参数指定从模型实例的 get_state_display 方法获取值，通常用于获取模型中某个字段的选择项的显示名称，
    state_display = serializers.CharField(source="get_state_display", read_only=True)

    class Meta:
        model = sensor
        read_only_fields = ["id"]
        fields = "__all__"
        extra_kwargs = {
            "sensortype": {"required": False},  # 非必填（通过sensortype_info处理）
        }

    def get_sensortype_info(self, instance, parsed_query):
        """动态获取传感器类型信息"""
        sensortype = instance.sensortype
        serializer = SensorTypeSerializer(
            sensortype,
            parsed_query=parsed_query
        )
        return serializer.data


class SensorCreateSerializer(CustomModelSerializer):
    """
    传感器新增-序列化器
    """
    # 传感器类型ID字段
    sensortype = serializers.PrimaryKeyRelatedField(
        queryset=SensorType.objects.all(),
        required=False,
        allow_null=True
    )

    class Meta:
        model = sensor
        fields = "__all__"

    def validate_state(self, value):
        """验证设备状态"""
        if value not in [0, 1]:
            raise serializers.ValidationError("无效的设备状态")
        return value


class SensorUpdateSerializer(CustomModelSerializer):
    """
    传感器修改-序列化器
    """
    sensortype = serializers.PrimaryKeyRelatedField(
        queryset=SensorType.objects.all(),
        required=False,
        allow_null=True
    )

    class Meta:
        model = sensor
        fields = "__all__"
        read_only_fields = ["id"]


class ExportSensorSerializer(CustomModelSerializer):
    """
    传感器导出 序列化器
    """
    sensortype_name = serializers.CharField(source="SensorType.name", default="")
    state = serializers.CharField(source="get_state_display", read_only=True)
    def get_state_display(self, instance):
        return instance.get_state_display_display()

    class Meta:
        model = sensor
        fields = (
            "point",
            "unit",
            "time",
            "state",
            "sensortype_name",
            "description"
        )


class SensorViewSet(CustomModelViewSet):
    """
    传感器接口
    list:查询
    create:新增
    update:修改
    retrieve:单例
    destroy:删除
    """
    queryset = sensor.objects.all()
    serializer_class = SensorSerializer
    create_serializer_class = SensorCreateSerializer
    update_serializer_class = SensorUpdateSerializer
    pagination_class = None
    # 过滤字段
    filter_fields = {
        "point": ["exact"],
        "state": ["exact"],
        "sensortype": ["exact"],
        "time": ["range"]
    }

    # 搜索字段
    search_fields = ["unit", "sensortype__name"]

    # 导出配置
    export_field_label = {
        "point": "监测点",
        "unit": "单位",
        "time": "安装时间",
        "state": "设备状态",
        "sensortype_name": "传感器类型"
    }
    export_serializer_class = ExportSensorSerializer

    @action(methods=["PUT"], detail=True, permission_classes=[IsAuthenticated])
    def change_state(self, request, pk):
        """修改设备状态"""
        instance = self.get_object()
        new_state = request.data.get("state")

        if new_state not in [0, 1]:
            return ErrorResponse(msg="无效的状态值")

        instance.state = new_state
        instance.save()
        return SuccessResponse(data={
            "id": instance.id,
            "new_state": instance.get_state_display()
        }, msg="状态更新成功")

    def list(self, request, *args, **kwargs):
        # 自定义过滤逻辑示例
        point = request.query_params.get('point')
        if point:
            self.queryset = self.queryset.filter(point=point)
        return super().list(request, *args, **kwargs)