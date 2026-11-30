"""
Add new data modules to NineNumbers.json for the nine numbers system enhancement.
Adds: karmic_debt_numbers, weakness_arrows, pinnacles_rules, pinnacle_meanings, 
      health_mapping, synastry_codes
"""
import json

with open('NineNumbers.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

modules = data['modules']

# ===== 1. 业力债务数 =====
modules['karmic_debt_numbers'] = [
    {
        "number": 13,
        "base": 4,
        "theme": "重建与蜕变",
        "challenge": "前世因懒惰或走捷径而积累的业力。此生必须通过脚踏实地的努力来偿还。你可能会反复遭遇计划被打乱、基础崩塌的困境，迫使你从废墟中重建。",
        "growth_path": "拥抱纪律与秩序，将每一次挫折视为重新打地基的机会。避免一切投机取巧，用汗水浇灌成果。",
        "icon": "🔄",
        "momo_tip": "13号的课题是学会「慢就是快」。每次推倒重来都不是白费，而是在打造更坚固的堡垒哦~"
    },
    {
        "number": 14,
        "base": 5,
        "theme": "自由的代价",
        "challenge": "前世过度放纵感官享乐或滥用自由而积累的业力。此生容易沉迷于物质诱惑、成瘾行为或不稳定的关系，必须学会在自由与自律之间找到平衡。",
        "growth_path": "建立健康的边界感，学会延迟满足。将对刺激的渴望转化为对知识和体验的正向探索。",
        "icon": "⚖️",
        "momo_tip": "14号人拥有超强的适应力，但要小心别让「自由」变成「逃避」。真正的自由来自内心的秩序~"
    },
    {
        "number": 16,
        "base": 7,
        "theme": "旧我崩塌",
        "challenge": "前世因傲慢自大或不负责任的亲密关系而积累的业力。此生可能经历突然的身份崩塌——事业翻车、关系破裂或自我认知的彻底瓦解，被迫在灰烬中重塑真实的自我。",
        "growth_path": "放下虚假的面具和对外在认可的依赖。通过深度内省和灵性修行，找到不依赖外界定义的真实自我。",
        "icon": "🗼",
        "momo_tip": "16号像塔罗的「塔」牌——看似毁灭，实则是宇宙帮你拆掉不属于你的东西。凤凰涅槃说的就是你！"
    },
    {
        "number": 19,
        "base": 1,
        "theme": "独立课题",
        "challenge": "前世滥用权力或过度依赖他人而积累的业力。此生必须学会真正的独立——既不控制他人，也不依附他人。你可能反复被推入必须独自面对的困境。",
        "growth_path": "培养健康的领导力，学会在独立与合作之间切换。放下对权力的执念，用影响力代替控制力。",
        "icon": "👑",
        "momo_tip": "19号的终极课题是「一个人也很好，但两个人可以更好」。学会求助不是软弱，而是智慧~"
    }
]

# ===== 2. 空缺预警线 =====
modules['weakness_arrows'] = [
    {
        "id": "1-5-9",
        "name": "迷惘与迟疑线",
        "name_en": "Arrow of Confusion",
        "condition": "数字1、5、9全部缺失",
        "warning": "面临重大抉择时缺乏内在指南针，容易通过迎合所有人来避免冲突，导致长期目标丧失与自我同一性崩塌。决策力是你最需要修炼的课题。",
        "advice": "每天练习做一个「小决定」并承担后果。建立自己的核心价值观清单，在迷茫时用它作为锚点。",
        "icon": "🌫️",
        "severity": "high"
    },
    {
        "id": "2-5-8",
        "name": "挫折与阻滞线",
        "name_en": "Arrow of Frustration",
        "condition": "数字2、5、8全部缺失",
        "warning": "在追求财务稳定或建立亲密关系的过程中将遭遇反复的突然阻断。你可能感觉每次接近目标时都会被莫名打回原形。",
        "advice": "三思而后行，通过每一次失败积累经验。建立「失败日志」，将挫折转化为系统化的教训。",
        "icon": "🧱",
        "severity": "high"
    },
    {
        "id": "3-6-9",
        "name": "高敏感与健忘线",
        "name_en": "Arrow of Hypersensitivity",
        "condition": "数字3、6、9全部缺失",
        "warning": "缺乏理性的护城河，极易受到外界负面情绪或批评的严重影响。在巨大压力下可能表现出记忆混乱或逻辑紊乱的应激反应。",
        "advice": "建立每日冥想或正念练习习惯。学习认知行为疗法（CBT）的基础技巧，在情绪风暴中找到理性的锚。",
        "icon": "🌊",
        "severity": "medium"
    },
    {
        "id": "4-5-6",
        "name": "孤立与隔离线",
        "name_en": "Arrow of Isolation",
        "condition": "数字4、5、6全部缺失",
        "warning": "内心深处存在无法被填补的孤独感，建立深层人际纽带存在严重障碍。可能在人群中依然感到强烈的疏离。",
        "advice": "主动参加社群活动，从「共同做事」开始建立连接而非从「深度对话」开始。允许关系慢慢生长。",
        "icon": "🏝️",
        "severity": "medium"
    },
    {
        "id": "3-5-7",
        "name": "怀疑与孤独线",
        "name_en": "Arrow of Scepticism",
        "condition": "数字3、5、7全部缺失",
        "warning": "缺乏信仰机制与对人性的基础信任。只接受绝对物理的证据，在追求世俗目标时容易完全忽略情感与亲情的滋养，可能导致生命晚期的精神荒芜。",
        "advice": "尝试接触艺术、音乐或大自然，唤醒内心的感性面。学会对「不确定性」保持开放，而非全部否定。",
        "icon": "🔒",
        "severity": "medium"
    }
]

# ===== 3. 大运规则与含义 =====
modules['pinnacles_rules'] = {
    "formula": {
        "first": "出生月 + 出生日（归约至单数）",
        "second": "出生日 + 出生年（归约至单数）",
        "third": "第一大运数 + 第二大运数（归约至单数）",
        "fourth": "出生月 + 出生年（归约至单数）"
    },
    "duration": {
        "first_end_formula": "36 - 主命数",
        "subsequent_years": 9
    }
}

modules['pinnacle_meanings'] = [
    {"number": 1, "theme": "独立开创期", "energy": "强烈的自我驱动与开拓精神。这个阶段要求你勇敢地走自己的路，建立独立的身份认同。", "keyword": "破局"},
    {"number": 2, "theme": "合作蓄力期", "energy": "耐心、外交与幕后协作的能量。这个阶段需要你放下自我，学会倾听与配合。", "keyword": "蓄水"},
    {"number": 3, "theme": "创意绽放期", "energy": "表达力、社交与艺术灵感的爆发期。这个阶段鼓励你大胆展示自我，拥抱生活的多彩。", "keyword": "绽放"},
    {"number": 4, "theme": "根基夯实期", "energy": "纪律、勤劳与务实建设的能量。这个阶段虽然辛苦，但打下的基础将支撑未来的辉煌。", "keyword": "筑基"},
    {"number": 5, "theme": "自由变革期", "energy": "突变、冒险与自由探索的能量。旧秩序被打破，新的机遇与挑战并存。", "keyword": "剧变"},
    {"number": 6, "theme": "责任担当期", "energy": "家庭、爱与社会责任的能量。这个阶段你可能被推向照顾他人的角色，学会在奉献中成长。", "keyword": "守护"},
    {"number": 7, "theme": "内省觉醒期", "energy": "深度思考、灵性探索与知识积累的能量。世俗成就放缓，内在智慧加速成长。", "keyword": "觉醒"},
    {"number": 8, "theme": "权力丰收期", "energy": "物质成就、权力与商业成功的巅峰能量。过去的努力在此阶段兑现为可见的回报。", "keyword": "收获"},
    {"number": 9, "theme": "圆满完成期", "energy": "结束、放下与博爱奉献的能量。这个阶段要求你清理旧业力，为下一个循环做准备。", "keyword": "圆满"},
    {"number": 11, "theme": "灵性使命期", "energy": "极高的直觉力与精神敏感度。你可能被推向公众舞台，承担灵性导师或艺术先锋的角色。伴随着巨大的精神压力。", "keyword": "使命"},
    {"number": 22, "theme": "宏图实现期", "energy": "将宏大愿景落地为现实的罕见能量。你有机会建立影响深远的事业或组织，但也面临巨大的责任与考验。", "keyword": "造物"}
]

# ===== 4. 五行健康映射 =====
modules['health_mapping'] = [
    {"number": 1, "element": "木", "organ": "肝/胆", "risk": "肝气郁结、偏头痛、眼疲劳、筋骨僵硬", "prevention": "保持情绪疏导，多做伸展运动，减少熬夜，多食绿色蔬菜。", "season": "春"},
    {"number": 2, "element": "木", "organ": "肝/胆", "risk": "消化不良、情绪性进食、睡眠障碍", "prevention": "规律饮食作息，学习情绪管理技巧，适量有氧运动。", "season": "春"},
    {"number": 3, "element": "火", "organ": "心/小肠", "risk": "心悸、失眠多梦、口腔溃疡、焦虑症", "prevention": "避免过度兴奋与情绪大起大落，练习冥想，多食苦味食物清心火。", "season": "夏"},
    {"number": 4, "element": "火", "organ": "心/小肠", "risk": "心血管压力、肩颈僵硬、慢性疲劳", "prevention": "定期体检心血管指标，避免过度劳累，保证充足睡眠。", "season": "夏"},
    {"number": 5, "element": "土", "organ": "脾/胃", "risk": "消化系统紊乱、体重波动、免疫力下降", "prevention": "规律三餐，减少生冷食物，适度运动增强脾胃功能。", "season": "四季"},
    {"number": 6, "element": "土", "organ": "脾/胃", "risk": "胃炎、过度操劳致气虚、皮肤问题", "prevention": "学会拒绝过度付出，保证个人休息时间，饮食清淡温补。", "season": "四季"},
    {"number": 7, "element": "金", "organ": "肺/大肠", "risk": "呼吸系统敏感、皮肤过敏、忧郁倾向", "prevention": "保持空气清新的生活环境，练习深呼吸，多接触大自然。", "season": "秋"},
    {"number": 8, "element": "金", "organ": "肺/大肠", "risk": "过劳性疾病、骨骼关节问题、便秘", "prevention": "劳逸结合，定期做力量训练保护骨骼，多摄入纤维食物。", "season": "秋"},
    {"number": 9, "element": "水", "organ": "肾/膀胱", "risk": "肾虚、泌尿系统问题、耳鸣、腰膝酸软", "prevention": "避免过度消耗精力，注意保暖，多食黑色食物（黑豆、黑芝麻）补肾。", "season": "冬"}
]

# ===== 5. 人际结合码 =====
modules['synastry_codes'] = [
    {"code": 1, "dynamic": "独立先锋组合", "strength": "双方都有强烈的进取心，能共同开拓新领域，在事业上形成强大的冲锋搭档。", "conflict": "两人都想当领导者，控制权争夺是最大隐患。", "advice": "明确各自的「领地」，将内部竞争转化为对外开拓的合力。"},
    {"code": 2, "dynamic": "和谐滋养组合", "strength": "天然的互补与默契，沟通顺畅，情感连接深厚，非常适合建立温馨的长期关系。", "conflict": "过度依赖对方可能导致双方都缺乏独立成长空间。", "advice": "在亲密中保持各自的独立爱好和社交圈，让爱呼吸。"},
    {"code": 3, "dynamic": "创意火花组合", "strength": "充满乐趣与创意灵感的关系，在一起时总有聊不完的话题和做不完的有趣事。", "conflict": "双方可能都不擅长处理严肃的现实问题，容易逃避冲突。", "advice": "在享受浪漫的同时，定期坐下来认真讨论财务和未来规划。"},
    {"code": 4, "dynamic": "磐石根基组合", "strength": "双方共同构建了极为稳固的现实基础——财务安全、生活秩序、长期规划。", "conflict": "关系可能变得过于严肃和无趣，缺少浪漫和惊喜。", "advice": "在稳定的日常中刻意制造小惊喜和浪漫时刻，别让爱情变成例行公事。"},
    {"code": 5, "dynamic": "冒险旋风组合", "strength": "充满激情与变化的关系，双方一起时总能激发出最大胆的想法和行动。", "conflict": "极度不稳定，双方都渴望自由，可能难以建立持久的承诺。", "advice": "建立一些「不可动摇的底线」，在自由的海洋中放下锚点。"},
    {"code": 6, "dynamic": "家庭守护组合", "strength": "以爱与责任为核心的关系，双方都愿意为家庭付出，能创造充满温情的家庭环境。", "conflict": "过度牺牲自我可能导致怨气积累，或一方成为另一方的「父母」角色。", "advice": "定期检查关系中的「能量账户」，确保付出与接受的平衡。"},
    {"code": 7, "dynamic": "灵魂共鸣组合", "strength": "深层的精神连接与心灵感应，双方能进行极有深度的对话和思想交流。", "conflict": "过度内敛和精神化可能导致现实生活被忽视，双方都不擅长表达需求。", "advice": "学会用语言表达爱而非仅靠「心灵感应」，也要一起享受世俗的快乐。"},
    {"code": 8, "dynamic": "权力联盟组合", "strength": "在事业和财富积累上具有超强的协同效应，能共同建立商业帝国。", "conflict": "金钱和权力可能腐蚀关系的纯粹性，利益冲突时感情退居其次。", "advice": "提前约定好「感情」和「利益」的边界，定期进行只谈感情不谈事业的约会。"},
    {"code": 9, "dynamic": "极致幸福搭档", "strength": "在共同推进事业、资源投资和维持生活品质上具有天然默契，能相互提携并持续追求灵性与物质的同步成长。", "conflict": "一方的理想主义可能让另一方感到不切实际。", "advice": "将远大理想拆解为可执行的小步骤，用行动证明梦想并非空想。"},
    {"code": 11, "dynamic": "高维业力修练", "strength": "这段关系并非为了获取轻松愉悦的世俗体验，而是旨在打破彼此舒适区、促进灵魂高度觉醒的业力修练。一旦跨越障碍，双方将获得前所未有的精神升华。", "conflict": "挑战巨大，双方会不断触碰彼此最深层的伤痛和恐惧。", "advice": "将关系视为「灵魂学校」而非「舒适港湾」。寻求专业的关系咨询来协助度过最困难的阶段。"}
]

# Save
with open('NineNumbers.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("Done! Added modules:")
for key in ['karmic_debt_numbers', 'weakness_arrows', 'pinnacles_rules', 'pinnacle_meanings', 'health_mapping', 'synastry_codes']:
    v = modules[key]
    if isinstance(v, list):
        print(f"  {key}: {len(v)} items")
    else:
        print(f"  {key}: dict")
