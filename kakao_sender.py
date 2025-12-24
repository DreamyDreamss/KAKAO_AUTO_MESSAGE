"""
카카오톡 PC 자동 메시지 전송 도구
Windows GUI 자동화를 사용하여 카카오톡 PC 버전에서 메시지를 자동 전송합니다.
"""

import time
import yaml
import pyautogui
import win32gui
import win32con
from typing import Optional
from datetime import datetime


class KakaoTalkSender:
    """카카오톡 PC 자동 메시지 전송 클래스"""
    
    def __init__(self, config_path: str = "config.yaml"):
        """
        초기화
        
        Args:
            config_path: 설정 파일 경로
        """
        self.config = self._load_config(config_path)
        self.kakao_hwnd: Optional[int] = None
        
        # 안전 설정 적용
        pyautogui.FAILSAFE = self.config['safety']['fail_safe']
        pyautogui.PAUSE = 0.1
        
    def _load_config(self, config_path: str) -> dict:
        """설정 파일 로드"""
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def find_kakao_window(self) -> bool:
        """
        카카오톡 메인 창 찾기
        
        Returns:
            카카오톡 창을 찾으면 True
        """
        def callback(hwnd, hwnds):
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd)
                if "카카오톡" in title:
                    hwnds.append(hwnd)
            return True
        
        hwnds = []
        win32gui.EnumWindows(callback, hwnds)
        
        if hwnds:
            self.kakao_hwnd = hwnds[0]
            print(f"✅ 카카오톡 창 발견: {win32gui.GetWindowText(self.kakao_hwnd)}")
            return True
        else:
            print("❌ 카카오톡 창을 찾을 수 없습니다. 카카오톡을 실행해주세요.")
            return False
    
    def activate_kakao_window(self) -> bool:
        """카카오톡 창 활성화"""
        if not self.kakao_hwnd:
            return False
        
        try:
            # 최소화 상태면 복원
            if win32gui.IsIconic(self.kakao_hwnd):
                win32gui.ShowWindow(self.kakao_hwnd, win32con.SW_RESTORE)
            
            # 창 활성화
            win32gui.SetForegroundWindow(self.kakao_hwnd)
            time.sleep(0.3)
            return True
        except Exception as e:
            print(f"❌ 창 활성화 실패: {e}")
            return False
    
    def find_chat_room(self, room_name: str) -> bool:
        """
        채팅방 찾기 및 열기
        
        Args:
            room_name: 채팅방 이름
            
        Returns:
            채팅방을 찾으면 True
        """
        if not self.activate_kakao_window():
            return False
        
        # Ctrl+F로 검색창 열기
        pyautogui.hotkey('ctrl', 'f')
        time.sleep(0.5)
        
        # 채팅방 이름 입력
        pyautogui.typewrite(room_name, interval=0.05) if room_name.isascii() else self._type_korean(room_name)
        time.sleep(0.5)
        
        # Enter로 첫 번째 결과 선택
        pyautogui.press('enter')
        time.sleep(0.5)
        
        print(f"✅ 채팅방 '{room_name}' 열기 시도")
        return True
    
    def _type_korean(self, text: str):
        """
        한글 텍스트 입력 (클립보드 사용)
        태그(@멘션)가 포함된 경우 특별 처리
        
        Args:
            text: 입력할 텍스트
        """
        import pyperclip
        import re
        
        # 태그 패턴 찾기: @이름 형태
        tag_pattern = r'@([^\s@]+)'
        
        # 태그가 있는지 확인
        if '@' in text:
            # 텍스트를 태그와 일반 텍스트로 분리
            parts = re.split(r'(@[^\s@]+)', text)
            
            for part in parts:
                if not part:
                    continue
                    
                if part.startswith('@'):
                    # 태그 처리: @ 입력 후 이름 입력, 자동완성에서 선택
                    self._type_tag(part[1:])  # @ 제외한 이름 전달
                else:
                    # 일반 텍스트: 클립보드로 붙여넣기
                    self._paste_text(part)
        else:
            # 태그 없으면 그냥 붙여넣기
            self._paste_text(text)
    
    def _paste_text(self, text: str):
        """클립보드를 통해 텍스트 붙여넣기"""
        import pyperclip
        
        try:
            original = pyperclip.paste()
        except:
            original = ""
        
        pyperclip.copy(text)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.1)
        
        try:
            pyperclip.copy(original)
        except:
            pass
    
    def _type_tag(self, name: str):
        """
        카카오톡 태그(@멘션) 입력
        
        Args:
            name: 태그할 사람 이름 (@ 제외)
        """
        import pyperclip
        
        # 1. @ 입력 (자동완성 트리거)
        pyautogui.press('@') if '@'.isascii() else pyautogui.typewrite('@')
        # 직접 @ 키 입력
        pyautogui.hotkey('shift', '2')  # 한글 키보드에서 @ 입력
        time.sleep(0.3)  # 자동완성 드롭다운 대기
        
        # 2. 이름 입력 (클립보드 사용)
        pyperclip.copy(name)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.5)  # 검색 결과 대기
        
        # 3. 첫 번째 결과 선택 (Enter 또는 Tab)
        pyautogui.press('enter')
        time.sleep(0.2)
        
        # 4. 태그 뒤에 공백 추가
        pyautogui.press('space')
        time.sleep(0.1)
    
    def send_message(self, message: str) -> bool:
        """
        메시지 전송
        
        Args:
            message: 전송할 메시지
            
        Returns:
            전송 성공 시 True
        """
        try:
            delay_before = self.config['safety']['delay_before_send']
            delay_after = self.config['safety']['delay_after_send']
            
            time.sleep(delay_before)
            
            # 메시지 입력
            self._type_korean(message)
            time.sleep(0.2)
            
            # Enter로 전송
            pyautogui.press('enter')
            time.sleep(delay_after)
            
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"📤 [{timestamp}] 메시지 전송: {message[:30]}...")
            return True
            
        except Exception as e:
            print(f"❌ 메시지 전송 실패: {e}")
            return False
    
    def open_chat_room_directly(self, room_name: str) -> bool:
        """
        채팅방 직접 열기 (이미 열려있는 채팅방 창 활용)
        
        Args:
            room_name: 채팅방 이름
            
        Returns:
            성공 시 True
        """
        def callback(hwnd, rooms):
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd)
                if room_name in title:
                    rooms.append(hwnd)
            return True
        
        rooms = []
        win32gui.EnumWindows(callback, rooms)
        
        if rooms:
            self.chat_hwnd = rooms[0]
            win32gui.SetForegroundWindow(self.chat_hwnd)
            time.sleep(0.3)
            print(f"✅ 채팅방 창 활성화: {room_name}")
            return True
        else:
            print(f"ℹ️ 채팅방 '{room_name}'이 열려있지 않습니다. 검색으로 찾습니다.")
            return self.find_chat_room(room_name)
    
    def run(self):
        """메인 실행 루프"""
        chat_room = self.config['chat_room']['name']
        message = self.config['message']['text']
        interval = self.config['schedule']['interval_seconds']
        repeat_count = self.config['schedule']['repeat_count']
        
        print("=" * 50)
        print("🚀 카카오톡 자동 메시지 전송 시작")
        print(f"   채팅방: {chat_room}")
        print(f"   메시지: {message}")
        print(f"   간격: {interval}초")
        print(f"   반복: {'무한' if repeat_count == 0 else f'{repeat_count}회'}")
        print("=" * 50)
        print("⚠️ 중단하려면 마우스를 화면 모서리로 이동하거나 Ctrl+C")
        print()
        
        # 카카오톡 창 찾기
        if not self.find_kakao_window():
            return
        
        # 채팅방 열기
        if not self.open_chat_room_directly(chat_room):
            return
        
        # 메시지 반복 전송
        count = 0
        try:
            while True:
                if repeat_count > 0 and count >= repeat_count:
                    print(f"\n✅ 총 {count}회 전송 완료!")
                    break
                
                # 채팅방 활성화 확인
                self.open_chat_room_directly(chat_room)
                
                # 메시지 전송
                if self.send_message(message):
                    count += 1
                
                if repeat_count == 0 or count < repeat_count:
                    print(f"⏳ {interval}초 대기 중... (전송 횟수: {count})")
                    time.sleep(interval)
                    
        except KeyboardInterrupt:
            print(f"\n\n🛑 사용자에 의해 중단됨 (총 {count}회 전송)")
        except pyautogui.FailSafeException:
            print(f"\n\n🛑 안전 장치 작동 - 마우스가 모서리로 이동함 (총 {count}회 전송)")


def main():
    """메인 함수"""
    sender = KakaoTalkSender()
    sender.run()


if __name__ == "__main__":
    main()

