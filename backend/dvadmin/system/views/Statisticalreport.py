from django.db.models import Q
from rest_framework import serializers
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from dvadmin.utils.json_response import ErrorResponse, DetailResponse, SuccessResponse
from dvadmin.utils.serializers import CustomModelSerializer
from dvadmin.utils.validator import CustomUniqueValidator
from dvadmin.utils.viewset import CustomModelViewSet
from dvadmin.system.models import Statisticalreport, sensor, SensorType
from django_restql.fields import DynamicSerializerMethodField
import re
from datetime import datetime


class SensorTypeSerializer(CustomModelSerializer):
    class Meta:
        model = SensorType
        fields = "__all__"


class SensorSerializer(CustomModelSerializer):
    class Meta:
        model = sensor
        fields = "__all__"


class StatisticalreportSerializer(CustomModelSerializer):
    device_type_info = DynamicSerializerMethodField()
    monitoring_point_info = DynamicSerializerMethodField()
    statistical_time = serializers.DateField(format="%Y-%m-%d")

    class Meta:
        model = Statisticalreport
        read_only_fields = ["id"]
        fields = "__all__"
        extra_kwargs = {
            "device_type": {"required": False},
            "monitoring_point": {"required": False},
        }

    def get_device_type_info(self, instance, parsed_query):
        if instance.device_type:
            return SensorTypeSerializer(instance.device_type, parsed_query=parsed_query).data
        return None

    def get_monitoring_point_info(self, instance, parsed_query):
        if instance.monitoring_point:
            return SensorSerializer(instance.monitoring_point, parsed_query=parsed_query).data
        return None


class StatisticalreportCreateUpdateSerializer(CustomModelSerializer):
    device_type = serializers.PrimaryKeyRelatedField(queryset=SensorType.objects.all(), allow_null=True, required=False)
    monitoring_point = serializers.PrimaryKeyRelatedField(queryset=sensor.objects.all(), allow_null=True, required=False)

    class Meta:
        model = Statisticalreport
        fields = "__all__"


class ExportStatisticalreportSerializer(CustomModelSerializer):
    device_type = serializers.CharField(source="device_type.name", default="")
    monitoring_point = serializers.CharField(source="monitoring_point.point", default="")
    statistical_time = serializers.DateField(format="%Y-%m-%d")

    class Meta:
        model = Statisticalreport
        fields = (
            "device_type",
            "monitoring_point",
            "mean_value",
            "variance",
            "statistical_time",
            "remark",
        )


