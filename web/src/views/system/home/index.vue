<template>
  <div class="home-container">
    <el-row>
      <div class="top-button-container">
        <button class="button" @click="goToLink">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5"
            stroke="currentColor" class="w-6 h-6">
            <path stroke-linecap="round" stroke-linejoin="round" d="M4.5 12h15m0 0l-6.75-6.75M19.5 12l-6.75 6.75">
            </path>
          </svg>
          <div class="text">
            福 通 大 桥 健 康 数 据 大 屏
          </div>
        </button>
      </div>
    </el-row>

    <!-- 主要内容区域 -->
    <el-row :gutter="20">
      <!-- 左侧区域 -->
      <el-col :xs="24" :sm="24" :md="16" :lg="16" :xl="16">
        <!-- 项目概况模块 -->
        <div class="card-project-overview-card">
          <div class="card-header">
            <div class="header-accent"></div>
            <h3 class="card-title">
              <span class="title-icon"></span>
              项目概况
            </h3>
          </div>
          <div class="card-body">
            <el-row :gutter="20">
              <!-- 左侧信息列 -->
              <el-col :xs="24" :sm="12" :md="12" :lg="12" :xl="12">
                <div class="project-info">
                  <div class="info-item">
                    <span class="label">
                      <span class="label-icon"></span>
                      桥梁名称：
                    </span>
                    <span class="value">{{ project.name }}</span>
                  </div>
                  <div class="info-item">
                    <span class="label">
                      <span class="label-icon"></span>
                      全长：
                    </span>
                    <span class="value">{{ project.total_length }} 米</span>
                  </div>
                  <div class="info-item">
                    <span class="label">
                      <span class="label-icon"></span>
                      车道设置：
                    </span>
                    <span class="value">{{ getLaneTypeText(project.lane_type) }}</span>
                  </div>
                  <div class="info-item">
                    <span class="label">
                      <span class="label-icon"></span>
                      设计行车速度：
                    </span>
                    <span class="value">{{ project.design_speed }} 千米/小时</span>
                  </div>
                  <div class="info-item">
                    <span class="label">
                      <span class="label-icon"></span>
                      跨越龙江桥体长：
                    </span>
                    <span class="value">{{ project.river_length }} 米</span>
                  </div>
                </div>
              </el-col>

              <!-- 右侧图片列 -->
              <el-col :xs="24" :sm="12" :md="12" :lg="12" :xl="12">
                <div class="image-wrapper">
                  <img v-if="project.bridge_image" :src="getImageUrl(project.bridge_image)" alt="项目图片"
                    class="project-image">
                  <img v-else src="/@/assets/bridge-model.jpg" alt="项目图片"
                    class="project-image">
                  <div class="image-caption">{{ project.name }}</div>
                </div>
              </el-col>

              <!-- 项目简介 -->
              <el-col :span="24">
                <div class="description-section">
                  <div class="description-header">
                    <span class="label">
                      <span class="label-icon"></span>
                      项目简介：
                    </span>
                  </div>
                  <div class="description-content">
                    {{ project.description || '暂无项目简介' }}
                  </div>
                </div>
              </el-col>
            </el-row>
          </div>
        </div>

      
        <!-- 桥梁模型展示模块 -->
        <div class="card-project-overview-card" style="height: 480px;">
          <div class="card-header">
            <h3 class="card-title">
              桥梁模型展示
            </h3>
          </div>
          <div class="bridge-model" style="display: flex; justify-content: center;  height: 100%;">
            <div ref="domIdRef" style="width: 750px; height: 400px; margin-top: 5px;"></div>
          </div>
        </div>
      </el-col>

      <!-- 右侧区域 -->
      <el-col :xs="24" :sm="24" :md="8" :lg="8" :xl="8">
        <div class="card-project-overview-card" style="height: 950px;">
          <div class="card-header">
            <h3 class="card-title">动态展示</h3>
          </div>
          <div class="card-body">
            <div class="date-filter">
              <el-date-picker v-model="dynamicDate" type="date" placeholder="选择查看日期"
                @change="fetchDynamicData"></el-date-picker>
            </div>

            <!-- 天气信息显示区域 -->
            <div class="weather-card">
              <svg class="weather-background" fill="none" viewBox="0 0 342 184" height="184" width="342"
                xmlns="http://www.w3.org/2000/svg">
                <path fill="url(#paint0_linear_103_640)"
                  d="M0 66.4396C0 31.6455 0 14.2484 11.326 5.24044C22.6519 -3.76754 39.6026 0.147978 73.5041 7.97901L307.903 62.1238C324.259 65.9018 332.436 67.7909 337.218 73.8031C342 79.8154 342 88.2086 342 104.995V131C342 151.742 342 162.113 335.556 168.556C329.113 175 318.742 175 298 175H44C23.2582 175 12.8873 175 6.44365 168.556C0 162.113 0 151.742 0 131V66.4396Z">
                </path>
                <defs>
                  <linearGradient gradientUnits="userSpaceOnUse" y2="128" x2="354.142" y1="128" x1="0"
                    id="paint0_linear_103_640">
                    <stop stop-color="#5936B4"></stop>
                    <stop stop-color="#362A84" offset="1"></stop>
                  </linearGradient>
                </defs>
              </svg>
              <div class="weather-cloud">
                <svg fill="#000000" preserveAspectRatio="xMidYMid meet" class="iconify iconify--emojione" role="img"
                  aria-hidden="true" xmlns:xlink="http://www.w3.org/1999/xlink" xmlns="http://www.w3.org/2000/svg"
                  viewBox="0 0 64 64">
                  <g stroke-width="0" id="SVGRepo_bgCarrier"></g>
                  <g stroke-linejoin="round" stroke-linecap="round" id="SVGRepo_tracerCarrier"></g>
                  <g id="SVGRepo_iconCarrier">
                    <g fill="#75d6ff">
                      <path
                        d="M10.8 42.9c-.5 1.5-.1 3 1 3.4c1.1.4 2.4-.5 3-2c.6-1.8.7-4.1.2-6.9c-2.1 1.9-3.6 3.8-4.2 5.5">
                      </path>
                      <path
                        d="M13.2 57.4c.6-1.8.7-4.1.2-6.9c-2.1 1.8-3.6 3.7-4.2 5.5c-.5 1.5-.1 3 1 3.4c1.1.4 2.5-.5 3-2">
                      </path>
                      <path
                        d="M51.5 37.4c-2.1 1.8-3.6 3.7-4.2 5.5c-.5 1.5-.1 3 1 3.4c1.1.4 2.4-.5 3-2c.5-1.7.6-4.1.2-6.9">
                      </path>
                      <path d="M38.2 55.9c-.5 1.5-.1 3 1 3.4s2.4-.5 3-2c.6-1.8.7-4.1.2-6.9c-2 1.9-3.5 3.8-4.2 5.5">
                      </path>
                      <path d="M46.9 55.9c-.5 1.5-.1 3 1 3.4s2.4-.5 3-2c.6-1.8.7-4.1.2-6.9c-2.1 1.9-3.6 3.8-4.2 5.5">
                      </path>
                      <path d="M18.6 55.9c-.5 1.5-.1 3 1 3.4s2.4-.5 3-2c.6-1.8.7-4.1.2-6.9c-2.1 1.9-3.6 3.8-4.2 5.5">
                      </path>
                    </g>
                    <path d="M24.5 31.9l-4.9 16.2h12.5L27.9 62l16.5-20.2H32.5l2.9-9.9z" fill="#ffce31"></path>
                    <path fill="#ffffff"
                      d="M18.2 32.5c-.8 0-1.6-.1-2.4-.4c-3.1-1-5.3-3.9-5.3-7.2c0-2.2 1-4.3 2.6-5.7c.4-.4.9-.7 1.4-1l.5-1.8c1.3-4.4 5.4-7.5 10-7.5c.5 0 .9 0 1.5.1c.4.1.8.1 1.2.3l.2-.4c1.9-3.3 5.4-5.4 9.2-5.4C43 3.5 47.7 8.2 47.7 14v1c.4.2.9.4 1.3.6c2.8 1.6 4.5 4.6 4.5 7.8c0 4.2-2.9 7.8-7 8.8c-.7.2-1.4.2-2 .2H18.2z">
                    </path>
                    <path fill="#b6c1d1"
                      d="M37.1 5c5 0 9 4 9 8.9v.7c-2.1.2-4 1-5.4 2.3c1.1-.6 2.4-1 3.7-1c.5 0 1 .1 1.5.1c.8.2 1.6.5 2.3.9c2.3 1.3 3.8 3.7 3.8 6.5c0 3.6-2.5 6.5-5.8 7.3c-.7.2-1.2.3-1.8.3H18.2c-.7 0-1.3-.1-1.9-.3c-2.4-.8-4.2-3.1-4.2-5.8c0-1.8.8-3.5 2.1-4.6c.6-.5 1.3-.9 2-1.2c.6-.2 1.3-.3 2-.3c2 0 3.7.9 4.9 2.4h.1c-1.3-2.4-3.7-4.1-6.6-4.3c1.1-3.7 4.5-6.4 8.5-6.4c.4 0 .9 0 1.3.1c.8.1 1.6.3 2.3.7c2.7 1.2 4.7 3.7 5.1 6.8V18c0-3.4-1.8-6.5-4.5-8.3C30.8 6.9 33.8 5 37.1 5m0-3C33 2 29.2 4.1 27 7.6h-.3c-.6-.1-1.2-.1-1.7-.1c-5.3 0-10 3.5-11.4 8.6l-.3 1.2c-.4.2-.7.5-1.1.8c-2 1.7-3.1 4.2-3.1 6.9c0 4 2.5 7.4 6.3 8.7c.9.3 1.9.5 2.9.5h26.2c.8 0 1.6-.1 2.4-.3c4.8-1.1 8.2-5.3 8.2-10.3c0-3.8-2-7.3-5.3-9.1c-.2-.1-.3-.2-.5-.3v-.1C49.2 7.4 43.8 2 37.1 2z">
                    </path>
                  </g>
                </svg>
              </div>
              <p class="weather-main-text">25°</p>
              <div class="weather-info">
                <div class="weather-info-left">
                  <p class="weather-text-gray">H:30° L: 23°</p>
                  <p>福清市</p>
                </div>
                <div class="weather-info-right">
                  <p>风速：5公里/小时</p>
                  <p>湿度：83%</p>
                </div>
              </div>
            </div>

            <!-- 预警分级展示 -->
            <div class="warning-levels">
              <div v-for="(level, index) in warningLevels" :key="index" class="level-item"
                :style="{ backgroundColor: level.color }" @click="showWarningDetail(level)">
                <div class="level-count">{{ level.count }}</div>
                <div class="level-label">{{ level.label }}</div>
              </div>
            </div>

            <el-tabs v-model="activeTab" class="dynamic-tabs" >
              <!-- 预警数量情况 -->
              <el-tab-pane label="预警数量情况" name="warnings">
                <div class="tab-content">
                  <div class="warning-stats">
                    <warningBox/>
                  </div>
                  <div ref="warningTrendChartRef" style="height: 200px; margin-top: 15px;"></div>
                </div>
              </el-tab-pane>

              <!-- 设备在线率 -->
              <el-tab-pane label="设备在线率" name="onlineRate">
                <div class="tab-content">
                  <!-- 传感器状态模块 -->
                  <el-col :xs="24" :sm="24" :md="24" :lg="24" :xl="24">
                    <el-row :gutter="8">
                      <el-col :xs="24" :sm="24" :md="24" :lg="24" :xl="24">
                        <div class="sensor-status">
                          <div class="status-item">
                            <i class="el-icon-success" style="color: #4CAF50;"></i>
                            <span class="label">动挠度传感器</span>
                          </div>
                          <div ref="displacementChartRef" class="sensor-chart" style="height: 120px; width: 250px;">
                          </div>
                        </div>
                      </el-col>
                      <el-col :xs="24" :sm="24" :md="24" :lg="24" :xl="24">
                        <div class="sensor-status">
                          <div class="status-item">
                            <i class="el-icon-success" style="color: #4CAF50;"></i>
                            <span class="label">智能索传感器</span>
                          </div>
                          <div ref="cableChartRef" class="sensor-chart" style="height: 120px; width: 250px;"></div>
                        </div>
                      </el-col>
                      <el-col :xs="24" :sm="24" :md="24" :lg="24" :xl="24">
                        <div class="sensor-status">
                          <div class="status-item">
                            <i class="el-icon-success" style="color: #4CAF50;"></i>
                            <span class="label">振弦应变传感器</span>
                          </div>
                          <div ref="strainChartRef" class="sensor-chart" style="height: 120px; width: 250px;"></div>
                        </div>
                      </el-col>
                    </el-row>
                  </el-col>

                  <div class="rate-item">
                    <span class="label">动挠度传感器：</span>
                    <span class="value">80%</span>
                    <el-progress :percentage="80" :show-text="false"></el-progress>
                  </div>
                  <div class="rate-item">
                    <span class="label">智能索传感器：</span>
                    <span class="value">80%</span>
                    <el-progress :percentage="80" :show-text="false"></el-progress>
                  </div>
                  <div class="rate-item">
                    <span class="label">振弦应变传感器：</span>
                    <span class="value">75%</span>
                    <el-progress :percentage="75" :show-text="false"></el-progress>
                  </div>
                  <div ref="onlineRateChartRef" style="height: 1px; margin-top: 1px;"></div>
                </div>
              </el-tab-pane>

              <!-- 桥梁健康评分 -->
              <el-tab-pane label="桥梁健康评分" name="healthScore">
                  <VerticalHealthCard />
              </el-tab-pane>
            </el-tabs>
          </div>
        </div>
      </el-col>
    </el-row>


    <!-- 第二行：百度地图 -->
    <el-row :gutter="15" class="mb15">
      <el-col :xs="24" :sm="24" :md="24" :lg="24" :xl="24">
        <div class="card-project-overview-card">
          <div class="card-header">
            <h3 class="card-title">桥梁位置地图</h3>
          </div>
          <div class="map-container" ref="baiduRef"></div>
        </div>
      </el-col>
    </el-row>

    <!-- 第三行：传感器数据趋势和状态统计 -->
    <el-row :gutter="15" class="mb15">
      <el-col :xs="24" :sm="24" :md="12" :lg="12" :xl="12">
        <div class="card-project-overview-card">
          <div class="card-header">
            <h3 class="card-title">传感器历史统计值</h3>
          </div>
          <linechart/>
        </div>
      </el-col>
      <el-col :xs="24" :sm="24" :md="12" :lg="12" :xl="12">
        <div class="card-project-overview-card">
          <div class="card-header">
            <h3 class="card-title">历史健康评分统计</h3>
          </div>
          <div ref="healthScoreChartRef" style="height:600px; margin-top: 20px;margin-left: 25px;"></div>
        </div>
      </el-col>
    </el-row>

    <!-- 第四行：今日预警情况 -->
    <el-row :gutter="15" class="mb15">
      <el-col :xs="24" :sm="24" :md="24" :lg="24" :xl="24">
        <div class="card-project-overview-card" style="height: 300px;">
          <div class="card-header">
            <h3 class="card-title">今日预警情况</h3>
          </div>
          <div class="warning-filter">
            <el-date-picker v-model="selectedDate" type="date" placeholder="选择日期"
              @change="fetchWarnings"></el-date-picker>
          </div>
          <el-table :data="todayWarning" style="width: 100%">
            <el-table-column prop="time" label="预警时间" width="180"></el-table-column>
            <el-table-column prop="sensorType" label="传感器类型" width="180"></el-table-column>
            <el-table-column prop="location" label="位置" width="180"></el-table-column>
            <el-table-column prop="warningLevel" label="预警等级"></el-table-column>
            <el-table-column prop="warningInfo" label="预警信息"></el-table-column>
          </el-table>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script lang="ts">
