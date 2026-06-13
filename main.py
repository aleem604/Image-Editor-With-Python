from tkinter import ttk, Tk, PhotoImage, Canvas, filedialog, colorchooser, RIDGE, GROOVE, ROUND, Scale, HORIZONTAL
import cv2
from PIL import ImageTk, Image
import numpy as np
import os


class FrontEnd:
    def __init__(self, master):
        self.master = master
        self.initialize_attributes()
        self.menu_initialization()

    def initialize_attributes(self):
        """Initialize all instance attributes"""
        self.filename = None
        self.original_image = None
        self.edited_image = None
        self.filtered_image = None
        self.ratio = 1.0
        self.rectangle_id = None
        self.crop_start_x = 0
        self.crop_start_y = 0
        self.crop_end_x = 0
        self.crop_end_y = 0
        self.color_code = ((255, 0, 0), '#ff0000')
        self.text_extracted = ""
        self.text_on_image = None
        self.side_frame = None
        self.draw_ids = []
        self.x = 0
        self.y = 0

    def menu_initialization(self):
        """Initialize the main menu UI"""
        self.master.geometry('750x630+250+10')
        self.master.title('Image Editor App with Tkinter and OpenCV')
        self.create_header()
        self.create_main_menu()
        self.create_footer()

    def create_header(self):
        """Create the header section"""
        self.frame_header = ttk.Frame(self.master)
        self.frame_header.pack(fill='x', pady=10)
        
        # Load logo with error handling
        try:
            self.logo = PhotoImage(file='python_logo.gif').subsample(3, 3)
            ttk.Label(self.frame_header, image=self.logo).grid(row=0, column=0, rowspan=2, padx=10)
        except Exception as e:
            ttk.Label(self.frame_header, text="📷").grid(row=0, column=0, rowspan=2, padx=10)
        
        ttk.Label(self.frame_header, text='Welcome to the Image Editor App!', 
                 font=('Arial', 14, 'bold')).grid(row=0, column=1, sticky='w')
        ttk.Label(self.frame_header, text='Upload, edit and save your images easily!', 
                 font=('Arial', 10)).grid(row=1, column=1, sticky='w')

    def create_main_menu(self):
        """Create the main menu with buttons and canvas"""
        self.frame_menu = ttk.Frame(self.master)
        self.frame_menu.pack(fill='both', expand=True, padx=10, pady=10)
        self.frame_menu.config(relief=RIDGE, padding=(20, 15))

        # Buttons
        buttons = [
            ("Upload An Image", self.upload_action),
            ("Crop Image", self.crop_action),
            ("Add Text", self.text_action_1),
            ("Draw Over Image", self.draw_action),
            ("Apply Filters", self.filter_action),
            ("Blur/Smoothening", self.blur_action),
            ("Adjust Levels", self.adjust_action),
            ("Rotate", self.rotate_action),
            ("Flip", self.flip_action),
            ("Save As", self.save_action)
        ]

        for i, (text, command) in enumerate(buttons):
            ttk.Button(self.frame_menu, text=text, command=command).grid(
                row=i, column=0, padx=5, pady=5, sticky='ew')

        # Canvas for image display
        self.canvas = Canvas(self.frame_menu, bg="gray", width=300, height=400)
        self.canvas.grid(row=0, column=1, rowspan=len(buttons), padx=20)

    def create_footer(self):
        """Create the footer section with action buttons"""
        self.footer_frame = ttk.Frame(self.master)
        self.footer_frame.pack(fill='x', pady=10)

        ttk.Button(self.footer_frame, text="Apply", command=self.apply_action).grid(
            row=0, column=0, padx=5, pady=5)
        ttk.Button(self.footer_frame, text="Cancel", command=self.cancel_action).grid(
            row=0, column=1, padx=5, pady=5)
        ttk.Button(self.footer_frame, text="Revert All Changes", command=self.revert_action).grid(
            row=0, column=2, padx=5, pady=5)

    def refresh_side_frame(self):
        """Refresh the side frame and reset bindings"""
        if self.side_frame:
            self.side_frame.destroy()
        
        self.canvas.unbind("<ButtonPress>")
        self.canvas.unbind("<B1-Motion>")
        self.canvas.unbind("<ButtonRelease>")
        
        if self.edited_image is not None:
            self.display_image(self.edited_image)
        
        self.side_frame = ttk.Frame(self.frame_menu)
        self.side_frame.grid(row=0, column=2, rowspan=10, padx=10)
        self.side_frame.config(relief=GROOVE, padding=(20, 15))

    def upload_action(self):
        """Upload an image file"""
        self.filename = filedialog.askopenfilename(
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.gif")]
        )
        
        if self.filename:
            self.original_image = cv2.imread(self.filename)
            if self.original_image is None:
                return
            self.edited_image = self.original_image.copy()
            self.filtered_image = self.original_image.copy()
            self.display_image(self.edited_image)

    def display_image(self, image=None):
        """Display image on canvas"""
        if image is None:
            if self.edited_image is None:
                return
            image = self.edited_image.copy()
        
        self.canvas.delete("all")
        
        # Convert BGR to RGB
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        height, width = image.shape[:2]
        
        # Calculate new dimensions
        max_height, max_width = 400, 300
        if height > max_height or width > max_width:
            ratio = min(max_width / width, max_height / height)
            new_width = int(width * ratio)
            new_height = int(height * ratio)
            self.ratio = height / new_height
            image = cv2.resize(image, (new_width, new_height))
        else:
            new_width, new_height = width, height
            self.ratio = 1.0
        
        # Convert to PhotoImage
        self.photo_image = ImageTk.PhotoImage(Image.fromarray(image))
        
        self.canvas.config(width=new_width, height=new_height)
        self.canvas.create_image(new_width // 2, new_height // 2, image=self.photo_image)

    def apply_action(self):
        """Apply current filter to edited image"""
        if self.filtered_image is not None:
            self.edited_image = self.filtered_image.copy()
            self.display_image(self.edited_image)

    def cancel_action(self):
        """Cancel current operation"""
        if self.edited_image is not None:
            self.display_image(self.edited_image)

    def revert_action(self):
        """Revert all changes to original image"""
        if self.original_image is not None:
            self.edited_image = self.original_image.copy()
            self.filtered_image = self.original_image.copy()
            self.display_image(self.edited_image)

    def save_action(self):
        """Save the edited image"""
        if self.edited_image is None:
            return
        
        original_file_type = self.filename.split('.')[-1] if self.filename else 'png'
        filename = filedialog.asksaveasfilename(
            defaultextension=f".{original_file_type}",
            filetypes=[("Image files", f"*.{original_file_type}"), ("All files", "*.*")]
        )
        
        if filename:
            cv2.imwrite(filename, self.edited_image)
            self.filename = filename

    # Crop functionality
    def crop_action(self):
        """Activate crop mode"""
        if self.edited_image is None:
            return
        self.refresh_side_frame()
        self.canvas.bind("<ButtonPress>", self.start_crop)
        self.canvas.bind("<B1-Motion>", self.perform_crop)
        self.canvas.bind("<ButtonRelease>", self.end_crop)

    def start_crop(self, event):
        self.crop_start_x = event.x
        self.crop_start_y = event.y
        self.rectangle_id = None

    def perform_crop(self, event):
        if self.rectangle_id:
            self.canvas.delete(self.rectangle_id)
        
        self.crop_end_x = event.x
        self.crop_end_y = event.y
        
        self.rectangle_id = self.canvas.create_rectangle(
            self.crop_start_x, self.crop_start_y,
            self.crop_end_x, self.crop_end_y, 
            outline='red', width=2
        )

    def end_crop(self, event):
        if self.edited_image is None:
            return
        
        x1, x2 = sorted([self.crop_start_x, self.crop_end_x])
        y1, y2 = sorted([self.crop_start_y, self.crop_end_y])
        
        start_x = int(x1 * self.ratio)
        start_y = int(y1 * self.ratio)
        end_x = int(x2 * self.ratio)
        end_y = int(y2 * self.ratio)
        
        if start_x < end_x and start_y < end_y:
            self.filtered_image = self.edited_image[start_y:end_y, start_x:end_x]
            self.display_image(self.filtered_image)

    # Text functionality
    def text_action_1(self):
        """Activate text mode"""
        if self.edited_image is None:
            return
        self.refresh_side_frame()
        
        ttk.Label(self.side_frame, text="Enter text:").grid(row=0, column=0, pady=5)
        self.text_on_image = ttk.Entry(self.side_frame, width=20)
        self.text_on_image.grid(row=1, column=0, pady=5)
        
        ttk.Button(self.side_frame, text="Pick Font Color", 
                  command=self.choose_color).grid(row=2, column=0, pady=5)
        ttk.Button(self.side_frame, text="Place Text", 
                  command=self.text_action).grid(row=3, column=0, pady=5)

    def text_action(self):
        """Place text on image"""
        if self.edited_image is None or not self.text_on_image.get():
            return
        
        self.refresh_side_frame()
        self.canvas.bind("<ButtonPress>", self.start_crop)
        self.canvas.bind("<B1-Motion>", self.perform_crop)
        self.canvas.bind("<ButtonRelease>", self.place_text)

    def place_text(self, event):
        x = int(event.x * self.ratio)
        y = int(event.y * self.ratio)
        text = self.text_on_image.get()
        
        r, g, b = tuple(map(int, self.color_code[0]))
        
        self.filtered_image = cv2.putText(
            self.edited_image.copy(), text, (x, y),
            cv2.FONT_HERSHEY_SIMPLEX, 1, (b, g, r), 2
        )
        self.display_image(self.filtered_image)

    # Draw functionality
    def draw_action(self):
        """Activate draw mode"""
        if self.edited_image is None:
            return
        self.refresh_side_frame()
        
        ttk.Button(self.side_frame, text="Pick Color", 
                  command=self.choose_color).grid(row=0, column=0, pady=5)
        
        self.canvas.bind("<ButtonPress>", self.start_draw)
        self.canvas.bind("<B1-Motion>", self.draw)

    def choose_color(self):
        self.color_code = colorchooser.askcolor(title="Choose color")

    def start_draw(self, event):
        self.x = event.x
        self.y = event.y

    def draw(self, event):
        if self.filtered_image is None:
            self.filtered_image = self.edited_image.copy()
        
        cv2.line(
            self.filtered_image,
            (int(self.x * self.ratio), int(self.y * self.ratio)),
            (int(event.x * self.ratio), int(event.y * self.ratio)),
            (0, 0, 255), thickness=int(2 * self.ratio)
        )
        
        self.canvas.create_line(
            self.x, self.y, event.x, event.y,
            width=2, fill=self.color_code[-1], capstyle=ROUND
        )
        
        self.x = event.x
        self.y = event.y
        self.display_image(self.filtered_image)

    # Filter actions
    def filter_action(self):
        """Show filter options"""
        if self.edited_image is None:
            return
        self.refresh_side_frame()
        
        filters = [
            ("Negative", self.negative_action),
            ("Black & White", self.bw_action),
            ("Stylisation", self.stylisation_action),
            ("Sketch Effect", self.sketch_action),
            ("Emboss", self.emb_action),
            ("Sepia", self.sepia_action),
            ("Binary Threshold", self.binary_threshold_action),
            ("Erosion", self.erosion_action),
            ("Dilation", self.dilation_action)
        ]
        
        for i, (text, command) in enumerate(filters):
            ttk.Button(self.side_frame, text=text, command=command).grid(
                row=i, column=0, pady=3, sticky='ew')

    def negative_action(self):
        self.filtered_image = cv2.bitwise_not(self.edited_image)
        self.display_image(self.filtered_image)

    def bw_action(self):
        gray = cv2.cvtColor(self.edited_image, cv2.COLOR_BGR2GRAY)
        self.filtered_image = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        self.display_image(self.filtered_image)

    def stylisation_action(self):
        self.filtered_image = cv2.stylization(self.edited_image, sigma_s=150, sigma_r=0.25)
        self.display_image(self.filtered_image)

    def sketch_action(self):
        _, self.filtered_image = cv2.pencilSketch(
            self.edited_image, sigma_s=60, sigma_r=0.5, shade_factor=0.02
        )
        self.display_image(self.filtered_image)

    def emb_action(self):
        kernel = np.array([[-1, -1, 0], [-1, 0, 1], [0, 1, 1]])
        self.filtered_image = cv2.filter2D(self.edited_image, -1, kernel)
        self.display_image(self.filtered_image)

    def sepia_action(self):
        kernel = np.array([[0.272, 0.534, 0.131],
                           [0.349, 0.686, 0.168],
                           [0.393, 0.769, 0.189]])
        self.filtered_image = cv2.filter2D(self.edited_image, -1, kernel)
        self.display_image(self.filtered_image)

    def binary_threshold_action(self):
        gray = cv2.cvtColor(self.edited_image, cv2.COLOR_BGR2GRAY)
        _, self.filtered_image = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        self.filtered_image = cv2.cvtColor(self.filtered_image, cv2.COLOR_GRAY2BGR)
        self.display_image(self.filtered_image)

    def erosion_action(self):
        kernel = np.ones((5, 5), np.uint8)
        self.filtered_image = cv2.erode(self.edited_image, kernel, iterations=1)
        self.display_image(self.filtered_image)

    def dilation_action(self):
        kernel = np.ones((5, 5), np.uint8)
        self.filtered_image = cv2.dilate(self.edited_image, kernel, iterations=1)
        self.display_image(self.filtered_image)

    # Blur actions
    def blur_action(self):
        """Show blur options"""
        if self.edited_image is None:
            return
        self.refresh_side_frame()
        
        ttk.Label(self.side_frame, text="Averaging Blur").grid(row=0, column=0, pady=5)
        self.average_slider = Scale(self.side_frame, from_=1, to=31, orient=HORIZONTAL,
                                     command=self.averaging_action)
        self.average_slider.grid(row=1, column=0, pady=5)
        
        ttk.Label(self.side_frame, text="Gaussian Blur").grid(row=2, column=0, pady=5)
        self.gaussian_slider = Scale(self.side_frame, from_=1, to=31, orient=HORIZONTAL,
                                      command=self.gaussian_action)
        self.gaussian_slider.grid(row=3, column=0, pady=5)
        
        ttk.Label(self.side_frame, text="Median Blur").grid(row=4, column=0, pady=5)
        self.median_slider = Scale(self.side_frame, from_=1, to=31, orient=HORIZONTAL,
                                    command=self.median_action)
        self.median_slider.grid(row=5, column=0, pady=5)

    def averaging_action(self, value):
        value = int(value)
        value = value if value % 2 else value + 1
        self.filtered_image = cv2.blur(self.edited_image, (value, value))
        self.display_image(self.filtered_image)

    def gaussian_action(self, value):
        value = int(value)
        value = value if value % 2 else value + 1
        self.filtered_image = cv2.GaussianBlur(self.edited_image, (value, value), 0)
        self.display_image(self.filtered_image)

    def median_action(self, value):
        value = int(value)
        value = value if value % 2 else value + 1
        self.filtered_image = cv2.medianBlur(self.edited_image, value)
        self.display_image(self.filtered_image)

    # Adjust actions
    def adjust_action(self):
        """Show adjustment options"""
        if self.edited_image is None:
            return
        self.refresh_side_frame()
        
        ttk.Label(self.side_frame, text="Brightness").grid(row=0, column=0, pady=5)
        self.brightness_slider = Scale(self.side_frame, from_=0.5, to=1.5, resolution=0.1,
                                        orient=HORIZONTAL, command=self.brightness_action)
        self.brightness_slider.set(1.0)
        self.brightness_slider.grid(row=1, column=0, pady=5)
        
        ttk.Label(self.side_frame, text="Contrast").grid(row=2, column=0, pady=5)
        self.contrast_slider = Scale(self.side_frame, from_=-50, to=50, resolution=1,
                                      orient=HORIZONTAL, command=self.contrast_action)
        self.contrast_slider.set(0)
        self.contrast_slider.grid(row=3, column=0, pady=5)

    def brightness_action(self, value):
        self.filtered_image = cv2.convertScaleAbs(self.edited_image, alpha=float(value))
        self.display_image(self.filtered_image)

    def contrast_action(self, value):
        self.filtered_image = cv2.convertScaleAbs(
            self.edited_image, alpha=1.0, beta=float(value)
        )
        self.display_image(self.filtered_image)

    # Rotate and flip actions
    def rotate_action(self):
        """Show rotate options"""
        if self.edited_image is None:
            return
        self.refresh_side_frame()
        
        ttk.Button(self.side_frame, text="Rotate Left", 
                  command=self.rotate_left_action).grid(row=0, column=0, pady=5)
        ttk.Button(self.side_frame, text="Rotate Right", 
                  command=self.rotate_right_action).grid(row=1, column=0, pady=5)

    def flip_action(self):
        """Show flip options"""
        if self.edited_image is None:
            return
        self.refresh_side_frame()
        
        ttk.Button(self.side_frame, text="Flip Vertical", 
                  command=self.vertical_action).grid(row=0, column=0, pady=5)
        ttk.Button(self.side_frame, text="Flip Horizontal", 
                  command=self.horizontal_action).grid(row=1, column=0, pady=5)

    def rotate_left_action(self):
        self.filtered_image = cv2.rotate(self.edited_image, cv2.ROTATE_90_COUNTERCLOCKWISE)
        self.display_image(self.filtered_image)

    def rotate_right_action(self):
        self.filtered_image = cv2.rotate(self.edited_image, cv2.ROTATE_90_CLOCKWISE)
        self.display_image(self.filtered_image)

    def vertical_action(self):
        self.filtered_image = cv2.flip(self.edited_image, 0)
        self.display_image(self.filtered_image)

    def horizontal_action(self):
        self.filtered_image = cv2.flip(self.edited_image, 1)
        self.display_image(self.filtered_image)


# Main execution
if __name__ == "__main__":
    root = Tk()
    app = FrontEnd(root)
    root.mainloop()