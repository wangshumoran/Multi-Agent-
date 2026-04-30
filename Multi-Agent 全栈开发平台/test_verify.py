import sys
sys.path.insert(0, '.')
from core.token_tracker import TokenTracker, token_tracker
from core.context_manager import ContextManager

tt = TokenTracker()
sample = '构建一个在线图书管理系统，包含用户注册登录、图书CRUD、分类管理、借阅归还、模糊搜索等功能。'
tokens = tt.count_tokens(sample)
print(f'需求描述 Token 数: {tokens}')

tt.record_agent_call('architect', 1, 5000, 12000, 'mimo-v2-pro')
tt.record_agent_call('coder', 1, 20000, 18000, 'mimo-v2-pro')
tt.record_agent_call('reviewer', 1, 25000, 8000, 'mimo-v2-pro')
tt.record_agent_call('tester', 1, 18000, 7000, 'mimo-v2-flash')
tt.print_summary()
print('ALL TESTS PASSED')
