/**
 * 灵机阁类型定义
 */

export type StarId = string
export type DomainId = 'north_dipper' | 'south_dipper' | 'assets_domain'

export interface Star {
    id: StarId
    name: string
    description: string
    x: number // 0-9 Grid Coordinate
    y: number // 0-9 Grid Coordinate
    icon: string // Icon name from lucide
    size?: 'sm' | 'md' | 'lg' // Visual importance
    route?: string // Optional route to navigate to
}

export interface StarDomain {
    id: DomainId
    name: string
    subTitle: string
    themeColor: string
    accentColor: string
    stars: Star[]
    connections: [number, number][] // Array of index pairs in the stars array to draw lines
    momoDialogue: string
}
