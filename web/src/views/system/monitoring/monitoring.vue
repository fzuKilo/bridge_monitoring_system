<template>
	<div class="home-container">
		<el-row :gutter="15" class="mb15">
			<!-- 左侧区域 -->
			<el-col :xs="24" :sm="12" :md="12" :lg="12" :xl="12">
				<!-- 传感器热点模型 -->
				<el-row :gutter="15" class="home-card-item">
					<div class="home-card-item-title">传感器热点模型</div>
					<div class="bridge-model">
						<div ref="domIdRef" style="width: 570px; height: 310px"></div>
					</div>
				</el-row>
				<!-- 传感器数据图表 -->
				<el-row :gutter="15" class="home-card-item">
					<div class="home-card-item-title">传感器数据趋势分析</div>
					<div class="sensor-selector">
						<el-select
							v-model="selectedChartSensor"
							placeholder="请选择传感器类型"
							style="width: 200px; margin-right: 15px;"
							@change="handleChartFilterChange">
							<el-option
								v-for="type in sensorTypes"
								:key="type"
								:label="type"
								:value="type">
							</el-option>
						</el-select>
						<el-select
							v-model="selectedChartMonitor"
							placeholder="请选择监测点"
							:disabled="!selectedChartSensor"
							style="width: 200px;"
							@change="handleChartFilterChange">
							<el-option
								v-for="point in filteredChartMonitorPoints"
								:key="point"
								:label="point"
								:value="point">
							</el-option>
						</el-select>
					</div>
					<div ref="sensorLineChartRef" style="height: 400px; width: 100%;"></div>
				</el-row>
			</el-col>

			<!-- 右侧区域 -->
			<el-col :xs="24" :sm="24" :md="12" :lg="12" :xl="12">
				<!-- 传感器实时数据 -->
				<el-row>
					<div class="another-item">
						<div class="home-card-item-title">传感器实时数据</div>
						<div class="sensor-filter">
							<el-select
								v-model="selectedSensorType"
								placeholder="请选择传感器类型"
								@change="handleSensorTypeChange"
								style="width: 200px; margin-right: 15px;">
								<el-option
									v-for="type in sensorTypes"
									:key="type"
									:label="type"
									:value="type">
								</el-option>
							</el-select>

							<el-select
								v-model="selectedMonitorPoint"
								placeholder="请选择监测点"
								:disabled="!selectedSensorType"
								@change="filterSensorData"
								style="width: 200px;">
								<el-option
									v-for="point in filteredMonitorPoints"
									:key="point"
									:label="point"
									:value="point">
								</el-option>
							</el-select>
						</div>
						<el-table :data="filteredSensorData" style="width: 100%" height="750">
							<el-table-column prop="sensorType" label="传感器类型" width="150"></el-table-column>
							<el-table-column prop="monitorPoint" label="监测点" width="120"></el-table-column>
							<el-table-column prop="collectionTime" label="采集时间" width="180"></el-table-column>
							<el-table-column prop="dataValue" label="数据值"></el-table-column>
							<el-table-column prop="unit" label="单位" width="80"></el-table-column>
							<el-table-column prop="status" label="状态" width="100">
								<template #default="{row}">
									<el-tag :type="getStatusTagType(row.status)">
										{{ row.status }}
									</el-tag>
								</template>
							</el-table-column>
						</el-table>
					</div>
				</el-row>
			</el-col>
		</el-row>
	</div>
</template>

<script lang="ts">
import { defineComponent, reactive, ref, onMounted, watch, computed } from 'vue';
import * as echarts from 'echarts';
import axios from 'axios';
import {
	getVideoDisplacementData,
	getSmartCableData,
	getStrainSensorData,
	getMonitoringPoints,
	getSensorRealtimeData
} from './api';
import { ElMessage } from 'element-plus';

