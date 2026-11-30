export enum MetaphysicsTool {
  MBTI = 'MBTI',
  BAZI = 'BAZI',
  TAROT = 'TAROT',
  NINE_NUMBERS = 'NINE_NUMBERS',
  ZODIAC = 'ZODIAC'
}

export interface UserProfile {
  id: string
  name: string
  mbti?: string
  baziDayColumn?: string
  birthDate?: string
  avatar: string
  zodiac: string
  bio: string
}

export interface FortuneResult {
  score: number
  keyword: string
  description: string
  yi: string[]
  ji: string[]
}

export interface MatchingResult {
  score: number
  reason: string
  threadStrength: number
}

export interface NavItem {
  id: string
  label: string
  icon: string
}

export interface Tool {
  id: string
  title: string
  desc: string
  icon: string
  color: string
}
