"""
桃花谭匹配算法服务
算法总公式（来自设计文档 C.1）:
  匹配总分 = 资料硬筛通过 × (画像层60% + 校园层25% + 玄学时机层15%)
"""
import random
from datetime import date
from typing import Optional, Dict, Any, List, Tuple

from app.models.peach_blossom import PeachBlossomProfile
from app.models.user import User

# ──────────────────────────────────────────────────────────────────
# 1. 12恋爱原型
# ──────────────────────────────────────────────────────────────────
ARCHETYPE_KEYS = [
    'idealist', 'explorer', 'guardian', 'healer', 'architect', 'artist',
    'companion', 'sage', 'appreciator', 'harmonizer', 'leader', 'supporter',
]

# 双向兼容性矩阵（未列出的对称取反查）
_COMPAT_TABLE: Dict[Tuple[str, str], int] = {
    ('idealist',   'idealist'):    75,
    ('idealist',   'guardian'):    92,
    ('idealist',   'healer'):      90,
    ('idealist',   'explorer'):    72,
    ('idealist',   'architect'):   60,
    ('idealist',   'artist'):      80,
    ('idealist',   'companion'):   75,
    ('idealist',   'sage'):        72,
    ('idealist',   'appreciator'): 82,
    ('idealist',   'harmonizer'):  68,
    ('idealist',   'leader'):      55,
    ('idealist',   'supporter'):   65,
    ('explorer',   'explorer'):    70,
    ('explorer',   'companion'):   90,
    ('explorer',   'artist'):      80,
    ('explorer',   'healer'):      68,
    ('explorer',   'guardian'):    60,
    ('explorer',   'architect'):   55,
    ('explorer',   'sage'):        65,
    ('explorer',   'appreciator'): 75,
    ('explorer',   'harmonizer'):  65,
    ('explorer',   'leader'):      58,
    ('explorer',   'supporter'):   60,
    ('guardian',   'guardian'):    72,
    ('guardian',   'healer'):      88,
    ('guardian',   'architect'):   78,
    ('guardian',   'companion'):   72,
    ('guardian',   'harmonizer'):  80,
    ('guardian',   'supporter'):   85,
    ('guardian',   'artist'):      65,
    ('guardian',   'sage'):        70,
    ('guardian',   'appreciator'): 68,
    ('guardian',   'leader'):      55,
    ('healer',     'healer'):      75,
    ('healer',     'artist'):      90,
    ('healer',     'appreciator'): 82,
    ('healer',     'companion'):   75,
    ('healer',     'architect'):   62,
    ('healer',     'sage'):        70,
    ('healer',     'harmonizer'):  78,
    ('healer',     'leader'):      58,
    ('healer',     'supporter'):   72,
    ('architect',  'architect'):   68,
    ('architect',  'harmonizer'):  90,
    ('architect',  'sage'):        85,
    ('architect',  'companion'):   78,
    ('architect',  'leader'):      65,
    ('architect',  'appreciator'): 70,
    ('architect',  'supporter'):   65,
    ('architect',  'artist'):      58,
    ('artist',     'artist'):      72,
    ('artist',     'appreciator'): 90,
    ('artist',     'companion'):   72,
    ('artist',     'sage'):        68,
    ('artist',     'harmonizer'):  70,
    ('artist',     'leader'):      50,
    ('artist',     'supporter'):   62,
    ('companion',  'companion'):   75,
    ('companion',  'sage'):        78,
    ('companion',  'appreciator'): 75,
    ('companion',  'harmonizer'):  70,
    ('companion',  'leader'):      60,
    ('companion',  'supporter'):   65,
    ('sage',       'sage'):        70,
    ('sage',       'appreciator'): 85,
    ('sage',       'harmonizer'):  72,
    ('sage',       'leader'):      60,
    ('sage',       'supporter'):   55,
    ('appreciator','appreciator'): 72,
    ('appreciator','harmonizer'):  70,
    ('appreciator','leader'):      60,
    ('appreciator','supporter'):   65,
    ('harmonizer', 'harmonizer'):  70,
    ('harmonizer', 'leader'):      88,
    ('harmonizer', 'supporter'):   75,
    ('leader',     'leader'):      45,
    ('leader',     'supporter'):   90,
    ('supporter',  'supporter'):   68,
}


def _archetype_compat(a: str, b: str) -> int:
    return (_COMPAT_TABLE.get((a, b))
            or _COMPAT_TABLE.get((b, a))
            or 65)


