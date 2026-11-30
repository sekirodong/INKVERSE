/**
 * 八字排盘服务
 * 基于 lunar-javascript 库提供专业的八字计算
 */

// @ts-ignore - lunar-javascript 没有 TS 类型定义
import { Solar, Lunar } from 'lunar-javascript'

// ============ 类型定义 ============

/** 五行枚举 */
export type WuXing = '金' | '木' | '水' | '火' | '土'

/** 天干信息 */
export interface TianGanInfo {
    gan: string       // 天干
    wuXing: WuXing    // 五行
    yinYang: '阳' | '阴' // 阴阳
}

/** 地支信息 */
export interface DiZhiInfo {
    zhi: string       // 地支
    wuXing: WuXing    // 五行
    yinYang: '阳' | '阴'
    shengXiao: string // 生肖
}

/** 单柱数据 */
export interface Pillar {
    name: string        // 年柱/月柱/日柱/时柱
    ganZhi: string      // 干支组合
    tianGan: string     // 天干
    diZhi: string       // 地支
    naYin: string       // 纳音
    shiShenGan: string  // 天干十神
    shiShenZhi: string  // 地支十神
    hideGan: string     // 地支藏干
    diShi: string       // 地势（十二长生）
    wuXing: WuXing      // 天干五行
}

/** 五行统计 */
export interface WuXingStats {
    jin: number   // 金
    mu: number    // 木
    shui: number  // 水
    huo: number   // 火
    tu: number    // 土
    total: number
}

/** 大运信息 */
export interface DaYunInfo {
    startAge: number    // 起运年龄
    endAge: number      // 结束年龄
    ganZhi: string      // 干支
    startYear: number   // 起始年 (公历)
    endYear: number     // 结束年 (公历)
}

/** 完整八字数据 */
export interface BaziResult {
    // 基本信息
    solarDate: string     // 公历日期
    lunarDate: string     // 农历日期
    xingZuo: string       // 星座
    shengXiao: string     // 生肖
    xingQi: string        // 星期

    // 四柱
    pillars: Pillar[]     // [年柱, 月柱, 日柱, 时柱]

    // 日主分析
    dayMaster: string     // 日主天干
    dayMasterWuXing: WuXing  // 日主五行
    dayMasterYinYang: '阳' | '阴'

    // 五行统计
    wuXingStats: WuXingStats

    // 命理信息
    taiYuan: string       // 胎元
    mingGong: string      // 命宫
    shenGong: string      // 身宫

    // 大运
    daYunList: DaYunInfo[]
    qiYunAge: number      // 起运年龄
    qiYunDate: string     // 起运日期

    // 纳音
    yearNaYin: string

    // 节气
    jieQi: string         // 当前节气

    // 吉神方位
    xiShen: string        // 喜神
    caiShen: string       // 财神
    fuShen: string        // 福神

    // 冲煞
    chong: string
    sha: string
}

// ============ 映射表 ============

const TIAN_GAN_WU_XING: Record<string, WuXing> = {
    '甲': '木', '乙': '木',
    '丙': '火', '丁': '火',
    '戊': '土', '己': '土',
    '庚': '金', '辛': '金',
    '壬': '水', '癸': '水'
}

const TIAN_GAN_YIN_YANG: Record<string, '阳' | '阴'> = {
    '甲': '阳', '乙': '阴',
    '丙': '阳', '丁': '阴',
    '戊': '阳', '己': '阴',
    '庚': '阳', '辛': '阴',
    '壬': '阳', '癸': '阴'
}

const DI_ZHI_WU_XING: Record<string, WuXing> = {
    '子': '水', '丑': '土',
    '寅': '木', '卯': '木',
    '辰': '土', '巳': '火',
    '午': '火', '未': '土',
    '申': '金', '酉': '金',
    '戌': '土', '亥': '水'
}

const WU_XING_COLOR: Record<WuXing, string> = {
    '金': '#D4AF37',
    '木': '#2E8B57',
    '水': '#1E90FF',
    '火': '#DC143C',
    '土': '#DAA520'
}

// ============ 核心计算函数 ============

/**
 * 计算完整八字排盘
 * @param birthDate 出生日期 (YYYY-MM-DD)
 * @param birthTime 出生时间 (HH:mm) 或空字符串
 * @param isLunar 是否是农历日期
 * @param gender 性别: 1=男(阳), 0=女(阴)
 */
