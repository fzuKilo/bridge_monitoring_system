from rest_framework import serializers
from dvadmin.system.models import VideoDisplacementChart, StrainSensorChart, SmartCableChart
from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend


class VideoDisplacementSerializer(serializers.ModelSerializer):
    data_value = serializers.FloatField(source='displacement_change', read_only=True)
    
    class Meta:
        model = VideoDisplacementChart
        fields = '__all__'

class StrainSensorSerializer(serializers.ModelSerializer):
    data_value = serializers.FloatField(source='Stress_changes', read_only=True)
    
    class Meta:
        model = StrainSensorChart
        fields = '__all__'

class SmartCableSerializer(serializers.ModelSerializer):
    data_value = serializers.FloatField(source='cable_force_kn', read_only=True)
    
    class Meta:
        model = SmartCableChart
        fields = '__all__'

class VideoDisplacementViewSet(viewsets.ModelViewSet):
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['monitoring_point', 'timestamp']
    queryset = VideoDisplacementChart.objects.all().order_by('-timestamp')
    serializer_class = VideoDisplacementSerializer

class StrainSensorViewSet(viewsets.ModelViewSet):
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['monitoring_point', 'timestamp']
    queryset = StrainSensorChart.objects.all().order_by('-timestamp')
    serializer_class = StrainSensorSerializer

class SmartCableViewSet(viewsets.ModelViewSet):
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['monitoring_point', 'timestamp']
    queryset = SmartCableChart.objects.all().order_by('-timestamp')
    serializer_class = SmartCableSerializer