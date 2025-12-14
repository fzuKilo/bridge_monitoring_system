# # threshold.py
# from django_restql.fields import DynamicSerializerMethodField
# from rest_framework import serializers
# from rest_framework.decorators import action
# from rest_framework.permissions import IsAuthenticated
#
# from dvadmin.system.models import threshold, SensorType
# from dvadmin.utils.json_response import DetailResponse, SuccessResponse, ErrorResponse
# from dvadmin.utils.serializers import CustomModelSerializer
# from dvadmin.utils.viewset import CustomModelViewSet
# from django.http import HttpResponse
# import csv
# from rest_framework.parsers import MultiPartParser
# from rest_framework.response import Response
# import pandas as pd
# from io import BytesIO
#
# class ThresholdSerializer(CustomModelSerializer):
#     """
#     阈值管理-序列化器
#     """
#     sensortype_name = serializers.CharField(source='sensortype.name', read_only=True)
#     sensortype_point = serializers.IntegerField(source='sensortype.point', read_only=True)
#
#     class Meta:
#         model = threshold
#         fields = '__all__'
#         read_only_fields = ["id"]
#
#
# class ThresholdCreateUpdateSerializer(CustomModelSerializer):
#     """
#     阈值管理 创建/更新序列化器
#     """
#
#     class Meta:
#         model = threshold
#         fields = '__all__'
#
#     def validate(self, attrs):
#         # 验证各级阈值关系
#         if attrs.get('oneup') <= attrs.get('onedown'):
#             raise serializers.ValidationError("一级阈值上限必须大于下限")
#
#         if attrs.get('twoup') <= attrs.get('twodown'):
#             raise serializers.ValidationError("二级阈值上限必须大于下限")
#
#         if attrs.get('threeup') <= attrs.get('threedown'):
#             raise serializers.ValidationError("三级阈值上限必须大于下限")
#
#         return super().validate(attrs)
#
#
# class ExportThresholdSerializer(CustomModelSerializer):
#     """
#     导出序列化器
#     """
#     sensortype = serializers.CharField(source='sensortype.name', default="")
#     point = serializers.IntegerField(source='sensortype.point', default="")
#
#     class Meta:
#         model = threshold
#         fields = (
#             'sensortype', 'point', 'oneup', 'onedown',
#             'twoup', 'twodown', 'threeup', 'threedown',
#             'theory', 'experiment'
#         )
#
#
# class ThresholdViewSet(CustomModelViewSet):
#     """
#     阈值管理接口
#     list:查询
#     create:新增
#     update:修改
#     retrieve:单例
#     destroy:删除
#     """
#     queryset = threshold.objects.all()
#     serializer_class = ThresholdSerializer
#     create_serializer_class = ThresholdCreateUpdateSerializer
#     update_serializer_class = ThresholdCreateUpdateSerializer
#     filter_fields = ['sensortype__name', 'point', 'sensortype__point']
#     search_fields = ['point', 'sensortype__name']
#
#     # 导出配置
#     export_serializer_class = ExportThresholdSerializer
#     export_field_label = {
#         "sensortype": "传感器类型",
#         "point": "测点编码",
#         "oneup": "一级上限",
#         "onedown": "一级下限",
#         "twoup": "二级上限",
#         "twodown": "二级下限",
#         "threeup": "三级上限",
#         "threedown": "三级下限",
#         "theory": "理论值",
#         "experiment": "实验值"
#     }
#
#     # 导入配置
#     import_serializer_class = ThresholdCreateUpdateSerializer
#     import_field_dict = {
#         "sensortype": {
#             "title": "传感器类型",
#             "choices": {
#                 "queryset": SensorType.objects.all(),
#                 "values_name": "point"  # 根据测点编码匹配
#             }
#         },
#         "point": "测点编码",
#         "oneup": "一级阈值上限",
#         "onedown": "一级阈值下限",
#         "twoup": "二级阈值上限",
#         "twodown": "二级阈值下限",
#         "threeup": "三级阈值上限",
#         "threedown": "三级阈值下限",
#         "theory": "理论值",
#         "experiment": "实验值"
#     }
#
#     @action(methods=["GET"], detail=False)
#     def sensor_options(self, request):
#         """获取传感器类型选项"""
#         sensors = SensorType.objects.all().values('id', 'name', 'point')
#         return SuccessResponse(data=list(sensors))
#
#     @action(methods=['POST'], detail=False, permission_classes=[IsAuthenticated])
#     def export_template(self, request):
#         """导出模板"""
#         template_fields = self.import_field_dict
#         return SuccessResponse(template_fields)
# threshold.py
from django_restql.fields import DynamicSerializerMethodField
from rest_framework import serializers
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from dvadmin.system.models import threshold, SensorType
from dvadmin.utils.json_response import DetailResponse, SuccessResponse, ErrorResponse
from dvadmin.utils.serializers import CustomModelSerializer
from dvadmin.utils.viewset import CustomModelViewSet
from django.http import HttpResponse
import csv
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
import pandas as pd
from io import BytesIO
from drf_yasg.utils import swagger_auto_schema

class ThresholdSerializer(CustomModelSerializer):
    """
    阈值管理-序列化器
    """
    sensortype_name = serializers.CharField(source='sensortype.name', read_only=True)
    sensortype_point = serializers.IntegerField(source='sensortype.point', read_only=True)

    class Meta:
        model = threshold
        fields = '__all__'
        read_only_fields = ["id"]


