import subprocess
import sys
import os

# --- 💡 앱 실행 경로 설정 (사용자 환경에 맞게 조정) ---
# **반드시** 사용자님의 Python 3.11 설치 경로로 정확하게 지정해야 합니다.
PYTHON_EXECUTABLE = "C:/Users/user/AppData/Local/Programs/Python/Python311/python.exe"
APP_FILE = "app.py"

# Streamlit 실행 명령: headless=False 옵션을 사용하여 브라우저를 자동으로 엽니다.
COMMAND = [
    PYTHON_EXECUTABLE,
    "-m",
    "streamlit",
    "run", 
    APP_FILE,
    "--server.port", "8501",
    "--server.headless", "False"
]

def launch_streamlit():
    print(f"✅ Streamlit 앱 ({APP_FILE}) 실행을 시작합니다. 잠시 후 브라우저가 자동으로 열립니다.")
    print("----------------------------------------------------------------------")
    
    try:
        # 서브프로세스로 Streamlit 실행 명령을 호출합니다.
        # cwd를 현재 파일의 디렉토리로 설정하여 상대 경로 (model/...) 문제가 없도록 합니다.
        current_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Streamlit 실행!
        process = subprocess.Popen(COMMAND, cwd=current_dir)
        process.wait() # Streamlit 서버가 종료될 때까지 기다립니다.
    except FileNotFoundError:
        print(f"❌ 오류: Python 실행 파일을 찾을 수 없습니다. 경로를 확인해주세요: {PYTHON_EXECUTABLE}")
        print("💡 만약 Python 경로가 바뀌었다면, launch.py 파일의 4번째 줄 PYTHON_EXECUTABLE 변수를 수정해주세요.")
    except Exception as e:
        print(f"❌ 앱 실행 중 예상치 못한 오류 발생: {e}")
        # 오류 발생 시 사용자에게 보일 수 있도록 잠시 대기
        input("오류가 발생했습니다. 확인 후 Enter를 누르세요...")

if __name__ == "__main__":
    launch_streamlit()