export default defineComponent({
	name: 'home',
	setup() {
		const sensorLineChartRef = ref();
		const domIdRef = ref(null);
		const selectedSensor = ref('动挠度传感器'); // 默认选择动挠度传感器
        const heatmapChart = ref<echarts.ECharts | null>(null);
		// 表格相关选择器
		const selectedSensorType = ref('');
		const selectedMonitorPoint = ref('');

		// 折线图相关选择器
		const selectedChartSensor = ref('');
		const selectedChartMonitor = ref('');

		// 传感器类型
		const sensorTypes = ['动挠度传感器', '智能索传感器', '振弦应变传感器'];
		const monitorPoints = reactive({
			'动挠度传感器': [] as string[],
			'智能索传感器': [] as string[],
			'振弦应变传感器': [] as string[]
		});

		// 根据传感器类型获取监测点
		const fetchMonitoringPoints = async (sensorType: string) => {
			try {
				// 获取该类型所有数据，然后从中提取不重复的监测点
				let response: any;
				if (sensorType === '动挠度传感器') {
					response = await getVideoDisplacementData({ limit: 600 });
				} else if (sensorType === '智能索传感器') {
					response = await getSmartCableData({ limit: 600 });
				} else if (sensorType === '振弦应变传感器') {
					response = await getStrainSensorData({ limit: 600 });
				} else {
					return;
				}

				// 从返回数据中提取唯一的监测点
				const points = [...new Set(response.data.map((item: any) => item.monitoring_point))];
				monitorPoints[sensorType as keyof typeof monitorPoints] = points;
			} catch (error) {
				console.error(`获取${sensorType}监测点失败:`, error);
				ElMessage.error(`获取${sensorType}监测点失败`);
			}
		};

		// 初始化获取所有传感器类型的监测点
		const initAllMonitoringPoints = async () => {
			for (const type of sensorTypes) {
				await fetchMonitoringPoints(type);
			}
		};

		// 传感器数据
		const allSensorData = ref<any[]>([]);

		// 获取传感器实时数据
		const fetchSensorRealtimeData = async () => {
			try {
				// 根据选择的传感器类型获取数据
				let response;
				let apiType = '';
				const params: any = { limit: 600 }; // 默认获取最近600条数据

				if (selectedMonitorPoint.value) {
					params.monitoring_point = selectedMonitorPoint.value;
				}

				if (selectedSensorType.value === '动挠度传感器') {
					response = await getVideoDisplacementData(params);
					apiType = '动挠度传感器';
				} else if (selectedSensorType.value === '智能索传感器') {
					response = await getSmartCableData(params);
					apiType = '智能索传感器';
				} else if (selectedSensorType.value === '振弦应变传感器') {
					response = await getStrainSensorData(params);
					apiType = '振弦应变传感器';
				}

				if (response && response.data && Array.isArray(response.data)) {
					allSensorData.value = response.data.map((item: any) => {
						// 确保item包含所需的所有字段
						if (!item || typeof item !== 'object') return null;

						// 根据API类型设置传感器类型
						const sensorType = apiType;

						// 获取监测点
						const monitorPoint = item.monitoring_point || item.point || '';

						// 获取数据值，优先使用统一的data_value字段
                        let value = 0;
                        if (item.data_value !== undefined && Number(item.data_value) !== 0) {
                            value = Number(item.data_value);
                        } else if (apiType === '动挠度传感器' && item.displacement_change !== undefined && Number(item.displacement_change) !== 0) {
                            value = Number(item.displacement_change);
                        } else if (apiType === '智能索传感器') {
                            if (item.cable_force_kn !== undefined && Number(item.cable_force_kn) !== 0) {
                                value = Number(item.cable_force_kn);
                            } else if (item.wavelength !== undefined && Number(item.wavelength) !== 0) {
                                value = Number(item.wavelength);
                            }
                        } else if (apiType === '振弦应变传感器') {
                            if (item.temperature_celsius !== undefined && Number(item.temperature_celsius) !== 0) {
                                value = Number(item.temperature_celsius);
                            } else if (item.Stress_changes !== undefined && Number(item.Stress_changes) !== 0) {
                                value = Number(item.Stress_changes);
                            }
                        } else if (item.value !== undefined && Number(item.value) !== 0) {
                            value = Number(item.value);
                        } else if (item.dataValue !== undefined && Number(item.dataValue) !== 0) {
                            value = Number(item.dataValue);
                        }

						// 获取时间戳
						let timestamp = new Date().toLocaleString();
						if (item.timestamp) {
							timestamp = new Date(item.timestamp).toLocaleString();
						} else if (item.time) {
							timestamp = new Date(item.time).toLocaleString();
						} else if (item.collection_time) {
							timestamp = new Date(item.collection_time).toLocaleString();
						}

						// 获取单位
						const unit = getUnitBySensorType(sensorType,monitorPoint);

						// 获取状态
						const status = getStatusByValue(value, sensorType);

						return {
							sensorType,
							monitorPoint,
							collectionTime: timestamp,
							dataValue: value.toFixed(2),
							unit,
							status
						};
					}).filter(Boolean); // 过滤掉null值
				} else {
					// 如果没有数据或格式不正确，设置为空数组
					allSensorData.value = [];
					ElMessage.info('没有获取到传感器数据');
				}
			} catch (error) {
				console.error('获取传感器实时数据失败:', error);
				ElMessage.error('获取传感器实时数据失败');
			}
		};

		// 根据传感器类型获取单位
		const getUnitBySensorType = (type: string, monitorPoint?: string): string => {
        if (type === '振弦应变传感器' && monitorPoint) {
            if (monitorPoint.endsWith('t')) {
                return '℃';
            } else {
                return 'MPa';
            }
        } else if (type === '智能索传感器' && monitorPoint) {
            if (monitorPoint.includes('波长')) {
                return 'μm';
            } else {
                return 'kN';
            }
        } else {

            return 'mm';
        }
    };

		// 根据数值判断状态
		const getStatusByValue = (value: number, type: string): string => {
			const thresholds: Record<string, number> = {
				'动挠度传感器': 28,
				'智能索传感器': 580,
				'振弦应变传感器': 140
			};
			return value > thresholds[type] ? '异常' : '正常';
		};

		// 计算属性
		const filteredMonitorPoints = computed(() => {
			return selectedSensorType.value ? monitorPoints[selectedSensorType.value] : [];
		});

		const filteredChartMonitorPoints = computed(() => {
			return selectedChartSensor.value ? monitorPoints[selectedChartSensor.value] : [];
		});

		const filteredSensorData = computed(() => {
			return allSensorData.value;
		});

		// 方法
		const handleSensorTypeChange = () => {
			selectedMonitorPoint.value = '';
			fetchSensorRealtimeData();
		};

		const filterSensorData = () => {
			fetchSensorRealtimeData();
		};

		const getStatusTagType = (status: string) => {
			return status === '正常' ? 'success' : 'danger';
		};

		// 折线图
		const sensorLineChart = ref<echarts.ECharts | null>(null);

		const initSensorLineChart = () => {
			if (sensorLineChartRef.value) {
				sensorLineChart.value = echarts.init(sensorLineChartRef.value);
			}
		};

		// 更新折线图
		const updateSensorLineChart = () => {
			if (!sensorLineChart.value) return;
			// 从表格数据中过滤
			const filteredData = allSensorData.value.filter(item => {
				let match = true;
				if (selectedChartSensor.value) {
					match = item.sensorType === selectedChartSensor.value;
				}
				if (selectedChartMonitor.value) {
					match = match && item.monitorPoint === selectedChartMonitor.value;
				}
				return match;
			});
			// 处理数据格式
			const data = filteredData
				.sort((a, b) => new Date(a.collectionTime).getTime() - new Date(b.collectionTime).getTime())
				.map(item => (parseFloat(item.dataValue)));

			const timestamps = filteredData
				.sort((a, b) => new Date(a.collectionTime).getTime() - new Date(b.collectionTime).getTime())
				.map(item => item.collectionTime);

			if (data.length === 0 || timestamps.length === 0) {
				sensorLineChart.value.setOption({
					title: {
						text: '无数据',
						left: 'center'
					},
					xAxis: {
						type: 'category',
						data: ['无数据'],
					},
					yAxis: {
						type: 'value',
						name: getUnitBySensorType(selectedChartSensor.value, selectedChartMonitor.value)
},
					series: [{
						name: '传感器数据',
						type: 'line',
						data: [0],
					}],
				});
				return;
			}

			const option = {
				title: {
					text: selectedChartSensor.value + ' - ' + selectedChartMonitor.value,
					left: 'center',
				},
				tooltip: {
					trigger: 'axis',
					formatter: function (params: any) {
                return `${params[0].axisValue}<br>${params[0].seriesName}: ${params[0].value}${getUnitBySensorType(selectedChartSensor.value, selectedChartMonitor.value)}`;
            }
				},
				legend: {
					data: [selectedChartSensor.value],
					right: 0,
				},
				xAxis: {
					type: 'category',
					data: timestamps,
					axisLabel: {
						rotate: 45,
						formatter: function(value: string) {
							return value.replace('年', '\n年');
						}
					}
				},
				yAxis: {
					type: 'value',
					name: getUnitBySensorType(selectedChartSensor.value, selectedChartMonitor.value)
        },
				series: [{
					name: selectedChartSensor.value,
					type: 'line',
					data: data.map(value => parseFloat(value.toFixed(2))),
					smooth: true, // 平滑曲线
				}],
			};

			sensorLineChart.value.setOption(option, true);
		};

		const handleChartFilterChange = () => {
			updateSensorLineChart();
		};

		// 监听选择器的变化
		watch([selectedChartSensor, selectedChartMonitor], () => {
			updateSensorLineChart();
		});

		// BIMFace 相关代码
		const viewer3D = ref(null);
		const app = ref(null);
		const viewToken = "8b9e65d9f91c4f279165a7d611596353"; // 替换为你的视图Token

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
				position: { x: 40, y: 350, z: 40},
				target: { x: 0, y: 0, z: 0},
				up: { x: 3, y: 1, z:0 },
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

		const failureCallback = (error) => {
			console.error("Failed to initialize BIMFace viewer:", error);
		};

		onMounted(async () => {
			await initAllMonitoringPoints();
			await fetchSensorRealtimeData();
			initSensorLineChart();
			loadBimfaceSDK();
		});

		return {
			sensorLineChartRef,
			domIdRef,
			selectedSensor,
			selectedSensorType,
			selectedMonitorPoint,
			selectedChartSensor,
			selectedChartMonitor,
			sensorTypes,
			filteredMonitorPoints,
			filteredChartMonitorPoints,
			filteredSensorData,
			handleSensorTypeChange,
			filterSensorData,
			getStatusTagType,
			handleChartFilterChange
		};
	},
});
</script>

