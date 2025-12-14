// import * as api from './api';
// import {
//     dict,
//     UserPageQuery,
//     AddReq,
//     DelReq,
//     EditReq,
//     compute,
//     CreateCrudOptionsProps,
//     CreateCrudOptionsRet
// } from '@fast-crud/fast-crud';
// import { successMessage } from '/@/utils/message';
// import { auth } from '/@/utils/authFunction';
//
// export const createCrudOptions = function ({ crudExpose }: CreateCrudOptionsProps): CreateCrudOptionsRet {
//     const pageRequest = async (query: UserPageQuery) => {
//         return await api.GetList(query);
//     };
//     const editRequest = async ({ form, row }: EditReq) => {
//         form.id = row.id;
//         return await api.UpdateObj(form);
//     };
//     const delRequest = async ({ row }: DelReq) => {
//         return await api.DelObj(row.id);
//     };
//     const addRequest = async ({ form }: AddReq) => {
//         return await api.AddObj(form);
//     };
//
//     return {
//         crudOptions: {
//             table: {
//                 remove: {
//                     confirmMessage: '是否删除该阈值配置？',
//                 },
//             },
//             request: {
//                 pageRequest,
//                 addRequest,
//                 editRequest,
//                 delRequest,
//             },
//             actionbar: {
//                 buttons: {
//                   export: {
//                     text: "导出",
//                     title: "导出",
//                     show: auth('threshold:Export'),
//
//                     }
//                   }
//
//               },
//             rowHandle: {
//                 fixed: 'right',
//                 width: 160, // 添加逗号
//                 buttons: {
//                     view: {
//                         show: false,
//                     },
//                     edit: {
//                         iconRight: 'Edit',
//                         type: 'text',
//                         show: auth('threshold:Update'),
//                     },
//                     remove: {
//                         iconRight: 'Delete',
//                         type: 'text',
//                         show: auth('threshold:Delete'),
//                     }
//                 },
//             },
//                         columns: {
//                 _index: {
//                     title: '序号',
//                     form: { show: false },
//                     column: {
//                         type: 'index',
//                         align: 'center',
//                         width: '70px',
//                         columnSetDisabled: true,
//                     },
//                 },
//                 sensortype: {
//                     title: '传感器类型',
//                     type: 'dict-select',
//                     dict: dict({
//                         url: '/api/system/sensortype/',
//                         value: 'id', // 根据实际需求可改为'point'
//                         label: 'name',
//                         cache: true
//                     }),
//                     search: { //
//                             show: true,
//                             component: {
//                                 props: {
//                                     filterable: true,
//                                     clearable: true
//                                 },
//                                 placeholder: '选择传感器类型'
//                             }
//                         },
//                     column: {
//                         minWidth: 200,
//                         formatter({ value, row }) {
//                             return row.sensortype_name || '-';
//                         }
//                     },
//                     form: {
//                         rules: [{ required: true, message: '请选择传感器类型' }],
//                         component: {
//                             props: {
//                                 filterable: true,
//                                 clearable: true
//                             },
//                             placeholder: '请选择传感器类型'
//                         }
//                     }
//                 },
//                 point: {
//                     title: '测点编码',
//                     search: { show: true },
//                     type: 'number',
//                     column: {
//                         minWidth: 120,
//                         sortable: true
//                     },
//                     form: {
//                         rules: [
//                             { required: true, message: '测点编码必填' },
//                             { pattern: /^\d+$/, message: '必须为数字' }
//                         ],
//                         component: {
//                             placeholder: '请输入测点编码'
//                         }
//                     }
//                 },
//                 oneup: {
//                     title: '一级阈值上限',
//                     type: 'number',
//                     column: { minWidth: 100 },
//                     form: {
//                         rules: [
//                             { required: true, message: '必填项' },
//                         ],
//                         component: {
//                             placeholder: '请输入一级阈值上限值'
//                         }
//                     }
//                 },
//                 onedown: {
//                     title: '一级阈值下限',
//                     type: 'number',
//                     column: { minWidth: 100 },
//                     form: {
//                         rules: [
//                             { required: true, message: '必填项' },
//                         ],
//                         component: {
//                             placeholder: '请输入一级阈值下限值'
//                         }
//                     }
//                 },
//                 twoup: {
//                     title: '二级阈值上限',
//                     type: 'number',
//                     column: { minWidth: 100 },
//                     form: {
//                         rules: [
//                             { required: true, message: '必填项' },
//                         ],
//                         component: {
//                             placeholder: '请输入二级阈值上限值'
//                         }
//                     }
//                 },
//                 twodown: {
//                     title: '二级阈值下限',
//                     type: 'number',
//                     column: { minWidth: 100 },
//                     form: {
//                         rules: [
//                             { required: true, message: '必填项' },
//                         ],
//                         component: {
//                             placeholder: '请输入二级阈值下限值'
//                         }
//                     }
//                 },
//                 threeup: {
//                     title: '三级阈值上限',
//                     type: 'number',
//                     column: { minWidth: 100 },
//                     form: {
//                         rules: [
//                             { required: true, message: '必填项' },
//                         ],
//                         component: {
//                             placeholder: '请输入三级阈值上限值'
//                         }
//                     }
//                 },
//                 threedown: {
//                     title: '三级阈值下限',
//                     type: 'number',
//                     column: { minWidth: 100 },
//                     form: {
//                         rules: [
//                             { required: true, message: '必填项' },
//                         ],
//                         component: {
//                             placeholder: '请输入三级阈值下限值'
//                         }
//                     }
//                 },
//                 theory: {
//                     title: '理论值',
//                     type: 'number',
//                     column: { minWidth: 100 },
//                     form: {
//                         component: {
//                             placeholder: '请输入理论值'
//                         }
//                     }
//                 },
//                 experiment: {
//                     title: '实验值',
//                     type: 'number',
//                     column: { minWidth: 100 },
//                     form: {
//                         component: {
//                             placeholder: '请输入实验值'
//                         }
//                     }
//                 }
//             }
//         }
//     };
// };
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
import { successMessage } from '/@/utils/message';
import { auth } from '/@/utils/authFunction';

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

    return {
        crudOptions: {
            table: {
                remove: {
                    confirmMessage: '是否删除该阈值配置？',
                },
            },
            request: {
                pageRequest,
                addRequest,
                editRequest,
                delRequest,
            },
            actionbar: {
                buttons: {
                    import: {
                        text: "导入",
                        show: auth('threshold:Import'),
                        click() {
                            crudExpose.openImportDialog({
                                // 导入配置
                                title: '阈值导入',
                                url: '/api/system/threshold/import_data/',
                                templateUrl: '/api/system/threshold/export_template/',
                                // 字段匹配说明
                                columns: [
                                    { label: '传感器类型', prop: 'sensortype', required: true },
                                    { label: '测点编码', prop: 'point', required: true },
                                    { label: '一级上限', prop: 'oneup', required: true },
                                    { label: '一级下限', prop: 'onedown', required: true },
                                    { label: '二级上限', prop: 'twoup', required: true },
                                    { label: '二级下限', prop: 'twodown', required: true },
                                    { label: '三级上限', prop: 'threeup', required: true },
                                    { label: '三级下限', prop: 'threedown', required: true },
                                    { label: '理论值', prop: 'theory' },
                                    { label: '实验值', prop: 'experiment' }
                                ]
                            });
                        }
                    },
                    export: {
                        text: "导出",
                        title: "导出",
                        show: auth('threshold:Export'),
                        click() {
                            crudExpose.exportData({
                                url: '/api/system/threshold/export_data/',
                                filename: '阈值数据导出',
                                columnNames: {
                                    sensortype: '传感器类型',
                                    point: '测点编码',
                                    oneup: '一级上限',
                                    onedown: '一级下限',
                                    twoup: '二级上限',
                                    twodown: '二级下限',
                                    threeup: '三级上限',
                                    threedown: '三级下限',
                                    theory: '理论值',
                                    experiment: '实验值'
                                }
                            });
                        }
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
                        show: auth('threshold:Update'),
                    },
                    remove: {
                        iconRight: 'Delete',
                        type: 'text',
                        show: auth('threshold:Delete'),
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
                },
                sensortype: {
                    title: '传感器类型',
                    type: 'dict-select',
                    dict: dict({
                        url: '/api/system/sensortype/sensor_options',
                        value: 'point', // 根据后端修改为使用测点编码匹配
                        label: 'name',
                        cache: true,
                        getData: (url: string, dict: any) => {
                            return api.GetSensortypeOptions().then(res => res.data);
                        }
                    }),
                    search: {
                        show: true,
                        component: {
                            props: {
                                filterable: true,
                                clearable: true
                            },
                            placeholder: '选择传感器类型'
                        }
                    },
                    column: {
                        minWidth: 120,
                        formatter({ value, row }) {
                            return row.sensortype_name || '-';
                        }
                    },
                    form: {
                        rules: [{ required: true, message: '请选择传感器类型' }],
                        component: {
                            props: {
                                filterable: true,
                                clearable: true
                            },
                            placeholder: '请选择传感器类型',
                            // 根据测点编码自动填充传感器类型
                            onChange: async (value: any, context: any) => {
                                if (value) {
                                    const res = await api.GetSensortypeDetail(value);
                                    context.form.point = res.data.point;
                                }
                            }
                        }
                    }
                },
                point: {
                    title: '测点编码',
                    search: { show: true },
                    type: 'number',
                    column: {
                        minWidth: 100,
                        sortable: true
                    },
                    form: {
                        rules: [
                            { required: true, message: '测点编码必填' },
                            { pattern: /^\d+$/, message: '必须为数字' }
                        ],
                        component: {
                            placeholder: '请输入测点编码'
                        }
                    }
                },
                // 以下阈值字段保持原样
                oneup: {
                    title: '一级阈值上限',
                    type: 'number',
                    column: { minWidth: 120 },
                    form: {
                        rules: [{ required: true, message: '必填项' }],
                        component: { placeholder: '请输入一级阈值上限值' }
                    }
                },
                onedown: {
                    title: '一级阈值下限',
                    type: 'number',
                    column: { minWidth: 100 },
                    form: {
                        rules: [{ required: true, message: '必填项' }],
                        component: { placeholder: '请输入一级阈值下限值' }
                    }
                },
                twoup: {
                    title: '二级阈值上限',
                    type: 'number',
                    column: { minWidth: 100 },
                    form: {
                        rules: [{ required: true, message: '必填项' }],
                        component: { placeholder: '请输入二级阈值上限值' }
                    }
                },
                twodown: {
                    title: '二级阈值下限',
                    type: 'number',
                    column: { minWidth: 100 },
                    form: {
                        rules: [{ required: true, message: '必填项' }],
                        component: { placeholder: '请输入二级阈值下限值' }
                    }
                },
                threeup: {
                    title: '三级阈值上限',
                    type: 'number',
                    column: { minWidth: 100 },
                    form: {
                        rules: [{ required: true, message: '必填项' }],
                        component: { placeholder: '请输入三级阈值上限值' }
                    }
                },
                threedown: {
                    title: '三级阈值下限',
                    type: 'number',
                    column: { minWidth: 100 },
                    form: {
                        rules: [{ required: true, message: '必填项' }],
                        component: { placeholder: '请输入三级阈值下限值' }
                    }
                },
                theory: {
                    title: '理论值',
                    type: 'number',
                    column: { minWidth: 100 },
                    form: { component: { placeholder: '请输入理论值' } }
                },
                experiment: {
                    title: '实验值',
                    type: 'number',
                    column: { minWidth: 100 },
                    form: { component: { placeholder: '请输入实验值' } }
                }
            }
        }
    };
};