import { defineComponent, reactive, ref, onMounted, watch, computed } from 'vue';
import * as echarts from 'echarts';
import axios from 'axios';
import { GetProjectInfo } from './api';
import VerticalHealthCard from './VerticalHealthCard.vue';
import warningBox from './warning-box.vue';
import linechart from './linechart-card.vue';
import { getBaseURL } from '/@/utils/baseUrl';

export default defineComponent({
  name: 'home',
  components: {
    // 注册VerticalHealthCard组件
    VerticalHealthCard,
    warningBox,
    linechart,
  },
  setup() {
    const displacementChartRef = ref();
    const cableChartRef = ref();
    const strainChartRef = ref();
    const warningTrendChartRef = ref();
    const onlineRateChartRef = ref();
    const healthScoreChartRef = ref();
    const baiduRef = ref(null);
    const activeTab = ref('healthScore'); // 默认选中健康评分
    const selectedDate = ref(null);
    const domIdRef = ref(null);
    const dynamicDate = ref(null);
    const healthRadarRef = ref(null);
    const statusChartRef = ref(null);

    const project = reactive({
      name: '',
      status: 0,
      longitude: 0,
      latitude: 0,
      total_length: 0,
      river_length: 0,
      lane_type: 1,
      design_speed: 0,
      address: '',
      description: '',
      bridge_image: ''
    });

    const state = reactive({
      todayWarning: [
        {
          time: '2024-04-16 08:30',
          sensorType: '动挠度传感器',
          location: '桥面中部',
          warningLevel: '低',
          warningInfo: '轻微振动',
        },
        {
          time: '2024-04-16 10:15',
          sensorType: '智能索传感器',
          location: '主索1号',
          warningLevel: '中',
          warningInfo: '索力异常',
        },
        {
          time: '2024-04-16 14:45',
          sensorType: '振弦应变传感器',
          location: '桥墩底部',
          warningLevel: '高',
          warningInfo: '应变过大',
        },
      ],
      warningLevels: [
        { label: '高危', count: 0, color: '#FF5252' },
        { label: '中危', count: 1, color: '#FFC107' },
        { label: '低危', count: 2, color: '#4CAF50' },
      ],
      currentScore: 85,
      scoreProgress: 85,
      customColors: ['#4CAF50', '#FFC107', '#FF5252'],
      totalDevices: 370,
      deviceStatus: [
        { label: '在线', count: 290, color: '#4CAF50', icon: 'el-icon-success' },
        { label: '离线', count: 80, color: '#F44336', icon: 'el-icon-warning' },
      ],
    });

    const getLaneTypeText = (type: number) => {
      const laneOptions = [
        { value: 1, label: '单向双车道' },
        { value: 2, label: '双向四车道' },
        { value: 3, label: '双向六车道' },
        { value: 4, label: '双向八车道' }
      ];
      return laneOptions.find(item => item.value === type)?.label || '未知类型';
    };

    const loadProjectData = async () => {
      try {
        const res = await GetProjectInfo({ id: 1 });
        Object.assign(project, res.data);
      } catch (error) {
        console.error('获取项目信息失败:', error);
      }
    };

    // 初始化百度地图
    const initMap = () => {
      if (!baiduRef.value) return;

      const map = new BMap.Map(baiduRef.value);
      const point = new BMap.Point(119.350397, 25.705850);

      // 创建自定义标记图标
      const icon = new BMap.Icon(
        'https://s1.chu0.com/prevfiles/904141dc1dca4697a6cfefc4db9a32b8.png?e=2051020800&token=1srnZGLKZ0Aqlz6dk7yF4SkiYf4eP-YrEOdM1sob:MPunnoqDyotCbwvXlBnYbEiJDmA=',
        new BMap.Size(60, 100)
      );

      const marker = new BMap.Marker(point, {
        icon: icon
      });

      map.centerAndZoom(point, 19);
      map.enableScrollWheelZoom(true);
      map.addOverlay(marker);

      // 创建文字标签
      const label = new BMap.Label('示例大桥', {
        position: point,
        offset: new BMap.Size(20, -10)
      });

      map.addOverlay(label);

      // 设置地图样式
      map.setMapStyleV2({
        styleId: '1fb853a740649182c004c7f05e3f1ac7',
      });

      // 标记点击事件
      marker.addEventListener('click', function () {
        alert('您点击了标注');
      });
    };

    // 动挠度传感器饼状图
    const initDisplacementChart = () => {
      const chart = echarts.init(displacementChartRef.value);
      const option = {
        tooltip: {
          trigger: 'item'
        },
        legend: {
          left: 120,
          top: 'middle',
          orient: 'vertical',
          itemGap: 15
        },
        series: [
          {
            name: '传感器状态',
            type: 'pie',
            center: ['25%', '50%'],
            radius: ['40%', '70%'],
            avoidLabelOverlap: false,
            itemStyle: {
              borderRadius: 10,
              borderColor: '#fff',
              borderWidth: 2
            },
            label: {
              show: false,
              position: 'center'
            },
            emphasis: {
              label: {
                show: true,
                fontSize: '18',
                fontWeight: 'bold'
              }
            },
            labelLine: {
              show: false
            },
            data: [
              { value: 120, name: '在线' },
              { value: 30, name: '离线' }
            ]
          }
        ]
      };
      chart.setOption(option);
    };

    // 智能索传感器饼状图
    const initCableChart = () => {
      const chart = echarts.init(cableChartRef.value);
      const option = {
        tooltip: {
          trigger: 'item'
        },
        legend: {
          left: 120,
          top: 'middle',
          orient: 'vertical',
          itemGap: 15
        },
        series: [
          {
            name: '传感器状态',
            type: 'pie',
            center: ['25%', '50%'],
            radius: ['40%', '70%'],
            avoidLabelOverlap: false,
            itemStyle: {
              borderRadius: 10,
              borderColor: '#fff',
              borderWidth: 2
            },
            label: {
              show: false,
              position: 'center'
            },
            emphasis: {
              label: {
                show: true,
                fontSize: '18',
                fontWeight: 'bold'
              }
            },
            labelLine: {
              show: false
            },
            data: [
              { value: 80, name: '在线' },
              { value: 20, name: '离线' }
            ]
          }
        ]
      };
      chart.setOption(option);
    };

    // 振弦应变传感器饼状图
    const initStrainChart = () => {
      const chart = echarts.init(strainChartRef.value);
      const option = {
        tooltip: {
          trigger: 'item'
        },
        legend: {
          left: 120,
          top: 'middle',
          orient: 'vertical',
          itemGap: 15
        },
        series: [
          {
            name: '传感器状态',
            type: 'pie',
            center: ['25%', '50%'],
            radius: ['40%', '70%'],
            avoidLabelOverlap: false,
            itemStyle: {
              borderRadius: 10,
              borderColor: '#fff',
              borderWidth: 2
            },
            label: {
              show: false,
              position: 'center'
            },
            emphasis: {
              label: {
                show: true,
                fontSize: '18',
                fontWeight: 'bold'
              }
            },
            labelLine: {
              show: false
            },
            data: [
              { value: 90, name: '在线' },
              { value: 30, name: '离线' }
            ]
          }
        ]
      };
      chart.setOption(option);
    };

    // 预警趋势图表
    const initWarningTrendChart = () => {
      const chart = echarts.init(warningTrendChartRef.value);
      const option = {
        tooltip: { trigger: 'axis' },
        xAxis: { type: 'category', data: ['5/1', '5/2', '5/3', '5/4', '5/5', '5/6', '5/7'] },
        yAxis: { type: 'value', name: '数量' },
        series: [{ name: '预警数量', type: 'line', data: [2, 1, 3, 2, 1, 2, 3], itemStyle: { color: '#ff7675' } }]
      };
      chart.setOption(option);
    };

    // 在线率图表
    const initOnlineRateChart = () => {
      const chart = echarts.init(onlineRateChartRef.value);
      const option = {
        tooltip: { trigger: 'axis' },
        xAxis: { type: 'category', data: ['5/1', '5/2', '5/3', '5/4', '5/5', '5/6', '5/7'] },
        yAxis: { type: 'value', name: '百分比(%)', max: 100 },
        series: [
          { name: '动挠度', type: 'line', data: [82, 80, 78, 79, 80, 81, 80] },
          { name: '智能索', type: 'line', data: [78, 79, 80, 77, 78, 79, 80] },
          { name: '振弦应变', type: 'line', data: [72, 73, 70, 75, 74, 73, 75] }
        ]
      };
      chart.setOption(option);
    };

    // 健康评分图表初始化函数
    const initHealthScoreChart = () => {
      const chart = echarts.init(healthScoreChartRef.value);
      const option = {
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'shadow'
          }
        },
        xAxis: {
          type: 'value',
          boundaryGap: [0, 0.01],
          name: '分数',
          max: 100,
          axisLine: {
            lineStyle: {
              color: '#666' // X轴标签文字颜色
            }
          },
          axisLabel: {
            color: '#666' // X轴标签文字颜色
          }
        },
        yAxis: {
          type: 'category',
          data: ['5/1', '5/2', '5/3', '5/4', '5/5', '5/6', '5/7'],
          name: '日期',
          axisLine: {
            lineStyle: {
              color: '#666' // Y轴标签文字颜色
            }
          },
          axisLabel: {
            color: '#666' // Y轴标签文字颜色
          }
        },
        series: [
          {
            name: '健康评分',
            type: 'bar',
            data: [
              { value: 88, itemStyle: { color: '#81ecec' } },
              { value: 89, itemStyle: { color: '#81ecec' } },
              { value: 90, itemStyle: { color: '#55efc4' } },
              { value: 87, itemStyle: { color: '#21ebe7' } },
              { value: 86, itemStyle: { color: '#28b7ff' } },
              { value: 88, itemStyle: { color: '#81ecec' } },
              { value: 85, itemStyle: { color: '#28b7ff' } }
            ],
            label: {
              show: true,
              position: 'right',
              formatter: '{c}',
              textStyle: {
                fontSize: 16 // 设置字体大小为16
              }
            }
          },
        ],
        grid: {
          left: '1%',
          right: '15%',
          bottom: '10%',
          top: '9%',
          containLabel: true
        }
      };
      chart.setOption(option);
    };

    // 动态请求预警数据
    const fetchWarnings = async () => {
      if (!selectedDate.value) return;
      const date = selectedDate.value.toISOString().split('T')[0];
      try {
        const response = await axios.get(`/api/warnings?date=${date}`);
        state.todayWarning = response.data;
      } catch (error) {
        console.error('Failed to fetch warnings:', error);
      }
    };

    // 动态请求数据
    const fetchDynamicData = async () => {
      if (!dynamicDate.value) return;
      const date = dynamicDate.value.toISOString().split('T')[0];
      try {
        const response = await axios.get(`/api/dynamic-data?date=${date}`);
        // 根据返回的数据更新相应的状态
      } catch (error) {
        console.error('Failed to fetch dynamic data:', error);
      }
    };

    // 显示预警详情
    const showWarningDetail = (level) => {
      console.log('Show warning detail for level:', level);
      // 这里可以添加显示预警详情的逻辑，例如打开一个对话框或跳转到详情页面
    };

    // 状态图表（仪表盘）
    const initStatusChart = () => {
      if (!statusChartRef.value) return;
      const chart = echarts.init(statusChartRef.value);
      const option = {
        tooltip: {
          formatter: '{a} <br/>{b} : {c}%'
        },
        series: [
          {
            name: '设备状态',
            type: 'gauge',
            progress: {
              show: true,
              width: 18
            },
            axisLine: {
              lineStyle: {
                width: 18
              }
            },
            detail: {
              valueAnimation: true,
              formatter: '{value}%',
              fontSize: 20
            },
            data: [
              {
                value: 85,
                name: '在线率'
              }
            ]
          }
        ]
      };
      chart.setOption(option);
    };

    // 监听选项卡变化，初始化对应图表
    watch(activeTab, (newVal) => {
      if (newVal === 'warnings' && warningTrendChartRef.value) {
        initWarningTrendChart();
      } else if (newVal === 'onlineRate' && onlineRateChartRef.value) {
        initOnlineRateChart();
      } else if (newVal === 'healthScore' && healthScoreChartRef.value) {
        initHealthScoreChart();
      }
    });

    // BIMFace 相关代码
    const viewer3D = ref(null);
    const app = ref(null);
    const viewToken = "bc3d614f514e40edaa8da2a35c5acb7c"; // 替换为你的视图Token

    const loadBimfaceSDK = () => {
      const script = document.createElement("script");
      script.src = "https://static.bimface.com/api/BimfaceSDKLoader/BimfaceSDKLoader@latest-release.js";
      script.charset = "utf-8";
      script.onload = () => {
        initializeViewer();
      };
      script.onerror = (error) => {
        console.error("Failed to load BIMFace SDK:", error);
      };
      document.body.appendChild(script);
    };

    const initializeViewer = () => {
      const loaderConfig = new BimfaceSDKLoaderConfig();
      loaderConfig.viewToken = viewToken;

      BimfaceSDKLoader.load(loaderConfig, successCallback, failureCallback);
    };

    const successCallback = (viewMetaData) => {
      const domShow = domIdRef.value;
      const webAppConfig = new Glodon.Bimface.Application.WebApplication3DConfig();
      webAppConfig.domElement = domShow;

      app.value = new Glodon.Bimface.Application.WebApplication3D(webAppConfig);
      app.value.addView(viewToken);
      viewer3D.value = app.value.getViewer();

      // 设置相机状态以锁定视角
      const cameraState = {
        name: 'persp',
        position: { x: 120, y: 30, z: 120 },
        target: { x: 30, y: 10, z: 30 },
        up: { x: 1, y: 1, z: 1 },
        near: 20,
        far: 200,
        zoom: 2,
        version: 1,
        fov: 80,
        aspect: 5,
        coordinateSystem: 'world',
      };

      viewer3D.value.setCameraStatus(cameraState);
      viewer3D.value.render();
    };

    // 跳转到指定链接
    const goToLink = () => {
      window.open("http://106.55.186.98:8080/#/de-link/S5cOJAlE", "_blank");
    };

    const failureCallback = (error) => {
      console.error("Failed to initialize BIMFace viewer:", error);
    };

    // 图片地址处理函数
    const getImageUrl = (url: string) => {
      if (!url) return '';
      return url.startsWith('http') ? url : `${getBaseURL()}${url}`;
    };

    onMounted(() => {
      loadProjectData();
      initMap();
      initDisplacementChart();
      initCableChart();
      initStrainChart();
      initWarningTrendChart();
      initOnlineRateChart();
      initHealthScoreChart();
      initStatusChart();
      loadBimfaceSDK();
    });

    return {
      displacementChartRef,
      cableChartRef,
      strainChartRef,
      warningTrendChartRef,
      onlineRateChartRef,
      healthScoreChartRef,
      baiduRef,
      domIdRef,
      activeTab,
      selectedDate,
      dynamicDate,
      project,
      ...state,
      fetchWarnings,
      fetchDynamicData,
      showWarningDetail,
      goToLink,
      getLaneTypeText,
      getImageUrl
    };
  }
});
</script>