<style scoped lang="scss">
$homeNavLengh: 8;
$themeColor: #409eff; // 全局主题色

.home-container {
	overflow: hidden;
	padding: 20px;

	.another-item {
		width: 100%;
		height: 900px;
		border-radius: 8px;
		transition: all ease 0.3s;
		padding: 20px;
		overflow: hidden;
		background: var(--el-color-white);
		color: var(--el-text-color-primary);
		border: 1px solid var(--next-border-color-light);
		box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);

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
		}

		.sensor-filter {
			margin-bottom: 20px;
			display: flex;
			align-items: center;
		}
	}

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
		}
	}

	.sensor-selector {
		margin-bottom: 20px;
		display: flex;
		justify-content: flex-end;
		align-items: center;
		gap: 5px;

		.el-select {
			width: 100%;
			max-width: 300px;
			background-color: #f9f9f9;
			border: 1px solid #dcdfe6;
			border-radius: 4px;
			padding: 0 10px;
			transition: all 0.3s ease;

			&:hover {
				border-color: #c0c4cc;
			}

			&:focus {
				border-color: #409eff;
				box-shadow: 0 0 0 2px rgba(64, 158, 255, 0.2);
			}
		}
	}

	.bridge-model {
		img {
			width: 100%;
			height: auto;
			border-radius: 8px;
		}
	}

	.model-fallback {
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		padding: 20px;

		.fallback-content {
			margin-top: 20px;
			width: 100%;
			display: flex;
			flex-direction: column;
			align-items: center;
		}
		
		.static-bridge-image {
			width: 100%;
			max-width: 570px;
			height: 310px;
			margin-bottom: 20px;
			border: 1px solid #dcdfe6;
			border-radius: 4px;
			overflow: hidden;
			
			img {
				width: 100%;
				height: 100%;
				object-fit: cover;
			}
		}
	}
}
</style>