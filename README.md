# 야구 데이터 통계

MariaDB의 `baseball2` 데이터베이스를 조회하는 Streamlit 앱입니다.

## 준비

Python 3.10 이상을 설치할 때 **Add python.exe to PATH**를 선택합니다.

```powershell
cd C:\Users\Win11Pro\Desktop\김태훈\baseball_streamlit
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 실행

```powershell
streamlit run app.py
```

브라우저가 열리면 왼쪽에 MariaDB 접속 정보를 입력합니다.

- 호스트: `127.0.0.1`
- 포트: `3306`
- 사용자: `root`
- 비밀번호: MariaDB 설치 시 설정한 비밀번호
- 데이터베이스: `baseball2`
