import cv2
import mediapipe as mp
import numpy as np
import time
import pyttsx3
import threading
from queue import Queue

engine = pyttsx3.init()
engine.setProperty('rate', 150)
engine.setProperty('volume', 0.9)

voices = engine.getProperty('voices')
female_voice_id = None
for voice in voices:
    if 'female' in voice.name.lower() or 'woman' in voice.name.lower():
        female_voice_id = voice.id
        break

if female_voice_id:
    engine.setProperty('voice', female_voice_id)

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)

cap = cv2.VideoCapture(0)

last_detection_time = 0
cooldown_duration = 2

current_text = ""
text_display_time = 0
text_duration = 3

speech_queue = Queue()
spoken_texts = set()

def count_fingers(hand_landmarks):
    """Hitung jumlah jari yang terangkat"""
    fingers_up = []
    
    if hand_landmarks[4].x < hand_landmarks[3].x:
        fingers_up.append(1)
    else:
        fingers_up.append(0)
    
    for tip in [8, 12, 16, 20]:
        if hand_landmarks[tip].y < hand_landmarks[tip - 2].y:
            fingers_up.append(1)
        else:
            fingers_up.append(0)
    
    return fingers_up

def detect_gesture(hand_landmarks, handedness):
    """Deteksi gesture berdasarkan posisi jari"""
    fingers_up = count_fingers(hand_landmarks)
    total_fingers = sum(fingers_up)
    
    thumb_tip = hand_landmarks[4]
    index_tip = hand_landmarks[8]
    middle_tip = hand_landmarks[12]
    ring_tip = hand_landmarks[16]
    pinky_tip = hand_landmarks[20]
    
    def distance(p1, p2):
        return ((p1.x - p2.x)**2 + (p1.y - p2.y)**2)**0.5
    
    thumb_index_dist = distance(thumb_tip, index_tip)
    thumb_pinky_dist = distance(thumb_tip, pinky_tip)
    
    if fingers_up == [0, 1, 1, 1, 0]:
        return "PERKENALKAN"
    
    if fingers_up == [0, 1, 0, 0, 0]:
        return "IKSAN"
    
    if fingers_up == [1, 0, 0, 0, 0]:
        return "NAMA SAYA"
    
    if fingers_up == [0, 1, 1, 0, 0]:
        return "DARI KELAS X RPL 1"
    
    if total_fingers == 5:
        return "HALO SEMUA"
    
    if total_fingers == 0:
        return "TERIMA KASIH"
    
    return None

def speech_worker():
    """Thread worker untuk membacakan teks dari queue"""
    while True:
        text = speech_queue.get()
        if text is None:
            break
        try:
            engine.say(text)
            engine.runAndWait()
            spoken_texts.add(text)
        except Exception as e:
            print(f"Error dalam text-to-speech: {e}")
        speech_queue.task_done()

def queue_speech(text):
    """Menambahkan teks ke queue untuk dibacakan"""
    speech_queue.put(text)

def draw_text_on_frame(frame, text, x=10, y=30):
    """Draw text on frame dengan background"""
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 1
    font_color = (255, 255, 255)
    font_thickness = 2
    bg_color = (0, 0, 0)
    
    text_size = cv2.getTextSize(text, font, font_scale, font_thickness)[0]
    
    cv2.rectangle(frame, (x - 5, y - text_size[1] - 10), 
                  (x + text_size[0] + 10, y + 5), bg_color, -1)
    
    cv2.putText(frame, text, (x, y), font, font_scale, font_color, font_thickness)

def main():
    global last_detection_time, current_text, text_display_time
    
    speech_thread = threading.Thread(target=speech_worker, daemon=True)
    speech_thread.start()
    
    print("=" * 50)
    print("halo! selamat datang di aplikasi perkenalan diri dengan gestur tangan")
    print("=" * 50)
    
    startup_text = "welcome to the hand gesture recognition application"
    print(f"\n[AI] {startup_text}")
    queue_speech(startup_text)
    current_text = startup_text
    text_display_time = time.time()
    
    print("\nGestur yang dapat dikenali:")
    gestures_info = [
        "1. 5 jari terbuka = Halo semua",
        "2. Telunjuk + Tengah = Perkenalkan",
        "3. Hanya Jempol = Nama saya Iksan",
        "4. Hanya Telunjuk = IKSAN",
        "5. Telunjuk + Tengah + Manis = Dari kelas sepuluh rekayasa perangkat lunak 1",
        "6. Tangan Menggenggam = Terima kasih"
    ]
    
    for info in gestures_info:
        print(info)
    
    print("\nTekan 'Q' untuk keluar")
    print("=" * 50 + "\n")
    
    instructions = "Mulai dengan lakukan gestur tangan di depan kamera"
    print(f"[AI] {instructions}")
    queue_speech(instructions)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame = cv2.flip(frame, 1)
        h, w, c = frame.shape
        
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        results = hands.process(rgb_frame)
        
        current_time = time.time()
        
        if current_time - text_display_time < text_duration:
            draw_text_on_frame(frame, current_text, x=10, y=40)
        
        if results.multi_hand_landmarks and results.multi_handedness:
            for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS
                )
                
                current_time = time.time()
                if current_time - last_detection_time > cooldown_duration:
                    gesture = detect_gesture(hand_landmarks.landmark, handedness)
                    if gesture:
                        print(f"[DETECTED] {gesture}")
                        current_text = gesture
                        text_display_time = current_time
                        last_detection_time = current_time
                        queue_speech(gesture)
        
        cv2.imshow('Hand Gesture Recognizer', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            closing_text = "Terima kasih telah menggunakan aplikasi ini"
            print(f"[AI] {closing_text}")
            queue_speech(closing_text)
            print("\nTerima kasih! Program ditutup.")
            break
    
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()