class StatisticalreportImportSerializer(CustomModelSerializer):
    device_type = serializers.SlugRelatedField(
        slug_field="name", queryset=SensorType.objects.all(), allow_null=True, required=False
    )
    monitoring_point = serializers.SlugRelatedField(
        slug_field="point", queryset=sensor.objects.all(), allow_null=True, required=False
    )

    def to_internal_value(self, data):
        """
        处理导入数据
        """
        print(f"导入数据处理开始: {data}")
        
        # 处理设备类型字段 - 优先尝试通过ID查找
        if 'device_type' in data:
            try:
                device_type_value = data['device_type']
                print(f"处理设备类型字段，原始值: {device_type_value}, 类型: {type(device_type_value).__name__}")
                
                # 处理None或空值
                if device_type_value is None or (isinstance(device_type_value, str) and not device_type_value.strip()):
                    print("设备类型为空，设置为None")
                    data['device_type'] = None
                # 如果是数字或数字字符串，直接作为ID查找
                elif str(device_type_value).isdigit():
                    try:
                        sensor_type = SensorType.objects.filter(id=int(device_type_value)).first()
                        if sensor_type:
                            data['device_type'] = sensor_type.name
                            print(f"通过ID找到设备类型: {sensor_type.name}")
                        else:
                            print(f"警告: 未找到ID为 {device_type_value} 的设备类型，尝试作为名称处理")
                            # 尝试查找同名的传感器类型
                            sensor_type = SensorType.objects.filter(name=str(device_type_value)).first()
                            if sensor_type:
                                data['device_type'] = sensor_type.name
                                print(f"找到与ID同名的设备类型: {sensor_type.name}")
                            else:
                                # 如果找不到，尝试创建
                                try:
                                    print(f"尝试创建新的设备类型: {device_type_value}")
                                    # 这里仅保留字符串值，让后续序列化处理
                                    data['device_type'] = str(device_type_value)
                                except Exception as e:
                                    print(f"创建设备类型失败: {str(e)}")
                    except Exception as e:
                        print(f"解析设备类型ID时出错: {str(e)}")
                # 如果是字符串，直接使用
                elif isinstance(device_type_value, str):
                    data['device_type'] = device_type_value
                    print(f"设备类型是字符串，保持原值: {device_type_value}")
            except Exception as e:
                print(f"处理设备类型时出错: {str(e)}")
        
        # 处理监测点字段 - 优先尝试通过ID查找
        if 'monitoring_point' in data:
            try:
                monitoring_point_value = data['monitoring_point']
                print(f"处理监测点字段，原始值: {monitoring_point_value}, 类型: {type(monitoring_point_value).__name__}")
                
                # 处理None或空值
                if monitoring_point_value is None or (isinstance(monitoring_point_value, str) and not monitoring_point_value.strip()):
                    print("监测点为空，设置为None")
                    data['monitoring_point'] = None
                # 如果是数字或数字字符串，直接作为ID查找
                elif str(monitoring_point_value).isdigit():
                    try:
                        sensor_obj = sensor.objects.filter(id=int(monitoring_point_value)).first()
                        if sensor_obj:
                            data['monitoring_point'] = sensor_obj.point
                            print(f"通过ID找到监测点: {sensor_obj.point}")
                        else:
                            print(f"警告: 未找到ID为 {monitoring_point_value} 的监测点，尝试作为名称处理")
                            # 尝试查找同名的监测点
                            sensor_obj = sensor.objects.filter(point=str(monitoring_point_value)).first()
                            if sensor_obj:
                                data['monitoring_point'] = sensor_obj.point
                                print(f"找到与ID同名的监测点: {sensor_obj.point}")
                            else:
                                # 如果找不到，尝试创建
                                try:
                                    print(f"尝试将 {monitoring_point_value} 作为监测点名称使用")
                                    # 这里仅保留字符串值，让后续序列化处理
                                    data['monitoring_point'] = str(monitoring_point_value)
                                except Exception as e:
                                    print(f"设置监测点名称失败: {str(e)}")
                    except Exception as e:
                        print(f"解析监测点ID时出错: {str(e)}")
                # 如果是字符串，直接使用
                elif isinstance(monitoring_point_value, str):
                    data['monitoring_point'] = monitoring_point_value
                    print(f"监测点是字符串，保持原值: {monitoring_point_value}")
            except Exception as e:
                print(f"处理监测点时出错: {str(e)}")
        
        # 预处理数字字段
        for field in ['mean_value', 'variance']:
            if field in data:
                try:
                    original_value = data[field]
                    print(f"处理数字字段 {field}，原始值: {original_value}, 类型: {type(original_value).__name__}")
                    
                    # 处理None或空值
                    if original_value is None or (isinstance(original_value, str) and not original_value.strip()):
                        print(f"字段 {field} 为空，设置为None")
                        data[field] = None
                    # 如果是字符串，尝试清理它
                    elif isinstance(original_value, str):
                        value = original_value.strip()
                        # 尝试处理欧洲格式（逗号作为小数点）
                        value = value.replace(',', '.')
                        try:
                            converted_value = float(value)
                            print(f"字段 {field} 预处理成功: '{original_value}' -> {converted_value}")
                            data[field] = converted_value
                        except (ValueError, TypeError) as e:
                            print(f"字段 {field} 预处理失败: '{original_value}', 错误: {str(e)}")
                            data[field] = None
                    elif isinstance(original_value, (int, float)):
                        # 已经是数值类型
                        data[field] = float(original_value)
                        print(f"字段 {field} 是数值类型，保持不变: {data[field]}")
                except (ValueError, TypeError) as e:
                    print(f"字段 {field} 处理异常: {str(e)}")
                    data[field] = None
        
        # 处理日期字段 - 增强对日期时间格式的支持
        if 'statistical_time' in data:
            try:
                date_value = data['statistical_time']
                print(f"处理日期字段，原始值: {date_value}, 类型: {type(date_value).__name__}")
                
                # 处理None或空值
                if date_value is None or (isinstance(date_value, str) and not date_value.strip()):
                    print("日期字段为空，设置为None")
                    data['statistical_time'] = None
                # 如果是字符串，尝试解析
                elif isinstance(date_value, str):
                    # 尝试处理不同格式的日期字符串
                    try:
                        # 处理 "YYYY-MM-DD HH:MM:SS" 格式
                        if ' ' in date_value:
                            date_part = date_value.split(' ')[0]
                            print(f"从日期时间中提取日期部分: {date_part}")
                            data['statistical_time'] = date_part
                        # 检查标准日期格式 YYYY-MM-DD
                        elif re.match(r'\d{4}-\d{2}-\d{2}', date_value):
                            print(f"日期格式正确: {date_value}")
                            data['statistical_time'] = date_value
                        # 处理各种日期格式
                        elif re.match(r'\d{2}/\d{2}/\d{4}', date_value):
                            # 美式日期格式 MM/DD/YYYY
                            m, d, y = date_value.split('/')
                            iso_date = f"{y}-{m.zfill(2)}-{d.zfill(2)}"
                            print(f"转换美式日期格式: {date_value} -> {iso_date}")
                            data['statistical_time'] = iso_date
                        elif re.match(r'\d{2}\.\d{2}\.\d{4}', date_value):
                            # 欧式日期格式 DD.MM.YYYY
                            d, m, y = date_value.split('.')
                            iso_date = f"{y}-{m.zfill(2)}-{d.zfill(2)}"
                            print(f"转换欧式日期格式: {date_value} -> {iso_date}")
                            data['statistical_time'] = iso_date
                        else:
                            # 尝试更多格式
                            try:
                                # 尝试默认格式
                                dt = datetime.strptime(date_value, "%Y-%m-%d")
                                data['statistical_time'] = dt.date().isoformat()
                            except ValueError:
                                # 尝试更多格式
                                for format_str in ["%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d", "%d-%m-%Y", "%m-%d-%Y", 
                                                  "%Y.%m.%d", "%d.%m.%Y", "%m.%d.%Y", 
                                                  "%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M:%S", 
                                                  "%d.%m.%Y %H:%M:%S", "%m.%d.%Y %H:%M:%S"]:
                                    try:
                                        dt = datetime.strptime(date_value, format_str)
                                        formatted_date = dt.date().isoformat()
                                        print(f"成功解析日期: {date_value} -> {formatted_date} (使用格式: {format_str})")
                                        data['statistical_time'] = formatted_date
                                        break
                                    except ValueError:
                                        continue
                                else:
                                    print(f"无法解析日期格式: {date_value}")
                                    # 如果找不到合适的格式，尝试使用当前日期
                                    import datetime as dt
                                    today = dt.date.today().isoformat()
                                    print(f"使用当前日期作为备选: {today}")
                                    data['statistical_time'] = today
                    except Exception as e:
                        print(f"日期解析异常: {str(e)}")
                        # 出现异常时使用当前日期
                        import datetime as dt
                        today = dt.date.today().isoformat()
                        print(f"日期解析失败，使用当前日期: {today}")
                        data['statistical_time'] = today
                # 如果是datetime对象，转换为日期字符串
                elif hasattr(date_value, 'date'):
                    date_str = date_value.date().isoformat()
                    print(f"将datetime转换为日期字符串: {date_str}")
                    data['statistical_time'] = date_str
            except Exception as e:
                print(f"处理日期字段异常: {str(e)}")
                # 出现异常时使用当前日期
                import datetime as dt
                today = dt.date.today().isoformat()
                print(f"日期处理异常，使用当前日期: {today}")
                data['statistical_time'] = today
        
        # 打印预处理后的数据
        print(f"预处理后的数据: {data}")      
        try:
            result = super().to_internal_value(data)
            print(f"to_internal_value 结果: {result}")
            return result
        except Exception as e:
            print(f"to_internal_value 异常: {str(e)}")
            import traceback
            traceback.print_exc()
            
            # 尝试清理数据中不应该出现在fields中的字段
            for field_name in list(data.keys()):
                if field_name not in self.Meta.fields:
                    print(f"移除不在字段列表中的字段: {field_name}")
                    data.pop(field_name, None)
            
            # 尝试使用简单版本的序列化
            clean_data = {}
            for field_name in self.Meta.fields:
                if field_name in data:
                    clean_data[field_name] = data[field_name]
            
            print(f"清理后的数据: {clean_data}")
            return clean_data
    
    class Meta:
        model = Statisticalreport
        fields = ('id', 'device_type', 'monitoring_point', 'mean_value', 
                 'variance', 'statistical_time', 'remark')
        # 禁用父类继承的字段
        update_datetime = None
        create_datetime = None
        creator = None
        modifier = None
        dept_belong_id = None


