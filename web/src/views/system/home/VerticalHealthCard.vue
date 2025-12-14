<template>
    <div class="vertical-health-container">
        <div class="vertical-health-card">
            <!-- 放大的雷达图 -->
            <div class="enlarged-radar-container" ref="radarChart"></div>

            <!-- 分数信息区域 -->
            <div class="vertical-score-area">
                <div class="vertical-score-display">
                    <span class="vertical-score-value">{{ currentScore }}</span>
                    <span class="vertical-score-unit">分</span>
                </div>
                <div class="vertical-score-label">综合健康指数</div>
                <div class="compact-progress-container">
                    <el-progress :percentage="scoreProgress" :color="customColors" :show-text="false"
                        :stroke-width="6"></el-progress>
                </div>
            </div>
        </div>
    </div>

</template>


<script>
import * as echarts from 'echarts';
import { GetProjectInfo } from './api';

export default {
    name: 'VerticalHealthCard',
    data() {
        return {
            currentScore: 82,
            scoreProgress: 82,
            customColors: [
                { color: '#f56c6c', percentage: 20 },
                { color: '#e6a23c', percentage: 40 },
                { color: '#5cb87a', percentage: 60 },
                { color: '#1989fa', percentage: 80 },
                { color: '#6f7ad3', percentage: 100 }
            ]
        };
    },
    mounted() {
        this.initEnlargedRadarChart();
    },
    methods: {
        initEnlargedRadarChart() {
            const chartDom = this.$refs.radarChart;
            if (!chartDom) return;

            const myChart = echarts.init(chartDom);
            const option = {
                radar: {
                    indicator: [
                        { name: '结构安全', max: 100 },
                        { name: '材料耐久', max: 100 },
                        { name: '运营状态', max: 100 },
                        { name: '环境因素', max: 100 },
                        { name: '维护记录', max: 100 }
                    ],
                    radius: '75%',
                    axisName: {
                        color: '#333',
                        fontSize: 10
                    },
                    splitNumber: 3,
                    splitArea: {
                        show: true,
                        areaStyle: {
                            color: ['rgba(25, 144, 255, 0.05)', 'rgba(25, 144, 255, 0.1)', 'rgba(25, 144, 255, 0.15)']
                        }
                    },
                    axisLine: {
                        lineStyle: {
                            color: 'rgba(0, 0, 0, 0.15)'
                        }
                    },
                    splitLine: {
                        lineStyle: {
                            color: 'rgba(0, 0, 0, 0.15)'
                        }
                    }
                },
                series: [{
                    type: 'radar',
                    data: [{
                        value: [85, 90, 80, 75, 88],
                        name: '健康指数',
                        areaStyle: {
                            color: 'rgba(64, 158, 255, 0.35)'
                        },
                        lineStyle: {
                            width: 2,
                            color: '#409EFF'
                        },
                        symbolSize: 5
                    }]
                }]
            };

            myChart.setOption(option);

            window.addEventListener('resize', function () {
                myChart.resize();
            });
        }
    }
};
</script>

<style lang="scss" scoped>
.vertical-health-container {
    width: 100%;
    padding: 10px;
}

.vertical-health-card {
    background-color: #fff;
    border-radius: 8px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
    padding: 15px;
    display: flex;
    flex-direction: column;
    height: 380px;
    /* 纵向拉长 */
    transition: all 0.3s ease;

    &:hover {
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
    }
}

.enlarged-radar-container {
    width: 100%;
    height: 240px;
    /* 雷达图放大100% */
    flex-shrink: 0;
}

.vertical-score-area {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding-top: 10px;
}

.vertical-score-display {
    display: flex;
    align-items: baseline;
    margin-bottom: 5px;
}

.vertical-score-value {
    font-size: 32px;
    font-weight: bold;
    color: #409eff;
    line-height: 1;
}

.vertical-score-unit {
    font-size: 16px;
    color: #606266;
    margin-left: 2px;
}

.vertical-score-label {
    font-size: 14px;
    color: #909399;
    margin-bottom: 8px;
}

.compact-progress-container {
    width: 30%;
    /* 进度条缩短为30% */

    :deep(.el-progress-bar) {
        padding-right: 0;
    }

    :deep(.el-progress-bar__outer) {
        border-radius: 3px;
    }

    :deep(.el-progress-bar__inner) {
        border-radius: 3px;
    }
}

@media (max-width: 768px) {
    .vertical-health-card {
        height: auto;
    }

    .enlarged-radar-container {
        height: 200px;
    }

    .compact-progress-container {
        width: 50%;
    }
}
</style>