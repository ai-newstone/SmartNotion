import subprocess
import time

# 启动SmartNotion
process = subprocess.Popen(['python', 'run.py'], 
                         stdin=subprocess.PIPE, 
                         stdout=subprocess.PIPE, 
                         stderr=subprocess.PIPE, 
                         text=True, 
                         cwd='c:\\Users\\chasi\\Documents\\trae_projects\\SmartNotion\\src')

# 等待程序启动
print("启动SmartNotion...")
time.sleep(2)

# 读取初始输出
initial_output = process.stdout.read(1000)
print(initial_output)

# 测试任务输入
test_input = "我明天要去参加会议\n"
print(f"\n发送输入: {test_input.strip()}")
process.stdin.write(test_input)
process.stdin.flush()

# 读取响应
time.sleep(5)  # 等待LLM响应
response = process.stdout.read(5000)
print("\n=== 详细日志输出 ===")
print(response)

# 发送退出命令
process.stdin.write("exit\n")
process.stdin.flush()

# 等待进程结束
process.wait()
