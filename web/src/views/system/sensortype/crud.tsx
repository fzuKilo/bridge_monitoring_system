import { CreateCrudOptionsProps, CreateCrudOptionsRet, AddReq, DelReq, EditReq, dict, compute } from '@fast-crud/fast-crud';
import * as api from './api';
import { dictionary } from '/@/utils/dictionary';
import { successMessage } from '../../../utils/message';
import { auth } from '/@/utils/authFunction';

export const createCrudOptions = function ({ crudExpose, context }: CreateCrudOptionsProps): CreateCrudOptionsRet {
  const pageRequest = async (query: any) => {
    return await api.GetList(query);
  };
  const editRequest = async ({ form, row }: EditReq) => {
    form.id = row.id;
    return await api.UpdateObj(form);
  };
  const delRequest = async ({ row }: DelReq) => {
    return await api.DelObj(row.id);
  };
  const addRequest = async ({ form }: AddReq) => {
    return await api.AddObj(form);
  };

  return {
    crudOptions: {
      request: {
        pageRequest,
        addRequest,
        editRequest,
        delRequest,
      },
      pagination: {
        show: true,
      },
       actionbar: {
                buttons: {
                    add: {
                        show: auth('sensortype:Create')
                    },
                export: {
                        text: "导出",//按钮文字
                        title: "导出",//鼠标停留显示的信息
                        show: auth('sensortype:Export'),
                    }

                }
            },
            rowHandle: {
                fixed: 'right',
                width: 160,
                buttons: {
                    view: {
                        show: false,
                    },
                    edit: {
                        iconRight: 'Edit',
                        type: 'text',
                        show: auth('sensortype:Update'),
                    },
                    remove: {
                        iconRight: 'Delete',
                        type: 'text',
                        show: auth('sensortype:Delete'),
                    }
                },
            },
      form: {
        col: { span: 24 },
        labelWidth: '120px',
        wrapper: {
          is: 'el-dialog',
          width: '700px',
        },
      },
      columns: {
        _index: {
          title: '序号',
          form: { show: false },
          column: {
            type: 'index',
            align: 'center',
            width: '70px',
            columnSetDisabled: true,
          },
        },
        id: {
          title: 'ID',
          column: { show: false },
          search: { show: false },
          form: { show: false },
        },
        name: {
          title: '传感器类型',
          search: { show: true },
          column: {
            minWidth: 120,
            sortable: 'custom',
          },
          form: {
            rules: [{ required: true, message: '类型名称必填' }],
            component: {
              placeholder: '请输入传感器类型名称',
            },
          },
        },
        point: {
          title: '类型编码',
          search: { show: true },
          column: {
            minWidth: 100,
            sortable: 'custom',
          },
          form: {
            rules: [
              { required: true, message: '类型编码必填' },
              { pattern: /^\d+$/, message: '必须为数字' }
            ],
            component: {
              placeholder: '请输入唯一类型编码',
            },
          },
        },
        up: {
          title: '阈值上限',
          search: { show: false },
          column: {
            minWidth: 100,
          },
          form: {
            rules: [
              { required: true, message: '上限必填' },
              { validator: (form: any) => form.up > form.down, message: '上限必须大于下限' }
            ],
            component: {
              type: 'number',
              placeholder: '请输入测量上限值',
            },
          },
        },
        down: {
          title: '阈值下限',
          search: { show: false },
          column: {
            minWidth: 100,
          },
          form: {
            rules: [
              { required: true, message: '下限必填' },
              { validator: (form: any) => form.down < form.up, message: '下限必须小于上限' }
            ],
            component: {
              type: 'number',
              placeholder: '请输入测量下限值',
            },
          },
        },
        unit: {
          title: '单位',
          search: { show: true },
          column: {
            minWidth: 80,
          },
          form: {
            rules: [{ required: true, message: '单位必填' }],
            component: {
              placeholder: '请输入测量单位',
            },
          },
        },
        transmission: {
          title: '传输方式',
          search: { show: true },
          column: {
            minWidth: 120,
          },
          form: {
            component: {
              placeholder: '请输入传输方式',
            },
          },
        },
        maintenance: {
          title: '维护单位',
          search: { show: true },
          column: {
            minWidth: 150,
          },
          form: {
            component: {
              placeholder: '请输入维护单位名称',
            },
          },
        },
//         parameter: {
//           title: '产品参数',
//           column: {
//             show: false,
//           },
//           form: {
//             component: {
//               name: 'code-editor',
//               language: 'json',
//               height: 200,
//               placeholder: '请输入JSON格式参数',
//             },
//             rules: [
//               {
//                 validator: (context: any) => {
//                   try {
//                     JSON.parse(context.form.parameter);
//                     return true;
//                   } catch (e) {
//                     return false;
//                   }
//                 },
//                 message: '必须是合法的JSON格式'
//               }
//             ]
//           },
//         },
      },
    },
  };
};