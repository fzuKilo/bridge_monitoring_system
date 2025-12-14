from rest_framework import serializers, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from dvadmin.utils.json_response import DetailResponse, ErrorResponse
from dvadmin.utils.viewset import CustomModelViewSet
from dvadmin.system.models import Project
from django.db import connection
from datetime import datetime

class ProjectDetailSerializer(serializers.ModelSerializer):
    longitude = serializers.FloatField()  # 转换为浮点
    latitude = serializers.FloatField()
    total_length = serializers.FloatField()
    bridge_image = serializers.CharField(read_only=True)

    class Meta:
        model = Project
        exclude = ['create_datetime', 'update_datetime']


class ProjectUpdateSerializer(ProjectDetailSerializer):
    bridge_image = serializers.CharField(required=False, allow_blank=True)

    class Meta(ProjectDetailSerializer.Meta):
        fields = '__all__'
        extra_kwargs = {
            'bridge_image': {'required': False}
        }

class ProjectViewSet(CustomModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectDetailSerializer
    update_serializer_class = ProjectUpdateSerializer

    @action(methods=["GET"], detail=True, permission_classes=[IsAuthenticated])
    def project_info(self, request, pk=None):
        project = self.get_object()
        result = {
            "id": project.id,
            "name": project.name,
            "status": project.status,
            "longitude": float(project.longitude),
            "latitude": float(project.latitude),
            "total_length": float(project.total_length),
            "lane_type": project.lane_type,
            "design_speed": project.design_speed,
            "address": project.address,
            "description": project.description,
            "bridge_image": project.bridge_image,
            "river_length":project.river_length
        }
        if hasattr(connection, 'tenant'):
            result['tenant_id'] = getattr(connection.tenant, 'id', None)
            result['tenant_name'] = getattr(connection.tenant, 'name', None)
        return DetailResponse(data=result, msg="获取成功")

    @action(methods=["PUT"], detail=True, permission_classes=[IsAuthenticated])
    def update_project_info(self, request, pk=None):
        project = self.get_object()
        
        # 打印请求数据，方便调试
        print("更新项目信息请求数据:", request.data)
        
        serializer = self.get_serializer(instance=project, data=request.data, partial=True)
        try:
            serializer.is_valid(raise_exception=True)
        except serializers.ValidationError as e:
            print("验证错误:", e.detail)
            return ErrorResponse(data=e.detail, status=status.HTTP_400_BAD_REQUEST)
        
        # 特别处理bridge_image字段
        bridge_image = request.data.get('bridge_image')
        
        # 如果提交了新的图片地址
        if bridge_image and bridge_image != project.bridge_image:
            print(f"更新项目图片: 旧图片 {project.bridge_image} -> 新图片 {bridge_image}")
            # 这里确保新图片地址被正确保存
            project.bridge_image = bridge_image
            project.save(update_fields=['bridge_image'])
        
        serializer.save()
        print("项目信息更新成功:", serializer.data)
        
        # 从数据库重新获取最新数据
        project.refresh_from_db()
        
        # 构建带有时间戳的响应数据
        result = serializer.data
        result['_timestamp'] = datetime.now().timestamp()
        # 如果有图片，加上时间戳
        if project.bridge_image:
            result['bridge_image'] = project.bridge_image + f"?t={int(result['_timestamp'])}"
        
        # 创建响应并设置缓存控制头
        response = DetailResponse(data=result, msg="修改成功")
        # 添加缓存控制头
        response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response['Pragma'] = 'no-cache'
        response['Expires'] = '0'
        
        return response