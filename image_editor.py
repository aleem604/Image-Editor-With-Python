

from pathlib import Path
from tkinter import HORIZONTAL, Canvas, Image, Tk, colorchooser, filedialog, ttk
from PIL import Image, ImageTk
import cv2
import numpy as np

from point import Point


class ImageEditor:
    CANVAS_SIZE = (300, 400)
    IMAGE_TYPES = [("Image files", "*.jpg *.jpeg *.png *.bmp *.gif")]

    def __init__(self, root: Tk):
        self.root = root
        self.path: Path | None = None
        self.original: np.ndarray | None = None
        self.current: np.ndarray | None = None
        self.preview: np.ndarray | None = None

        self.scale = 1.0
        self.tk_image = None
        self.side = None
        self.rect_id = None
        self.start = Point()
        self.last = Point()
        self.color_rgb = (255, 0, 0)
        self.color_hex = "#ff0000"
        self.pending_text = ""

        self.build_ui()

    # ---------------- UI ----------------

    def build_ui(self):
        self.root.geometry("780x630+250+10")
        self.root.title("Image Editor - Tkinter + OpenCV")

        header = ttk.Frame(self.root)
        header.pack(fill="x", pady=10)

        ttk.Label(header, text="📷", font=("Arial", 28)).grid(row=0, column=0, rowspan=2, padx=10)
        ttk.Label(header, text="Image Editor App", font=("Arial", 15, "bold")).grid(row=0, column=1, sticky="w")
        ttk.Label(header, text="Upload, edit, preview, apply and save images.").grid(row=1, column=1, sticky="w")

        self.main = ttk.Frame(self.root, relief="ridge", padding=(20, 15))
        self.main.pack(fill="both", expand=True, padx=10, pady=10)

        actions = [
            ("Upload Image", self.upload),
            ("Crop", self.crop_mode),
            ("Add Text", self.text_panel),
            ("Draw", self.draw_mode),
            ("Filters", self.filter_panel),
            ("Blur", self.blur_panel),
            ("Adjust", self.adjust_panel),
            ("Rotate", self.rotate_panel),
            ("Flip", self.flip_panel),
            ("Save As", self.save),
        ]

        for row, (text, cmd) in enumerate(actions):
            ttk.Button(self.main, text=text, command=cmd).grid(row=row, column=0, padx=5, pady=5, sticky="ew")

        self.canvas = Canvas(self.main, bg="gray", width=self.CANVAS_SIZE[0], height=self.CANVAS_SIZE[1])
        self.canvas.grid(row=0, column=1, rowspan=len(actions), padx=20)

        footer = ttk.Frame(self.root)
        footer.pack(fill="x", pady=10)

        for col, (text, cmd) in enumerate([
            ("Apply", self.apply),
            ("Cancel", self.cancel),
            ("Revert All", self.revert),
        ]):
            ttk.Button(footer, text=text, command=cmd).grid(row=0, column=col, padx=5)

    def clear_panel(self):
        if self.side:
            self.side.destroy()

        for event in ("<ButtonPress-1>", "<B1-Motion>", "<ButtonRelease-1>"):
            self.canvas.unbind(event)

        if self.current is not None:
            self.show(self.current)

        self.side = ttk.Frame(self.main, relief="groove", padding=(15, 12))
        self.side.grid(row=0, column=2, rowspan=10, padx=10, sticky="n")

    def require_image(self) -> bool:
        return self.current is not None

    def add_buttons(self, items):
        self.clear_panel()
        for row, (text, cmd) in enumerate(items):
            ttk.Button(self.side, text=text, command=cmd).grid(row=row, column=0, pady=3, sticky="ew")

    # ---------------- Core ----------------

    def upload(self):
        filename = filedialog.askopenfilename(filetypes=self.IMAGE_TYPES)
        if not filename:
            return

        image = cv2.imread(filename)
        if image is None:
            return

        self.path = Path(filename)
        self.original = image
        self.current = image.copy()
        self.preview = image.copy()
        self.show(self.current)

    def save(self):
        if self.current is None:
            return

        ext = self.path.suffix if self.path else ".png"
        filename = filedialog.asksaveasfilename(
            defaultextension=ext,
            filetypes=[("Image files", f"*{ext}"), ("All files", "*.*")]
        )

        if filename:
            cv2.imwrite(filename, self.current)
            self.path = Path(filename)

    def apply(self):
        if self.preview is not None:
            self.current = self.preview.copy()
            self.show(self.current)

    def cancel(self):
        if self.current is not None:
            self.preview = self.current.copy()
            self.show(self.current)

    def revert(self):
        if self.original is not None:
            self.current = self.original.copy()
            self.preview = self.original.copy()
            self.show(self.current)

    def show(self, image: np.ndarray):
        self.canvas.delete("all")

        img = cv2.cvtColor(image, cv2.COLOR_BGR2RGB) if image.ndim == 3 else image
        h, w = img.shape[:2]
        max_w, max_h = self.CANVAS_SIZE

        factor = min(max_w / w, max_h / h, 1)
        new_w, new_h = int(w * factor), int(h * factor)
        self.scale = 1 / factor

        if factor < 1:
            img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)

        self.tk_image = ImageTk.PhotoImage(Image.fromarray(img))
        self.canvas.config(width=new_w, height=new_h)
        self.canvas.create_image(new_w // 2, new_h // 2, image=self.tk_image)

    def set_preview(self, image: np.ndarray):
        self.preview = image
        self.show(image)

    def odd(self, value) -> int:
        value = max(1, int(float(value)))
        return value if value % 2 else value + 1

    def canvas_to_image(self, x, y) -> tuple[int, int]:
        return int(x * self.scale), int(y * self.scale)

    # ---------------- Crop ----------------

    def crop_mode(self):
        if not self.require_image():
            return

        self.clear_panel()
        self.canvas.bind("<ButtonPress-1>", self.crop_start)
        self.canvas.bind("<B1-Motion>", self.crop_drag)
        self.canvas.bind("<ButtonRelease-1>", self.crop_end)

    def crop_start(self, event):
        self.start = Point(event.x, event.y)
        self.rect_id = None

    def crop_drag(self, event):
        if self.rect_id:
            self.canvas.delete(self.rect_id)

        self.rect_id = self.canvas.create_rectangle(
            self.start.x, self.start.y, event.x, event.y,
            outline="red",
            width=2
        )

    def crop_end(self, event):
        if self.current is None:
            return

        x1, x2 = sorted([self.start.x, event.x])
        y1, y2 = sorted([self.start.y, event.y])

        x1, y1 = self.canvas_to_image(x1, y1)
        x2, y2 = self.canvas_to_image(x2, y2)

        if x2 > x1 and y2 > y1:
            self.set_preview(self.current[y1:y2, x1:x2])

    # ---------------- Text ----------------

    def text_panel(self):
        if not self.require_image():
            return

        self.clear_panel()

        entry = ttk.Entry(self.side, width=22)
        ttk.Label(self.side, text="Text").grid(row=0, column=0, pady=4)
        entry.grid(row=1, column=0, pady=4)

        ttk.Button(self.side, text="Pick Color", command=self.pick_color).grid(row=2, column=0, pady=4)
        ttk.Button(self.side, text="Place Text", command=lambda: self.text_mode(entry.get())).grid(row=3, column=0, pady=4)

    def text_mode(self, text: str):
        if not text.strip():
            return

        self.pending_text = text
        self.clear_panel()
        ttk.Label(self.side, text="Click image to place text").grid(row=0, column=0)
        self.canvas.bind("<ButtonPress-1>", self.place_text)

    def place_text(self, event):
        if self.current is None:
            return

        x, y = self.canvas_to_image(event.x, event.y)
        r, g, b = self.color_rgb

        image = self.current.copy()
        cv2.putText(
            image,
            self.pending_text,
            (x, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (b, g, r),
            2,
            cv2.LINE_AA,
        )
        self.set_preview(image)

    # ---------------- Draw ----------------

    def draw_mode(self):
        if not self.require_image():
            return

        self.clear_panel()
        ttk.Button(self.side, text="Pick Color", command=self.pick_color).grid(row=0, column=0, pady=5)

        self.preview = self.current.copy()
        self.canvas.bind("<ButtonPress-1>", self.draw_start)
        self.canvas.bind("<B1-Motion>", self.draw)

    def draw_start(self, event):
        self.last = Point(event.x, event.y)

    def draw(self, event):
        if self.preview is None:
            return

        x1, y1 = self.canvas_to_image(self.last.x, self.last.y)
        x2, y2 = self.canvas_to_image(event.x, event.y)

        r, g, b = self.color_rgb
        cv2.line(self.preview, (x1, y1), (x2, y2), (b, g, r), max(1, int(2 * self.scale)))

        self.last = Point(event.x, event.y)
        self.show(self.preview)

    def pick_color(self):
        rgb, hex_code = colorchooser.askcolor(title="Choose Color")
        if rgb and hex_code:
            self.color_rgb = tuple(map(int, rgb))
            self.color_hex = hex_code

    # ---------------- Filters ----------------

    def filter_panel(self):
        if not self.require_image():
            return

        self.add_buttons([
            ("Negative", lambda: self.set_preview(cv2.bitwise_not(self.current))),
            ("Black & White", self.black_white),
            ("Stylisation", lambda: self.set_preview(cv2.stylization(self.current, sigma_s=150, sigma_r=0.25))),
            ("Sketch", self.sketch),
            ("Emboss", lambda: self.kernel_filter([[-1, -1, 0], [-1, 0, 1], [0, 1, 1]])),
            ("Sepia", lambda: self.kernel_filter([[0.272, 0.534, 0.131], [0.349, 0.686, 0.168], [0.393, 0.769, 0.189]])),
            ("Binary Threshold", self.binary),
            ("Erosion", lambda: self.morph(cv2.erode)),
            ("Dilation", lambda: self.morph(cv2.dilate)),
        ])

    def black_white(self):
        gray = cv2.cvtColor(self.current, cv2.COLOR_BGR2GRAY)
        self.set_preview(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR))

    def sketch(self):
        _, image = cv2.pencilSketch(self.current, sigma_s=60, sigma_r=0.5, shade_factor=0.02)
        self.set_preview(image)

    def kernel_filter(self, kernel):
        self.set_preview(cv2.filter2D(self.current, -1, np.array(kernel, dtype=np.float32)))

    def binary(self):
        gray = cv2.cvtColor(self.current, cv2.COLOR_BGR2GRAY)
        _, image = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        self.set_preview(cv2.cvtColor(image, cv2.COLOR_GRAY2BGR))

    def morph(self, operation):
        kernel = np.ones((5, 5), np.uint8)
        self.set_preview(operation(self.current, kernel, iterations=1))

    # ---------------- Blur / Adjust ----------------

    def blur_panel(self):
        if not self.require_image():
            return

        self.clear_panel()
        self.slider("Averaging Blur", 1, 31, 1, lambda v: self.set_preview(cv2.blur(self.current, (self.odd(v), self.odd(v)))))
        self.slider("Gaussian Blur", 1, 31, 1, lambda v: self.set_preview(cv2.GaussianBlur(self.current, (self.odd(v), self.odd(v)), 0)))
        self.slider("Median Blur", 1, 31, 1, lambda v: self.set_preview(cv2.medianBlur(self.current, self.odd(v))))

    def adjust_panel(self):
        if not self.require_image():
            return

        self.clear_panel()
        self.slider("Brightness", 0.5, 1.5, 0.1, lambda v: self.set_preview(cv2.convertScaleAbs(self.current, alpha=float(v))))
        self.slider("Contrast", -50, 50, 1, lambda v: self.set_preview(cv2.convertScaleAbs(self.current, alpha=1, beta=float(v))))

    def slider(self, label, start, end, step, command):
        row = len(self.side.grid_slaves())
        ttk.Label(self.side, text=label).grid(row=row, column=0, pady=4)

        scale = ttk.Scale(
            self.side,
            from_=start,
            to=end,
            orient=HORIZONTAL,
            command=command,
        )
        scale.grid(row=row + 1, column=0, pady=4, sticky="ew")

    # ---------------- Rotate / Flip ----------------

    def rotate_panel(self):
        if not self.require_image():
            return

        self.add_buttons([
            ("Rotate Left", lambda: self.set_preview(cv2.rotate(self.current, cv2.ROTATE_90_COUNTERCLOCKWISE))),
            ("Rotate Right", lambda: self.set_preview(cv2.rotate(self.current, cv2.ROTATE_90_CLOCKWISE))),
        ])

    def flip_panel(self):
        if not self.require_image():
            return

        self.add_buttons([
            ("Flip Vertical", lambda: self.set_preview(cv2.flip(self.current, 0))),
            ("Flip Horizontal", lambda: self.set_preview(cv2.flip(self.current, 1))),
        ])