# ──────────────────────────────────────────────────────────────────
# 2. MBTI 兼容性
# ──────────────────────────────────────────────────────────────────
_MBTI_GOLDEN = {
    frozenset(['INFP', 'ENFJ']), frozenset(['INTJ', 'ENFP']),
    frozenset(['INTP', 'ENTJ']), frozenset(['INFJ', 'ENTP']),
    frozenset(['ISFP', 'ESFJ']), frozenset(['ISTP', 'ESTJ']),
    frozenset(['ISFJ', 'ESTP']), frozenset(['ISTJ', 'ESFP']),
}
_MBTI_COMPLEMENT = {
    frozenset(['INFP', 'INFJ']), frozenset(['ENFP', 'INFJ']),
    frozenset(['INTJ', 'INTP']), frozenset(['ENTJ', 'INTJ']),
}


def _mbti_compat(a: str, b: str) -> int:
    if not a or not b:
        return 70
    a, b = a.upper(), b.upper()
    if a == b:
        return 70
    pair = frozenset([a, b])
    if pair in _MBTI_GOLDEN:
        return 90
    if pair in _MBTI_COMPLEMENT:
        return 82
    shared = sum(1 for x, y in zip(a, b) if x == y)
    return {3: 78, 2: 72, 1: 60}.get(shared, 50)


# ──────────────────────────────────────────────────────────────────
# 3. 八字五行兼容性（年柱天干简化版）
# ──────────────────────────────────────────────────────────────────
_YEAR_ELEM = {0: 'metal', 1: 'metal', 2: 'water', 3: 'water',
              4: 'wood',  5: 'wood',  6: 'fire',  7: 'fire',
              8: 'earth', 9: 'earth'}
_GENERATING = {('wood','fire'),('fire','earth'),('earth','metal'),
               ('metal','water'),('water','wood')}
_CONTROLLING = {('water','fire'),('fire','metal'),('metal','wood'),
                ('wood','earth'),('earth','water')}


def _bazi_compat(year_a: Optional[int], year_b: Optional[int]) -> int:
    if not year_a or not year_b:
        return 70
    ea, eb = _YEAR_ELEM[year_a % 10], _YEAR_ELEM[year_b % 10]
    if ea == eb:
        return 70
    if (ea, eb) in _GENERATING or (eb, ea) in _GENERATING:
        return 90
    if (ea, eb) in _CONTROLLING or (eb, ea) in _CONTROLLING:
        return 50
    return 65


# ──────────────────────────────────────────────────────────────────
# 4. 九数兼容性（生命灵数）
# ──────────────────────────────────────────────────────────────────
_NINE_HARMONY   = {frozenset([2,6]),frozenset([2,9]),frozenset([3,5]),
                   frozenset([3,9]),frozenset([1,4]),frozenset([1,7]),
                   frozenset([4,8]),frozenset([5,7]),frozenset([6,8])}
_NINE_CONFLICT  = {frozenset([1,8]),frozenset([2,5]),frozenset([3,7]),frozenset([4,6])}


def _life_number(birth: Optional[date]) -> Optional[int]:
    if not birth:
        return None
    s = sum(int(c) for c in str(birth).replace('-','') if c.isdigit())
    while s > 9:
        s = sum(int(c) for c in str(s))
    return s or 9


def _nine_compat(b_a: Optional[date], b_b: Optional[date]) -> int:
    na, nb = _life_number(b_a), _life_number(b_b)
    if not na or not nb or na == nb:
        return 70
    pair = frozenset([na, nb])
    if pair in _NINE_HARMONY:  return 90
    if pair in _NINE_CONFLICT: return 50
    return 70


# ──────────────────────────────────────────────────────────────────
# 5. 恋爱原型推断
# ──────────────────────────────────────────────────────────────────
_RULES = {
    'idealist':   lambda a: a.get('q_love_belief') == 'soulmate'   or a.get('q_life_goal') == 'romance',
    'explorer':   lambda a: a.get('q_life_style')  == 'freedom'    or a.get('q_personality') == 'adventurous',
    'guardian':   lambda a: a.get('q_care_style')  == 'protect'    or a.get('q_responsibility') == 'high',
    'healer':     lambda a: a.get('q_empathy')     == 'high'       or a.get('q_emotional_support') == 'giver',
    'architect':  lambda a: a.get('q_decision')    == 'rational'   or a.get('q_planning') == 'detailed',
    'artist':     lambda a: a.get('q_creativity')  == 'high'       or a.get('q_sensitivity') == 'high',
    'companion':  lambda a: a.get('q_independence')== 'high'       or a.get('q_equal_relationship') == 'yes',
    'sage':       lambda a: a.get('q_wisdom')      == 'high'       or a.get('q_depth') == 'prefer',
    'appreciator':lambda a: a.get('q_express_love')== 'verbal'     or a.get('q_encouragement') == 'giver',
    'harmonizer': lambda a: a.get('q_conflict_style')=='avoid'     or a.get('q_harmony') == 'priority',
    'leader':     lambda a: a.get('q_dominant')    == 'yes'        or a.get('q_leadership') == 'natural',
    'supporter':  lambda a: a.get('q_support_style')=='follow'     or a.get('q_self_assertion') == 'low',
}

