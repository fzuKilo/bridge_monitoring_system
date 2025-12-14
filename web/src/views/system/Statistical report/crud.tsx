import * as api from './api';
import {
  dict,
  compute,
  CreateCrudOptionsProps,
  CreateCrudOptionsRet,
  UserPageQuery,
  AddReq,
  EditReq,
  DelReq
} from '@fast-crud/fast-crud';
import { request } from '/@/utils/service';
import { dictionary } from '/@/utils/dictionary';
import { successMessage } from '/@/utils/message';
import { auth } from '/@/utils/authFunction';
import { ElMessageBox } from 'element-plus';
import { commonCrudConfig } from "/@/utils/commonCrud";
import { getBaseURL } from '/@/utils/baseUrl';



export const createCrudOptions = function ({ crudExpose }: CreateCrudOptionsProps): CreateCrudOptionsRet {
  const pageRequest = async (query: UserPageQuery) => {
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
  const exportRequest = async (query: UserPageQuery) => {
    return await api.exportData(query);
  };

  return {
    crudOptions: {
      request: {
        pageRequest,
        addRequest,
        editRequest,
        delRequest,
      },
      actionbar: {
        buttons: {
          add: {
            show: auth('statisticalreport:Create')
          },
          export: {
            show: auth('statisticalreport:Export'),
            click: () => {
              // 调用导出功能
              exportRequest({});
            }
          }
        }
      },
      rowHandle: {
        fixed: 'right',
        width: 200,
        buttons: {
          view: {
            show: false,
          },
          edit: {
            iconRight: 'Edit',
            type: 'text',
            show: auth('statisticalreport:Update'),
          },
          remove: {
            iconRight: 'Delete',
            type: 'text',
            show: auth('statisticalreport:Delete'),
          }
        }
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
       device_type: {
                    title: '传感器类型',search: {
                        show: true,
                    },
                    type: 'dict-select',
                    dict: dict({
                        url: '/api/system/sensortype/',
                        value: 'id',
                        label: 'name',
                    }),
                    form: {
                        rules: [
                            { required: true, message: '必须选择传感器类型' }
                        ],
                        component: {
                            placeholder: '请选择传感器类型',
                            props: {
                                filterable: true
                            }
                        }
                    }
                },        monitoring_point: {
                    title: '监测点',search: {
                        show: true,
                    },
                    type: 'dict-select',
                    dict: dict({
                        url: '/api/system/sensor/',
                        value: 'id',
                        label: 'point',
                    }),
                    form: {
                        rules: [
                            { required: true, message: '必须选择传感器类型' }
                        ],
                        component: {
                            placeholder: '请选择传感器类型',
                            props: {
                                filterable: true
                            }
                        }
                    }
                },

        mean_value: {
          title: '均值',
          type: 'number',
          column: {
            minWidth: 120
          },
          form: {
            rules: [
              { required: true, message: '请输入均值' },
              { type: 'number', message: '必须为数字值' }
            ],
            component: {
              placeholder: '请输入均值',
              step: 0.01,
              precision: 2
            }
          }
        },
        variance: {
          title: '方差',
          type: 'number',
          column: {
            minWidth: 120

          },
          form: {
            rules: [
              { required: true, message: '请输入方差' },
              { type: 'number', message: '必须为数字值' }
            ],
            component: {
              placeholder: '请输入方差',
              step: 0.01,
              precision: 2
            }
          }
        },
        statistical_time: {
          title: '统计时间',
          search: {
            show: true,
            component: {
              name: 'el-date-picker',
              type: 'date',
              valueFormat: 'YYYY-MM-DD'
            }
          },
          type: 'date',
          column: {
            minWidth: 120,
            formatter: ({ value }) => {
              return value ? new Date(value).toLocaleDateString() : '';
            }
          },
          form: {
            rules: [{ required: true, message: '请选择统计时间' }],
            component: {
              placeholder: '请选择统计时间',
              valueFormat: 'YYYY-MM-DD'
            }
          }
        },
        remark: {
          title: '备注',
          type: 'textarea',
          column: {
            minWidth: 200,
            showOverflowTooltip: true
          },
          form: {
            component: {
              placeholder: '请输入备注',
              maxlength: 200,
              showWordLimit: true,
              type: 'textarea',
              rows: 3
            }
          }
        },
        ...commonCrudConfig()
      }
    }
  };
};