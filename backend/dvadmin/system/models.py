import hashlib
import os
from time import time
from pathlib import PurePosixPath

from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
from django.core.exceptions import ObjectDoesNotExist, ValidationError
from application import dispatch
from dvadmin.utils.models import CoreModel, table_prefix, get_custom_app_models
from django.conf import settings as django_settings

# 角色表（职位）
class Role(CoreModel):
    name = models.CharField(max_length=64, verbose_name="角色名称", help_text="角色名称")
    key = models.CharField(max_length=64, unique=True, verbose_name="权限字符", help_text="权限字符")
    sort = models.IntegerField(default=1, verbose_name="角色顺序", help_text="角色顺序")
    status = models.BooleanField(default=True, verbose_name="角色状态", help_text="角色状态")

    class Meta:
        db_table = table_prefix + "system_role"
        verbose_name = "角色表"
        verbose_name_plural = verbose_name
        ordering = ("sort",)


# 大屏示例数据表
# 示例大屏单个数据
class DashboardBaseData(CoreModel):
    video_strain_gauge_online = models.IntegerField(verbose_name="视频应变计在线数量", help_text="视频应变计在线数量")
    video_strain_gauge_offline = models.IntegerField(verbose_name="视频应变计离线数量", help_text="视频应变计离线数量")
    smart_cable_online = models.IntegerField(verbose_name="智能索在线数量", help_text="智能索在线数量")
    smart_cable_offline = models.IntegerField(verbose_name="智能索离线数量", help_text="智能索离线数量")
    strain_sensor_online = models.IntegerField(verbose_name="应变传感器在线数量", help_text="应变传感器在线数量")
    strain_sensor_offline = models.IntegerField(verbose_name="应变传感器离线数量", help_text="应变传感器离线数量")
    environment_temperature = models.FloatField(verbose_name="环境温度", help_text="环境温度")
    environment_humidity = models.FloatField(verbose_name="环境空气湿度", help_text="环境空气湿度")
    environment_wind_direction = models.CharField(max_length=64, verbose_name="环境风向", help_text="环境风向")
    environment_wind_speed = models.FloatField(verbose_name="环境风速", help_text="环境风速")
    health_score = models.FloatField(verbose_name="健康评分", help_text="健康评分")

    class Meta:
        db_table = table_prefix + "dashboard_basedata"
        verbose_name = "示例大屏单个数据"
        verbose_name_plural = verbose_name
        ordering = ("-create_datetime",)  # 假设 CoreModel 中有 created_at 字段，按创建时间倒序排列

    def __str__(self):
        return f"Dashboard Data ({self.id})"


# 传感器警示区位统计
class SensorAlertLocation(CoreModel):
    side_span_section = models.IntegerField(
        verbose_name="边跨截面",
        help_text="边跨截面示警数量",
        default=0
    )
    mid_span_section = models.IntegerField(
        verbose_name="中跨截面",
        help_text="中跨截面示警数量",
        default=0
    )
    pier = models.IntegerField(
        verbose_name="桥墩",
        help_text="桥墩示警数量",
        default=0
    )
    arch_section = models.IntegerField(
        verbose_name="拱肋截面",
        help_text="拱肋截面示警数量",
        default=0
    )

    class Meta:
        db_table = table_prefix + "sensor_alert_location"
        verbose_name = "传感器示警区位统计"
        verbose_name_plural = verbose_name
        ordering = ("-create_datetime",)  # 假设 CoreModel 中有 created_at 字段

    def __str__(self):
        return f"Sensor Alert Location ({self.id})"


# 传感器三个折线图
# 视频位移计
class VideoDisplacementChart(CoreModel):
    monitoring_point = models.CharField(
        max_length=128,
        verbose_name="监测点",
        help_text="监测点名称"
    )
    timestamp = models.DateTimeField(
        verbose_name="时间",
        help_text="记录时间"
    )
    displacement_change = models.FloatField(
        verbose_name="位移变化",
        help_text="位移变化值"
    )

    class Meta:
        db_table = table_prefix + "video_displacement_chart"
        verbose_name = "视频位移计折线图"
        verbose_name_plural = verbose_name
        ordering = ("timestamp",)  # 按时间升序排列

    def __str__(self):
        return f"Monitoring Point: {self.monitoring_point}, Time: {self.timestamp}, Displacement Change: {self.displacement_change}"


# 应变传感器
class StrainSensorChart(CoreModel):
    monitoring_point = models.CharField(
        max_length=128,
        verbose_name="监测点",
        help_text="监测点名称"
    )
    timestamp = models.DateTimeField(
        verbose_name="时间",
        help_text="记录时间"
    )
    temperature_celsius = models.FloatField(
        verbose_name="摄氏度",
        help_text="温度值（摄氏度）",
        null=True, blank=True
    )
    Stress_changes=models.FloatField(
        verbose_name="应力变化值",
        help_text="应力变化值（Mpa）",
        null=True, blank=True
    )

    class Meta:
        db_table = table_prefix + "strain_sensor_chart"
        verbose_name = "应变传感器折线图"
        verbose_name_plural = verbose_name
        ordering = ("timestamp",)  # 按时间升序排列

    def __str__(self):
        return f"Monitoring Point: {self.monitoring_point}, Time: {self.timestamp}, Temperature: {self.temperature_celsius}°C"


