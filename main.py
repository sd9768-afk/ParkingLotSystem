import os
import threading
import pickle
import time
import os
import threading
import pickle
import time
import cv2
import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk


# Constants
WIDTH, HEIGHT = 107, 48
PREVIEW_MAX_W = 720


def load_positions(path='CarParkPos'):
    if not os.path.exists(path):
        return []
    try:
        with open(path, 'rb') as f:
            return pickle.load(f)
    except Exception:
        return []


def annotate_parking(img, img_pro, pos_list):
    free = 0
    for (x, y) in pos_list:
        crop = img_pro[y:y + HEIGHT, x:x + WIDTH]
        cnt = cv2.countNonZero(crop)
        if cnt < 900:
            color = (0, 255, 0)
            thickness = 3
            free += 1
        else:
            color = (0, 0, 255)
            thickness = 2
        cv2.rectangle(img, (x, y), (x + WIDTH, y + HEIGHT), color, thickness)
        cv2.putText(img, str(cnt), (x, y + HEIGHT - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
    cv2.putText(img, f'Free: {free}/{len(pos_list)}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 200, 0), 2)
    return img


class ParkingGUI:
    def __init__(self, master):
        self.master = master
        master.title('Parking Space Detector')
        master.geometry('900x600')

        self.pos_list = load_positions('CarParkPos')

        # state
        self.file_path = None
        self.is_image = False
        self.previewing = False
        self.running = False
        self.paused = False
        self.cap = None
        self.preview_thread = None
        self.proc_thread = None

        left = tk.Frame(master)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        right = tk.Frame(master, bg='black')
        right.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH, padx=10, pady=10)

        tk.Label(left, text='Upload and Control', font=('Arial', 14)).pack(pady=(0, 10))
        self.upload_area = tk.Label(left, text='Upload a video or image', width=30, height=6, bg='#222', fg='white')
        self.upload_area.pack(pady=4)
        tk.Button(left, text='Upload File', width=20, command=self.open_file).pack(pady=6)
        self.start_btn = tk.Button(left, text='Start', width=20, command=self.start, state=tk.DISABLED)
        self.start_btn.pack(pady=6)
        self.pause_btn = tk.Button(left, text='Pause', width=20, command=self.toggle_pause, state=tk.DISABLED)
        self.pause_btn.pack(pady=6)
        self.stop_btn = tk.Button(left, text='Stop', width=20, command=self.stop, state=tk.DISABLED)
        self.stop_btn.pack(pady=6)
        self.status = tk.Label(left, text='Status: idle')
        self.status.pack(pady=(20, 0))

        self.preview_label = tk.Label(right, bg='black')
        self.preview_label.pack(expand=True)

        master.protocol('WM_DELETE_WINDOW', self._on_close)

    def _on_close(self):
        self.stop()
        self._stop_preview()
        try:
            self.master.destroy()
        except Exception:
            pass

    def open_file(self):
        p = filedialog.askopenfilename(title='Select image or video', filetypes=[('Media', '*.mp4;*.avi;*.mov;*.jpg;*.png;*.jpeg')])
        if not p:
            return
        # ensure no other threads/captures running
        self._stop_preview()
        self.stop()
        self.file_path = p
        ext = os.path.splitext(p)[1].lower()
        self.is_image = ext in ('.jpg', '.jpeg', '.png')
        self.upload_area.config(text=os.path.basename(p))
        self.status.config(text='Status: previewing')
        self.start_btn.config(state=tk.NORMAL)
        if self.is_image:
            img = cv2.imread(p)
            if img is None:
                messagebox.showerror('Error', 'Could not read image')
                return
            self._show_image_preview(img)
        else:
            self.cap = cv2.VideoCapture(p)
            if not self.cap.isOpened():
                messagebox.showerror('Error', 'Could not open video')
                return
            self.previewing = True
            self.preview_thread = threading.Thread(target=self._preview_video_loop, args=(self.cap,))
            self.preview_thread.daemon = True
            self.preview_thread.start()

    def _fit_preview(self, pil):
        if pil.width > PREVIEW_MAX_W:
            ratio = PREVIEW_MAX_W / pil.width
            new_size = (int(pil.width * ratio), int(pil.height * ratio))
            try:
                resample = Image.Resampling.LANCZOS
            except Exception:
                resample = Image.BICUBIC
            pil = pil.resize(new_size, resample)
        return pil

    def _show_image_preview(self, img):
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        pil = Image.fromarray(rgb)
        pil = self._fit_preview(pil)
        imgtk = ImageTk.PhotoImage(pil)
        self.preview_label.imgtk = imgtk
        self.preview_label.config(image=imgtk)

    def _preview_video_loop(self, cap):
        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        delay = 1.0 / fps
        while self.previewing and cap.isOpened():
            success, frame = cap.read()
            if not success:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil = Image.fromarray(rgb)
            pil = self._fit_preview(pil)
            imgtk = ImageTk.PhotoImage(pil)

            def update():
                self.preview_label.imgtk = imgtk
                self.preview_label.config(image=imgtk)

            self.master.after(0, update)
            time.sleep(delay)

    def _stop_preview(self):
        self.previewing = False
        if self.preview_thread and self.preview_thread.is_alive():
            self.preview_thread.join(timeout=0.5)
        if self.cap:
            try:
                self.cap.release()
            except Exception:
                pass
        self.preview_thread = None
        self.cap = None

    def start(self):
        if not self.file_path:
            messagebox.showwarning('No file', 'Please upload a file first')
            return
        # Stop preview before processing to avoid codec conflicts
        self._stop_preview()
        time.sleep(0.05)
        self.running = True
        self.status.config(text='Status: processing')
        self.start_btn.config(state=tk.DISABLED)
        self.pause_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.NORMAL)
        if self.is_image:
            self.proc_thread = threading.Thread(target=self._process_image, args=(self.file_path,))
        else:
            self.proc_thread = threading.Thread(target=self._process_video, args=(self.file_path,))
        self.proc_thread.daemon = True
        self.proc_thread.start()

    def toggle_pause(self):
        if not self.running:
            return
        self.paused = not self.paused
        self.pause_btn.config(text='Resume' if self.paused else 'Pause')

    def stop(self):
        self.running = False
        self.previewing = False
        self.paused = False
        self.start_btn.config(state=tk.NORMAL)
        self.pause_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.DISABLED)
        self.status.config(text='Status: idle')
        if self.cap:
            try:
                self.cap.release()
            except Exception:
                pass
        self.cap = None

    def _process_image(self, path):
        img = cv2.imread(path)
        if img is None:
            messagebox.showerror('Error', 'Could not read image')
            self.running = False
            return
        img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        img_blur = cv2.GaussianBlur(img_gray, (3, 3), 1)
        img_threshold = cv2.adaptiveThreshold(img_blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                              cv2.THRESH_BINARY_INV, 25, 16)
        img_median = cv2.medianBlur(img_threshold, 5)
        kernel = np.ones((3, 3), np.uint8)
        img_dilate = cv2.dilate(img_median, kernel, iterations=1)
        annotated = annotate_parking(img.copy(), img_dilate, self.pos_list)
        rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
        pil = Image.fromarray(rgb)
        pil = self._fit_preview(pil)
        imgtk = ImageTk.PhotoImage(pil)

        def update():
            self.preview_label.imgtk = imgtk
            self.preview_label.config(image=imgtk)
            self.status.config(text='Status: done (image)')

        self.master.after(0, update)
        self.running = False

    def _process_video(self, path):
        cap = cv2.VideoCapture(path)
        if not cap.isOpened():
            messagebox.showerror('Error', 'Could not open video for processing')
            self.running = False
            return
        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        delay = 1.0 / fps
        while self.running and cap.isOpened():
            if self.paused:
                time.sleep(0.1)
                continue
            success, frame = cap.read()
            if not success:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            img_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            img_blur = cv2.GaussianBlur(img_gray, (3, 3), 1)
            img_threshold = cv2.adaptiveThreshold(img_blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                                 cv2.THRESH_BINARY_INV, 25, 16)
            img_median = cv2.medianBlur(img_threshold, 5)
            kernel = np.ones((3, 3), np.uint8)
            img_dilate = cv2.dilate(img_median, kernel, iterations=1)
            annotated = annotate_parking(frame, img_dilate, self.pos_list)
            rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
            pil = Image.fromarray(rgb)
            pil = self._fit_preview(pil)
            imgtk = ImageTk.PhotoImage(pil)

            def update():
                self.preview_label.imgtk = imgtk
                self.preview_label.config(image=imgtk)

            self.master.after(0, update)
            time.sleep(delay)

        try:
            cap.release()
        except Exception:
            pass
        self.running = False
        self.master.after(0, lambda: self.status.config(text='Status: stopped'))


def main():
    root = tk.Tk()
    app = ParkingGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()


if __name__ == '__main__':
    main()



def main():
    root = tk.Tk()
    app = ParkingGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()