export function calculateBazi(
    birthDate: string,
    birthTime: string,
    isLunar: boolean,
    gender: number
): BaziResult {
    // 解析日期
    const [yearStr, monthStr, dayStr] = birthDate.split('-')
    const year = parseInt(yearStr)
    const month = parseInt(monthStr)
    const day = parseInt(dayStr)

    // 解析时间
    let hour = 12, minute = 0 // 默认正午
    if (birthTime) {
        const [h, m] = birthTime.split(':')
        hour = parseInt(h)
        minute = parseInt(m)
    }

    // 创建 Solar/Lunar 对象
    let solar: any
    let lunar: any

    if (isLunar) {
        lunar = Lunar.fromYmdHms(year, month, day, hour, minute, 0)
        solar = lunar.getSolar()
    } else {
        solar = Solar.fromYmdHms(year, month, day, hour, minute, 0)
        lunar = solar.getLunar()
    }

    // 获取八字对象
    const eightChar = lunar.getEightChar()

    // 四柱数据
    // 四柱数据
    const pillars: Pillar[] = [
        buildPillar('年柱', eightChar.getYear(), eightChar.getYearNaYin(),
            eightChar.getYearShiShenGan(), eightChar.getYearShiShenZhi().toString(),
            eightChar.getYearHideGan().toString(), eightChar.getYearDiShi()),
        buildPillar('月柱', eightChar.getMonth(), eightChar.getMonthNaYin(),
            eightChar.getMonthShiShenGan(), eightChar.getMonthShiShenZhi().toString(),
            eightChar.getMonthHideGan().toString(), eightChar.getMonthDiShi()),
        buildPillar('日柱', eightChar.getDay(), eightChar.getDayNaYin(),
            '日主', eightChar.getDayShiShenZhi().toString(),
            eightChar.getDayHideGan().toString(), eightChar.getDayDiShi()),
        buildPillar('时柱', eightChar.getTime(), eightChar.getTimeNaYin(),
            eightChar.getTimeShiShenGan(), eightChar.getTimeShiShenZhi().toString(),
            eightChar.getTimeHideGan().toString(), eightChar.getTimeDiShi()),
    ]

    // 日主
    const dayGanZhi = eightChar.getDay()
    const dayGan = dayGanZhi.charAt(0)

    // 五行统计
    const wuXingStats = countWuXing(pillars)

    // 大运
    const yun = eightChar.getYun(gender)
    const daYunArr = yun.getDaYun()
    const daYunList: DaYunInfo[] = []

    // 跳过第一个（出生大运），取后续大运
    for (let i = 1; i < daYunArr.length && i <= 10; i++) {
        const dy = daYunArr[i]
        daYunList.push({
            startAge: dy.getStartAge(),
            endAge: dy.getEndAge(),
            ganZhi: dy.getGanZhi(),
            startYear: dy.getStartYear(),
            endYear: dy.getEndYear(),
        })
    }

    // 起运信息
    const qiYunAge = yun.getStartYear()
    const qiYunSolar = yun.getStartSolar()
    const qiYunDate = qiYunSolar ? qiYunSolar.toYmd() : ''

    // 吉神方位
    let xiShen = '', caiShen = '', fuShen = ''
    try {
        xiShen = lunar.getDayPositionXiDesc()
        caiShen = lunar.getDayPositionCaiDesc()
        fuShen = lunar.getDayPositionFuDesc()
    } catch { /* 部分日期可能无数据 */ }

    // 冲煞
    let chong = '', sha = ''
    try {
        chong = lunar.getDayChongDesc()
        sha = lunar.getDaySha()
    } catch { /* ignore */ }

    // 节气
    let jieQi = ''
    try {
        const jq = lunar.getCurrentJieQi()
        if (jq) jieQi = jq.getName()
    } catch { /* ignore */ }

    return {
        solarDate: solar.toYmd(),
        lunarDate: lunar.toString(),
        xingZuo: solar.getXingZuo(),
        shengXiao: lunar.getYearShengXiao(),
        xingQi: solar.getWeekInChinese(),

        pillars,
        dayMaster: dayGan,
        dayMasterWuXing: TIAN_GAN_WU_XING[dayGan] || '土',
        dayMasterYinYang: TIAN_GAN_YIN_YANG[dayGan] || '阳',

        wuXingStats,
        taiYuan: eightChar.getTaiYuan(),
        mingGong: eightChar.getMingGong(),
        shenGong: eightChar.getShenGong(),

        daYunList,
        qiYunAge,
        qiYunDate,

        yearNaYin: eightChar.getYearNaYin(),
        jieQi,
        xiShen,
        caiShen,
        fuShen,
        chong,
        sha,
    }
}

// ============ 辅助函数 ============

function buildPillar(
    name: string,
    ganZhi: string,
    naYin: string,
    shiShenGan: string,
    shiShenZhi: string,
    hideGan: string,
    diShi: string
): Pillar {
    const tianGan = ganZhi.charAt(0)
    const diZhi = ganZhi.charAt(1)

    return {
        name,
        ganZhi,
        tianGan,
        diZhi,
        naYin,
        shiShenGan,
        shiShenZhi,
        hideGan,
        diShi,
        wuXing: TIAN_GAN_WU_XING[tianGan] || '土',
    }
}

function countWuXing(pillars: Pillar[]): WuXingStats {
    const stats: WuXingStats = { jin: 0, mu: 0, shui: 0, huo: 0, tu: 0, total: 0 }

    for (const p of pillars) {
        // 天干五行
        addWuXing(stats, TIAN_GAN_WU_XING[p.tianGan])
        // 地支五行
        addWuXing(stats, DI_ZHI_WU_XING[p.diZhi])
        // 藏干五行
        const hideGans = p.hideGan.split(',')
        for (const hg of hideGans) {
            const g = hg.trim()
            if (g && TIAN_GAN_WU_XING[g]) {
                addWuXing(stats, TIAN_GAN_WU_XING[g])
            }
        }
    }

    return stats
}

function addWuXing(stats: WuXingStats, wx: WuXing | undefined) {
    if (!wx) return
    stats.total++
    switch (wx) {
        case '金': stats.jin++; break
        case '木': stats.mu++; break
        case '水': stats.shui++; break
        case '火': stats.huo++; break
        case '土': stats.tu++; break
    }
}

/** 获取五行对应的颜色 */
export function getWuXingColor(wx: WuXing): string {
    return WU_XING_COLOR[wx] || '#888'
}

/** 获取五行对应的 CSS class 名 */
export function getWuXingClass(wx: WuXing): string {
    const map: Record<WuXing, string> = {
        '金': 'wx-jin',
        '木': 'wx-mu',
        '水': 'wx-shui',
        '火': 'wx-huo',
        '土': 'wx-tu'
    }
    return map[wx] || 'wx-tu'
}