# 智能索
class SmartCableChart(CoreModel):
    monitoring_point = models.CharField(
        max_length=128,
        verbose_name="监测点",
        help_text="监测点名称"
    )
    timestamp = models.DateTimeField(
        verbose_name="时间",
        help_text="记录时间"
    )
    cable_force_kn = models.FloatField(
        verbose_name="索力（kN）",
        help_text="索力值（单位：千牛，kN）",
        null=True, blank=True
    )
    wavelength=models.FloatField(
        verbose_name="波长（kN）",
        help_text="波长值（单位：μm）",
        null=True, blank=True
    )

    class Meta:
        db_table = table_prefix + "smart_cable_chart"
        verbose_name = "智能索折线图"
        verbose_name_plural = verbose_name
        ordering = ("timestamp",)  # 按时间升序排列

    def __str__(self):
        return f"Monitoring Point: {self.monitoring_point}, Time: {self.timestamp}, Cable Force: {self.cable_force_kn} kN"

#统计报表部分#########################################################################################
class Statisticalreport(CoreModel):
    """
    用于存储监测数据的模型
    """
    device_type = models.ForeignKey(
        to="SensorType",
        on_delete=models.PROTECT,
        verbose_name="传感器类型",
        help_text="传感器类型",
        db_constraint=False,
        null=True,
        blank=True,
    )

    monitoring_point = models.ForeignKey(
        to="sensor",
        on_delete=models.PROTECT,
        verbose_name="监测点",
        help_text="监测点",
        db_constraint=False,
        null=True,
        blank=True,
    )

    mean_value = models.FloatField(
        verbose_name="均值",
        help_text="均值",
        null=True,
        blank=True
    )

    variance = models.FloatField(
        verbose_name="方差",
        help_text="方差",
        null=True,
        blank=True
    )

    statistical_time = models.DateField(
        verbose_name="统计时间",
        help_text="统计时间"
    )

    remark = models.TextField(
        verbose_name="备注",
        help_text="备注",
        max_length=200,
        null=True,
        blank=True
    )

    class Meta:
        """
        元数据类，用于定义模型的元信息
        """
        db_table = table_prefix + "Statistical-report"  # 定义数据库表名
        verbose_name = "监测数据"  # 定义模型的可读名称（单数形式）
        verbose_name_plural = verbose_name  # 定义模型的可读名称（复数形式）
        ordering = ("-create_datetime",)  # 按创建时间倒序排列（假设 CoreModel 中有 create_datetime 字段）

    def __str__(self):
        """
        返回模型的字符串表示，用于在 Django 管理后台等地方显示模型的友好名称
        """
        return f"Statistical report ({self.id})"

# 今日预警数值
class TodayAlertStatistics(CoreModel):
    alert_time = models.DateTimeField(
        verbose_name="预警时间",
        help_text="预警发生的时间"
    )
    sensor_type = models.CharField(
        max_length=128,
        verbose_name="传感器类型",
        help_text="传感器类型名称"
    )
    monitoring_point = models.CharField(
        max_length=128,
        verbose_name="测点",
        help_text="测点名称"
    )
    alert_value = models.FloatField(
        verbose_name="预警数值",
        help_text="预警时的数值"
    )

    class Meta:
        db_table = table_prefix + "today_alert_statistics"
        verbose_name = "今日预警情况统计"
        verbose_name_plural = verbose_name
        ordering = ("-alert_time",)  # 按预警时间降序排列

    def __str__(self):
        return f"Alert Time: {self.alert_time}, Sensor Type: {self.sensor_type}, Monitoring Point: {self.monitoring_point}, Alert Value: {self.alert_value}"


# 传感器类型表
class SensorType(CoreModel):
    name = models.CharField(max_length=64, verbose_name="传感器类型", help_text="传感器类型")
    point = models.IntegerField(verbose_name="类型编码", help_text="类型编码", unique=True)  # 添加唯一约束
    up = models.IntegerField(verbose_name="测量阈值上限", help_text="测量阈值上限")
    down = models.IntegerField(verbose_name="测量阈值下限", help_text="测量阈值下限")
    unit = models.CharField(max_length=64, verbose_name="单位", help_text="单位")
    transmission = models.CharField(max_length=64, verbose_name="传输方式", help_text="传输方式")
    maintenance = models.CharField(max_length=64, verbose_name="维护单位", help_text="维护单位")
    # parameter = models.JSONField(
    #     verbose_name="产品参数",
    #     help_text="产品参数",
    #     default=dict,
    #     blank=True,
    #     null=True
    # )
    class Meta:
        db_table = table_prefix + "sensortype"
        verbose_name = "传感器类型表"
        verbose_name_plural = verbose_name
        ordering = ("point",)

# 阈值管理表
class threshold(CoreModel):
    sensortype = models.ForeignKey(
        to="SensorType",
        on_delete=models.PROTECT,
        verbose_name="传感器类型",
        help_text="传感器类型",
        db_constraint=False,
        null=True,
        blank=True,
    )
    point = models.IntegerField(verbose_name="测点编码", help_text="测点编码")
    oneup = models.IntegerField(verbose_name="一级阈值上限", help_text="一级阈值上限")
    onedown = models.IntegerField(verbose_name="一级阈值下限", help_text="一级阈值下限")
    twoup = models.IntegerField(verbose_name="二级阈值上限", help_text="二级阈值上限")
    twodown = models.IntegerField(verbose_name="二级阈值下限", help_text="二级阈值下限")
    threeup = models.IntegerField(verbose_name="三级阈值上限", help_text="三级阈值上限")
    threedown = models.IntegerField(verbose_name="三级阈值下限", help_text="三级阈值下限")
    theory = models.IntegerField(verbose_name="理论值", help_text="理论值")
    experiment = models.IntegerField(verbose_name="实验值", help_text="实验值")

    class Meta:
        db_table = table_prefix + "threshold"
        verbose_name = "阈值管理表"
        verbose_name_plural = verbose_name
        ordering = ("point",)

