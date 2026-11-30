"""
占卜订单查询和导出属性测试
Feature: astryx-admin-system
Properties: 26, 27, 28, 29
"""
import pytest
import csv
import io
from datetime import datetime, timedelta
from hypothesis import given, strategies as st, settings, HealthCheck
from flask import Flask
from app.extensions import db
from app.models.mbti_result import MBTIResult
from app.models.fortune_record import FortuneRecord
from app.models.user import User
from app.admin.services.divination_admin_service import DivinationAdminService


@pytest.fixture
def app():
    """创建测试应用"""
    app = Flask(__name__)
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def sample_user(app):
    """创建测试用户"""
    with app.app_context():
        # 清理所有现有数据
        db.session.query(MBTIResult).delete()
        db.session.query(FortuneRecord).delete()
        db.session.query(User).delete()
        db.session.commit()
        
        # 创建新用户
        user = User(
            uid=User.generate_uid(),
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password'
        )
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        
    return user_id


class TestDivinationOrderQuery:
    """
    属性 26-27：占卜订单查询过滤和分页正确性
    Feature: astryx-admin-system, Properties 26-27
    
    验证需求：5.4, 5.5
    """
    
    @settings(
        max_examples=20,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    @given(
        num_orders=st.integers(min_value=1, max_value=10),
        page_size=st.integers(min_value=1, max_value=5)
    )
    def test_mbti_order_query_pagination(self, app, sample_user, num_orders, page_size):
        """
        属性 26-27：占卜订单查询过滤和分页正确性
        
        对于任何订单查询条件，返回的所有订单应该满足查询条件，
        且分页数量应该不超过page_size
        """
        with app.app_context():
            # 清理现有数据
            db.session.query(MBTIResult).delete()
            db.session.commit()
            
            # 创建测试订单
            for i in range(num_orders):
                result = MBTIResult(
                    user_id=sample_user,
                    personality_type='INTJ',
                    ei_score=12,
                    sn_score=15,
                    tf_score=18,
                    jp_score=14,
                    ei_percentage=50,
                    sn_percentage=62,
                    tf_percentage=75,
                    jp_percentage=58,
                    answers={'1': 'A', '2': 'B'}
                )
                db.session.add(result)
            db.session.commit()
            
            # 查询订单
            orders, total = DivinationAdminService.query_mbti_orders(
                user_id=sample_user,
                page=1,
                page_size=page_size
            )
            
            # 验证分页正确性（属性 27）
            assert len(orders) <= page_size, f"返回的订单数量 {len(orders)} 超过了 page_size {page_size}"
            assert total == num_orders, f"总数 {total} 不等于创建的订单数 {num_orders}"
            
            # 验证过滤正确性（属性 26）
            for order in orders:
                assert order['user_id'] == sample_user, "返回的订单不属于查询的用户"
                assert order['divination_type'] == 'MBTI', "返回的订单类型不正确"
    
    @settings(
        max_examples=15,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    @given(
        days_ago=st.integers(min_value=1, max_value=30)
    )
    def test_order_query_time_filter(self, app, sample_user, days_ago):
        """
        属性 26：占卜订单查询过滤正确性（时间过滤）
        
        对于任何时间范围查询条件，返回的所有订单应该在该时间范围内
        """
        with app.app_context():
            # 清理现有数据
            db.session.query(MBTIResult).delete()
            db.session.commit()
            
            # 创建不同时间的订单
            old_time = datetime.utcnow() - timedelta(days=days_ago + 5)
            recent_time = datetime.utcnow() - timedelta(days=days_ago - 1)
            
            # 创建旧订单
            old_result = MBTIResult(
                user_id=sample_user,
                personality_type='INTJ',
                ei_score=12, sn_score=15, tf_score=18, jp_score=14,
                ei_percentage=50, sn_percentage=62, tf_percentage=75, jp_percentage=58,
                answers={'1': 'A'},
                created_at=old_time
            )
            db.session.add(old_result)
            
            # 创建最近订单
            recent_result = MBTIResult(
                user_id=sample_user,
                personality_type='ENFP',
                ei_score=18, sn_score=12, tf_score=10, jp_score=16,
                ei_percentage=75, sn_percentage=50, tf_percentage=42, jp_percentage=67,
                answers={'1': 'B'},
                created_at=recent_time
            )
            db.session.add(recent_result)
            db.session.commit()
            
            # 查询指定时间范围的订单
            start_time = datetime.utcnow() - timedelta(days=days_ago)
            orders, total = DivinationAdminService.query_mbti_orders(
                start_time=start_time,
                page=1,
                page_size=100
            )
            
            # 验证所有返回的订单都在时间范围内
            for order in orders:
                order_time = datetime.fromisoformat(order['created_at'])
                assert order_time >= start_time, f"订单时间 {order_time} 早于查询开始时间 {start_time}"


class TestDivinationResultDataIntegrity:
    """
    属性 28：占卜结果数据完整性
    Feature: astryx-admin-system, Property 28
    
    验证需求：5.6
    """
    
    @settings(
        max_examples=15,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    @given(
        personality_type=st.sampled_from(['INTJ', 'ENFP', 'ISTJ', 'ESFP'])
    )
    def test_mbti_result_data_completeness(self, app, sample_user, personality_type):
        """
        属性 28：占卜结果数据完整性
        
        对于任何占卜结果查询，返回的数据应该包含占卜问题、答案和解读内容字段
        """
        with app.app_context():
            # 清理现有数据
            db.session.query(MBTIResult).delete()
            db.session.commit()
            
            # 创建MBTI结果
            result = MBTIResult(
                user_id=sample_user,
                personality_type=personality_type,
                ei_score=12, sn_score=15, tf_score=18, jp_score=14,
                ei_percentage=50, sn_percentage=62, tf_percentage=75, jp_percentage=58,
                answers={'1': 'A', '2': 'B', '3': 'A'}
            )
            db.session.add(result)
            db.session.commit()
            
            # 查询结果
            orders, total = DivinationAdminService.query_mbti_orders(
                user_id=sample_user,
                page=1,
                page_size=10
            )
            
            assert len(orders) > 0, "没有查询到订单"
            
            # 验证数据完整性
            order = orders[0]
            assert 'id' in order, "缺少id字段"
            assert 'user_id' in order, "缺少user_id字段"
            assert 'personality_type' in order, "缺少personality_type字段（解读内容）"
            assert 'dimensions' in order, "缺少dimensions字段（答案详情）"
            assert 'created_at' in order, "缺少created_at字段"
            assert 'divination_type' in order, "缺少divination_type字段"
            
            # 验证维度数据完整性
            dimensions = order['dimensions']
            assert 'EI' in dimensions, "缺少EI维度"
            assert 'SN' in dimensions, "缺少SN维度"
            assert 'TF' in dimensions, "缺少TF维度"
            assert 'JP' in dimensions, "缺少JP维度"


class TestCSVExport:
    """
    属性 29：CSV导出格式正确性
    Feature: astryx-admin-system, Property 29
    
    验证需求：5.7
    """
    
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    @given(
        num_orders=st.integers(min_value=1, max_value=5)
    )
    def test_csv_export_format(self, app, sample_user, num_orders):
        """
        属性 29：CSV导出格式正确性
        
        对于任何占卜订单数据导出，生成的CSV文件应该包含所有必需列且格式符合CSV标准
        """
        with app.app_context():
            # 清理现有数据
            db.session.query(MBTIResult).delete()
            db.session.commit()
            
            # 创建测试订单
            for i in range(num_orders):
                result = MBTIResult(
                    user_id=sample_user,
                    personality_type=f'INT{"J" if i % 2 == 0 else "P"}',
                    ei_score=12, sn_score=15, tf_score=18, jp_score=14,
                    ei_percentage=50, sn_percentage=62, tf_percentage=75, jp_percentage=58,
                    answers={'1': 'A'}
                )
                db.session.add(result)
            db.session.commit()
            
            # 导出CSV
            csv_content = DivinationAdminService.export_orders_csv({
                'user_id': sample_user,
                'divination_type': 'MBTI'
            })
            
            # 验证CSV格式
            assert csv_content is not None, "CSV内容为空"
            assert len(csv_content) > 0, "CSV内容长度为0"
            
            # 解析CSV
            csv_reader = csv.reader(io.StringIO(csv_content))
            rows = list(csv_reader)
            
            # 验证表头
            assert len(rows) > 0, "CSV没有表头"
            header = rows[0]
            assert 'ID' in header, "CSV缺少ID列"
            assert 'User ID' in header, "CSV缺少User ID列"
            assert 'Divination Type' in header, "CSV缺少Divination Type列"
            assert 'Result' in header, "CSV缺少Result列"
            assert 'Created At' in header, "CSV缺少Created At列"
            
            # 验证数据行数（表头 + 数据行）
            assert len(rows) == num_orders + 1, f"CSV行数 {len(rows)} 不等于预期的 {num_orders + 1}"
            
            # 验证每行数据
            for i in range(1, len(rows)):
                row = rows[i]
                assert len(row) == len(header), f"第{i}行列数不匹配表头"
                assert row[1] == str(sample_user), f"第{i}行用户ID不正确"
                assert row[2] == 'MBTI', f"第{i}行占卜类型不正确"
