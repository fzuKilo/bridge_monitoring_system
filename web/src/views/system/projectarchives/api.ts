import { request } from '/@/utils/service';
import { PageQuery, AddReq, DelReq, EditReq, InfoReq } from '@fast-crud/fast-crud';
import { ElMessage } from 'element-plus';
import { Session } from '/@/utils/storage';
export const apiPrefix = '/api/system/ProjectArchives/';

// 检查并确保认证信息存在
function checkAuthToken() {
  const token = Session.get('token');
  if (!token) {
    console.error('认证token不存在，请重新登录');
    ElMessage.error('您的登录已过期，请重新登录');
    return false;
  }
  return true;
}

/**
 * 获取项目档案列表
 */
export function GetList(query: PageQuery) {
  if (!checkAuthToken()) {
    return Promise.reject(new Error('认证token不存在，请重新登录'));
  }

  // 添加时间戳参数防止缓存
  const timestamp = new Date().getTime();
  
  return request({
    url: `${apiPrefix}?t=${timestamp}`,
    method: 'get',
    params: query,
  });
}

/**
 * 获取单个项目档案详情
 */
export function GetObj(id: InfoReq) {
  if (!checkAuthToken()) {
    return Promise.reject(new Error('认证token不存在，请重新登录'));
  }

  return request({
    url: apiPrefix + id + '/',
    method: 'get',
  });
}

/**
 * 添加项目档案
 */
export function AddObj(obj: AddReq) {
  if (!checkAuthToken()) {
    return Promise.reject(new Error('认证token不存在，请重新登录'));
  }
  
  // 判断obj是否已经是FormData，如果不是，则转换成FormData
  let formData: FormData;
  if (obj instanceof FormData) {
    formData = obj;
  } else {
    formData = new FormData();
    for (const key in obj) {
      // 如果是文件对象，需要特殊处理
      if (obj[key] instanceof File) {
        formData.append(key, obj[key]);
      } else if (obj[key] !== null && obj[key] !== undefined) {
        formData.append(key, obj[key]);
      }
    }
  }
  
  // 添加时间戳参数防止缓存
  const timestamp = new Date().getTime();
  
  console.log('发送档案添加请求:', apiPrefix);
  
  return request({
    url: `${apiPrefix}?t=${timestamp}`,
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data', // 文件上传需要修改内容类型
      'Cache-Control': 'no-cache', // 添加缓存控制头
      'Pragma': 'no-cache'
    }
  }).catch((error: unknown) => {
    console.error('档案添加请求失败:', error);
    throw error;
  });
}

/**
 * 更新项目档案
 */
export function UpdateObj(obj: EditReq) {
  // 判断obj是否已经是FormData，如果不是，则转换成FormData
  let formData: FormData;
  if (obj instanceof FormData) {
    formData = obj;
  } else {
    formData = new FormData();
    for (const key in obj) {
      // 如果是文件对象，需要特殊处理
      if (obj[key] instanceof File) {
        formData.append(key, obj[key]);
      } else if (obj[key] !== null && obj[key] !== undefined) {
        formData.append(key, obj[key]);
      }
    }
  }
  
  // 添加时间戳参数防止缓存
  const timestamp = new Date().getTime();
  
  return request({
    url: `${apiPrefix}${obj.id}/?t=${timestamp}`,
    method: 'put',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data', // 更新可能包含文件
      'Cache-Control': 'no-cache', // 添加缓存控制头
      'Pragma': 'no-cache'
    }
  });
}

/**
 * 删除项目档案
 */
export function DelObj(id: DelReq) {
  return request({
    url: apiPrefix + id + '/',
    method: 'delete',
  });
}

/**
 * 文件下载
 */
export function DownloadFile(id: any) {
  // 创建一个新窗口下载文件
  const timestamp = new Date().getTime();
  window.open(`${apiPrefix}${id}/download/?t=${timestamp}`, '_blank');
  return Promise.resolve(); // 返回一个已解决的Promise
}

/**
 * 批量导入
 */
export function ImportData(params: any) {
  return request({
    url: apiPrefix + 'import_data/',
    method: 'post',
    data: params,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  });
}

/**
 * 获取最近文件
 */
export function GetRecent() {
  const timestamp = new Date().getTime();
  return request({
    url: `${apiPrefix}recent/?t=${timestamp}`,
    method: 'get'
  });
}

/**
 * 导出数据
 */
export function ExportData(params: any) {
  // 创建一个新窗口导出数据
  const query = new URLSearchParams();
  if (params) {
    Object.keys(params).forEach(key => {
      if (params[key] !== undefined && params[key] !== null) {
        query.append(key, params[key]);
      }
    });
  }
  
  // 添加时间戳参数防止缓存
  query.append('t', new Date().getTime().toString());
  
  window.open(`${apiPrefix}export_data/?${query.toString()}`, '_blank');
  return Promise.resolve(); // 返回一个已解决的Promise
}

/**
 * 文件上传（单独上传接口）
 */
export function UploadFile(data: FormData) {
  const timestamp = new Date().getTime();
  return request({
    url: `${apiPrefix}upload/?t=${timestamp}`,
    method: 'post',
    data: data,
    headers: {
      'Content-Type': 'multipart/form-data',
      'Cache-Control': 'no-cache',
      'Pragma': 'no-cache'
    }
  });
}

/**
 * 获取项目列表
 */
export function GetProjects() {
  if (!checkAuthToken()) {
    return Promise.reject(new Error('认证token不存在，请重新登录'));
  }

  return request({
    url: '/api/project/list/',
    method: 'get'
  });
}

/**
 * 获取档案统计数据
 */
export function GetStats() {
  if (!checkAuthToken()) {
    return Promise.reject(new Error('认证token不存在，请重新登录'));
  }

  const timestamp = new Date().getTime();
  return request({
    url: `${apiPrefix}stats/?t=${timestamp}`,
    method: 'get'
  });
}