# 传感器信息表
class sensor(CoreModel):
    # 将 name 字段改为外键，关联到 sensortype 表
    sensortype = models.ForeignKey(
        to="SensorType",
        on_delete=models.PROTECT,
        verbose_name="传感器类型",
        help_text="传感器类型",
        db_constraint=False,
        null=True,
        blank=True,
    )
    point = models.CharField(max_length=255,verbose_name="监测点", help_text="监测点")
    unit = models.CharField(max_length=64, verbose_name="单位", help_text="单位")
    time = models.DateField(verbose_name="安装时间", help_text="安装时间")
    state_CHOICES = (
        (0, "正常"),
        (1, "异常"),
    )
    state = models.IntegerField(
        choices=state_CHOICES, default=0, verbose_name="设备状态", null=True, blank=True, help_text="设备状态"
    )

    class Meta:
        db_table = table_prefix + "sensor"
        verbose_name = "传感器信息表"
        verbose_name_plural = verbose_name
        # 默认排序
        ordering = ("point",)

#项目信息表
class Project(CoreModel):
    PROJECT_STATUS_CHOICES = (
        (0, "筹备中"),
        (1, "进行中"),
        (2, "竣工"),
        (3, "暂停中"),
    )
    LANE_TYPE_CHOICES = (
        (1, "单向双车道"),
        (2, "双向四车道"),
        (3, "双向六车道"),
        (4, "双向八车道"),
    )
    name = models.CharField(max_length=255, verbose_name="项目名称", help_text="项目名称", db_index=True)
    status = models.IntegerField(choices=PROJECT_STATUS_CHOICES, default=0, verbose_name="项目状态", help_text="项目状态")
    longitude = models.DecimalField(max_digits=9, decimal_places=6, verbose_name="经度", help_text="经度")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, verbose_name="纬度", help_text="纬度")
    total_length = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="大桥全长", help_text="单位：米")
    river_length=models.DecimalField(max_digits=10, decimal_places=2, verbose_name="跨越龙江桥体长", help_text="单位：米")
    lane_type = models.IntegerField(choices=LANE_TYPE_CHOICES, verbose_name="车道类型", help_text="车道类型")
    design_speed = models.IntegerField(verbose_name="设计行车速度", help_text="单位：km/h")
    address = models.CharField(max_length=512, verbose_name="项目地址", help_text="项目地址")
    description = models.TextField(verbose_name="项目简介", help_text="项目简介", null=True, blank=True)
    bridge_image = models.CharField(max_length=255, verbose_name="项目图片",
                                    help_text="项目图片路径",
                                    null=True, blank=True)


    class Meta:
        verbose_name = "项目信息表"
        verbose_name_plural = verbose_name
        ordering = ['-create_datetime']

    def __str__(self):
        return self.name

class CustomUserManager(UserManager):

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        user = super(CustomUserManager, self).create_superuser(username, email, password, **extra_fields)
        user.set_password(password)
        try:
            user.role.add(Role.objects.get(name="管理员"))
            user.save(using=self._db)
            return user
        except ObjectDoesNotExist:
            user.delete()
            raise ValidationError("角色`管理员`不存在, 创建失败, 请先执行python manage.py init")

# 用户表（用户账号信息）
class Users(CoreModel, AbstractUser):
    username = models.CharField(max_length=150, unique=True, db_index=True, verbose_name="用户账号",
                                help_text="用户账号")
    email = models.EmailField(max_length=255, verbose_name="邮箱", null=True, blank=True, help_text="邮箱")
    mobile = models.CharField(max_length=255, verbose_name="电话", null=True, blank=True, help_text="电话")
    avatar = models.CharField(max_length=255, verbose_name="头像", null=True, blank=True, help_text="头像")
    name = models.CharField(max_length=40, verbose_name="姓名", help_text="姓名")
    GENDER_CHOICES = (
        (0, "未知"),
        (1, "男"),
        (2, "女"),
    )
    gender = models.IntegerField(
        choices=GENDER_CHOICES, default=0, verbose_name="性别", null=True, blank=True, help_text="性别"
    )
    USER_TYPE = (
        (0, "后台用户"),
        (1, "前台用户"),
    )
    user_type = models.IntegerField(
        choices=USER_TYPE, default=0, verbose_name="用户类型", null=True, blank=True, help_text="用户类型"
    )
    post = models.ManyToManyField(to="Post", blank=True, verbose_name="关联岗位", db_constraint=False,
                                  help_text="关联岗位")
    role = models.ManyToManyField(to="Role", blank=True, verbose_name="关联角色", db_constraint=False,
                                  help_text="关联角色")
    dept = models.ForeignKey(
        to="Dept",
        verbose_name="所属部门",
        on_delete=models.PROTECT,
        db_constraint=False,
        null=True,
        blank=True,
        help_text="关联部门",
    )
    login_error_count = models.IntegerField(default=0, verbose_name="登录错误次数", help_text="登录错误次数")
    pwd_change_count = models.IntegerField(default=0,blank=True, verbose_name="密码修改次数", help_text="密码修改次数")
    objects = CustomUserManager()

    def set_password(self, raw_password):
        super().set_password(hashlib.md5(raw_password.encode(encoding="UTF-8")).hexdigest())

    class Meta:
        db_table = table_prefix + "system_users"
        verbose_name = "用户表"
        verbose_name_plural = verbose_name
        ordering = ("-create_datetime",)


class Post(CoreModel):
    name = models.CharField(null=False, max_length=64, verbose_name="岗位名称", help_text="岗位名称")
    code = models.CharField(max_length=32, verbose_name="岗位编码", help_text="岗位编码")
    sort = models.IntegerField(default=1, verbose_name="岗位顺序", help_text="岗位顺序")
    STATUS_CHOICES = (
        (0, "离职"),
        (1, "在职"),
    )
    status = models.IntegerField(choices=STATUS_CHOICES, default=1, verbose_name="岗位状态", help_text="岗位状态")

    class Meta:
        db_table = table_prefix + "system_post"
        verbose_name = "岗位表"
        verbose_name_plural = verbose_name
        ordering = ("sort",)