<style scoped lang="scss">
$themeColor: #409eff;

:deep(.el-card) {
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.card-project-overview-card {
  border-radius: 10px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  background: white;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
  margin-bottom: 20px;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.12);
  }
}

// 卡片通用样式
.card {
  border-radius: 10px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  background: white;
  transition: transform 0.3s ease, box-shadow 0.3s ease;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.12);
  }
}


.card-header {
  position: relative;
  padding: 16px 20px;
  background: #f8fafc;
  border-bottom: 1px solid #eaeef5;

  .header-accent {
    position: absolute;
    left: 0;
    top: 0;
    height: 100%;
    width: 4px;
  }

  .card-title {
    margin: 0;
    font-size: 18px;
    font-weight: 600;
    color: $themeColor;
    display: flex;
    align-items: center;

    .title-icon {
      margin-right: 8px;
      font-size: 20px;
    }
  }
}

.card-body {
  padding: 20px;
  
}

// 项目概况模块样式
.project-info {
  .info-item {
    display: flex;
    margin-bottom: 16px;

    .label {
      flex: 0 0 120px;
      font-weight: 600;
      color: #000486;
      display: flex;
      align-items: center;

      .label-icon {
        margin-right: 6px;
        font-size: 16px;
      }
    }

    .value {
      flex: 1;
      color: #333;
      font-weight: 500;
    }
  }
}