# MBTI → 默认原型（答题不足时兜底）
_MBTI_ARCHETYPE = {
    'INTJ':'architect','INTP':'sage','ENTJ':'leader','ENTP':'explorer',
    'INFJ':'idealist', 'INFP':'artist','ENFJ':'healer','ENFP':'appreciator',
    'ISTJ':'guardian', 'ISFJ':'supporter','ESTJ':'architect','ESFJ':'harmonizer',
    'ISTP':'companion','ISFP':'artist','ESTP':'explorer','ESFP':'appreciator',
}


def infer_archetype(answers: Dict) -> str:
    if not answers:
        return 'companion'
    scores = {k: 0 for k in ARCHETYPE_KEYS}
    for arch, rule in _RULES.items():
        try:
            if rule(answers):
                scores[arch] += 1
        except Exception:
            pass
    best = max(scores, key=lambda k: scores[k])
    if scores[best] == 0:
        mbti = str(answers.get('mbti', '')).upper()
        return _MBTI_ARCHETYPE.get(mbti, 'companion')
    return best


# ──────────────────────────────────────────────────────────────────
# 6. 星座工具
# ──────────────────────────────────────────────────────────────────
_ZODIAC_COMPAT: Dict[frozenset, int] = {
    frozenset(['水瓶','双子']): 90, frozenset(['水瓶','天秤']): 88,
    frozenset(['双子','天秤']): 88, frozenset(['白羊','狮子']): 88,
    frozenset(['白羊','射手']): 90, frozenset(['狮子','射手']): 88,
    frozenset(['金牛','处女']): 88, frozenset(['金牛','摩羯']): 90,
    frozenset(['处女','摩羯']): 88, frozenset(['巨蟹','天蝎']): 90,
    frozenset(['巨蟹','双鱼']): 88, frozenset(['天蝎','双鱼']): 88,
    frozenset(['水瓶','金牛']): 55, frozenset(['水瓶','天蝎']): 55,
    frozenset(['狮子','天蝎']): 55,
}

_TAROT_POOL = [
    (95,'恋人'), (90,'圣杯王牌'), (88,'圣杯二'), (85,'圣杯十'),
    (82,'命运之轮'), (80,'星星'), (78,'月亮'), (75,'太阳'),
    (72,'节制'), (70,'力量'), (68,'皇帝'), (65,'女皇'),
    (60,'宝剑二'), (58,'宝剑七'), (55,'宝剑九'), (52,'塔'),
]


def _date_to_zodiac(bd: date) -> str:
    m, d = bd.month, bd.day
    if (m == 1 and d >= 20) or (m == 2 and d <= 18): return '水瓶'
    if (m == 2 and d >= 19) or (m == 3 and d <= 20): return '双鱼'
    if (m == 3 and d >= 21) or (m == 4 and d <= 19): return '白羊'
    if (m == 4 and d >= 20) or (m == 5 and d <= 20): return '金牛'
    if (m == 5 and d >= 21) or (m == 6 and d <= 20): return '双子'
    if (m == 6 and d >= 21) or (m == 7 and d <= 22): return '巨蟹'
    if (m == 7 and d >= 23) or (m == 8 and d <= 22): return '狮子'
    if (m == 8 and d >= 23) or (m == 9 and d <= 22): return '处女'
    if (m == 9 and d >= 23) or (m == 10 and d <= 22): return '天秤'
    if (m == 10 and d >= 23) or (m == 11 and d <= 21): return '天蝎'
    if (m == 11 and d >= 22) or (m == 12 and d <= 21): return '射手'
    return '摩羯'


def _zodiac_score(za: str, zb: str) -> int:
    if not za or not zb or za == zb:
        return 70
    return _ZODIAC_COMPAT.get(frozenset([za, zb]), 70)