# 部门表
class Dept(CoreModel):
    name = models.CharField(max_length=64, verbose_name="部门名称", help_text="部门名称")
    key = models.CharField(max_length=64, unique=True, null=True, blank=True, verbose_name="关联字符", help_text="关联字符")
    sort = models.IntegerField(default=1, verbose_name="显示排序", help_text="显示排序")
    owner = models.CharField(max_length=32, verbose_name="负责人", null=True, blank=True, help_text="负责人")
    phone = models.CharField(max_length=32, verbose_name="联系电话", null=True, blank=True, help_text="联系电话")
    email = models.EmailField(max_length=32, verbose_name="邮箱", null=True, blank=True, help_text="邮箱")
    status = models.BooleanField(default=True, verbose_name="部门状态", null=True, blank=True, help_text="部门状态")
    parent = models.ForeignKey(
        to="Dept",
        on_delete=models.CASCADE,
        default=None,
        verbose_name="上级部门",
        db_constraint=False,
        null=True,
        blank=True,
        help_text="上级部门",
    )

    @classmethod
    def recursion_all_dept(cls, dept_id: int, dept_all_list=None, dept_list=None):
        """
        递归获取部门的所有下级部门
        :param dept_id: 需要获取的id
        :param dept_all_list: 所有列表
        :param dept_list: 递归list
        :return:
        """
        if not dept_all_list:
            dept_all_list = Dept.objects.values("id", "parent")
        if dept_list is None:
            dept_list = [dept_id]
        for ele in dept_all_list:
            if ele.get("parent") == dept_id:
                dept_list.append(ele.get("id"))
                cls.recursion_all_dept(ele.get("id"), dept_all_list, dept_list)
        return list(set(dept_list))

    class Meta:
        db_table = table_prefix + "system_dept"
        verbose_name = "部门表"
        verbose_name_plural = verbose_name
        ordering = ("sort",)

# 菜单表（功能按键）
class Menu(CoreModel):
    parent = models.ForeignKey(
        to="Menu",
        on_delete=models.CASCADE,
        verbose_name="上级菜单",
        null=True,
        blank=True,
        db_constraint=False,
        help_text="上级菜单",
    )
    icon = models.CharField(max_length=64, verbose_name="菜单图标", null=True, blank=True, help_text="菜单图标")
    name = models.CharField(max_length=64, verbose_name="菜单名称", help_text="菜单名称")
    sort = models.IntegerField(default=1, verbose_name="显示排序", null=True, blank=True, help_text="显示排序")
    ISLINK_CHOICES = (
        (0, "否"),
        (1, "是"),
    )
    is_link = models.BooleanField(default=False, verbose_name="是否外链", help_text="是否外链")
    link_url = models.CharField(max_length=255, verbose_name="链接地址", null=True, blank=True, help_text="链接地址")
    is_catalog = models.BooleanField(default=False, verbose_name="是否目录", help_text="是否目录")
    web_path = models.CharField(max_length=128, verbose_name="路由地址", null=True, blank=True, help_text="路由地址")
    component = models.CharField(max_length=128, verbose_name="组件地址", null=True, blank=True, help_text="组件地址")
    component_name = models.CharField(max_length=50, verbose_name="组件名称", null=True, blank=True,
                                      help_text="组件名称")
    status = models.BooleanField(default=True, blank=True, verbose_name="菜单状态", help_text="菜单状态")
    cache = models.BooleanField(default=False, blank=True, verbose_name="是否页面缓存", help_text="是否页面缓存")
    visible = models.BooleanField(default=True, blank=True, verbose_name="侧边栏中是否显示",
                                  help_text="侧边栏中是否显示")
    is_iframe = models.BooleanField(default=False, blank=True, verbose_name="框架外显示", help_text="框架外显示")
    is_affix = models.BooleanField(default=False, blank=True, verbose_name="是否固定", help_text="是否固定")

    @classmethod
    def get_all_parent(cls, id: int, all_list=None, nodes=None):
        """
        递归获取给定ID的所有层级
        :param id: 参数ID
        :param all_list: 所有列表
        :param nodes: 递归列表
        :return: nodes
        """
        if not all_list:
            all_list = Menu.objects.values("id", "name", "parent")
        if nodes is None:
            nodes = []
        for ele in all_list:
            if ele.get("id") == id:
                parent_id = ele.get("parent")
                if parent_id is not None:
                    cls.get_all_parent(parent_id, all_list, nodes)
                nodes.append(ele)
        return nodes
    class Meta:
        db_table = table_prefix + "system_menu"
        verbose_name = "菜单表"
        verbose_name_plural = verbose_name
        ordering = ("sort",)

class MenuField(CoreModel):
    model = models.CharField(max_length=64, verbose_name='表名')
    menu = models.ForeignKey(to='Menu', on_delete=models.CASCADE, verbose_name='菜单', db_constraint=False)
    field_name = models.CharField(max_length=64, verbose_name='模型表字段名')
    title = models.CharField(max_length=64, verbose_name='字段显示名')
    class Meta:
        db_table = table_prefix + "system_menu_field"
        verbose_name = "菜单字段表"
        verbose_name_plural = verbose_name
        ordering = ("id",)