class ThresholdCreateUpdateSerializer(CustomModelSerializer):
    """
    阈值管理 创建/更新序列化器
    """

    class Meta:
        model = threshold
        fields = '__all__'

    def validate(self, attrs):
        # 验证各级阈值关系
        if attrs.get('oneup') <= attrs.get('onedown'):
            raise serializers.ValidationError("一级阈值上限必须大于下限")

        if attrs.get('twoup') <= attrs.get('twodown'):
            raise serializers.ValidationError("二级阈值上限必须大于下限")

        if attrs.get('threeup') <= attrs.get('threedown'):
            raise serializers.ValidationError("三级阈值上限必须大于下限")

        return super().validate(attrs)


class ExportThresholdSerializer(CustomModelSerializer):
    """
    导出序列化器
    """
    sensortype = serializers.CharField(source='sensortype.name', default="")
    point = serializers.IntegerField(source='sensortype.point', default="")

    class Meta:
        model = threshold
        fields = (
            'sensortype', 'point', 'oneup', 'onedown',
            'twoup', 'twodown', 'threeup', 'threedown',
            'theory', 'experiment'
        )


class ThresholdViewSet(CustomModelViewSet):
    """
    阈值管理接口
    list:查询
    create:新增
    update:修改
    retrieve:单例
    destroy:删除
    """
    queryset = threshold.objects.all()
    serializer_class = ThresholdSerializer
    create_serializer_class = ThresholdCreateUpdateSerializer
    update_serializer_class = ThresholdCreateUpdateSerializer
    filter_fields = ['sensortype__name', 'point', 'sensortype__point']
    search_fields = ['point', 'sensortype__name']
    # 添加文件解析器
    parser_classes = [MultiPartParser]

    # 导出配置
    export_serializer_class = ExportThresholdSerializer
    export_field_label = {
        "sensortype": "传感器类型",
        "point": "测点编码",
        "oneup": "一级上限",
        "onedown": "一级下限",
        "twoup": "二级上限",
        "twodown": "二级下限",
        "threeup": "三级上限",
        "threedown": "三级下限",
        "theory": "理论值",
        "experiment": "实验值"
    }

    # 导入配置
    import_serializer_class = ThresholdCreateUpdateSerializer
    import_field_dict = {
        "sensortype": {
            "title": "传感器类型",
            "choices": {
                "queryset": SensorType.objects.all(),
                "values_name": "point"  # 根据测点编码匹配
            }
        },
        "point": "测点编码",
        "oneup": "一级阈值上限",
        "onedown": "一级阈值下限",
        "twoup": "二级阈值上限",
        "twodown": "二级阈值下限",
        "threeup": "三级阈值上限",
        "threedown": "三级阈值下限",
        "theory": "理论值",
        "experiment": "实验值"
    }

    @action(methods=["GET"], detail=False)
    def sensor_options(self, request):
        """获取传感器类型选项"""
        sensors = SensorType.objects.all().values('id', 'name', 'point')
        return SuccessResponse(data=list(sensors))

    @action(methods=['POST'], detail=False, permission_classes=[IsAuthenticated])
    def export_template(self, request):
        """导出模板"""
        # 创建空DataFrame
        df = pd.DataFrame(columns=list(self.import_field_dict.keys()))

        # 添加示例数据
        example_data = {
            "sensortype": "TS-001",
            "point": 1,
            "oneup": 100,
            "onedown": 0,
            "twoup": 80,
            "twodown": 20,
            "threeup": 60,
            "threedown": 40,
            "theory": 50,
            "experiment": 52
        }
        df = df.append(example_data, ignore_index=True)

        # 生成CSV文件
        buffer = BytesIO()
        df.to_csv(buffer, index=False, encoding='utf-8-sig')
        buffer.seek(0)

        response = HttpResponse(buffer.getvalue(), content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="threshold_template.csv"'
        return response

    @action(methods=["POST"], detail=False, permission_classes=[IsAuthenticated])
    def import_data(self, request):
        """导入数据"""
        file = request.FILES.get('file')
        if not file:
            return ErrorResponse(msg="请上传文件")

        try:
            df = pd.read_csv(file)
        except Exception as e:
            return ErrorResponse(msg=f"文件解析失败: {str(e)}")

        success = 0
        errors = []
        for index, row in df.iterrows():
            serializer = self.get_serializer(data=row.to_dict())
            try:
                serializer.is_valid(raise_exception=True)
                serializer.save()
                success += 1
            except Exception as e:
                errors.append(f"第{index + 2}行错误: {str(e)}")

        if errors:
            return ErrorResponse(data={"success": success, "errors": errors},
                                 msg=f"成功导入{success}条，失败{len(errors)}条")
        return SuccessResponse(msg=f"成功导入{success}条数据")

    @action(methods=["GET"], detail=False)
    def export_data(self, request):
        """导出数据"""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.export_serializer_class(queryset, many=True)

        # 创建DataFrame
        df = pd.DataFrame(serializer.data)

        # 中文列头
        df.columns = [self.export_field_label.get(col, col) for col in df.columns]

        # 生成CSV文件
        buffer = BytesIO()
        df.to_csv(buffer, index=False, encoding='utf-8-sig')
        buffer.seek(0)

        response = HttpResponse(buffer.getvalue(), content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="threshold_export.csv"'
        return response
