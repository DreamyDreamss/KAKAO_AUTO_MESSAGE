"""
카카오톡 자동 메시지 전송 - GUI 버전
tkinter를 사용한 간단한 GUI 인터페이스
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import time
from datetime import datetime
from kakao_sender import KakaoTalkSender


class KakaoSenderGUI:
    """GUI 인터페이스"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("카카오톡 자동 메시지 전송")
        self.root.geometry("500x600")
        self.root.resizable(False, False)
        
        self.is_running = False
        self.sender_thread = None
        
        self._setup_ui()
        
    def _setup_ui(self):
        """UI 구성"""
        # 스타일 설정
        style = ttk.Style()
        style.configure("TLabel", font=("맑은 고딕", 10))
        style.configure("TButton", font=("맑은 고딕", 10))
        style.configure("Header.TLabel", font=("맑은 고딕", 14, "bold"))
        
        # 메인 프레임
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 제목
        title_label = ttk.Label(main_frame, text="🗨️ 카카오톡 자동 메시지", style="Header.TLabel")
        title_label.pack(pady=(0, 20))
        
        # 채팅방 이름
        room_frame = ttk.LabelFrame(main_frame, text="채팅방 설정", padding="10")
        room_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(room_frame, text="채팅방 이름:").pack(anchor=tk.W)
        self.room_entry = ttk.Entry(room_frame, width=50)
        self.room_entry.pack(fill=tk.X, pady=(5, 0))
        self.room_entry.insert(0, "테스트 채팅방")
        
        # 메시지 내용
        msg_frame = ttk.LabelFrame(main_frame, text="메시지 설정", padding="10")
        msg_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(msg_frame, text="전송할 메시지:").pack(anchor=tk.W)
        self.message_text = tk.Text(msg_frame, height=3, font=("맑은 고딕", 10))
        self.message_text.pack(fill=tk.X, pady=(5, 0))
        self.message_text.insert("1.0", "안녕하세요!")
        
        # 스케줄 설정
        schedule_frame = ttk.LabelFrame(main_frame, text="반복 설정", padding="10")
        schedule_frame.pack(fill=tk.X, pady=(0, 10))
        
        interval_frame = ttk.Frame(schedule_frame)
        interval_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(interval_frame, text="전송 간격:").pack(side=tk.LEFT)
        self.interval_var = tk.StringVar(value="60")
        self.interval_entry = ttk.Entry(interval_frame, textvariable=self.interval_var, width=10)
        self.interval_entry.pack(side=tk.LEFT, padx=5)
        ttk.Label(interval_frame, text="초").pack(side=tk.LEFT)
        
        repeat_frame = ttk.Frame(schedule_frame)
        repeat_frame.pack(fill=tk.X)
        
        ttk.Label(repeat_frame, text="반복 횟수:").pack(side=tk.LEFT)
        self.repeat_var = tk.StringVar(value="10")
        self.repeat_entry = ttk.Entry(repeat_frame, textvariable=self.repeat_var, width=10)
        self.repeat_entry.pack(side=tk.LEFT, padx=5)
        ttk.Label(repeat_frame, text="회 (0 = 무한)").pack(side=tk.LEFT)
        
        # 중지 키워드 설정
        stop_frame = ttk.LabelFrame(main_frame, text="자동 중지 설정", padding="10")
        stop_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(stop_frame, text="중지 키워드 (채팅방에 이 단어가 나오면 멈춤):").pack(anchor=tk.W)
        self.stop_keyword_entry = ttk.Entry(stop_frame, width=50)
        self.stop_keyword_entry.pack(fill=tk.X, pady=(5, 0))
        self.stop_keyword_entry.insert(0, "")  # 기본값 비워둠
        
        ttk.Label(stop_frame, text="💡 비워두면 키워드 체크 안 함 | 예: 강화성공, 완료", 
                  font=("맑은 고딕", 8), foreground="gray").pack(anchor=tk.W, pady=(2, 0))
        
        # 버튼
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(10, 10))
        
        self.start_btn = ttk.Button(btn_frame, text="▶️ 시작", command=self.start_sending)
        self.start_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.stop_btn = ttk.Button(btn_frame, text="⏹️ 중지", command=self.stop_sending, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT)
        
        # 로그
        log_frame = ttk.LabelFrame(main_frame, text="로그", padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, font=("Consolas", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # 상태바
        self.status_var = tk.StringVar(value="준비됨")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(fill=tk.X, pady=(10, 0))
        
    def log(self, message: str):
        """로그 추가"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        
    def start_sending(self):
        """메시지 전송 시작"""
        room_name = self.room_entry.get().strip()
        message = self.message_text.get("1.0", tk.END).strip()
        
        if not room_name:
            messagebox.showerror("오류", "채팅방 이름을 입력해주세요.")
            return
        
        if not message:
            messagebox.showerror("오류", "메시지를 입력해주세요.")
            return
        
        try:
            interval = int(self.interval_var.get())
            repeat_count = int(self.repeat_var.get())
        except ValueError:
            messagebox.showerror("오류", "간격과 반복 횟수는 숫자로 입력해주세요.")
            return
        
        self.is_running = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status_var.set("실행 중...")
        
        # 중지 키워드
        stop_keyword = self.stop_keyword_entry.get().strip()
        
        # 별도 스레드에서 실행
        self.sender_thread = threading.Thread(
            target=self._sending_loop,
            args=(room_name, message, interval, repeat_count, stop_keyword),
            daemon=True
        )
        self.sender_thread.start()
        
    def _sending_loop(self, room_name: str, message: str, interval: int, repeat_count: int, stop_keyword: str = ""):
        """메시지 전송 루프 (별도 스레드)"""
        import pyautogui
        import win32gui
        import win32con
        import pyperclip
        
        pyautogui.FAILSAFE = True
        
        self.log(f"시작: 채팅방='{room_name}', 간격={interval}초")
        if stop_keyword:
            self.log(f"🔍 중지 키워드: '{stop_keyword}'")
        
        # 채팅방 창 찾기
        def find_chat_window():
            def callback(hwnd, rooms):
                if win32gui.IsWindowVisible(hwnd):
                    title = win32gui.GetWindowText(hwnd)
                    if room_name in title:
                        rooms.append(hwnd)
                return True
            
            rooms = []
            win32gui.EnumWindows(callback, rooms)
            return rooms[0] if rooms else None
        
        chat_hwnd = find_chat_window()
        if not chat_hwnd:
            self.log(f"❌ 채팅방 '{room_name}'을 찾을 수 없습니다.")
            self.log("   해당 채팅방을 먼저 열어주세요.")
            self._reset_ui()
            return
        
        self.log(f"✅ 채팅방 발견")
        
        count = 0
        try:
            while self.is_running:
                if repeat_count > 0 and count >= repeat_count:
                    self.log(f"✅ 완료: 총 {count}회 전송")
                    break
                
                # 창 활성화
                try:
                    if win32gui.IsIconic(chat_hwnd):
                        win32gui.ShowWindow(chat_hwnd, win32con.SW_RESTORE)
                    win32gui.SetForegroundWindow(chat_hwnd)
                    time.sleep(0.3)
                except:
                    self.log("⚠️ 창 활성화 실패, 재시도...")
                    chat_hwnd = find_chat_window()
                    if not chat_hwnd:
                        self.log("❌ 채팅방을 찾을 수 없습니다.")
                        break
                    continue
                
                # 중지 키워드 체크 (메시지 전송 전)
                if stop_keyword:
                    chat_text = self._read_chat_content(chat_hwnd)
                    if stop_keyword in chat_text:
                        self.log(f"🎯 중지 키워드 '{stop_keyword}' 발견!")
                        self.log("⏹️ 자동 중지됨")
                        break
                
                # 메시지 입력 (태그 처리 포함)
                self._type_message_with_tags(message)
                time.sleep(0.2)
                
                # 전송
                pyautogui.press('enter')
                count += 1
                self.log(f"📤 메시지 전송 ({count}회)")
                
                # 전송 후에도 키워드 체크 (응답 확인용)
                if stop_keyword:
                    time.sleep(1.5)  # 응답 대기
                    chat_text = self._read_chat_content(chat_hwnd)
                    if stop_keyword in chat_text:
                        self.log(f"🎯 중지 키워드 '{stop_keyword}' 발견!")
                        self.log("⏹️ 자동 중지됨")
                        break
                
                if repeat_count == 0 or count < repeat_count:
                    for i in range(interval):
                        if not self.is_running:
                            break
                        time.sleep(1)
                        
        except pyautogui.FailSafeException:
            self.log("🛑 안전 장치 작동")
        except Exception as e:
            self.log(f"❌ 오류: {e}")
        
        self.log(f"종료: 총 {count}회 전송")
        self._reset_ui()
    
    def _type_message_with_tags(self, message: str):
        """
        태그(@멘션) 포함 메시지 입력
        
        순서: @ 입력 → 이름 입력 → Enter(태그 선택) → 나머지 텍스트
        
        Args:
            message: 전송할 메시지 (예: "@플레이봇 강화")
        """
        import re
        import pyperclip
        import pyautogui
        
        # 태그가 있는지 확인
        if '@' in message:
            # 텍스트를 태그와 일반 텍스트로 분리
            # "@플레이봇 강화" → ["", "@플레이봇", " 강화"]
            parts = re.split(r'(@[^\s]+)', message)
            
            for part in parts:
                if not part:
                    continue
                    
                if part.startswith('@'):
                    # 태그 처리: @ 제외한 이름 전달
                    name = part[1:]
                    self._type_tag(name)
                else:
                    # 일반 텍스트 (앞뒤 공백 포함해서 그대로)
                    text = part.lstrip()  # 앞 공백만 제거 (태그 뒤 공백)
                    if text:
                        pyperclip.copy(text)
                        pyautogui.hotkey('ctrl', 'v')
                        time.sleep(0.1)
        else:
            # 태그 없으면 그냥 붙여넣기
            pyperclip.copy(message)
            pyautogui.hotkey('ctrl', 'v')
    
    def _type_tag(self, name: str):
        """
        카카오톡 태그(@멘션) 입력
        
        순서:
        1. @ 입력 (자동완성 창 트리거)
        2. 이름 입력 (검색)
        3. Enter (태그 선택)
        
        Args:
            name: 태그할 사람 이름 (@ 제외)
        """
        import pyperclip
        import pyautogui
        
        # 1. @ 입력 - 클립보드로 직접 입력
        pyperclip.copy('@')
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.5)  # 자동완성 드롭다운 대기 (중요!)
        
        # 2. 이름 입력
        pyperclip.copy(name)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.7)  # 검색 결과 대기 (중요!)
        
        # 3. 첫 번째 결과 선택 (Enter)
        pyautogui.press('enter')
        time.sleep(0.3)
        
        # 4. 태그 완료 후 공백 추가 (다음 텍스트와 구분)
        pyautogui.press('space')
        time.sleep(0.1)
    
    def _read_chat_content(self, chat_hwnd) -> str:
        """
        채팅방 내용 읽기 (최근 메시지 확인용)
        
        방법: 채팅 영역 클릭 → Ctrl+A → Ctrl+C → 클립보드에서 읽기
        
        Args:
            chat_hwnd: 채팅방 창 핸들
            
        Returns:
            채팅 내용 텍스트
        """
        import pyautogui
        import pyperclip
        import win32gui
        import win32con
        
        try:
            # 현재 클립보드 백업
            try:
                original_clipboard = pyperclip.paste()
            except:
                original_clipboard = ""
            
            # 창 활성화
            if win32gui.IsIconic(chat_hwnd):
                win32gui.ShowWindow(chat_hwnd, win32con.SW_RESTORE)
            win32gui.SetForegroundWindow(chat_hwnd)
            time.sleep(0.2)
            
            # 채팅 영역으로 포커스 이동 (Alt+방향키 또는 Tab)
            # 입력창이 아닌 채팅 내용 영역 선택 시도
            pyautogui.hotkey('ctrl', 'shift', 'end')  # 맨 아래로
            time.sleep(0.1)
            
            # 최근 메시지 영역 선택 (Shift+PgUp으로 일부 선택)
            pyautogui.hotkey('shift', 'ctrl', 'home')  # 위로 선택
            time.sleep(0.1)
            
            # 복사
            pyautogui.hotkey('ctrl', 'c')
            time.sleep(0.2)
            
            # Esc로 선택 해제
            pyautogui.press('escape')
            time.sleep(0.1)
            
            # 클립보드에서 읽기
            try:
                chat_text = pyperclip.paste()
            except:
                chat_text = ""
            
            # 클립보드 복원
            try:
                pyperclip.copy(original_clipboard)
            except:
                pass
            
            return chat_text
            
        except Exception as e:
            self.log(f"⚠️ 채팅 읽기 실패: {e}")
            return ""
        
    def _reset_ui(self):
        """UI 초기화"""
        self.is_running = False
        self.root.after(0, lambda: self.start_btn.config(state=tk.NORMAL))
        self.root.after(0, lambda: self.stop_btn.config(state=tk.DISABLED))
        self.root.after(0, lambda: self.status_var.set("준비됨"))
        
    def stop_sending(self):
        """전송 중지"""
        self.is_running = False
        self.log("⏹️ 중지 요청됨...")
        
    def run(self):
        """GUI 실행"""
        self.root.mainloop()


def main():
    app = KakaoSenderGUI()
    app.run()


if __name__ == "__main__":
    main()