# 权限表
class FieldPermission(CoreModel):
    role = models.ForeignKey(to='Role', on_delete=models.CASCADE, verbose_name='角色', db_constraint=False)
    field = models.ForeignKey(to='MenuField', on_delete=models.CASCADE,related_name='menu_field', verbose_name='字段', db_constraint=False)
    is_query = models.BooleanField(default=1, verbose_name='是否可查询')
    is_create = models.BooleanField(default=1, verbose_name='是否可创建')
    is_update = models.BooleanField(default=1, verbose_name='是否可更新')

    class Meta:
        db_table = table_prefix + "system_field_permission"
        verbose_name = "字段权限表"
        verbose_name_plural = verbose_name
        ordering = ("id",)


class MenuButton(CoreModel):
    menu = models.ForeignKey(
        to="Menu",
        db_constraint=False,
        related_name="menuPermission",
        on_delete=models.CASCADE,
        verbose_name="关联菜单",
        help_text="关联菜单",
    )
    name = models.CharField(max_length=64, verbose_name="名称", help_text="名称")
    value = models.CharField(unique=True, max_length=64, verbose_name="权限值", help_text="权限值")
    api = models.CharField(max_length=200, verbose_name="接口地址", help_text="接口地址")
    METHOD_CHOICES = (
        (0, "GET"),
        (1, "POST"),
        (2, "PUT"),
        (3, "DELETE"),
    )
    method = models.IntegerField(default=0, verbose_name="接口请求方法", null=True, blank=True,
                                 help_text="接口请求方法")

    class Meta:
        db_table = table_prefix + "system_menu_button"
        verbose_name = "菜单权限表"
        verbose_name_plural = verbose_name
        ordering = ("-name",)


class RoleMenuPermission(CoreModel):
    role = models.ForeignKey(
        to="Role",
        db_constraint=False,
        related_name="role_menu",
        on_delete=models.CASCADE,
        verbose_name="关联角色",
        help_text="关联角色",
    )
    menu = models.ForeignKey(
        to="Menu",
        db_constraint=False,
        related_name="role_menu",
        on_delete=models.CASCADE,
        verbose_name="关联菜单",
        help_text="关联菜单",
    )

    class Meta:
        db_table = table_prefix + "role_menu_permission"
        verbose_name = "角色菜单权限表"
        verbose_name_plural = verbose_name
        # ordering = ("-create_datetime",)


class RoleMenuButtonPermission(CoreModel):
    role = models.ForeignKey(
        to="Role",
        db_constraint=False,
        related_name="role_menu_button",
        on_delete=models.CASCADE,
        verbose_name="关联角色",
        help_text="关联角色",
    )
    menu_button = models.ForeignKey(
        to="MenuButton",
        db_constraint=False,
        related_name="menu_button_permission",
        on_delete=models.CASCADE,
        verbose_name="关联菜单按钮",
        help_text="关联菜单按钮",
        null=True,
        blank=True
    )
    DATASCOPE_CHOICES = (
        (0, "仅本人数据权限"),
        (1, "本部门及以下数据权限"),
        (2, "本部门数据权限"),
        (3, "全部数据权限"),
        (4, "自定数据权限"),
    )
    data_range = models.IntegerField(default=0, choices=DATASCOPE_CHOICES, verbose_name="数据权限范围",
                                     help_text="数据权限范围")
    dept = models.ManyToManyField(to="Dept", blank=True, verbose_name="数据权限-关联部门", db_constraint=False,
                                  help_text="数据权限-关联部门")

    class Meta:
        db_table = table_prefix + "role_menu_button_permission"
        verbose_name = "角色按钮权限表"
        verbose_name_plural = verbose_name
        ordering = ("-create_datetime",)


class Dictionary(CoreModel):
    TYPE_LIST = (
        (0, "text"),
        (1, "number"),
        (2, "date"),
        (3, "datetime"),
        (4, "time"),
        (5, "files"),
        (6, "boolean"),
        (7, "images"),
    )
    label = models.CharField(max_length=100, blank=True, null=True, verbose_name="字典名称", help_text="字典名称")
    value = models.CharField(max_length=200, blank=True, null=True, verbose_name="字典编号", help_text="字典编号/实际值")
    parent = models.ForeignKey(
        to="self",
        related_name="sublist",
        db_constraint=False,
        on_delete=models.PROTECT,
        blank=True,
        null=True,
        verbose_name="父级",
        help_text="父级",
    )
    type = models.IntegerField(choices=TYPE_LIST, default=0, verbose_name="数据值类型", help_text="数据值类型")
    color = models.CharField(max_length=20, blank=True, null=True, verbose_name="颜色", help_text="颜色")
    is_value = models.BooleanField(default=False, verbose_name="是否为value值",
                                   help_text="是否为value值,用来做具体值存放")
    status = models.BooleanField(default=True, verbose_name="状态", help_text="状态")
    sort = models.IntegerField(default=1, verbose_name="显示排序", null=True, blank=True, help_text="显示排序")
    remark = models.CharField(max_length=2000, blank=True, null=True, verbose_name="备注", help_text="备注")

    class Meta:
        db_table = table_prefix + "system_dictionary"
        verbose_name = "字典表"
        verbose_name_plural = verbose_name
        ordering = ("sort",)

    def save(self, force_insert=False, force_update=False, using=None, update_fields=None):
        super().save(force_insert, force_update, using, update_fields)
        dispatch.refresh_dictionary()  # 有更新则刷新字典配置

    def delete(self, using=None, keep_parents=False):
        res = super().delete(using, keep_parents)
        dispatch.refresh_dictionary()
        return res


