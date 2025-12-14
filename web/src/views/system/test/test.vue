<template>
  <div class="home-container">
    <el-tabs v-model="activeTab" class="dynamic-tabs">
      <!-- 桥梁健康评分 -->
      <el-tab-pane label="桥梁健康评分" name="healthScore">
        <div class="tab-content">
          <div class="health-score-card">
            <div class="score-radar" ref="healthRadarRef"></div>
            <div class="score-main">
              <div class="digital-score">{{ currentScore }}</div>
              <div class="score-label">综合健康指数</div>
              <div class="score-progress">
                <el-progress :percentage="scoreProgress" :color="customColors" :show-text="false" :stroke-width="16"></el-progress>
              </div>
            </div>
          </div>
          <div ref="healthScoreChartRef" style="height: 200px; margin-top: 15px;"></div>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script>
import { defineComponent, ref, onMounted } from 'vue';
import * as echarts from 'echarts';

export default defineComponent({
  name: 'Home',
  setup() {
    const activeTab = ref('healthScore'); // 默认选中健康评分
    const healthRadarRef = ref(null);
    const healthScoreChartRef = ref(null);

    const currentScore = ref(85); // 当前健康评分
    const scoreProgress = ref(85); // 进度条进度
    const customColors = ref([ // 自定义颜色
      { color: '#f56c6c', percentage: 20 },
      { color: '#e6a23c', percentage: 40 },
      { color: '#5cb87a', percentage: 60 },
      { color: '#1989fa', percentage: 80 },
      { color: '#6f7ad3', percentage: 100 }
    ]);

    // 初始化健康雷达图
    const initHealthRadarChart = () => {
      if (!healthRadarRef.value) return;
      const chart = echarts.init(healthRadarRef.value);
      const option = {
        radar: {
          indicator: [
            { name: '结构安全', max: 100 },
            { name: '材料耐久', max: 100 },
            { name: '运营状态', max: 100 },
            { name: '环境因素', max: 100 },
            { name: '维护记录', max: 100 }
          ],
          shape: 'polygon',
          splitArea: {
            areaStyle: {
              color: ['rgba(25, 144, 255, 0.1)']
            }
          }
        },
        series: [
          {
            type: 'radar',
            data: [
              {
                value: [85, 90, 80, 75, 88],
                name: '健康指数',
                areaStyle: {
                  color: 'rgba(64, 158, 255, 0.4)'
                }
              }
            ]
          }
        ]
      };
      chart.setOption(option);
    };

    // 初始化健康评分图表
    const initHealthScoreChart = () => {
      if (!healthScoreChartRef.value) return;
      const chart = echarts.init(healthScoreChartRef.value);
      const option = {
        tooltip: { trigger: 'axis' },
        xAxis: { type: 'category', data: ['4/10', '4/11', '4/12', '4/13', '4/14', '4/15', '4/16'] },
        yAxis: { type: 'value', name: '分数', max: 100 },
        series: [{ name: '健康评分', type: 'line', data: [88, 89, 90, 87, 86, 88, 85], itemStyle: { color: '#55efc4' } }]
      };
      chart.setOption(option);
    };

    // 挂载时初始化图表
    onMounted(() => {
      initHealthRadarChart();
      initHealthScoreChart();
    });

    return {
      activeTab,
      healthRadarRef,
      healthScoreChartRef,
      currentScore,
      scoreProgress,
      customColors
    };
  }
});
</script>

<style scoped lang="scss">
$themeColor: #409eff;

.home-container {
  overflow: hidden;
  padding: 20px;

  .tab-content {
    padding: 20px;
  }

  .health-score-card {
    display: flex;
    align-items: center; /* 垂直居中 */
    margin-bottom: 20px;
    gap: 20px; /* 添加间距 */
  }

  .score-radar {
    width: 250px !important; /* 增加宽度 */
    height: 250px !important; /* 增加高度 */
    color: #073ca5;
    flex-shrink: 0; /* 防止被压缩 */
  }

  .score-main {
    text-align: center;
    flex-grow: 1; /* 占据剩余空间 */
  }

  .digital-score {
    font-size: 36px;
    font-weight: bold;
    color: $themeColor;
    margin-bottom: 5px;
  }

  .score-label {
    font-size: 14px;
    color: #606266;
    margin-bottom: 10px;
  }

  .score-progress {
    margin-top: 10px;
  }
}
</style>