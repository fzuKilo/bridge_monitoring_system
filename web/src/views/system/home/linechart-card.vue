<template>
  <div class="sensor-dashboard">
    <!-- 控制面板卡片 -->
    <div class="control-panel">
      <div class="filter-controls">
        <el-select 
          v-model="selectedSensorType" 
          placeholder="全部传感器类型"
          class="filter-select"
          clearable
        >
          <el-option 
            v-for="type in deviceTypes" 
            :key="type.id" 
            :label="type.name" 
            :value="type.id"
          />
        </el-select>

        <el-select 
          v-model="selectedMonitoringPoint" 
          placeholder="全部监测点"
          class="filter-select"
          clearable
        >
          <el-option 
            v-for="point in monitoringPoints" 
            :key="point.id" 
            :label="point.point" 
            :value="point.id"
          />
        </el-select>

        <el-button 
          @click="toggleMetric" 
          type="primary" 
          plain
          class="metric-toggle"
        >
          <i class="el-icon-data-line"></i>
          {{ currentMetric === 'mean_value' ? '显示方差' : '显示均值' }}
        </el-button>

        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          format="YYYY-MM-DD"
          value-format="YYYY-MM-DD"
          class="date-range-picker"
        />
      </div>
    </div>

    <!-- 图表卡片 -->
    <div class="chart-container">
      <div 
        ref="sensorLineChartRef" 
        class="sensor-chart"
      ></div>
    </div>
  </div>
</template>

<script lang="ts">
import { defineComponent, ref, onMounted, watch } from 'vue';
import * as echarts from 'echarts';
import {
  getDeviceTypes,
  getMonitoringPoints,
  getMonitoringPointsBySensorType,
  getStatisticalReportData
} from './api';
import { ElDatePicker, ElMessage } from 'element-plus';

interface DeviceType {
  id: number;
  name: string;
  [key: string]: any;
}

interface MonitoringPoint {
  id: number;
  point: string;
  [key: string]: any;
}

interface StatisticalData {
  id: number;
  device_type: number;
  monitoring_point: number;
  statistical_time: string;
  mean_value: number;
  variance: number;
  [key: string]: any;
}

