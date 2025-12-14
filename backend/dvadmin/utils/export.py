import csv
from io import StringIO
from django.http import HttpResponse

def export_model_as_csv(queryset, filename):
    # 创建一个 StringIO 对象
    output = StringIO()
    writer = csv.writer(output)

    # 获取模型字段
    model = queryset.model
    fields = [field.name for field in model._meta.fields]

    # 写入表头
    writer.writerow(fields)

    # 写入数据
    for obj in queryset:
        writer.writerow([getattr(obj, field) for field in fields])

    # 设置 HTTP 响应
    response = HttpResponse(output.getvalue(), content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response