def _tarot_score(seed: int) -> Tuple[int, str]:
    rng = random.Random(seed)
    s, name = rng.choice(_TAROT_POOL)
    return s, name


def _almanac_score() -> int:
    today = date.today()
    if (today.month, today.day) in [(2, 14), (7, 7), (12, 25), (1, 1)]:
        return 90
    if today.month in [3, 7, 11]:  # 水逆月
        return 60
    return 70


# ──────────────────────────────────────────────────────────────────
# 7. 三层分数计算
# ──────────────────────────────────────────────────────────────────
def _extract_birth(answers: Dict, user: User) -> Optional[date]:
    """从问卷或用户对象中提取生日"""
    raw = answers.get('birth_date') or answers.get('birthday')
    if raw:
        try:
            from datetime import datetime as dt
            return dt.strptime(str(raw)[:10], '%Y-%m-%d').date()
        except Exception:
            pass
    year = answers.get('birth_year')
    if year:
        try:
            return date(int(year), 1, 1)
        except Exception:
            pass
    return None


def calc_profile_score(pa: PeachBlossomProfile, pb: PeachBlossomProfile,
                       ua: User, ub: User) -> Tuple[float, Dict]:
    aa, ab = pa.answers or {}, pb.answers or {}

    arch_a = infer_archetype(aa)
    arch_b = infer_archetype(ab)
    arch_s = _archetype_compat(arch_a, arch_b)

    mbti_a = str(aa.get('mbti', '') or '').upper()
    mbti_b = str(ab.get('mbti', '') or '').upper()
    mbti_s = _mbti_compat(mbti_a, mbti_b)

    birth_a = _extract_birth(aa, ua)
    birth_b = _extract_birth(ab, ub)
    bazi_s  = _bazi_compat(birth_a.year if birth_a else None,
                            birth_b.year if birth_b else None)
    nine_s  = _nine_compat(birth_a, birth_b)

    # 画像层内权重: 桃花谭60%、MBTI25%、八字10%、九数5%
    total = arch_s * 0.60 + mbti_s * 0.25 + bazi_s * 0.10 + nine_s * 0.05

    return total, {
        'archetype_a': arch_a, 'archetype_b': arch_b,
        'archetype_score': arch_s,
        'mbti_a': mbti_a or '未填', 'mbti_b': mbti_b or '未填',
        'mbti_score': mbti_s,
        'bazi_score': bazi_s,
        'nine_score': nine_s,
    }


def calc_campus_score(pa: PeachBlossomProfile, pb: PeachBlossomProfile) -> Tuple[float, Dict]:
    loc_a, loc_b = pa.location or '', pb.location or ''
    edu_a, edu_b = pa.education or '', pb.education or ''
    tags_a, tags_b = set(pa.tags or []), set(pb.tags or [])

    # 地缘亲近度
    if loc_a and loc_b and loc_a == loc_b:
        geo = 80
    elif loc_a[:2] and loc_b[:2] and loc_a[:2] == loc_b[:2]:
        geo = 40
    else:
        geo = 20

    # 圈层重叠度
    circle = 50
    school_a = edu_a.split('/')[0].strip()
    school_b = edu_b.split('/')[0].strip()
    same_school = bool(school_a and school_a == school_b)
    if same_school:
        circle += 30
    shared_tags = tags_a & tags_b
    circle += min(len(shared_tags), 10) * 5
    circle = min(circle, 100)

    # 社交距离（用共同标签数量估算陌生程度）
    common_n = len(shared_tags)
    if common_n == 0:   social = 100
    elif common_n <= 2: social = 90
    elif common_n <= 5: social = 70
    else:               social = 50

    total = geo * 0.30 + circle * 0.40 + social * 0.30

    return total, {
        'geo': geo, 'circle': circle, 'social': social,
        'same_school': same_school,
        'shared_tags': list(shared_tags),
    }


def calc_meta_score(pa: PeachBlossomProfile, pb: PeachBlossomProfile,
                    ua: User, ub: User) -> Tuple[float, Dict]:
    aa, ab = pa.answers or {}, pb.answers or {}

    birth_a = _extract_birth(aa, ua)
    birth_b = _extract_birth(ab, ub)

    za = aa.get('zodiac', '') or (birth_a and _date_to_zodiac(birth_a)) or ''
    zb = ab.get('zodiac', '') or (birth_b and _date_to_zodiac(birth_b)) or ''
    zodiac_s = _zodiac_score(za, zb)

    week = date.today().isocalendar()[1]
    seed = (min(ua.id, ub.id) * 10000 + max(ua.id, ub.id)) * 100 + week
    tarot_s, tarot_name = _tarot_score(seed)

    almanac_s = _almanac_score()

    total = zodiac_s * 0.50 + tarot_s * 0.30 + almanac_s * 0.20

    return total, {
        'zodiac_a': za or '未知', 'zodiac_b': zb or '未知',
        'zodiac_score': zodiac_s,
        'tarot_score': tarot_s, 'tarot_card': tarot_name,
        'almanac_score': almanac_s,
    }


