import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()
print('Environment loaded')

# 检查API密钥
api_key = os.getenv('OPENAI_API_KEY')
print(f'API key found: {api_key is not None}')
if api_key:
    print(f'API key length: {len(api_key)}')

# 尝试导入LangChain
print('\nTesting LangChain import...')
try:
    from langchain_openai import ChatOpenAI
    print('LangChain imported successfully')
    
    # 尝试初始化LLM
    print('\nTesting LLM initialization...')
    try:
        llm = ChatOpenAI(model='gpt-4o', temperature=0.3)
        print('LLM initialized successfully')
        
        # 测试简单的推理
        print('\nTesting LLM inference...')
        response = llm.invoke('Hello, how are you?')
        print(f'Response: {response.content[:100]}...')
        print('OpenAI API is working!')
    except Exception as e:
        print(f'LLM initialization failed: {e}')
except Exception as e:
    print(f'LangChain import failed: {e}')