.image-wrapper {
  position: relative;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  height: 160px;

  .project-image {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.3s ease;

    &:hover {
      transform: scale(1.02);
    }
  }

  .image-caption {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    background: rgba(0, 0, 0, 0.6);
    color: white;
    padding: 8px 12px;
    font-size: 14px;
  }
}

.description-section {
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px dashed #eaeef5;

  .description-header {
    margin-bottom: 12px;

    .label {
      font-weight: 600;
      color: #000486;
      display: flex;
      align-items: center;

      .label-icon {
        margin-right: 8px;
      }
    }
  }

  .description-content {
    background: #f9fafc;
    padding: 14px;
    border-radius: 6px;
    line-height: 1.8;
    text-indent: 2em;
    color: #555;
    border-left: 3px solid #409eff;
  }
}

// 传感器状态模块样式
.sensor-status {
  display: flex;
  justify-content: space-between;
  margin-bottom: 15px;
}

.status-item {
  display: flex;
  align-items: center;
  width: 55%;
}

.status-item i {
  width: 40%;
  margin-right: 5px;
}

.sensor-chart {
  height: 195px;
  width: 100%;
  margin-left: 10px;
}

// 动态展示模块样式
.date-filter {
  margin-bottom: 15px;
}

.warning-levels {
  display: flex;
  justify-content: space-between;
  margin-bottom: 20px;
}