# ──────────────────────────────────────────────────────────────────
# 8. 硬筛
# ──────────────────────────────────────────────────────────────────
def _passes_hard_filter(pa: PeachBlossomProfile, pb: PeachBlossomProfile) -> bool:
    aa, ab = pa.answers or {}, pb.answers or {}

    # 性别匹配（默认异性）
    ga = aa.get('gender', '')
    gb = ab.get('gender', '')
    if ga and gb and ga == gb:
        oa = aa.get('orientation', 'straight')
        ob = ab.get('orientation', 'straight')
        if oa == 'straight' or ob == 'straight':
            return False

    # Dealbreaker
    for breaker in aa.get('dealbreakers', []):
        if not isinstance(breaker, dict):
            continue
        field, want = breaker.get('field'), breaker.get('value')
        if field and ab.get(field) != want:
            return False
    for breaker in ab.get('dealbreakers', []):
        if not isinstance(breaker, dict):
            continue
        field, want = breaker.get('field'), breaker.get('value')
        if field and aa.get(field) != want:
            return False

    return True


# ──────────────────────────────────────────────────────────────────
# 9. 主函数
# ──────────────────────────────────────────────────────────────────
def compute_match(ua: User, ub: User,
                  pa: PeachBlossomProfile,
                  pb: PeachBlossomProfile) -> Optional[Dict]:
    """
    计算双向匹配分数，返回 None 表示被硬筛过滤。
    """
    if not _passes_hard_filter(pa, pb):
        return None

    p_s, p_d = calc_profile_score(pa, pb, ua, ub)
    c_s, c_d = calc_campus_score(pa, pb)
    m_s, m_d = calc_meta_score(pa, pb, ua, ub)

    # 反向（B→A）用于双向平均
    p_sr, _, = calc_profile_score(pb, pa, ub, ua)
    c_sr, _  = calc_campus_score(pb, pa)
    m_sr, _  = calc_meta_score(pb, pa, ub, ua)

    ab = p_s * 0.60 + c_s * 0.25 + m_s * 0.15
    ba = p_sr* 0.60 + c_sr* 0.25 + m_sr* 0.15
    total = (ab + ba) / 2

    return {
        'total': round(total, 2),
        'profile_score':  round(p_s, 2),
        'campus_score':   round(c_s, 2),
        'meta_score':     round(m_s, 2),
        'score_ab':       round(ab, 2),
        'score_ba':       round(ba, 2),
        'detail': {
            'profile':    p_d,
            'campus':     c_d,
            'metaphysics': m_d,
        },
    }


def get_weekly_matches(user: User, limit: int = 5) -> List[Dict]:
    """
    为指定用户生成本周精选匹配推荐列表。
    优先级: ≥80分 → 70-80 → 65-70（10%概率惊喜匹配）
    """
    my_profile = PeachBlossomProfile.query.filter_by(user_id=user.id, is_complete=True).first()
    if not my_profile:
        return []

    others = PeachBlossomProfile.query.filter(
        PeachBlossomProfile.is_complete == True,
        PeachBlossomProfile.user_id != user.id,
    ).all()

    candidates = []
    for op in others:
        ou = User.query.get(op.user_id)
        if not ou or not ou.is_active:
            continue
        result = compute_match(user, ou, my_profile, op)
        if result:
            candidates.append({'user_id': ou.id, 'username': ou.username,
                                'score': result})

    candidates.sort(key=lambda x: x['score']['total'], reverse=True)

    high     = [c for c in candidates if c['score']['total'] >= 80]
    mid      = [c for c in candidates if 70 <= c['score']['total'] < 80]
    surprise = [c for c in candidates if 65 <= c['score']['total'] < 70]

    selected: List[Dict] = []
    selected.extend(high[:limit])
    if len(selected) < limit:
        selected.extend(mid[:limit - len(selected)])
    if len(selected) < limit and random.random() < 0.10:
        selected.extend(surprise[:limit - len(selected)])

    return selected[:limit]
