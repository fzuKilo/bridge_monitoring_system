<template>
    <div class="dashboard">
        <!-- 通知卡片 - 保持原有样式不变 -->
        <div class="notifications-container">
            <div v-for="(notification, index) in notifications" :key="index" class="notification">
                <div class="notiglow"></div>
                <div class="notiborderglow"></div>
                <div class="notititle">{{ notification.title }}</div>
                <div class="notibody">{{ notification.body }}</div>
            </div>
        </div>
        <!-- 新增的分层条形图 -->
        <div class="chart-container">
            <div class="chart-card">
                <div class="chart-notiglow"></div>
                <div class="chart-notiborderglow"></div>
                <h3 class="chart-title">风险等级统计</h3>
                <div class="bar-chart">
                    <div v-for="(period, index) in chartData" :key="index" class="chart-period">
                        <div class="period-label">{{ period.label }}</div>
                        <div class="bar">
                            <div v-for="(level, levelIndex) in period.levels" :key="levelIndex" class="bar-segment"
                                :style="{
                                    width: `${(level.value / maxValue) * 100}%`,
                                    'background-color': levelColors[levelIndex]
                                }" :title="`${level.name}: ${level.value}`">
                                <span class="segment-value" v-if="level.value > 0">{{ level.value }}</span>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="chart-legend">
                    <div v-for="(color, index) in levelColors" :key="index" class="legend-item">
                        <div class="legend-color" :style="{ 'background-color': color }"></div>
                        <span>{{ ['高危', '中危', '低危'][index] }}</span>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
import { GetProjectInfo } from './api';


export default {
    data() {
        return {
            notifications: [
                { title: '今日预警：3', body: '高危0 中危1 低危2' },
                { title: '本周预警：12', body: '高危1 中危5 低危6' },
                { title: '本月预警：26', body: '高危2 中危11 低危13' }
            ],
            chartData: [
                {
                    label: '今日',
                    levels: [
                        { name: '高危', value: 0 },
                        { name: '中危', value: 1 },
                        { name: '低危', value: 2 }
                    ]
                },
                {
                    label: '本周',
                    levels: [
                        { name: '高危', value: 1 },
                        { name: '中危', value: 5 },
                        { name: '低危', value: 6 }
                    ]
                },
                {
                    label: '本月',
                    levels: [
                        { name: '高危', value: 2 },
                        { name: '中危', value: 11 },
                        { name: '低危', value: 13 }
                    ]
                }
            ],
            levelColors: ['#ff4d4f', '#faad14', '#52c41a'] // 红、黄、绿
        }
    },
    computed: {
        maxValue() {
            // 计算最大值为条形图提供比例参考
            return Math.max(
                ...this.chartData.flatMap(period =>
                    period.levels.map(level => level.value)
                )
            );
        }
    }
}
</script>

<style>
.notifications-container {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    align-items: center;
    /* 水平居中 */
}