.level-item {
  width: 30%;
  height: 60px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  color: white;
  cursor: pointer;
  border-radius: 4px;
}

.level-count {
  font-size: 24px;
  font-weight: bold;
}

.level-label {
  font-size: 12px;
}

//选择器样式
.dynamic-tabs {
  margin-top: 20px;
}


// 其他模块样式
.map-container {
  height: 400px;
}

.warning-stats {
  display: flex;
  flex-wrap: wrap;
  margin-bottom: 20px;
}

.stat-item {
  width: 100%;
  margin-bottom: 10px;
}

.warning-count {
  color: #f56c6c;
  font-weight: bold;
}

.health-score-card {
  display: flex;
  align-items: center;
  /* 垂直居中 */
  margin-bottom: 20px;
  gap: 20px;
  /* 添加间距 */
}

.score-radar {
  width: 250px !important;
  /* 增加宽度 */
  height: 250px !important;
  /* 增加高度 */
  color: #073ca5;
  flex-shrink: 0;
  /* 防止被压缩 */
}

.score-main {
  text-align: center;
  flex-grow: 1;
  /* 占据剩余空间 */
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

.rate-item {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
}

.warning-filter {
  margin-bottom: 15px;
}

.home-container {
  overflow: hidden;
  padding: 20px;

  .home-card-item {
    width: 100%;
    border-radius: 8px;
    transition: all ease 0.3s;
    padding: 20px;
    overflow: hidden;
    background: var(--el-color-white);
    color: var(--el-text-color-primary);
    border: 1px solid var(--next-border-color-light);
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
    margin-bottom: 20px;

    &:hover {
      box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
      transition: all ease 0.3s;
    }

    &-title {
      font-size: 18px;
      font-weight: bold;
      height: 30px;
      color: $themeColor;
      margin-bottom: 15px;
      padding-bottom: 10px;
      border-bottom: 1px solid #eee;
      margin: 0;
    }
  }
}

.top-button-container {
  position: fixed;
  top: 50px;
  right: 15px;
  z-index: 1000;
}

.button {
  background-color: rgb(91, 5, 182);
  color: #fff;
  width: 400px;
  height: 2.6em;
  border: #e1e6ff 0.1em solid;
  border-radius: 5px;
  text-align: right;
  transition: all 0.6s ease;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 1em;
}

.button:hover {
  background-color: #a35dff;
  cursor: pointer;
}

.button svg {
  width: 20px;
  margin: 1em 4em 1em;
  position: absolute;
  display: flex;
  transition: all 0.6s ease;
}

.button:hover svg {
  transform: translateX(5px);
}

.text {
  margin: 0 6.5em;
  font-size: 1rem;
  font-weight: 550;
}


/* 天气卡片样式 */
.weather-card {
  width: 342px;
  height: 184px;
  position: relative;
  /* 父容器设为相对定位 */
  padding: 20px;
  color: #ffffff;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  overflow: hidden;
  /* 防止背景溢出 */
}

.weather-background {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  /* 确保宽度填满 */
  height: 100%;
  /* 确保高度填满 */
  z-index: 0;
  /* 设置适当的层级 */
}

.weather-cloud {
  position: absolute;
  right: 0;
  top: -3px;
  z-index: 1;
  /* 云在背景之上 */
}

.weather-cloud svg {
  height: 120px;
  fill: #ffffff;
}

.weather-main-text {
  font-size: 48px;
  z-index: 2;
  /* 文字在云之上 */
  margin: 0;
  /* 移除默认边距 */
}

.weather-info {
  display: flex;
  justify-content: space-between;
  z-index: 2;
  /* 信息文字也在云之上 */
}

/* 其他样式保持不变 */
.weather-info .weather-text-gray {
  color: rgba(235, 235, 245, 0.60);
}

.weather-info .weather-info-right {
  align-self: flex-end;
}
</style>