export default defineComponent({
  name: 'SensorLineChart',
  components: {
    ElDatePicker
  },
  setup() {
    const sensorLineChartRef = ref<HTMLElement | null>(null);
    const chartInstance = ref<echarts.ECharts | null>(null);

    // 设备类型和监测点数据
    const deviceTypes = ref<DeviceType[]>([]);
    const monitoringPoints = ref<MonitoringPoint[]>([]);

    // 当前选择的传感器类型和监测点
    const selectedSensorType = ref<string | number>('');
    const selectedMonitoringPoint = ref<string | number>('');

    // 当前显示的指标（均值或方差）
    const currentMetric = ref<'mean_value' | 'variance'>('mean_value');

    // 设置默认日期范围为2025年5月2日至2025年5月7日
    const getDefaultDateRange = () => {
      const start = new Date(2025, 4, 3); // 月份从0开始，4表示5月
      const end = new Date(2025, 4, 8);
      return [
        start.toISOString().slice(0, 10), // 格式化为YYYY-MM-DD
        end.toISOString().slice(0, 10)
      ];
    };

    // 日期范围，默认为过去7天到今天
    const dateRange = ref<string[]>(getDefaultDateRange());

    // 获取设备类型选项
    const fetchDeviceTypes = async () => {
      try {
        const response = await getDeviceTypes();
        deviceTypes.value = response.data;
      } catch (error) {
        console.error('获取设备类型失败:', error);
        ElMessage.error('获取传感器类型失败');
      }
    };

    // 获取所有监测点选项
    const fetchAllMonitoringPoints = async () => {
      try {
        const response = await getMonitoringPoints();
        monitoringPoints.value = response.data;
      } catch (error) {
        console.error('获取监测点失败:', error);
        ElMessage.error('获取监测点失败');
      }
    };

    // 根据传感器类型筛选监测点
    const fetchMonitoringPointsByType = async (sensorTypeId: number | string) => {
      if (!sensorTypeId) {
        await fetchAllMonitoringPoints();
        return;
      }
      
      try {
        const response = await getMonitoringPointsBySensorType(sensorTypeId);
        monitoringPoints.value = response.data;
      } catch (error) {
        console.error('根据传感器类型获取监测点失败:', error);
        ElMessage.error('根据传感器类型获取监测点失败');
      }
    };

    // 获取统计报表数据
    const fetchStatisticalData = async () => {
      try {
        const params: {
          device_type?: number | string;
          monitoring_point?: number | string;
          start_date?: string;
          end_date?: string;
        } = {
          device_type: selectedSensorType.value || undefined,
          monitoring_point: selectedMonitoringPoint.value || undefined
        };

        // 如果选择了日期范围，添加到参数中
        if (dateRange.value && dateRange.value.length === 2) {
          params.start_date = dateRange.value[0];
          params.end_date = dateRange.value[1];
        }

        const response = await getStatisticalReportData(params);
        
        // 验证返回的数据
        if (!response || !response.data || !Array.isArray(response.data)) {
          console.error('API返回数据格式无效:', response);
          return [];
        }
        
        // 过滤掉无效数据
        const validData = response.data.filter((item: any) => {
          return item && 
                 typeof item === 'object' && 
                 item.statistical_time && 
                 (typeof item.mean_value === 'number' || typeof item.variance === 'number');
        });
        
        if (validData.length === 0 && response.data.length > 0) {
          console.warn('过滤后没有有效数据');
        }
        
        return validData as StatisticalData[];
      } catch (error) {
        console.error('获取统计报表数据失败:', error);
        ElMessage.error('获取统计报表数据失败');
        return [];
      }
    };

    // 初始化图表
    const initChart = (data: StatisticalData[]) => {
      if (!sensorLineChartRef.value) return;

      // 尝试处理图表实例可能引起的问题
      try {
        // 如果实例已存在，先销毁
        if (chartInstance.value) {
          chartInstance.value.dispose();
        }
        
        // 创建新实例
        chartInstance.value = echarts.init(sensorLineChartRef.value);
        
        // 处理空数据情况
        if (!data || data.length === 0) {
          chartInstance.value.setOption({
            title: {
              text: '暂无数据',
              left: 'center',
              top: 'center',
              textStyle: {
                fontSize: 20,
                color: '#909399'
              }
            },
            xAxis: { show: false },
            yAxis: { show: false },
            series: []
          }, true);
          return;
        }

        // 按时间排序数据
        data.sort((a, b) => new Date(a.statistical_time).getTime() - new Date(b.statistical_time).getTime());

        // 提取日期和值
        const xAxisData: string[] = [];
        const seriesData: number[] = [];

        // 确保每个数据点都有有效的日期和数值
        data.forEach(item => {
          if (item && item.statistical_time) {
            // 格式化日期时间
            const datetime = new Date(item.statistical_time);
            const formattedDate = `${datetime.toISOString().slice(0, 10)} ${datetime.toTimeString().slice(0, 8)}`;
            
            // 获取值并处理空值
            let value = currentMetric.value === 'mean_value' ? item.mean_value : item.variance;
            if (value === undefined || value === null) {
              value = 0;
            }
            
            // 只有当日期和值都有效时才添加数据点
            xAxisData.push(formattedDate);
            seriesData.push(value);
          }
        });

        const deviceName = selectedSensorType.value ? 
          deviceTypes.value.find(item => item.id === Number(selectedSensorType.value))?.name || '全部传感器' : 
          '全部传感器';
        
        const pointName = selectedMonitoringPoint.value ? 
          monitoringPoints.value.find(item => item.id === Number(selectedMonitoringPoint.value))?.point || '全部监测点' : 
          '全部监测点';

        // 确保提取到了有效数据
        if (xAxisData.length === 0) {
          chartInstance.value.setOption({
            title: {
              text: '暂无有效数据',
              left: 'center',
              top: 'center',
              textStyle: {
                fontSize: 20,
                color: '#909399'
              }
            },
            xAxis: { show: false },
            yAxis: { show: false },
            series: []
          }, true);
          return;
        }

        // 使用简化的配置
        const option = {
          title: {
            text: `${deviceName} - ${pointName} 历史统计数据`,
            subtext: dateRange.value && dateRange.value.length === 2 ? 
              `日期范围: ${dateRange.value[0]} 至 ${dateRange.value[1]}` : 
              '未选择日期范围',
            left: 'center',
            textStyle: {
              fontSize: 16,
              color: '#333'
            },
            subtextStyle: {
              fontSize: 12,
              color: '#666'
            }
          },
          tooltip: {
            trigger: 'axis',
            backgroundColor: 'rgba(50, 50, 50, 0.9)',
            borderColor: '#333',
            textStyle: {
              color: '#fff'
            },
            axisPointer: {
              type: 'shadow',
              shadowStyle: {
                color: 'rgba(150, 150, 150, 0.1)'
              }
            }
          },
          grid: {
            left: '5%', // 调整左侧间距
            right: '8%', // 调整右侧间距
            bottom: '20%', // 调整底部间距，为横轴标签留出更多空间
            top: '80px',
            containLabel: true // 确保标签完全显示
          },
          xAxis: {
            type: 'category',
            data: xAxisData,
            boundaryGap: false,
            axisLine: {
              lineStyle: {
                color: '#DCDFE6'
              }
            },
            axisLabel: {
              rotate: 45,
              color: '#666',
              formatter: function(value: string) {
                // 如果数据点很多，只显示时间部分
                if (xAxisData.length > 10) {
                  const parts = value.split(' ');
                  return parts.length > 1 ? parts[1] : value;
                }
                return value;
              },
              margin: 10, // 增加标签与坐标轴线的间距
              fontSize: 12 // 调整字体大小
            }
          },
          yAxis: {
            type: 'value',
            name: currentMetric.value === 'mean_value' ? '均值' : '方差',
            nameTextStyle: {
              color: '#666'
            },
            axisLine: {
              show: true,
              lineStyle: {
                color: '#DCDFE6'
              }
            },
            splitLine: {
              lineStyle: {
                type: 'dashed',
                color: '#E4E7ED'
              }
            },
            axisLabel: {
              margin: 10, // 增加标签与坐标轴线的间距
              fontSize: 12 // 调整字体大小
            }
          },
          dataZoom: [
            {
              type: 'inside',
              start: 0,
              end: 100,
              fillerColor: 'rgba(64, 158, 255, 0.2)'
            },
            {
              type: 'slider',
              show: true,
              bottom: '5%',
              height: 20,
              handleSize: '80%',
              fillerColor: 'rgba(64, 158, 255, 0.2)',
              borderColor: '#DCDFE6',
              backgroundColor: '#F5F7FA'
            }
          ],
          series: [{
            type: 'line',
            data: seriesData,
            name: currentMetric.value === 'mean_value' ? '均值' : '方差',
            smooth: true,
            symbolSize: 8,
            showSymbol: seriesData.length < 30,
            itemStyle: {
              color: '#409EFF',
              borderColor: '#fff',
              borderWidth: 2
            },
            lineStyle: {
              width: 3,
              color: '#409EFF'
            },
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(64, 158, 255, 0.5)' },
                { offset: 1, color: 'rgba(64, 158, 255, 0.1)' }
              ])
            }
          }]
        };

        // 设置选项并渲染
        chartInstance.value.setOption(option, true);
      } catch (error) {
        console.error('渲染图表出错:', error);
        
        // 发生错误时显示错误状态
        if (chartInstance.value) {
          chartInstance.value.setOption({
            title: {
              text: '图表渲染错误',
              left: 'center',
              top: 'center',
              textStyle: {
                fontSize: 20,
                color: '#F56C6C'
              }
            },
            xAxis: { show: false },
            yAxis: { show: false },
            series: []
          }, true);
        }
      }
    };

    // 切换显示的指标
    const toggleMetric = () => {
      currentMetric.value = currentMetric.value === 'mean_value' ? 'variance' : 'mean_value';
      fetchAndRenderData();
    };

    // 获取并渲染数据
    const fetchAndRenderData = async () => {
      console.log('开始获取数据，日期范围:', dateRange.value);
      const data = await fetchStatisticalData();
      console.log('获取到的数据:', data);
      
      if (data && data.length > 0) {
        // 检查是否只有一个日期的数据
        const uniqueDates = [...new Set(data.map(item => item.statistical_time))];
        console.log('唯一日期:', uniqueDates);
        
        if (uniqueDates.length === 1 && dateRange.value.length === 2) {
          console.log('警告: 只返回了一个日期的数据，可能需要扩大日期范围或检查数据库中是否有足够的历史数据');
          ElMessage.warning({
            message: '当前只有一天的数据可用，尝试调整日期范围查看更多数据',
            duration: 5000
          });
        }
        
        initChart(data);
      } else {
        // 没有数据时显示空状态
        if (chartInstance.value) {
          chartInstance.value.setOption({
            title: {
              text: '暂无数据',
              left: 'center',
              top: 'center',
              textStyle: {
                fontSize: 20,
                color: '#909399'
              }
            },
            xAxis: { show: false },
            yAxis: { show: false },
            series: []
          }, true);
        }
      }
    };

    // 监听传感器类型变化
    watch(selectedSensorType, async (newValue) => {
      // 当传感器类型变化时，重新获取对应的监测点
      await fetchMonitoringPointsByType(newValue);
      // 传感器类型变化时，清空已选的监测点
      selectedMonitoringPoint.value = '';
      // 重新获取数据并渲染图表
      fetchAndRenderData();
    });

    // 监听监测点和日期范围变化
    watch([selectedMonitoringPoint], () => {
      fetchAndRenderData();
    });
    
    // 单独监听日期范围的变化，以便添加更多日志
    watch(dateRange, (newValue) => {
      console.log('日期范围变化为:', newValue);
      if (newValue && newValue.length === 2) {
        console.log(`将筛选 ${newValue[0]} 至 ${newValue[1]} 的数据`);
      }
      fetchAndRenderData();
    });

    // 页面加载时初始化
    onMounted(async () => {
      await fetchDeviceTypes();
      await fetchAllMonitoringPoints();
      await fetchAndRenderData();

      // 窗口大小变化时重新调整图表大小
      window.addEventListener('resize', () => {
        if (chartInstance.value) {
          chartInstance.value.resize();
        }
      });
    });

    return {
      sensorLineChartRef,
      deviceTypes,
      monitoringPoints,
      selectedSensorType,
      selectedMonitoringPoint,
      currentMetric,
      dateRange,
      toggleMetric
    };
  }
});
</script>

