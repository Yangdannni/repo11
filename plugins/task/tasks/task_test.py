# 示例：创建一个简单的任务函数

def hello_world():
    print('Hello, World! 这是一个计划任务')
    
def test_task(a, b):
    print(f'Task executed with params: {a}, {b}')

# 可选：添加主函数用于测试
if __name__ == '__main__':
    hello_world()
    test_task('param1', 'param2')