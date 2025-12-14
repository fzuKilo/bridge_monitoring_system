import * as api from './api';
import {
  CreateCrudOptionsProps,
  CreateCrudOptionsRet,
  dict,
  compute,
  UserPageQuery,
  EditReq,
  DelReq,
  AddReq
} from '@fast-crud/fast-crud';
import { dictionary } from '/@/utils/dictionary';
import { successMessage, errorMessage } from '/@/utils/message';
import { auth } from '/@/utils/authFunction';
import { ElMessage } from 'element-plus';
import { ref, reactive } from 'vue';

// 定义全局变量类型
declare global {
  interface Window {
    _currentUploadedFile: File | null;
  }
}

// 初始化全局变量
window._currentUploadedFile = null;

// 扩展CRUD暴露的类型
interface ExtendedCrudExpose {
  tableRef?: {
    refresh: () => void;
  };
  pageContext?: {
    modelRef?: {
      dialogClose: () => void;
    };
  };
  [key: string]: any;
}

export const createCrudOptions = function ({ crudExpose }: CreateCrudOptionsProps): CreateCrudOptionsRet {
  // 格式化文件大小
  function formatFileSize(bytes: number): string {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  }
  
  // 截断文件链接展示
  function truncateUrl(url: string, maxLength: number = 30): string {
    if (!url) return '';
    if (url.length <= maxLength) return url;
    
    // 获取文件名部分
    const parts = url.split('/');
    const fileName = parts[parts.length - 1];
    
    // 如果文件名已经很短，直接返回
    if (fileName.length <= maxLength) return fileName;
    
    // 否则截断文件名
    const ext = fileName.lastIndexOf('.') > 0 ? fileName.substring(fileName.lastIndexOf('.')) : '';
    const name = fileName.substring(0, fileName.lastIndexOf('.') > 0 ? fileName.lastIndexOf('.') : fileName.length);
    
    if (ext) {
      // 保留扩展名，截断文件名部分
      const truncatedName = name.substring(0, maxLength - ext.length - 3) + '...';
      return truncatedName + ext;
    } else {
      // 没有扩展名，直接截断
      return name.substring(0, maxLength - 3) + '...';
    }
  }
  
  interface PageOptions {
    crudOptions: {
      request: {
        pageRequest: (query: any) => Promise<any>;
        addRequest: (options: { form: any }) => Promise<any>;
        editRequest: (options: { form: any }) => Promise<any>;
        delRequest: (options: { row: any }) => Promise<any>;
      };
      form: {
        wrapper: { isFull: boolean };
        display: string;
        labelWidth: string;
        column: number;
        formProps: { class: string; size: string; validateOnRuleChange: boolean };
        beforeSubmit: (context: any) => Promise<boolean>;
        modelValue?: any;
      };
      [key: string]: any;
    }
  }
  
  const page = reactive<PageOptions>({
    crudOptions: {
      request: {
        pageRequest: async (query: any) => await api.GetList(query),
        addRequest: async ({ form }: any) => {
          console.log('开始提交表单', form);
          
          try {
            // 确保有文件被上传
            if (!form.original_file || !(form.original_file instanceof File)) {
              console.error('表单中没有找到有效的文件对象:', form.original_file);
              throw new Error('请选择文件');
            }

            // 创建并清楚地记录FormData构建过程
            const formData = new FormData();
            
            // 添加文件到FormData
            console.log('文件名:', form.original_file.name, '大小:', form.original_file.size, '类型:', form.original_file.type);
            formData.append('original_file', form.original_file);
            
            // 添加其他表单字段
            Object.keys(form).forEach(key => {
              if (key !== 'original_file' && form[key] !== undefined && form[key] !== null) {
                console.log(`添加字段 ${key}:`, form[key]);
                formData.append(key, form[key]);
              }
            });
            
            // 检查项目编码是否存在
            if (!form.project_code) {
              console.error('项目编码不能为空');
              throw new Error('项目编码不能为空');
            }
            
            // 检查FormData内容
            console.log('FormData内容:');
            for (const pair of formData.entries()) {
              console.log(pair[0] + ': ' + (pair[1] instanceof File ? `File(${(pair[1] as File).name})` : pair[1]));
            }
            
            // 提交表单
            console.log('即将提交表单数据');
            const res = await api.AddObj(formData);
            console.log('提交结果:', res);
            
            if (res.code === 2000) {
              ElMessage.success('添加成功');
              const extendedCrudExpose = crudExpose as ExtendedCrudExpose;
              if (extendedCrudExpose.tableRef) {
                extendedCrudExpose.tableRef.refresh();
              }
              if (extendedCrudExpose.pageContext?.modelRef) {
                extendedCrudExpose.pageContext.modelRef.dialogClose();
              }
              return res;
            } else {
              ElMessage.error(res.msg || '添加失败');
              throw new Error(res.msg || '添加失败');
            }
          } catch (error: any) {
            console.error('添加请求出错:', error);
            ElMessage.error(error instanceof Error ? error.message : '添加失败');
            throw error;
          }
        },
        editRequest: async ({ form }: any) => {
          try {
            // 构建FormData对象
            const formData = new FormData();
            
            // 特别处理文件字段
            for (const key in form) {
              if (form[key] instanceof File || (key === 'original_file' && form[key] && typeof form[key] !== 'string')) {
                formData.append(key, form[key]);
              } else if (form[key] !== null && form[key] !== undefined) {
                // 其他字段，包括数字和布尔值需要转成字符串
                formData.append(key, String(form[key]));
              }
            }
            
            const res = await api.UpdateObj(formData);
            successMessage('更新成功');
            return res;
          } catch (error: any) {
            console.error('更新错误:', error);
            errorMessage(error.message || '更新失败');
            throw error;
          }
        },
        delRequest: async ({ row }: any) => await api.DelObj(row.id)
      },
      table: {
        remove: {
          confirmMessage: '确定要删除该档案记录吗？删除后文件不可恢复！'
        },
        stripe: true,
        border: true,
        scroll: { x: 1500 }, // 设置表格水平滚动
        highlightCurrentRow: true,
        size: 'default',
        rowClassName: ({ row }) => {
          return row.is_confidential ? 'confidential-row' : '';
        },
        columnSortable: true,
        columnFilter: true,
      },
      form: {
        wrapper: {
          isFull: true
        },
        display: 'flex', // 设置表单为flex布局
        labelWidth: '120px',
        column: 1, // 设置表单为一列布局
        formProps: {
          class: 'project-archives-form',
          size: 'large', // 增大表单组件尺寸
          validateOnRuleChange: false, // 规则变化不触发验证
        },
        async beforeSubmit(context) {
          console.log('提交前检查表单内容:', context.form, '模式:', context.mode);
          
          // 仅在添加模式下验证文件上传
          if (context.mode === 'add') {
            // 确保有文件被上传
            if (!context.form.original_file) {
              // 尝试从全局变量中获取文件
              if (window._currentUploadedFile) {
                context.form.original_file = window._currentUploadedFile;
                console.log('从全局变量获取到文件:', window._currentUploadedFile.name);
              } else {
                // 尝试从上传组件中获取文件
                try {
                  const uploadRef = context.getComponentRef('original_file');
                  console.log('上传组件引用:', uploadRef);
                  
                  if (uploadRef) {
                    // Element Plus的el-upload组件文件存储在uploadFiles中
                    const uploadFiles = uploadRef.uploadFiles || [];
                    console.log('找到上传文件列表:', uploadFiles);
                    
                    if (uploadFiles.length > 0) {
                      context.form.original_file = uploadFiles[0].raw;
                      console.log('从上传组件获取到文件:', context.form.original_file.name);
                    } else {
                      throw new Error('请选择文件');
                    }
                  } else {
                    console.error('无法找到上传组件引用');
                    throw new Error('请选择文件');
                  }
                } catch (error) {
                  console.error('获取文件过程中出错:', error);
                  throw new Error('请选择文件');
                }
              }
            }
            
            // 确保文件是有效的File对象
            if (!(context.form.original_file instanceof File)) {
              console.error('文件对象类型错误:', typeof context.form.original_file);
              throw new Error('文件格式无效');
            }
            
            // 确保项目编码不为空
            if (!context.form.project_code) {
              throw new Error('项目编码不能为空');
            }
            
            // 如果文档标题为空，尝试从文件名获取
            if (!context.form.document_title && context.form.original_file?.name) {
              const fileName = context.form.original_file.name;
              // 去除扩展名作为标题
              context.form.document_title = fileName.substring(0, fileName.lastIndexOf('.')) || fileName;
            }
          }
          
          console.log('表单验证通过，即将提交:', context.form);
          return true;
        }
      },
      actionbar: {
        buttons: {
          add: {
            show: auth('archive:add')
          }
        }
      },
      rowHandle: {
        width: 240,
        buttons: {
          view: { show: false },
          edit: {
            iconRight: 'Edit',
            show: auth('archive:edit')
          },
          remove: {
            iconRight: 'Delete',
            show: auth('archive:delete')
          },
          custom: {
            text: '下载',
            show: auth('archive:download'),
            click: (context) => api.DownloadFile(context.row.id)
          }
        }
      },
      columns: {
        _index: {
          title: '序号',
          column: { 
            type: 'index', 
            width: '70px',
            align: 'center' 
          }
        },
        project_code: {
          title: '项目编号',
          search: {
            show: true,
            component: {
              name: 'el-input', // 指定搜索组件为输入框
              clearable: true // 输入框可清除
            }
          },
          type: 'input',
          column: {
            width: 100,
            minWidth: 100,
            align: 'center',
            showOverflowTooltip: true
          },
          form: {
            col: { span: 24 }, // 占整行
            rules: [{ required: true, message: '项目编号必填' }]
          }
        },
        document_title: {
          title: '文档标题',
          type: 'input',
          search: {
            show: true,
            component: {
              name: 'el-input',
              clearable: true
            }
          },
          column: {
            width: 300,
            align: 'center',
            showOverflowTooltip: true,
            formatter: (row: any) => {
              return truncateUrl(row.document_title, 20);
            }
          },
          form: {
            col: { span: 24 }, // 占整行
            component: {
              placeholder: '请输入文档标题',
            },
            rules: [{ required: true, message: '文档标题必填' }]
          }
        },
        file_type: {
          title: '文件类型',
          type: 'dict-select',
          dict: dict({
            data: [
              { value: 0, label: '设计图纸' },
              { value: 1, label: '定期巡检报告' },
              { value: 2, label: '监测方案' },
              { value: 3, label: '规范标准' }
            ]
          }),
          column: {
            width: 100,
            align: 'center'
          },
          search: {
            show: true,
            component: {
              name: 'fs-dict-select',
              clearable: true,
              filterable: true,
              props: {
                value: 'value',
                label: 'label'
              }
            }
          },
          form: {
            col: { span: 12 }, // 占半行
            component: {
              name: 'fs-dict-select',
              clearable: true,
              filterable: true,
              props: {
                value: 'value',
                label: 'label'
              }
            },
            rules: [{ required: true, message: '请选择文件类型' }]
          }
        },
        version: {
          title: '版本号',
          type: 'input',
          column: {
            width: 80,
            align: 'center'
          },
          form: {
            col: { span: 12 }, // 占半行
            defaultValue: '1.0.0',
            rules: [{ pattern: /^\d+\.\d+\.\d+$/, message: '版本号格式x.y.z' }]
          }
        },
        is_confidential: {
          title: '保密文件',
          type: 'dict-switch',
          column: {
            width: 120,
            align: 'center',
            component: {
              name: 'fs-dict-switch',
              props: {
                activeText: '是',
                inactiveText: '否',
                activeValue: true,
                inactiveValue: false
              }
            }
          },
          form: {
            col: { span: 12 },
            value: false,
            component: {
              name: 'el-switch',
              props: {
                activeText: '是',
                inactiveText: '否',
                activeValue: true,
                inactiveValue: false
              }
            }
          }
        },
        create_datetime: {
          title: '创建时间',
          type: 'datetime',
          column: {
            width: 160,
            align: 'center',
            sortable: true
          },
          form: {
            show: false
          }
        },
        file_url: {
          title: '文件链接',
          search: {
            show: false
          },
          type: 'text',
          column: {
            width: 160,
            align: 'left',
            showOverflowTooltip: true,
            formatter: (row: any) => {
              // 只有在列宽不足时才截断
              if (row.document_title.length > 300) {
                return truncateUrl(row.document_title, 20);
              }
              return row.document_title; // 否则显示完整内容
            }
          },
          form: {
            show: false
          }
        },
        original_file: {
          title: '上传文件',
          type: 'file-uploader',
          column: {
            show: false
          },
          form: {
            col: { span: 24 }, // 占整行
            component: {
              name: 'el-upload',
              props: {
                drag: true,
                action: '#',
                'auto-upload': false,
                limit: 1,
                'http-request': () => {},
                accept: '.doc,.docx,.xls,.xlsx,.pdf,.jpg,.png,.zip,.rar,.txt',
                onChange: (uploadFile: any) => {
                  console.log('文件变更事件触发:', uploadFile);
                  // 在上传文件时，直接更新表单对象
                  if (uploadFile && uploadFile.raw) {
                    // 直接把文件对象赋值到全局变量中
                    window._currentUploadedFile = uploadFile.raw;
                    console.log('文件已在change事件中更新:', uploadFile.raw.name);
                    return uploadFile.raw;
                  }
                }
              },
              slots: {
                default: (scope: any) => {
                  return (<div>
                    <i class="el-icon-upload"></i>
                    <div class="el-upload__text">
                      将文件拖到此处，或<em>点击上传</em>
                    </div>
                  </div>)
                },
                tip: () => {
                  return (<div class="el-upload__tip">只能上传常用文档格式，且不超过50MB</div>)
                }
              }
            },
            helper: "支持常见文档格式",
            rules: [{
              validator: (rule: any, value: any, callback: any) => {
                // 如果表单中已经有文件对象，或者全局变量中有文件对象，则验证通过
                if (value instanceof File || window._currentUploadedFile) {
                  callback();
                } else {
                  // 尝试从upload组件获取文件
                  try {
                    // 这里可能需要使用组件引用，但在validator中无法获取
                    // 所以主要依靠全局变量和表单值
                    callback(new Error('请选择文件'));
                  } catch (error) {
                    callback(new Error('请选择文件'));
                  }
                }
              },
              required: true,
              trigger: 'change'
            }]
          }
        },
        md5sum: {
          title: '文件指纹',
          column: { show: false },
          form: { show: false }
        },
        mime_type: {
          title: '文件类型',
          column: { show: false },
          form: { show: false }
        },
        effective_date: {
          title: '生效日期',
          type: 'date',
          column: {
            width: 120,
            align: 'center',
            sortable: true
          },
          form: {
            col: { span: 12 }, // 占半行
            component: {
              name: 'el-date-picker',
              props: {
                type: 'date',
                valueFormat: 'YYYY-MM-DD',
                placeholder: '请选择生效日期'
              }
            },
            value: new Date().toISOString().slice(0, 10), // 设置默认值为当前日期，格式为YYYY-MM-DD
            rules: [{ required: true, message: '生效日期必填' }]
          }
        }
      }
    }
  });

  return page;
};