<style scoped lang="scss">
$primary-color: #409EFF;
$border-color: #EBEEF5;
$shadow-color: rgba(0, 0, 0, 0.1);
$card-bg: #FFFFFF;

.sensor-dashboard {
  padding: 20px;
  background-color: #F5F7FA;
  min-height: 100%;
}

.control-panel {
  background: $card-bg;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 $shadow-color;
  padding: 20px;
  margin-bottom: 20px;
  transition: all 0.3s ease;

  &:hover {
    box-shadow: 0 4px 16px 0 rgba(0, 0, 0, 0.15);
  }
}

.filter-controls {
  display: flex;
  flex-wrap: wrap;
  gap: 15px;
  align-items: center;

  @media (max-width: 768px) {
    flex-direction: column;
    align-items: stretch;
  }
}

.filter-select {
  flex: 1;
  min-width: 200px;
}

.metric-toggle {
  flex-shrink: 0;
  transition: all 0.3s;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 2px 8px rgba(64, 158, 255, 0.3);
  }
}

.date-range-picker {
  flex: 2;
  min-width: 300px;
}

.chart-container {
  background: $card-bg;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 $shadow-color;
  padding: 20px;
  transition: all 0.3s ease;

  &:hover {
    box-shadow: 0 4px 16px 0 rgba(0, 0, 0, 0.15);
  }
}

.sensor-chart {
  width: 100%;
  height: 400px;
  transition: height 0.3s ease;

  @media (max-width: 768px) {
    height: 200px;
  }
}

/* 动画效果 */
.fade-enter-active, .fade-leave-active {
  transition: opacity 0.5s;
}
.fade-enter, .fade-leave-to {
  opacity: 0;
}
</style>