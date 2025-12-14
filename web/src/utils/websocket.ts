import {ElNotification  as message} from 'element-plus'
import {Session} from "/@/utils/storage";
import {getWsBaseURL} from "/@/utils/baseUrl";
// @ts-ignore
import socket from '@/types/api/socket'
import {useUserInfo} from "/@/stores/userInfo";
const websocket: socket = {
    websocket: null,
    connectURL: getWsBaseURL(),
    // 开启标识
    socket_open: false,
    // 心跳timer
    hearbeat_timer: null,
    // 心跳发送频率
    hearbeat_interval: 2 * 1000,
    // 是否自动重连
    is_reonnect: true,
    // 重连次数
    reconnect_count: 3,
    // 已发起重连次数
    reconnect_current: 1,
    // 重连timer
    reconnect_timer: null,
    // 重连频率
    reconnect_interval: 5 * 1000,
    init: (receiveMessage: Function | null) => {
        if (!('WebSocket' in window)) {
            message.warning('浏览器不支持WebSocket')
            return null
        }
        const token = Session.get('token')
        if(!token){
            // message.warning('websocket认证失败')
            return null
        }
        
        try {
            // 获取WebSocket服务地址
            const wsUrl = `${getWsBaseURL()}ws/${token}/`
            console.log('WebSocket连接地址:', wsUrl)
            
            // 创建WebSocket连接
            websocket.websocket = new WebSocket(wsUrl)
            
            // 消息接收处理
            websocket.websocket.onmessage = (e: any) => {
                if (receiveMessage) {
                    receiveMessage(e)
                }
            }
            
            // 连接关闭处理
            websocket.websocket.onclose = (e: any) => {
                console.log('WebSocket连接关闭:', e)
                websocket.socket_open = false
                useUserInfo().setWebSocketState(websocket.socket_open);
                // 需要重新连接
                if (websocket.is_reonnect) {
                    websocket.reconnect_timer = setTimeout(() => {
                        // 超过重连次数
                        if (websocket.reconnect_current > websocket.reconnect_count) {
                            clearTimeout(websocket.reconnect_timer)
                            websocket.is_reonnect = false
                            websocket.socket_open = false
                            useUserInfo().setWebSocketState(websocket.socket_open);
                            message.warning(`WebSocket连接已断开，请刷新页面重试`)
                            return
                        }
                        // 记录重连次数
                        console.log(`WebSocket尝试第${websocket.reconnect_current}次重连`)
                        websocket.reconnect_current++
                        websocket.reconnect()
                    }, websocket.reconnect_interval)
                }
            }
            
            // 连接成功
            websocket.websocket.onopen = function () {
                console.log('WebSocket连接成功')
                websocket.socket_open = true
                useUserInfo().setWebSocketState(websocket.socket_open);
                websocket.is_reonnect = true
                websocket.reconnect_current = 1 // 重置重连计数
                // 开启心跳
                websocket.heartbeat()
            }
            
            // 连接发生错误
            websocket.websocket.onerror = function (error: Event) {
                console.error('WebSocket连接错误:', error)
                message.error('WebSocket连接失败，部分功能可能无法正常使用')
            }
        } catch (error) {
            console.error('WebSocket初始化错误:', error)
            message.error('WebSocket初始化失败')
        }
    },
    heartbeat: () => {
        websocket.hearbeat_timer && clearInterval(websocket.hearbeat_timer)

        websocket.hearbeat_timer = setInterval(() => {
            let data = {
                token: Session.get('token')
            }
            websocket.send(data)
        }, websocket.hearbeat_interval)
    },
    send: (data:string, callback = null) => {
        // 检查WebSocket是否存在
        if (!websocket.websocket) {
            console.error('WebSocket未初始化')
            return
        }
        
        // 开启状态直接发送
        if (websocket.websocket.readyState === websocket.websocket.OPEN) {
            websocket.websocket.send(JSON.stringify(data))
            // @ts-ignore
            callback && callback()
        } else {
            clearInterval(websocket.hearbeat_timer)
            console.warn('WebSocket未连接，无法发送消息')
            websocket.socket_open = false
            useUserInfo().setWebSocketState(websocket.socket_open);
        }
    },
    close: () => {
        if (!websocket.websocket) return
        
        websocket.is_reonnect = false
        websocket.websocket.close()
        websocket.websocket = null;
        websocket.socket_open = false
        useUserInfo().setWebSocketState(websocket.socket_open);
        console.log('WebSocket连接已关闭')
    },
    /**
     * 重新连接
     */
    reconnect: () => {
        if (websocket.websocket && !websocket.is_reonnect) {
            websocket.close()
        }
        websocket.init(null)
    },
}
export default websocket;
