import { request } from '/@/utils/service';
import { PageQuery, AddReq, DelReq, EditReq, InfoReq } from '@fast-crud/fast-crud';

// api.ts
export function GetProjectInfo(query: PageQuery) {
  return request({
    url: '/api/system/project/1/project_info/',
    method: 'get'
  });
}

export function UpdateProjectInfo(data: any) {
  return request({
    url: '/api/system/project/1/update_project_info/',
    method: 'put',
    data
  });
}
// 获取设备类型选项
export const getDeviceTypes = () => {
  return request({
    url: '/api/system/sensortype/',
    method: 'get'
  });
};

// 获取监测点选项
export const getMonitoringPoints = () => {
  return request({
    url: '/api/system/sensor/',
    method: 'get'
  });
};

// 获取基于传感器类型的监测点
export const getMonitoringPointsBySensorType = (sensorTypeId: number | string) => {
  return request({
    url: `/api/system/Statisticalreport/get_monitoring_points_by_sensortype/`,
    method: 'get',
    params: {
      sensortype_id: sensorTypeId
    }
  });
};

// 获取统计时间选项，这里使用统计报表中的统计时间作为选项
export const getStatisticalTimes = () => {
  return request({
    url: '/api/system/Statisticalreport/',
    method: 'get',
    params: {
      limit: 100, // 限制返回数量
      ordering: '-statistical_time' // 按时间倒序排列
    }
  });
};

// 获取统计报表数据
export const getStatisticalReportData = (params: {
  device_type?: number | string;
  monitoring_point?: number | string;
  statistical_time?: string;
  start_date?: string;
  end_date?: string;
  [key: string]: any;
}) => {
  // 创建新的参数对象
  const apiParams = { ...params };
  
  // 如果有开始日期和结束日期，转换为statistical_time__range格式
  if (params.start_date && params.end_date) {
    apiParams.statistical_time__range = `${params.start_date},${params.end_date}`;
    // 删除原始参数，避免重复
    delete apiParams.start_date;
    delete apiParams.end_date;
    console.log('转换日期参数为:', apiParams.statistical_time__range);
  }
  
  console.log('请求统计报表数据，参数:', apiParams);
  
  return request({
    url: '/api/system/Statisticalreport/',
    method: 'get',
    params: apiParams
  }).then((response: any) => {
    console.log('API响应:', response);
    return response;
  }).catch((error: any) => {
    console.error('API请求失败:', error);
    throw error;
  });
};
/***
 * 获取图片
 */
export function getimage() {
	return request<string>({
		url: 'api/system/file/1/',
		method: 'get',
	});
}
