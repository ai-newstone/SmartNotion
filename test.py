import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# 加载环境变量
load_dotenv()

# 检查API密钥
api_key = os.getenv('OPENAI_API_KEY')
print(f"API Key: {api_key}")

# 测试OpenAI连接
try:
    llm = ChatOpenAI(model="gpt-4o", temperature=0.3)
    response = llm.invoke("Hello, world!")
    print(f"Response: {response.content}")
    print("Test successful!")
except Exception as e:
    print(f"Error: {e}")