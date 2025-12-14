import { request } from '/@/utils/service';
import { PageQuery, AddReq, DelReq, EditReq, InfoReq } from '@fast-crud/fast-crud';
// api.ts
export function GetProjectInfo(query: PageQuery) {
  return request({
    url: '/api/system/project/1/project_info/', // 修改为包含ID的路径
    method: 'get'
  });
}

export function UpdateProjectInfo(data: any) {
  return request({
    url: '/api/system/project/1/update_project_info/', // 修改为包含ID的路径
    method: 'put',
    data
  });
}

/**
 * 上传图片
 * @param data 表单数据
 * @param noRedirect 是否禁止自动跳转（默认为false，允许跳转）
 */
export function uploadAvatar(data: AddReq, noRedirect: boolean = false) {
	return request({
		url: 'api/system/file/',
		method: 'post',
		data: data,
		headers: {
			'Content-Type': 'multipart/form-data',
		},
		params: noRedirect ? { noRedirect: 'true' } : {}
	});
}
