import { request } from '/@/utils/service';

// 获取视频位移计数据
export function getVideoDisplacementData(params?: {
  monitoring_point?: string;
  timestamp__gte?: string; // 大于等于某个时间
  timestamp__lte?: string; // 小于等于某个时间
  limit?: number;         // 限制返回数量
  [key: string]: any;
}) {
  return request({
    url: '/api/system/monitoring/video_displacement/',
    method: 'get',
    params
  });
}

// 获取振弦应变传感器数据
export function getStrainSensorData(params?: {
  monitoring_point?: string;
  timestamp__gte?: string;
  timestamp__lte?: string;
  limit?: number;
  [key: string]: any;
}) {
  return request({
    url: '/api/system/monitoring/strain_sensor/',
    method: 'get',
    params
  });
}

// 获取智能索传感器数据
export function getSmartCableData(params?: {
  monitoring_point?: string;
  timestamp__gte?: string;
  timestamp__lte?: string;
  limit?: number;
  [key: string]: any;
}) {
  return request({
    url: '/api/system/monitoring/smart_cable/',
    method: 'get',
    params
  });
}

// 获取传感器监测点选项
export function getMonitoringPoints(sensorType: '动挠度传感器' | '智能索传感器' | '振弦应变传感器') {
  const apiMap = {
    '动挠度传感器': '/api/system/monitoring/video_displacement/',
    '智能索传感器': '/api/system/monitoring/smart_cable/',
    '振弦应变传感器': '/api/system/monitoring/strain_sensor/'
  };
  
  return request({
    url: apiMap[sensorType],
    method: 'get',
    params: {
      limit: 20,
    }
  });
}

// 获取传感器实时数据
export function getSensorRealtimeData(params?: {
  sensor_type?: '动挠度传感器' | '智能索传感器' | '振弦应变传感器' | string;
  monitoring_point?: string;
  limit?: number;
  [key: string]: any;
}) {
  const { sensor_type, ...restParams } = params || {};
  
  // 根据传感器类型选择不同的API
  let url = '';
  if (sensor_type === '动挠度传感器') {
    url = '/api/system/monitoring/video_displacement/';
  } else if (sensor_type === '智能索传感器') {
    url = '/api/system/monitoring/smart_cable/';
  } else if (sensor_type === '振弦应变传感器') {
    url = '/api/system/monitoring/strain_sensor/';
  } else {
    // 默认返回动挠度传感器数据
    url = '/api/system/monitoring/video_displacement/';
  }
  
  return request({
    url,
    method: 'get',
    params: restParams
  });
} 