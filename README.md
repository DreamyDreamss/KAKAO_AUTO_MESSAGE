# 카카오톡 PC 자동 메시지 전송 도구

Windows GUI 자동화를 사용하여 카카오톡 PC 버전에서 특정 채팅방에 메시지를 반복 전송하는 도구입니다.

## 📋 요구사항

- Windows 10/11
- Python 3.8 이상
- 카카오톡 PC 버전 (실행 중이어야 함)

## 🚀 설치

```bash
# 프로젝트 폴더로 이동
cd kakao-auto-sender

# 가상환경 생성 (권장)
python -m venv venv
venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# pyperclip도 필요합니다 (한글 입력용)
pip install pyperclip
```

## 📖 사용법

### 1. GUI 버전 (권장)

```bash
python kakao_sender_gui.py
```

- 채팅방 이름, 메시지, 전송 간격, 반복 횟수를 GUI에서 설정
- 시작/중지 버튼으로 제어
- 로그 창에서 실시간 상태 확인

### 2. CLI 버전

```bash
# config.yaml 파일 수정 후 실행
python kakao_sender.py
```

### 3. 설정 파일 (config.yaml)

```yaml
chat_room:
  name: "채팅방 이름"      # 메시지를 보낼 채팅방 이름

message:
  text: "안녕하세요!"       # 전송할 메시지

schedule:
  interval_seconds: 60     # 전송 간격 (초)
  repeat_count: 10         # 반복 횟수 (0 = 무한)

safety:
  delay_before_send: 0.5   # 전송 전 대기
  delay_after_send: 0.3    # 전송 후 대기
  fail_safe: true          # 안전 장치 활성화
```

## ⚠️ 주의사항

1. **채팅방을 미리 열어두세요**: 자동화가 시작되기 전에 해당 채팅방을 별도 창으로 열어두면 더 안정적으로 동작합니다.

2. **안전 장치**: 마우스를 화면 모서리로 빠르게 이동하면 자동화가 중단됩니다.

3. **과도한 사용 금지**: 너무 짧은 간격으로 메시지를 보내면 카카오톡에서 제한될 수 있습니다.

4. **책임**: 이 도구 사용으로 인한 모든 책임은 사용자에게 있습니다.

## 🔧 문제 해결

### "채팅방을 찾을 수 없습니다"
- 카카오톡 PC 버전이 실행 중인지 확인
- 채팅방을 별도 창으로 열어두기 (채팅방에서 우클릭 → 새 창으로 열기)
- 채팅방 이름이 정확한지 확인

### 한글이 입력되지 않음
- `pip install pyperclip` 실행
- 클립보드 권한 확인

### 창이 활성화되지 않음
- 관리자 권한으로 실행
- 다른 프로그램이 포커스를 가져가지 않도록 주의

## 📁 파일 구조

```
kakao-auto-sender/
├── requirements.txt       # 의존성 목록
├── config.yaml           # 설정 파일
├── kakao_sender.py       # CLI 버전
├── kakao_sender_gui.py   # GUI 버전
└── README.md             # 이 문서
```

## 🛠️ 기술 스택

- **pyautogui**: 마우스/키보드 자동화
- **pywinauto**: Windows GUI 자동화
- **pywin32**: Windows API 접근
- **pyperclip**: 클립보드 조작 (한글 입력)
- **tkinter**: GUI 인터페이스

