"""
Unit tests for user identifier generation and parsing utilities.
"""

import pytest
from app.utils.user_identifier import generate_user_identifier, parse_user_identifier


class TestGenerateUserIdentifier:
    """Tests for generate_user_identifier function."""
    
    def test_generate_wecom_identifier(self):
        """Test generating WeCom user identifier."""
        result = generate_user_identifier('wecom', 'user123')
        assert result == 'wecom:user123'
    
    def test_generate_wechat_mp_identifier(self):
        """Test generating WeChat MP user identifier."""
        result = generate_user_identifier('wechat_mp', 'openid456')
        assert result == 'wechat_mp:openid456'
    
    def test_generate_public_identifier(self):
        """Test generating public platform user identifier."""
        result = generate_user_identifier('public', 'public_user789')
        assert result == 'public:public_user789'
    
    def test_generate_identifier_with_special_characters(self):
        """Test generating identifier with special characters in raw_id."""
        result = generate_user_identifier('wecom', 'user-123_abc')
        assert result == 'wecom:user-123_abc'
    
    def test_generate_identifier_empty_raw_id_raises_error(self):
        """Test that empty raw_id raises ValueError."""
        with pytest.raises(ValueError, match="raw_id cannot be empty"):
            generate_user_identifier('wecom', '')
    
    def test_generate_identifier_whitespace_raw_id_raises_error(self):
        """Test that whitespace-only raw_id raises ValueError."""
        with pytest.raises(ValueError, match="raw_id cannot be empty"):
            generate_user_identifier('wecom', '   ')
    
    def test_generate_identifier_unsupported_platform_raises_error(self):
        """Test that unsupported platform raises ValueError."""
        with pytest.raises(ValueError, match="Unsupported platform"):
            generate_user_identifier('unknown_platform', 'user123')


class TestParseUserIdentifier:
    """Tests for parse_user_identifier function."""
    
    def test_parse_wecom_identifier(self):
        """Test parsing WeCom user identifier."""
        platform, raw_id = parse_user_identifier('wecom:user123')
        assert platform == 'wecom'
        assert raw_id == 'user123'
    
    def test_parse_wechat_mp_identifier(self):
        """Test parsing WeChat MP user identifier."""
        platform, raw_id = parse_user_identifier('wechat_mp:openid456')
        assert platform == 'wechat_mp'
        assert raw_id == 'openid456'
    
    def test_parse_public_identifier(self):
        """Test parsing public platform user identifier."""
        platform, raw_id = parse_user_identifier('public:public_user789')
        assert platform == 'public'
        assert raw_id == 'public_user789'
    
    def test_parse_identifier_with_colon_in_raw_id(self):
        """Test parsing identifier where raw_id contains colon."""
        platform, raw_id = parse_user_identifier('wecom:user:123:abc')
        assert platform == 'wecom'
        assert raw_id == 'user:123:abc'
    
    def test_parse_identifier_no_colon_raises_error(self):
        """Test that identifier without colon raises ValueError."""
        with pytest.raises(ValueError, match="Invalid identifier format"):
            parse_user_identifier('wecomuser123')
    
    def test_parse_identifier_empty_platform_raises_error(self):
        """Test that identifier with empty platform raises ValueError."""
        with pytest.raises(ValueError, match="Invalid identifier format"):
            parse_user_identifier(':user123')
    
    def test_parse_identifier_empty_raw_id_raises_error(self):
        """Test that identifier with empty raw_id raises ValueError."""
        with pytest.raises(ValueError, match="Invalid identifier format"):
            parse_user_identifier('wecom:')
    
    def test_parse_identifier_unsupported_platform_raises_error(self):
        """Test that identifier with unsupported platform raises ValueError."""
        with pytest.raises(ValueError, match="Unsupported platform"):
            parse_user_identifier('unknown:user123')
    
    def test_parse_identifier_empty_string_raises_error(self):
        """Test that empty identifier raises ValueError."""
        with pytest.raises(ValueError, match="Invalid identifier format"):
            parse_user_identifier('')


class TestRoundTrip:
    """Tests for round-trip conversion between generation and parsing."""
    
    def test_round_trip_wecom(self):
        """Test round-trip for WeCom identifier."""
        original_platform = 'wecom'
        original_raw_id = 'user123'
        
        identifier = generate_user_identifier(original_platform, original_raw_id)
        parsed_platform, parsed_raw_id = parse_user_identifier(identifier)
        
        assert parsed_platform == original_platform
        assert parsed_raw_id == original_raw_id
    
    def test_round_trip_wechat_mp(self):
        """Test round-trip for WeChat MP identifier."""
        original_platform = 'wechat_mp'
        original_raw_id = 'openid456'
        
        identifier = generate_user_identifier(original_platform, original_raw_id)
        parsed_platform, parsed_raw_id = parse_user_identifier(identifier)
        
        assert parsed_platform == original_platform
        assert parsed_raw_id == original_raw_id
    
    def test_round_trip_public(self):
        """Test round-trip for public platform identifier."""
        original_platform = 'public'
        original_raw_id = 'public_user789'
        
        identifier = generate_user_identifier(original_platform, original_raw_id)
        parsed_platform, parsed_raw_id = parse_user_identifier(identifier)
        
        assert parsed_platform == original_platform
        assert parsed_raw_id == original_raw_id