.notification {
    display: flex;
    flex-direction: column;
    isolation: isolate;
    position: relative;
    width: 24rem;
    height: 4rem;
    background: #e8e8ff;
    border-radius: 0.5rem;
    overflow: hidden;
    font-family: 'Gill Sans', 'Gill Sans MT', Calibri, 'Trebuchet MS', sans-serif;
    font-size: 16px;
    --gradient: linear-gradient(to bottom, #2eadff, #3d83ff, #7e61ff);
    --color: #32a6ff;
}

.notification:before {
    position: absolute;
    content: "";
    inset: 0.0625rem;
    border-radius: 0.9375rem;
    background: #e8e8ff;
    z-index: 2;
}

.notification:after {
    position: absolute;
    content: "";
    width: 0.25rem;
    inset: 0.65rem auto 0.65rem 0.5rem;
    border-radius: 0.125rem;
    background: var(--gradient);
    transition: transform 300ms ease;
    z-index: 4;
}

.notification:hover:after {
    transform: translateX(0.15rem);
}

.notititle {
    color: var(--color);
    padding: 0.65rem 0.25rem 0.4rem 1.25rem;
    font-weight: 500;
    font-size: 1.2rem;
    transition: transform 300ms ease;
    z-index: 5;
    line-height: 1;
}

.notification:hover .notititle {
    transform: translateX(0.15rem);
}

.notibody {
    color: #5e5e5e;
    padding: 0 1.25rem;
    transition: transform 300ms ease;
    z-index: 5;
    line-height: 1;
    margin-top: 0.2rem;
}

.notification:hover .notibody {
    transform: translateX(0.25rem);
}

.notiglow,
.notiborderglow {
    position: absolute;
    width: 20rem;
    height: 20rem;
    transform: translate(-50%, -50%);
    background: radial-gradient(circle closest-side at center, white, transparent);
    opacity: 0;
    transition: opacity 300ms ease;
}

.notiglow {
    z-index: 3;
}

.notiborderglow {
    z-index: 1;
}

.notification:hover .notiglow {
    opacity: 0.1;
}

.notification:hover .notiborderglow {
    opacity: 0.1;
}

/* 新增的图表样式 - 与卡片风格一致 */
.dashboard {
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
    width: 25rem;
    height: auto;
    margin: 0 auto;
}

.chart-container {
    position: relative;
}

.chart-card {
    display: flex;
    flex-direction: column;
    position: relative;
    padding: 1.5rem;
    background: #ffffff;
    border-radius: 0.8rem;
    overflow: hidden;
    font-family: 'Gill Sans', 'Gill Sans MT', Calibri, 'Trebuchet MS', sans-serif;
    isolation: isolate;
}

.chart-card:before {
    position: absolute;
    content: "";
    inset: 0.5rem;
    border-radius: 0.5rem;
    background: #ffffff;
    z-index: 2;
}

.chart-notiglow,
.chart-notiborderglow {
    position: absolute;
    width: 20rem;
    height: 20rem;
    transform: translate(-50%, -50%);
    background: radial-gradient(circle closest-side at center, white, transparent);
    opacity: 0;
    transition: opacity 300ms ease;
}

.chart-notiglow {
    z-index: 3;
}

.chart-notiborderglow {
    z-index: 1;
}

.chart-card:hover .chart-notiglow {
    opacity: 0.1;
}

.chart-card:hover .chart-notiborderglow {
    opacity: 0.1;
}

.chart-title {
    color: #32a6ff;
    margin-bottom: 1.5rem;
    font-size: 1.2rem;
    font-weight: 600;
    z-index: 5;
    position: relative
}

.bar-chart {
    display: flex;
    flex-direction: column;
    gap: 1rem;
    z-index: 5;
    position: relative;
}

.chart-period {
    display: flex;
    align-items: center;
    gap: 0.8rem;
}

.period-label {
    color: #99999d;
    width: 3rem;
    font-size: 1.0rem;
}

.bar {
    flex: 1;
    height: 1.6rem;
    display: flex;
    background: #737373;
    border-radius: 0.3rem;
    overflow: hidden;
    box-shadow: inset 0 0 4px rgba(0, 0, 0, 0.3);
}

.bar-segment {
    height: 100%;
    transition: width 0.3s ease;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: flex-end;
    padding-right: 4px;
}

.bar-segment:hover {
    filter: brightness(1.1);
}

.segment-value {
    color: white;
    font-size: 0.7rem;
    font-weight: bold;
    text-shadow: 0 0 2px rgb(255, 255, 255);
}

.chart-legend {
    display: flex;
    justify-content: center;
    gap: 1.5rem;
    margin-top: 1.5rem;
    z-index: 5;
    position: relative;
}

.legend-item {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    color: #99999d;
    font-size: 0.8rem;
}

.legend-color {
    width: 0.8rem;
    height: 0.8rem;
    border-radius: 50%;
}
</style>