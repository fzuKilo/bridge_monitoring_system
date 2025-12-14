// src/api/system/sensor.ts
import * as api from './api';
import {
    dict,
    UserPageQuery,
    AddReq,
    DelReq,
    EditReq,
    compute,
    CreateCrudOptionsProps,
    CreateCrudOptionsRet
} from '@fast-crud/fast-crud';
import { request } from '/@/utils/service';
import { dictionary } from '/@/utils/dictionary';
import { successMessage } from '/@/utils/message';
import { auth } from '/@/utils/authFunction';
import { commonCrudConfig } from "/@/utils/commonCrud";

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
        return await api.exportData(query)
    }

    return {
        crudOptions: {
            request: {
                pageRequest,
                addRequest,
                editRequest,
                delRequest,
            },
            table: {
                remove: {
                    confirmMessage: '确定删除该传感器？',
                },
            },
            actionbar: {
                buttons: {
                    add: {
                        show: auth('sensor:Create')
                    },
                  export: {
                        text: "导出",//按钮文字
                        title: "导出",//鼠标停留显示的信息
                        show: auth('sensor:Export'),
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
                        show: auth('sensor:Update'),
                    },
                    remove: {
                        iconRight: 'Delete',
                        type: 'text',
                        show: auth('sensor:Delete'),
                    }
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
                },sensortype: {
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
                },
                point: {
                    title: '监测点',
                    search: {
                        show: true,
                    },
                    type: 'number',
                    form: {
                        rules: [
                            { required: true, message: '监测点必填项' },
                            { type: 'number', min: 1, message: '必须大于0' }
                        ],
                        component: {
                            placeholder: '请输入监测点编号',
                        }
                    }
                },
                unit: {
                    title: '单位',
                    search: {
                        show: true,
                    },
                    type: 'input',
                    form: {
                        rules: [
                            { required: true, message: '单位必填项' },
                            { max: 64, message: '最多64个字符' }
                        ],
                        component: {
                            placeholder: '请输入单位',
                        }
                    }
                },
                time: {
                    title: '安装时间', search: {
                        show: true,
                    },
                    type: 'date',
                    form: {
                        component: {
                            type: 'date',
                            valueFormat: 'YYYY-MM-DD'
                        },
                        rules: [
                            { required: true, message: '请选择安装时间' }
                        ]
                    }
                },
                state: {
                    title: '设备状态',
                    search: {
                        show: true,
                    },
                    type: 'dict-select',
                    dict: dict({
                        data: [
                            { value: 0, label: '正常', color: 'success' },
                            { value: 1, label: '异常', color: 'danger' }
                        ]
                    }),
                    form: {
                        value: 0,
                        component: {
                            placeholder: '请选择设备状态',
                        }
                    }
                },

                ...commonCrudConfig()
            }
        }
    };
};