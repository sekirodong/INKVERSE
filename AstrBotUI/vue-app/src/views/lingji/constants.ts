/**
 * 灵机阁星域配置
 */
import type { StarDomain } from './types'

export const STAR_DOMAINS: StarDomain[] = [
    {
        id: 'north_dipper',
        name: '天机域',
        subTitle: 'The North Dipper',
        themeColor: '#e2e8f0', // Slate-200 (Silver)
        accentColor: '#22d3ee', // Cyan-400 (Ethereal Blue)
        momoDialogue: '嘘...天机不可泄露。',
        stars: [
            { id: '1', name: '天枢', description: 'AI占卜', x: 7, y: 2, icon: 'Sparkles', size: 'lg', route: '/tarot' },
            { id: '2', name: '天璇', description: '命理历史', x: 6, y: 3, icon: 'Scroll', size: 'md' },
            { id: '3', name: '天玑', description: '星盘', x: 6, y: 5, icon: 'Sun', size: 'md' },
            { id: '4', name: '天权', description: '排行榜', x: 5, y: 5, icon: 'Trophy', size: 'md' },
            { id: '5', name: '玉衡', description: '墨墨对话', x: 4, y: 6, icon: 'MessageCircle', size: 'lg' },
            { id: '6', name: '开阳', description: '每日任务', x: 3, y: 7, icon: 'CheckSquare', size: 'sm' },
            { id: '7', name: '摇光', description: '系统设置', x: 1, y: 8, icon: 'Settings', size: 'sm' }
        ],
        connections: [
            [0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6]
        ]
    },
    {
        id: 'south_dipper',
        name: '万象域',
        subTitle: 'The South Dipper',
        themeColor: '#fef3c7', // Amber-100 (Warm Gold)
        accentColor: '#f59e0b', // Amber-500 (Golden)
        momoDialogue: '跟我去看看热闹的地方吧！',
        stars: [
            { id: '8', name: '天府', description: '签到', x: 2, y: 3, icon: 'CheckSquare', size: 'md' },
            { id: '9', name: '天梁', description: '宠物养成', x: 3, y: 2, icon: 'Heart', size: 'lg' },
            { id: '10', name: '天机', description: '社区', x: 5, y: 3, icon: 'Users', size: 'lg' },
            { id: '11', name: '天同', description: '分享', x: 6, y: 4, icon: 'Share2', size: 'md' },
            { id: '12', name: '天相', description: '商城', x: 7, y: 6, icon: 'Store', size: 'md' },
            { id: '13', name: '七杀', description: '竞技', x: 8, y: 8, icon: 'Swords', size: 'sm' }
        ],
        connections: [
            [0, 1], [1, 2], [2, 3], [3, 4], [4, 5]
        ]
    },
    {
        id: 'assets_domain',
        name: '藏经域',
        subTitle: 'The Azure Vault',
        themeColor: '#d1fae5', // Emerald-100 (Jade)
        accentColor: '#10b981', // Emerald-500 (Deep Green)
        momoDialogue: '来数数你的灵石吧...',
        stars: [
            { id: '14', name: '龙角', description: '充值', x: 8, y: 2, icon: 'Coins', size: 'lg' },
            { id: '15', name: '龙颈', description: '背包', x: 6, y: 4, icon: 'Backpack', size: 'lg' },
            { id: '16', name: '龙心', description: '个人资料', x: 4, y: 6, icon: 'UserCircle', size: 'lg', route: '/profile' },
            { id: '17', name: '龙尾', description: '设置', x: 2, y: 8, icon: 'Settings', size: 'md' }
        ],
        connections: [
            [0, 1], [1, 2], [2, 3]
        ]
    }
]
