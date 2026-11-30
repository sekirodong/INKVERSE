"""
Property-based tests for user identifier generation and parsing utilities.
"""

from hypothesis import given, strategies as st
from app.utils.user_identifier import generate_user_identifier, parse_user_identifier


# Strategy for generating valid raw IDs (non-empty strings)
valid_raw_ids = st.text(min_size=1, max_size=100).filter(lambda x: x.strip() != '')


@given(raw_id=valid_raw_ids)
def test_property_wecom_identifier_format(raw_id):
    """
    Feature: conversation-memory, Property 15: WeCom messages use correct identifier format
    Validates: Requirements 5.1
    
    For any message from the WeCom platform with user_id X, 
    the generated user_identifier should be "wecom:X".
    """
    identifier = generate_user_identifier('wecom', raw_id)
    
    # Verify format is "wecom:X"
    assert identifier.startswith('wecom:')
    assert identifier == f'wecom:{raw_id}'
    
    # Verify it can be parsed back correctly
    platform, parsed_raw_id = parse_user_identifier(identifier)
    assert platform == 'wecom'
    assert parsed_raw_id == raw_id


@given(raw_id=valid_raw_ids)
def test_property_wechat_mp_identifier_format(raw_id):
    """
    Feature: conversation-memory, Property 16: WeChat MP messages use correct identifier format
    Validates: Requirements 5.2
    
    For any message from the WeChat MP platform with openid Y, 
    the generated user_identifier should be "wechat_mp:Y".
    """
    identifier = generate_user_identifier('wechat_mp', raw_id)
    
    # Verify format is "wechat_mp:Y"
    assert identifier.startswith('wechat_mp:')
    assert identifier == f'wechat_mp:{raw_id}'
    
    # Verify it can be parsed back correctly
    platform, parsed_raw_id = parse_user_identifier(identifier)
    assert platform == 'wechat_mp'
    assert parsed_raw_id == raw_id


@given(
    platform=st.sampled_from(['wecom', 'wechat_mp', 'public']),
    raw_id=valid_raw_ids
)
def test_property_full_identifier_used_for_queries(platform, raw_id):
    """
    Feature: conversation-memory, Property 17: User queries use full identifier
    Validates: Requirements 5.3
    
    For any conversation query, the system should use the complete user_identifier 
    (including platform prefix) for database lookups.
    """
    identifier = generate_user_identifier(platform, raw_id)
    
    # Verify the identifier includes both platform and raw_id
    assert ':' in identifier
    assert identifier.count(':') >= 1
    
    # Verify parsing returns the full components
    parsed_platform, parsed_raw_id = parse_user_identifier(identifier)
    assert parsed_platform == platform
    assert parsed_raw_id == raw_id
    
    # Verify the identifier is unique to the platform
    assert identifier.startswith(f'{platform}:')


@given(raw_id=valid_raw_ids)
def test_property_platform_isolation(raw_id):
    """
    Feature: conversation-memory, Property 18: Platform isolation maintains separate sessions
    Validates: Requirements 5.4
    
    For any two conversations with identifiers "wecom:X" and "wechat_mp:X", 
    they should be treated as separate users with independent conversation histories.
    """
    wecom_identifier = generate_user_identifier('wecom', raw_id)
    wechat_mp_identifier = generate_user_identifier('wechat_mp', raw_id)
    
    # Verify identifiers are different even with same raw_id
    assert wecom_identifier != wechat_mp_identifier
    
    # Verify they parse to different platforms
    wecom_platform, wecom_parsed_id = parse_user_identifier(wecom_identifier)
    wechat_platform, wechat_parsed_id = parse_user_identifier(wechat_mp_identifier)
    
    assert wecom_platform == 'wecom'
    assert wechat_platform == 'wechat_mp'
    assert wecom_platform != wechat_platform
    
    # Both should have the same raw_id
    assert wecom_parsed_id == raw_id
    assert wechat_parsed_id == raw_id
    
    # But the full identifiers must be different
    assert wecom_identifier != wechat_mp_identifier