class OperationLog(CoreModel):
    request_modular = models.CharField(max_length=64, verbose_name="请求模块", null=True, blank=True,
                                       help_text="请求模块")
    request_path = models.CharField(max_length=400, verbose_name="请求地址", null=True, blank=True,
                                    help_text="请求地址")
    request_body = models.TextField(verbose_name="请求参数", null=True, blank=True, help_text="请求参数")
    request_method = models.CharField(max_length=8, verbose_name="请求方式", null=True, blank=True,
                                      help_text="请求方式")
    request_msg = models.TextField(verbose_name="操作说明", null=True, blank=True, help_text="操作说明")
    request_ip = models.CharField(max_length=32, verbose_name="请求ip地址", null=True, blank=True,
                                  help_text="请求ip地址")
    request_browser = models.CharField(max_length=64, verbose_name="请求浏览器", null=True, blank=True,
                                       help_text="请求浏览器")
    response_code = models.CharField(max_length=32, verbose_name="响应状态码", null=True, blank=True,
                                     help_text="响应状态码")
    request_os = models.CharField(max_length=64, verbose_name="操作系统", null=True, blank=True, help_text="操作系统")
    json_result = models.TextField(verbose_name="返回信息", null=True, blank=True, help_text="返回信息")
    status = models.BooleanField(default=False, verbose_name="响应状态", help_text="响应状态")

    class Meta:
        db_table = table_prefix + "system_operation_log"
        verbose_name = "操作日志"
        verbose_name_plural = verbose_name
        ordering = ("-create_datetime",)




def media_file_name(instance, filename):
    h = instance.md5sum
    basename, ext = os.path.splitext(filename)
    return os.path.join("files", h[:1], h[1:2], h + ext.lower())


class FileList(CoreModel):
    name = models.CharField(max_length=200, null=True, blank=True, verbose_name="名称", help_text="名称")
    url = models.FileField(upload_to=media_file_name, null=True, blank=True,)
    file_url = models.CharField(max_length=255, blank=True, verbose_name="文件地址", help_text="文件地址")
    engine = models.CharField(max_length=100, default='local', blank=True, verbose_name="引擎", help_text="引擎")
    mime_type = models.CharField(max_length=100, blank=True, verbose_name="Mime类型", help_text="Mime类型")
    size = models.CharField(max_length=36, blank=True, verbose_name="文件大小", help_text="文件大小")
    md5sum = models.CharField(max_length=36, blank=True, verbose_name="文件md5", help_text="文件md5")
    UPLOAD_METHOD_CHOIDES = (
        (0, '默认上传'),
        (1, '文件选择器上传'),
    )
    upload_method = models.SmallIntegerField(default=0, blank=True, null=True, choices=UPLOAD_METHOD_CHOIDES, verbose_name='上传方式', help_text='上传方式')
    FILE_TYPE_CHOIDES = (
        (0, '图片'),
        (1, '视频'),
        (2, '音频'),
        (3, '其他'),
    )
    file_type = models.SmallIntegerField(default=3, choices=FILE_TYPE_CHOIDES, blank=True, null=True, verbose_name='文件类型', help_text='文件类型')

    def save(self, *args, **kwargs):
        if not self.md5sum:  # file is new
            md5 = hashlib.md5()
            for chunk in self.url.chunks():
                md5.update(chunk)
            self.md5sum = md5.hexdigest()
        if not self.size:
            self.size = self.url.size
        if not self.file_url:
            url = media_file_name(self, self.name)
            self.file_url = f'media/{url}'
        super(FileList, self).save(*args, **kwargs)

    class Meta:
        db_table = table_prefix + "system_file_list"
        verbose_name = "文件管理"
        verbose_name_plural = verbose_name
        ordering = ("-create_datetime",)


def project_media_path(instance, filename):
    """
    生成项目档案文件的保存路径（确保每个项目的文件都保存在单独的目录中）
    """
    import time
    from pathlib import Path
    
    # 确保有项目编号
    project_code = getattr(instance, 'project_code', 'default')
    
    # 创建以项目编号为名的子目录
    subdir = f"projectarchives/{project_code}"
    
    # 添加时间戳前缀，避免文件名冲突
    timestamp = int(time.time())
    
    # 保留原始文件扩展名
    ext = Path(filename).suffix
    
    # 如果文件名已经包含扩展名，则只使用文件名的基本部分
    base_name = Path(filename).stem
    
    # 最终的文件名格式：{时间戳}_{原始文件名}{扩展名}
    return f"{subdir}/{timestamp}_{base_name}{ext}"

class ProjectArchive(CoreModel):
    FILE_TYPE_CHOICES = (
        (0, '设计图纸'),
        (1, '定期巡检报告'),
        (2, '监测方案'),
        (3, '规范标准'),
    )
    UPLOAD_METHOD_CHOICES = (
        (0, '默认上传'),
        (1, '文件选择器上传'),
    )

    # 基础信息
    project_code = models.CharField(max_length=50, verbose_name="项目编号", help_text="项目唯一标识码")
    document_title = models.CharField(max_length=200, verbose_name="文档标题", help_text="文件显示名称")

    # 文件核心字段
    original_file = models.FileField(
        upload_to=project_media_path,
        verbose_name="原始文件",
        help_text="上传的原始文件"
    )
    file_url = models.CharField(max_length=255, blank=True, verbose_name="访问地址", help_text="文件访问URL")

    # 文件特征信息
    md5sum = models.CharField(max_length=36, blank=True, verbose_name="文件指纹", help_text="MD5校验和")
    file_size = models.PositiveIntegerField(default=0, verbose_name="文件大小", help_text="字节数")
    mime_type = models.CharField(max_length=100, blank=True, verbose_name="媒体类型", help_text="MIME类型")

    # 业务属性
    file_type = models.SmallIntegerField(
        choices=FILE_TYPE_CHOICES,
        verbose_name="文件类型",
        help_text="选择文件所属业务分类"
    )
    version = models.CharField(max_length=20, default="1.0", verbose_name="文档版本", help_text="版本号格式：x.y.z")
    effective_date = models.DateField(verbose_name="生效日期", help_text="文件正式生效日期")
    is_confidential = models.BooleanField(default=False, verbose_name="是否保密", help_text="机密文件标记")

    # 系统信息
    upload_method = models.SmallIntegerField(
        choices=UPLOAD_METHOD_CHOICES,
        default=0,
        verbose_name="上传方式"
    )
    storage_engine = models.CharField(
        max_length=50,
        default='local',
        verbose_name="存储引擎",
        help_text="文件存储位置/方式"
    )

    def save(self, *args, **kwargs):
        """自动计算文件属性"""
        if not self.md5sum or not self.file_size:
            self.original_file.seek(0)
            content = self.original_file.read()

            # 计算MD5
            if not self.md5sum:
                self.md5sum = hashlib.md5(content).hexdigest()

            # 获取文件大小
            if not self.file_size:
                self.file_size = len(content)

            # 自动生成访问地址
            self.file_url = os.path.join(
                django_settings.MEDIA_URL,  # 自动使用项目配置的MEDIA_URL
                project_media_path(self, self.original_file.name)
            )

            # 识别MIME类型
            if not self.mime_type:
                self.mime_type = magic.from_buffer(content, mime=True)

        super().save(*args, **kwargs)

    class Meta:
        db_table = "projectarchive"  # 实际表名按需添加前缀
        verbose_name = "项目档案"
        verbose_name_plural = "项目档案库"
        ordering = ("-effective_date", "-create_datetime")
        indexes = [
            models.Index(fields=['project_code', 'file_type']),
            models.Index(fields=['md5sum']),
        ]

    def __str__(self):
        return f"{self.get_file_type_display()} - {self.document_title}（v{self.version}）"

