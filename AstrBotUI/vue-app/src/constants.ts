import type { NavItem, Tool, UserProfile } from './types'

export const COLORS = {
  paper: '#F7F5F0',
  ink: '#333333',
  rouge: '#F09199',
  bamboo: '#8CB196',
  gamboge: '#FFD35C',
}

export const NAV_ITEMS: NavItem[] = [
  { id: 'home', label: '首页', icon: 'Sparkles' },
  { id: 'tools', label: '灵机阁', icon: 'Compass' },
  { id: 'match', label: '桃花潭', icon: 'Heart' },
  { id: 'profile', label: '藏经阁', icon: 'User' },
]

export const TOOLS: Tool[] = [
  { id: 'mbti', title: '灵魂骨架 (MBTI)', desc: '探索你的灵魂深处', icon: 'Star', color: '#8CB196' },
  { id: 'bazi', title: 'AI命理大师', desc: '解读你的生辰八字', icon: 'Scroll', color: '#F09199' },
  { id: 'tarot', title: '命运之轮', desc: '星空下的塔罗启示', icon: 'Sparkles', color: '#333333' },
  { id: 'nine', title: '灵宫九数', desc: '生命数字的律动', icon: 'Calculator', color: '#FFD35C' },
]

export const DUMMY_USERS: UserProfile[] = [
  { id: '1', name: '墨小小', mbti: 'INFJ', baziDayColumn: '甲木', avatar: 'https://picsum.photos/seed/ink1/200', zodiac: '天蝎座', bio: '喜欢安静写字的墨团子' },
  { id: '2', name: '竹青青', mbti: 'ENFP', baziDayColumn: '丙火', avatar: 'https://picsum.photos/seed/ink2/200', zodiac: '射手座', bio: '热爱社交的快乐小树' },
  { id: '3', name: '胭脂豆', mbti: 'INTJ', baziDayColumn: '庚金', avatar: 'https://picsum.photos/seed/ink3/200', zodiac: '摩羯座', bio: '冷静分析命运的齿轮' },
]
