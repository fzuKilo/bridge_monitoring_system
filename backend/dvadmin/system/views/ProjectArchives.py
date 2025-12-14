import os
import time
import mimetypes
from django.http import FileResponse
from django.conf import settings as django_settings
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from dvadmin.utils.json_response import DetailResponse, ErrorResponse, SuccessResponse
from dvadmin.utils.viewset import CustomModelViewSet
from dvadmin.system.models import ProjectArchive
from application import dispatch
from dvadmin.utils.serializers import CustomModelSerializer
from rest_framework import serializers, status
from django.db.models import Count

class ProjectArchiveSerializer(CustomModelSerializer):
    """
    项目档案-序列化器
    """
    file_type_display = serializers.CharField(source='get_file_type_display', read_only=True)
    upload_method_display = serializers.CharField(source='get_upload_method_display', read_only=True)

    class Meta:
        model = ProjectArchive
        fields = "__all__"
        read_only_fields = ['md5sum', 'file_size', 'mime_type', 'file_url']


class ProjectArchiveCreateSerializer(CustomModelSerializer):
    """
    项目档案新增-序列化器（处理文件上传）
    """
    original_file = serializers.FileField(required=True, help_text='上传文件')
    
    class Meta:
        model = ProjectArchive
        fields = "__all__"
        extra_kwargs = {
            'original_file': {'required': True},
            'project_code': {'required': True},
        }

    def validate(self, attrs):
        # 打印收到的数据
        print("验证接收到的数据:", attrs)
        
        # 确保文件字段存在
        if 'original_file' not in attrs:
            raise serializers.ValidationError("上传文件不能为空")
            
        # 验证文件大小不超过系统配置
        max_size = dispatch.get_system_config_values("base.upload_file_max_size") or 52428800  # 默认50MB
        if attrs['original_file'].size > int(max_size):
            raise serializers.ValidationError(f"文件大小超过限制（最大{int(max_size) // 1024 // 1024}MB）")
        
        # 验证项目编号不包含特殊字符
        if not attrs.get('project_code'):
            raise serializers.ValidationError("项目编号不能为空")
        
        import re
        if not re.match(r'^[a-zA-Z0-9_\-]+$', attrs['project_code']):
            raise serializers.ValidationError("项目编号只能包含字母、数字、下划线和连字符")
        
        # 如果文档标题为空，使用文件名
        if not attrs.get('document_title') and attrs.get('original_file'):
            filename = os.path.basename(attrs['original_file'].name)
            attrs['document_title'] = os.path.splitext(filename)[0]
            
        # 设置文件大小和类型
        if 'original_file' in attrs:
            attrs['file_size'] = attrs['original_file'].size
            attrs['mime_type'] = attrs['original_file'].content_type or mimetypes.guess_type(attrs['original_file'].name)[0]
            
        return attrs
        
    def create(self, validated_data):
        print("创建实例，验证后的数据:", validated_data)
        instance = super().create(validated_data)
        
        # 打印创建的实例数据
        print("创建的实例:", instance.id, instance.document_title, instance.original_file)
        
        return instance