class Area(CoreModel):
    name = models.CharField(max_length=100, verbose_name="名称", help_text="名称")
    code = models.CharField(max_length=20, verbose_name="地区编码", help_text="地区编码", unique=True, db_index=True)
    level = models.BigIntegerField(verbose_name="地区层级(1省份 2城市 3区县 4乡级)",
                                   help_text="地区层级(1省份 2城市 3区县 4乡级)")
    pinyin = models.CharField(max_length=255, verbose_name="拼音", help_text="拼音")
    initials = models.CharField(max_length=20, verbose_name="首字母", help_text="首字母")
    enable = models.BooleanField(default=True, verbose_name="是否启用", help_text="是否启用")
    pcode = models.ForeignKey(
        to="self",
        verbose_name="父地区编码",
        to_field="code",
        on_delete=models.CASCADE,
        db_constraint=False,
        null=True,
        blank=True,
        help_text="父地区编码",
    )

    class Meta:
        db_table = table_prefix + "system_area"
        verbose_name = "地区表"
        verbose_name_plural = verbose_name
        ordering = ("code",)

    def __str__(self):
        return f"{self.name}"


class ApiWhiteList(CoreModel):
    url = models.CharField(max_length=200, help_text="url地址", verbose_name="url")
    METHOD_CHOICES = (
        (0, "GET"),
        (1, "POST"),
        (2, "PUT"),
        (3, "DELETE"),
    )
    method = models.IntegerField(default=0, verbose_name="接口请求方法", null=True, blank=True,
                                 help_text="接口请求方法")
    enable_datasource = models.BooleanField(default=True, verbose_name="激活数据权限", help_text="激活数据权限",
                                            blank=True)

    class Meta:
        db_table = table_prefix + "api_white_list"
        verbose_name = "接口白名单"
        verbose_name_plural = verbose_name
        ordering = ("-create_datetime",)


class SystemConfig(CoreModel):
    parent = models.ForeignKey(
        to="self",
        verbose_name="父级",
        on_delete=models.CASCADE,
        db_constraint=False,
        null=True,
        blank=True,
        help_text="父级",
    )
    title = models.CharField(max_length=50, verbose_name="标题", help_text="标题")
    key = models.CharField(max_length=100, verbose_name="键", help_text="键", db_index=True)
    value = models.JSONField(max_length=100, verbose_name="值", help_text="值", null=True, blank=True)
    sort = models.IntegerField(default=0, verbose_name="排序", help_text="排序", blank=True)
    status = models.BooleanField(default=True, verbose_name="启用状态", help_text="启用状态")
    data_options = models.JSONField(verbose_name="数据options", help_text="数据options", null=True, blank=True)
    FORM_ITEM_TYPE_LIST = (
        (0, "text"),
        (1, "datetime"),
        (2, "date"),
        (3, "textarea"),
        (4, "select"),
        (5, "checkbox"),
        (6, "radio"),
        (7, "img"),
        (8, "file"),
        (9, "switch"),
        (10, "number"),
        (11, "array"),
        (12, "imgs"),
        (13, "foreignkey"),
        (14, "manytomany"),
        (15, "time"),
    )
    form_item_type = models.IntegerField(
        choices=FORM_ITEM_TYPE_LIST, verbose_name="表单类型", help_text="表单类型", default=0, blank=True
    )
    rule = models.JSONField(null=True, blank=True, verbose_name="校验规则", help_text="校验规则")
    placeholder = models.CharField(max_length=50, null=True, blank=True, verbose_name="提示信息", help_text="提示信息")
    setting = models.JSONField(null=True, blank=True, verbose_name="配置", help_text="配置")

    class Meta:
        db_table = table_prefix + "system_config"
        verbose_name = "系统配置表"
        verbose_name_plural = verbose_name
        ordering = ("sort",)
        unique_together = (("key", "parent_id"),)

    def __str__(self):
        return f"{self.title}"

    def save(self, force_insert=False, force_update=False, using=None, update_fields=None):
        super().save(force_insert, force_update, using, update_fields)
        dispatch.refresh_system_config()  # 有更新则刷新系统配置

    def delete(self, using=None, keep_parents=False):
        res = super().delete(using, keep_parents)
        dispatch.refresh_system_config()
        return res