class StatisticalreportViewSet(CustomModelViewSet):
    queryset = Statisticalreport.objects.all()
    serializer_class = StatisticalreportSerializer
    create_serializer_class = StatisticalreportCreateUpdateSerializer
    update_serializer_class = StatisticalreportCreateUpdateSerializer
    filter_fields = {
        "device_type": ["exact"],
        "monitoring_point": ["exact"],
        "statistical_time": ["range", "exact"],
    }
    search_fields = [
        "device_type__name",
        "monitoring_point__point",
        "remark"
    ]

    # 导出配置
    export_field_label = {
        "device_type": "设备类型",
        "monitoring_point": "监测点",
        "mean_value": "均值",
        "variance": "方差",
        "statistical_time": "统计时间",
        "remark": "备注",
    }
    export_serializer_class = ExportStatisticalreportSerializer

    # 导入配置
    import_serializer_class = StatisticalreportImportSerializer
    import_field_dict = {
        "monitoring_point": {
            "title": "监测点 (必填)",
            "choices": {"queryset": sensor.objects.all(), "values_name": "point"}
        },
        "statistical_time": {
            "title": "统计时间 (必填)",
            "type": "date"
        },
        "device_type": {
            "title": "传感器类型 (选填，默认使用第一个可用的设备类型)",
            "choices": {"queryset": SensorType.objects.all(), "values_name": "name"}
        },
        "mean_value": {
            "title": "均值 (选填，默认为0)",
            "type": "number"
        },
        "variance": {
            "title": "方差 (选填，默认为0)",
            "type": "number"
        },
        "remark": {
            "title": "备注 (选填)"
        }
    }

    @action(methods=["GET"], detail=False, permission_classes=[IsAuthenticated])
    def filter_options(self, request):
        """获取过滤选项"""
        sensor_types = SensorType.objects.values("id", "name")
        monitoring_points = sensor.objects.values("id", "point")
        return SuccessResponse(data={
            "device_type": sensor_types,
            "monitoring_point": monitoring_points
        })

    def list(self, request, *args, **kwargs):
        # 自定义过滤条件
        queryset = self.filter_queryset(self.get_queryset())

        # 时间范围过滤
        time_range = request.query_params.get('statistical_time__range')
        if time_range:
            start, end = time_range.split(',')
            queryset = queryset.filter(statistical_time__range=(start, end))

        # 关键词搜索
        search = request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(device_type__name__icontains=search) |
                Q(monitoring_point__point__icontains=search) |
                Q(remark__icontains=search)
            )

        # 分页处理
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return SuccessResponse(data=serializer.data)

    @action(methods=["GET"], detail=False)
    def get_monitoring_points_by_sensortype(self, request):
        """根据传感器类型获取监测点"""
        sensortype_id = request.query_params.get('sensortype_id')
        if sensortype_id:
            monitoring_points = sensor.objects.filter(sensortype_id=sensortype_id).values("id", "point")
            return SuccessResponse(data=monitoring_points)
        else:
            return ErrorResponse(message="传感器类型ID不能为空")

    @action(methods=["POST"], detail=False, permission_classes=[IsAuthenticated])
    def import_data(self, request):
        """导入数据"""
        print("\n\n=== 开始导入统计报表数据 ===")
        print(f"请求数据: {request.data}")
        
        # 初始化文件变量
        file = None
        
        # 方法1: 从request.FILES获取文件对象
        if 'url' in request.FILES:
            file = request.FILES.get('url')
            print(f"从request.FILES获取文件: {file}")
        
        # 方法2: 从request.data获取文件路径
        elif 'url' in request.data and isinstance(request.data.get('url'), str):
            file_path = request.data.get('url')
            print(f"从request.data获取文件路径: {file_path}")
            
            try:
                from django.core.files import File
                import os
                
                # 处理相对路径或绝对路径
                if file_path.startswith('media/'):
                    # 获取项目根目录
                    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
                    full_path = os.path.join(base_dir, file_path)
                else:
                    full_path = file_path
                
                # 检查文件是否存在
                print(f"检查文件路径: {full_path}")
                if not os.path.exists(full_path):
                    print(f"错误: 文件不存在: {full_path}")
                    return ErrorResponse(msg=f"文件不存在: {full_path}")
                
                # 创建文件对象
                print(f"打开文件: {full_path}")
                file = File(open(full_path, 'rb'))
                print(f"成功创建文件对象: {file}")
            except Exception as e:
                print(f"处理文件路径时出错: {str(e)}")
                import traceback
                traceback.print_exc()
                return ErrorResponse(msg=f"无法打开文件: {str(e)}")
        
        # 确认是否获取到文件
        if not file:
            print("错误: 未找到上传文件")
            return ErrorResponse(msg="请选择上传文件")
        
        # 验证文件对象
        if not hasattr(file, 'read') or not callable(file.read):
            print(f"错误: 文件对象不可读")
            return ErrorResponse(msg="文件对象无效，请重新上传")
        
        if not hasattr(file, 'size') or file.size <= 0:
            print(f"错误: 文件大小为0或无效")
            return ErrorResponse(msg="文件大小为0或无效，请重新上传")
        
        try:
            # 获取导入字段字典
            print(f"导入字段配置: {self.import_field_dict}")
            
            # 获取模型多对多字段
            queryset = self.filter_queryset(self.get_queryset())
            m2m_fields = [
                ele.name
                for ele in queryset.model._meta.get_fields()
                if hasattr(ele, "many_to_many") and ele.many_to_many == True
            ]
            print(f"多对多字段: {m2m_fields}")
            
            # 添加id字段
            import_field_dict = {'id': '更新主键(勿改)', **self.import_field_dict}
            
            # 解析Excel数据
            print("开始解析Excel文件...")
            from dvadmin.utils.import_export import import_to_data
            try:
                data = import_to_data(file, import_field_dict, m2m_fields)
                print(f"解析Excel结果，共{len(data)}条记录")
            except Exception as e:
                print(f"Excel解析失败: {str(e)}")
                import traceback
                traceback.print_exc()
                return ErrorResponse(msg=f"Excel解析失败: {str(e)}")
            
            # 如果没有数据，直接返回错误
            if not data:
                return ErrorResponse(msg="Excel文件中没有有效数据，请检查文件内容或格式是否正确")
            
            # 逐行处理数据
            success_count = 0
            error_records = []
            skipped_records = []
            warning_records = []  # 添加警告记录，用于记录那些处理中有问题但仍能继续的记录
            
            print("\n=== 开始处理每条记录 ===")
            for index, row_data in enumerate(data):
                print(f"\n处理第{index+1}条记录: {row_data}")
                row_warnings = []  # 记录当前行的警告信息
                
                # 预处理设备类型ID
                if 'device_type' in row_data and row_data['device_type'] is not None:
                    device_type_value = row_data['device_type']
                    if str(device_type_value).isdigit():
                        try:
                            device_type_id = int(device_type_value)
                            device_type_obj = SensorType.objects.filter(id=device_type_id).first()
                            if device_type_obj:
                                print(f"设备类型ID {device_type_id} 有效，对应名称: {device_type_obj.name}")
                            else:
                                warning_msg = f"设备类型ID {device_type_id} 不存在，将尝试使用名称处理"
                                print(warning_msg)
                                row_warnings.append(warning_msg)
                        except Exception as e:
                            warning_msg = f"处理设备类型ID时出错: {str(e)}"
                            print(warning_msg)
                            row_warnings.append(warning_msg)
                
                # 预处理监测点ID
                if 'monitoring_point' in row_data and row_data['monitoring_point'] is not None:
                    monitoring_point_value = row_data['monitoring_point']
                    if str(monitoring_point_value).isdigit():
                        try:
                            monitoring_point_id = int(monitoring_point_value)
                            sensor_obj = sensor.objects.filter(id=monitoring_point_id).first()
                            if sensor_obj:
                                print(f"监测点ID {monitoring_point_id} 有效，对应名称: {sensor_obj.point}")
                            else:
                                warning_msg = f"监测点ID {monitoring_point_id} 不存在，将尝试使用名称处理"
                                print(warning_msg)
                                row_warnings.append(warning_msg)
                        except Exception as e:
                            warning_msg = f"处理监测点ID时出错: {str(e)}"
                            print(warning_msg)
                            row_warnings.append(warning_msg)
                
                # 检查关键字段是否存在，以确定是否跳过该记录
                row_valid = True
                missing_required_fields = []
                missing_optional_fields = []
                
                # 检查是否有必填字段为空 - 只将监测点和时间作为必填
                for field_name in ['monitoring_point', 'statistical_time']:
                    if field_name not in row_data or row_data[field_name] is None or (isinstance(row_data[field_name], str) and not row_data[field_name].strip()):
                        row_valid = False
                        missing_required_fields.append(field_name)
                
                # 检查可选字段
                for field_name in ['device_type', 'mean_value', 'variance']:
                    if field_name not in row_data or row_data[field_name] is None or (isinstance(row_data[field_name], str) and not row_data[field_name].strip()):
                        missing_optional_fields.append(field_name)
                        # 设置默认值
                        if field_name == 'device_type':
                            # 尝试使用第一个可用的设备类型
                            try:
                                default_device = SensorType.objects.first()
                                if default_device:
                                    row_data['device_type'] = default_device.name
                                    warning_msg = f"缺少设备类型，使用默认设备类型: {default_device.name}"
                                    print(warning_msg)
                                    row_warnings.append(warning_msg)
                                else:
                                    # 如果没有可用的设备类型，跳过此记录
                                    row_valid = False
                                    missing_required_fields.append('device_type')
                            except Exception as e:
                                print(f"获取默认设备类型时出错: {str(e)}")
                                row_valid = False
                                missing_required_fields.append('device_type')
                        elif field_name in ['mean_value', 'variance']:
                            row_data[field_name] = 0.0
                            warning_msg = f"缺少{field_name}，使用默认值0.0"
                            print(warning_msg)
                            row_warnings.append(warning_msg)
                
                if not row_valid and missing_required_fields:
                    skip_msg = f"第{index+1}条记录缺少必要字段: {', '.join(missing_required_fields)}，跳过处理"
                    print(skip_msg)
                    skipped_records.append({
                        "row": index + 1,
                        "data": row_data,
                        "reason": f"缺少必要字段: {', '.join(missing_required_fields)}"
                    })
                    continue
                
                # 确保均值和方差是有效的数字类型
                for field_name in ['mean_value', 'variance']:
                    if field_name in row_data and row_data[field_name] is not None:
                        try:
                            if isinstance(row_data[field_name], str):
                                # 尝试转换字符串为浮点数
                                cleaned_value = row_data[field_name].replace(',', '.').strip()
                                row_data[field_name] = float(cleaned_value)
                            elif not isinstance(row_data[field_name], (int, float)):
                                warning_msg = f"字段 {field_name} 的值 {row_data[field_name]} 不是有效的数字，设置为0"
                                print(warning_msg)
                                row_warnings.append(warning_msg)
                                row_data[field_name] = 0.0
                        except (ValueError, TypeError) as e:
                            warning_msg = f"转换字段 {field_name} 为数字时失败: {str(e)}，设置为0"
                            print(warning_msg)
                            row_warnings.append(warning_msg)
                            row_data[field_name] = 0.0
                
                try:
                    # 查找是否存在实例(用于更新)
                    instance = None
                    if row_data.get('id'):
                        filter_dic = {'id': row_data.get('id')}
                        instance = queryset.filter(**filter_dic).first()
                        if instance:
                            print(f"找到现有记录，ID: {instance.id}，将进行更新")
                    
                    # 使用序列化器验证并保存数据
                    print(f"使用序列化器: {self.import_serializer_class.__name__}")
                    serializer = self.import_serializer_class(instance, data=row_data, request=request)
                    
                    # 验证数据
                    print("验证数据...")
                    try:
                        validation_passed = serializer.is_valid()
                        if not validation_passed:
                            error_details = serializer.errors
                            error_msg = f"数据验证失败: {error_details}"
                            print(f"验证失败: {error_msg}")
                            error_records.append({
                                "row": index + 1,
                                "data": row_data,
                                "error": error_msg
                            })
                            continue
                        print(f"验证通过，有效数据: {serializer.validated_data}")
                    except Exception as e:
                        print(f"验证过程异常: {str(e)}")
                        error_records.append({
                            "row": index + 1,
                            "data": row_data,
                            "error": str(e)
                        })
                        continue
                    
                    # 保存数据
                    print("保存数据...")
                    saved_instance = serializer.save()
                    print(f"数据保存成功，ID: {saved_instance.id}")
                    success_count += 1
                    print(f"第{index+1}条记录处理成功")
                    
                    # 如果有警告信息，记录下来
                    if row_warnings:
                        warning_records.append({
                            "row": index + 1,
                            "data": row_data,
                            "warnings": row_warnings,
                            "success": True,
                            "id": saved_instance.id
                        })
                    
                except Exception as e:
                    error_msg = f"第{index+1}条记录处理失败: {str(e)}"
                    print(error_msg)
                    import traceback
                    traceback.print_exc()
                    error_records.append({
                        "row": index + 1,
                        "data": row_data,
                        "error": str(e)
                    })
            
            print(f"\n=== 导入完成，成功: {success_count}，失败: {len(error_records)}，跳过: {len(skipped_records)}，警告: {len(warning_records)} ===")
            
            # 返回结果
            result_data = {
                "success": success_count,
                "total": len(data),
                "errors": error_records if error_records else [],
                "skipped": skipped_records if skipped_records else [],
                "warnings": warning_records if warning_records else []
            }
            
            if error_records or skipped_records:
                return ErrorResponse(data=result_data,
                                   msg=f"成功导入{success_count}条，失败{len(error_records)}条，跳过{len(skipped_records)}条，有警告{len(warning_records)}条")
            elif warning_records:
                return SuccessResponse(data=result_data, 
                                     msg=f"成功导入{success_count}条，有{len(warning_records)}条数据存在警告")
            return SuccessResponse(data={"success": success_count, "total": len(data)}, 
                                 msg=f"成功导入{success_count}条数据")
            
        except Exception as e:
            print(f"导入过程发生异常: {str(e)}")
            import traceback
            traceback.print_exc()
            return ErrorResponse(msg=f"导入失败: {str(e)}")