class ProjectArchiveViewSet(CustomModelViewSet):
    """
    项目档案接口
    list:查询
    create:新增
    update:修改
    retrieve:单例
    destroy:删除
    """
    queryset = ProjectArchive.objects.all()
    serializer_class = ProjectArchiveSerializer
    create_serializer_class = ProjectArchiveCreateSerializer
    update_serializer_class = ProjectArchiveCreateSerializer
    filter_fields = ['project_code', 'file_type', 'is_confidential', 'effective_date']
    search_fields = ['document_title', 'project_code', 'version']
    permission_classes = [IsAuthenticated]

    # 导出配置
    export_field_label = {
        "project_code": "项目编号",
        "document_title": "文档标题",
        "file_type": "文件类型",
        "version": "版本号",
        "effective_date": "生效日期",
        "is_confidential": "是否保密",
        "file_size": "文件大小（字节）",
        "create_datetime": "创建时间",
    }
    
    def perform_create(self, serializer):
        """
        创建时进行额外处理
        """
        # 设置MIME类型
        instance = serializer.save()
        
        # 确保文件URL正确设置
        if instance.original_file and not instance.file_url:
            file_url = instance.original_file.url
            # 添加时间戳防止缓存
            timestamp = int(time.time())
            instance.file_url = f"{file_url}?t={timestamp}"
            instance.save(update_fields=['file_url'])
        
        return instance

    @action(methods=['get'], detail=True)
    def download(self, request, pk=None):
        """
        文件下载
        """
        instance = self.get_object()
        if not instance.original_file:
            return ErrorResponse(msg="文件不存在")

        file_path = os.path.join(django_settings.MEDIA_ROOT, instance.original_file.name)
        if not os.path.exists(file_path):
            return ErrorResponse(msg="文件不存在")

        # 设置正确的Content-Type
        content_type, encoding = mimetypes.guess_type(file_path)
        if not content_type:
            content_type = 'application/octet-stream'  # 默认二进制流

        # 创建响应对象
        response = FileResponse(open(file_path, 'rb'), content_type=content_type)
        
        # 设置文件名，处理中文文件名问题
        filename = instance.document_title
        file_ext = os.path.splitext(file_path)[1]
        
        # 添加扩展名
        if file_ext and not filename.endswith(file_ext):
            filename = f"{filename}{file_ext}"
            
        # 设置Content-Disposition头
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        # 添加缓存控制头
        response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response['Pragma'] = 'no-cache'
        response['Expires'] = '0'
        
        return response

    def perform_destroy(self, instance):
        """
        删除时同时删除物理文件
        """
        if instance.original_file:
            instance.original_file.delete()
        super().perform_destroy(instance)

    @action(methods=['post'], detail=False)
    def upload(self, request):
        """
        文件上传（兼容普通上传和文件选择器上传）
        """
        print("文件上传请求数据:", request.data)
        print("文件上传请求FILES:", request.FILES)
        
        # 检查请求中的文件
        if 'original_file' not in request.FILES and not request.data.get('original_file'):
            print("错误: 未找到上传的文件")
            return ErrorResponse(msg="请选择上传文件")
            
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            instance = self.perform_create(serializer)
            
            # 返回上传成功的响应，包含时间戳防止缓存
            response_data = self.get_serializer(instance).data
            response_data['_timestamp'] = int(time.time())
            
            print("上传成功响应数据:", response_data)
            
            response = DetailResponse(data=response_data, msg="上传成功")
            # 添加缓存控制头
            response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'
            
            return response
        except serializers.ValidationError as e:
            print("验证错误:", e.detail)
            return ErrorResponse(msg=str(e.detail), status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            print("上传异常:", str(e))
            import traceback
            traceback.print_exc()
            return ErrorResponse(msg=f"上传失败: {str(e)}")

    @action(methods=['post'], detail=False)
    def import_data(self, request):
        """
        批量导入（模仿用户管理导入）
        """
        file = request.FILES.get('file')
        if not file:
            return ErrorResponse(msg="请选择上传文件")

        try:
            # 简单处理，这里可以扩展实现excel解析等功能
            return SuccessResponse(msg="导入成功")
        except Exception as e:
            return ErrorResponse(msg=f"导入失败：{str(e)}")

    @action(methods=['get'], detail=False)
    def recent(self, request):
        """
        获取最近更新的文件
        """
        queryset = self.filter_queryset(self.get_queryset().order_by('-update_datetime')[:10])
        serializer = self.get_serializer(queryset, many=True)
        
        # 添加时间戳到每个文件URL
        data = []
        timestamp = int(time.time())
        for item in serializer.data:
            if 'file_url' in item and item['file_url']:
                url = item['file_url']
                if '?' in url:
                    item['file_url'] = f"{url}&t={timestamp}"
                else:
                    item['file_url'] = f"{url}?t={timestamp}"
            data.append(item)
            
        return SuccessResponse(data=data, msg="获取成功")

    @action(methods=['get'], detail=False)
    def stats(self, request):
        """
        获取档案统计数据
        """
        try:
            # 统计每种文件类型的数量
            type_counts = ProjectArchive.objects.values('file_type').annotate(count=Count('id'))
            type_count_dict = {item['file_type']: item['count'] for item in type_counts}
            
            # 统计每个项目中每种文件类型的数量
            project_type_counts = ProjectArchive.objects.values('project_code', 'file_type').annotate(count=Count('id'))
            
            # 转换为嵌套字典格式 { project_code: { file_type: count, ... }, ... }
            project_counts_dict = {}
            for item in project_type_counts:
                project_code = item['project_code']
                file_type = item['file_type']
                count = item['count']
                
                if project_code not in project_counts_dict:
                    project_counts_dict[project_code] = {}
                
                project_counts_dict[project_code][file_type] = count
            
            # 返回统计结果
            return SuccessResponse(data={
                'type_counts': type_count_dict,
                'project_type_counts': project_counts_dict,
                'total_count': ProjectArchive.objects.count()
            })
            
        except Exception as e:
            return ErrorResponse(msg=f"统计数据获取失败: {str(e)}")