class LoginLog(CoreModel):
    LOGIN_TYPE_CHOICES = ((1, "普通登录"), (2, "微信扫码登录"),)
    username = models.CharField(max_length=32, verbose_name="登录用户名", null=True, blank=True, help_text="登录用户名")
    ip = models.CharField(max_length=32, verbose_name="登录ip", null=True, blank=True, help_text="登录ip")
    agent = models.TextField(verbose_name="agent信息", null=True, blank=True, help_text="agent信息")
    browser = models.CharField(max_length=200, verbose_name="浏览器名", null=True, blank=True, help_text="浏览器名")
    os = models.CharField(max_length=200, verbose_name="操作系统", null=True, blank=True, help_text="操作系统")
    continent = models.CharField(max_length=50, verbose_name="州", null=True, blank=True, help_text="州")
    country = models.CharField(max_length=50, verbose_name="国家", null=True, blank=True, help_text="国家")
    province = models.CharField(max_length=50, verbose_name="省份", null=True, blank=True, help_text="省份")
    city = models.CharField(max_length=50, verbose_name="城市", null=True, blank=True, help_text="城市")
    district = models.CharField(max_length=50, verbose_name="县区", null=True, blank=True, help_text="县区")
    isp = models.CharField(max_length=50, verbose_name="运营商", null=True, blank=True, help_text="运营商")
    area_code = models.CharField(max_length=50, verbose_name="区域代码", null=True, blank=True, help_text="区域代码")
    country_english = models.CharField(max_length=50, verbose_name="英文全称", null=True, blank=True,
                                       help_text="英文全称")
    country_code = models.CharField(max_length=50, verbose_name="简称", null=True, blank=True, help_text="简称")
    longitude = models.CharField(max_length=50, verbose_name="经度", null=True, blank=True, help_text="经度")
    latitude = models.CharField(max_length=50, verbose_name="纬度", null=True, blank=True, help_text="纬度")
    login_type = models.IntegerField(default=1, choices=LOGIN_TYPE_CHOICES, verbose_name="登录类型",
                                     help_text="登录类型")

    class Meta:
        db_table = table_prefix + "system_login_log"
        verbose_name = "登录日志"
        verbose_name_plural = verbose_name
        ordering = ("-create_datetime",)


class MessageCenter(CoreModel):
    title = models.CharField(max_length=100, verbose_name="标题", help_text="标题")
    content = models.TextField(verbose_name="内容", help_text="内容")
    target_type = models.IntegerField(default=0, verbose_name="目标类型", help_text="目标类型")
    target_user = models.ManyToManyField(to=Users, related_name='user', through='MessageCenterTargetUser',
                                         through_fields=('messagecenter', 'users'), blank=True, verbose_name="目标用户",
                                         help_text="目标用户")
    target_dept = models.ManyToManyField(to=Dept, blank=True, db_constraint=False,
                                         verbose_name="目标部门", help_text="目标部门")
    target_role = models.ManyToManyField(to=Role, blank=True, db_constraint=False,
                                         verbose_name="目标角色", help_text="目标角色")

    class Meta:
        db_table = table_prefix + "message_center"
        verbose_name = "消息中心"
        verbose_name_plural = verbose_name
        ordering = ("-create_datetime",)


class MessageCenterTargetUser(CoreModel):
    users = models.ForeignKey(Users, related_name="target_user", on_delete=models.CASCADE, db_constraint=False,
                              verbose_name="关联用户表", help_text="关联用户表")
    messagecenter = models.ForeignKey(MessageCenter, on_delete=models.CASCADE, db_constraint=False,
                                      verbose_name="关联消息中心表", help_text="关联消息中心表")
    is_read = models.BooleanField(default=False, blank=True, null=True, verbose_name="是否已读", help_text="是否已读")

    class Meta:
        db_table = table_prefix + "message_center_target_user"
        verbose_name = "消息中心目标用户表"
        verbose_name_plural = verbose_name


def media_file_name_downloadcenter(instance:'DownloadCenter', filename):
    h = instance.md5sum
    basename, ext = os.path.splitext(filename)
    return PurePosixPath("files", "dlct", h[:1], h[1:2], basename + '-' + str(time()).replace('.', '') + ext.lower())


class DownloadCenter(CoreModel):
    TASK_STATUS_CHOICES = [
        (0, '任务已创建'),
        (1, '任务进行中'),
        (2, '任务完成'),
        (3, '任务失败'),
    ]
    task_name = models.CharField(max_length=255, verbose_name="任务名称", help_text="任务名称")
    task_status = models.SmallIntegerField(default=0, choices=TASK_STATUS_CHOICES, verbose_name='是否可下载', help_text='是否可下载')
    file_name = models.CharField(max_length=255, null=True, blank=True, verbose_name="文件名", help_text="文件名")
    url = models.FileField(upload_to=media_file_name_downloadcenter, null=True, blank=True)
    size = models.BigIntegerField(default=0, verbose_name="文件大小", help_text="文件大小")
    md5sum = models.CharField(max_length=36, null=True, blank=True, verbose_name="文件md5", help_text="文件md5")

    def save(self, *args, **kwargs):
        if self.url:
            if not self.md5sum:  # file is new
                md5 = hashlib.md5()
                for chunk in self.url.chunks():
                    md5.update(chunk)
                self.md5sum = md5.hexdigest()
            if not self.size:
                self.size = self.url.size
        super(DownloadCenter, self).save(*args, **kwargs)

    class Meta:
        db_table = table_prefix + "download_center"
        verbose_name = "下载中心"
        verbose_name_plural = verbose_name
        ordering = ("-create_datetime",)


