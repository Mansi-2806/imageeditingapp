import cv2
import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os
from datetime import datetime


class ImageProcessorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Processing Studio")
        self.root.geometry("1700x950")
        self.root.minsize(1400, 800)
        
        # Modern Color Scheme
        self.bg_primary = "#0f172a"      # Dark blue-black
        self.bg_secondary = "#1e293b"    # Slightly lighter
        self.bg_tertiary = "#334155"     # Medium dark
        self.accent_color = "#7c3aed"    # Purple accent
        self.accent_hover = "#6d28d9"    # Darker purple
        self.text_primary = "#f1f5f9"    # Light text
        self.text_secondary = "#cbd5e1"  # Medium text
        self.success_color = "#10b981"   # Green
        self.warning_color = "#f59e0b"   # Amber
        
        self.root.configure(bg=self.bg_primary)
        
        # Initialize variables
        self.original_image = None
        self.current_image = None
        self.image_path = None
        self.recent_images = []
        
        # Parameters for image processing
        self.brightness_value = tk.IntVar(value=0)
        self.contrast_value = tk.IntVar(value=100)
        self.blur_value = tk.IntVar(value=0)
        self.rotation_value = tk.IntVar(value=0)
        self.zoom_value = tk.IntVar(value=100)
        self.sharpness_value = tk.IntVar(value=0)
        self.saturation_value = tk.IntVar(value=100)
        self.hue_value = tk.IntVar(value=0)
        
        # Filter presets
        self.filters = {
            "Original": {"brightness": 0, "contrast": 100, "saturation": 100, "hue": 0},
            "Vivid": {"brightness": 10, "contrast": 120, "saturation": 150, "hue": 0},
            "Warm": {"brightness": 20, "contrast": 110, "saturation": 120, "hue": -10},
            "Cool": {"brightness": 10, "contrast": 110, "saturation": 120, "hue": 30},
            "B&W": {"brightness": 0, "contrast": 110, "saturation": 0, "hue": 0},
        }
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the professional UI layout"""
        # Left Sidebar
        sidebar = tk.Frame(self.root, bg=self.bg_secondary, width=80)
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=0, pady=0)
        sidebar.pack_propagate(False)
        
        self.create_sidebar(sidebar)
        
        # Main Container
        main_container = tk.Frame(self.root, bg=self.bg_primary)
        main_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        # Top area (image + controls)
        top_area = tk.Frame(main_container, bg=self.bg_primary)
        top_area.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Left panel - Image preview
        left_panel = tk.Frame(top_area, bg=self.bg_secondary)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
        
        # Image header
        img_header = tk.Frame(left_panel, bg=self.bg_secondary)
        img_header.pack(fill=tk.X, padx=15, pady=(15, 10))
        
        tk.Label(
            img_header,
            text="Image Preview",
            font=("Segoe UI", 12, "bold"),
            bg=self.bg_secondary,
            fg=self.text_primary
        ).pack(side=tk.LEFT)
        
        self.img_size_label = tk.Label(
            img_header,
            text="No image",
            font=("Segoe UI", 9),
            bg=self.bg_secondary,
            fg=self.text_secondary
        )
        self.img_size_label.pack(side=tk.RIGHT)
        
        # Image display
        self.image_label = tk.Label(
            left_panel,
            bg=self.bg_tertiary,
            width=65,
            height=32,
            font=("Segoe UI", 9),
            fg=self.text_secondary
        )
        self.image_label.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Right panel - Controls
        right_panel = tk.Frame(top_area, bg=self.bg_secondary, width=350)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=False, padx=0, pady=0)
        right_panel.pack_propagate(False)
        
        # Scrollable controls
        canvas = tk.Canvas(
            right_panel,
            bg=self.bg_secondary,
            highlightthickness=0,
            highlightcolor=self.bg_secondary
        )
        scrollbar = tk.Scrollbar(right_panel, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.bg_secondary)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Adjustments header
        adj_header = tk.Frame(scrollable_frame, bg=self.bg_secondary)
        adj_header.pack(fill=tk.X, padx=15, pady=(15, 10))
        
        tk.Label(
            adj_header,
            text="Adjustments",
            font=("Segoe UI", 12, "bold"),
            bg=self.bg_secondary,
            fg=self.text_primary
        ).pack(side=tk.LEFT)
        
        self.create_modern_button(
            adj_header,
            "Reset All",
            self.reset_image,
            self.accent_color,
            width=8,
            height=1
        ).pack(side=tk.RIGHT)
        
        # Sliders
        self.create_slider_control(
            scrollable_frame,
            "Brightness",
            self.brightness_value,
            -100,
            100,
            "☀️"
        )
        
        self.create_slider_control(
            scrollable_frame,
            "Contrast",
            self.contrast_value,
            50,
            200,
            "◎"
        )
        
        self.create_slider_control(
            scrollable_frame,
            "Saturation",
            self.saturation_value,
            0,
            200,
            "🎨"
        )
        
        self.create_slider_control(
            scrollable_frame,
            "Hue",
            self.hue_value,
            -180,
            180,
            "🌈"
        )
        
        self.create_slider_control(
            scrollable_frame,
            "Gaussian Blur",
            self.blur_value,
            0,
            50,
            "💨"
        )
        
        self.create_slider_control(
            scrollable_frame,
            "Sharpen",
            self.sharpness_value,
            0,
            100,
            "✨"
        )
        
        self.create_slider_control(
            scrollable_frame,
            "Rotation",
            self.rotation_value,
            -180,
            180,
            "🔄"
        )
        
        self.create_slider_control(
            scrollable_frame,
            "Zoom",
            self.zoom_value,
            50,
            300,
            "🔍"
        )
        
        # Divider
        tk.Frame(scrollable_frame, bg=self.bg_tertiary, height=1).pack(
            fill=tk.X, padx=15, pady=15
        )
        
        # Quick Filters
        self.create_filters_section(scrollable_frame)
        
        # Divider
        tk.Frame(scrollable_frame, bg=self.bg_tertiary, height=1).pack(
            fill=tk.X, padx=15, pady=15
        )
        
        # Action Buttons
        button_container = tk.Frame(scrollable_frame, bg=self.bg_secondary)
        button_container.pack(fill=tk.X, padx=15, pady=(15, 30))
        
        self.create_modern_button(
            button_container,
            "💾 Save Image",
            self.save_image,
            self.accent_color,
            width=35
        ).pack(fill=tk.X, pady=(0, 10))
        
        self.create_modern_button(
            button_container,
            "↻ Reset to Original",
            self.reset_image,
            self.warning_color,
            width=35
        ).pack(fill=tk.X)
        
        # Bottom panel - Thumbnail gallery
        bottom_panel = tk.Frame(main_container, bg=self.bg_secondary, height=120)
        bottom_panel.pack(fill=tk.X, padx=15, pady=(0, 15))
        bottom_panel.pack_propagate(False)
        
        bottom_header = tk.Frame(bottom_panel, bg=self.bg_secondary)
        bottom_header.pack(fill=tk.X, padx=15, pady=(10, 10))
        
        tk.Label(
            bottom_header,
            text="Recent Images",
            font=("Segoe UI", 11, "bold"),
            bg=self.bg_secondary,
            fg=self.text_primary
        ).pack(side=tk.LEFT)
        
        # Thumbnail container
        thumb_scroll_frame = tk.Frame(bottom_panel, bg=self.bg_secondary)
        thumb_scroll_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 10))
        
        thumb_canvas = tk.Canvas(
            thumb_scroll_frame,
            bg=self.bg_secondary,
            highlightthickness=0,
            height=90
        )
        thumb_scrollbar = tk.Scrollbar(thumb_scroll_frame, orient="horizontal", command=thumb_canvas.xview)
        self.thumb_frame = tk.Frame(thumb_canvas, bg=self.bg_secondary)
        
        self.thumb_frame.bind(
            "<Configure>",
            lambda e: thumb_canvas.configure(scrollregion=thumb_canvas.bbox("all"))
        )
        
        thumb_canvas.create_window((0, 0), window=self.thumb_frame, anchor="nw")
        thumb_canvas.configure(xscrollcommand=thumb_scrollbar.set)
        
        thumb_canvas.pack(side="top", fill="both", expand=True)
        thumb_scrollbar.pack(side="bottom", fill="x")
        
        # Add open button
        self.create_thumbnail_button()
    
    def create_sidebar(self, sidebar):
        """Create the left navigation sidebar"""
        # Store button references for highlighting
        self.active_button = None
        self.sidebar_buttons = {}
        
        sidebar_actions = [
            ("⚙️", "Adjust", self.show_adjustments),
            ("◉", "Filters", self.show_filters),
            ("▢", "Transform", self.show_transform),
            ("⚡", "Effects", self.show_effects),
            ("⬆️", "Export", self.save_image),
        ]
        
        for emoji, label, action in sidebar_actions:
            btn_frame = tk.Frame(sidebar, bg=self.bg_secondary)
            btn_frame.pack(fill=tk.X, padx=8, pady=8)
            
            btn = tk.Button(
                btn_frame,
                text=emoji,
                font=("Segoe UI", 18, "bold"),
                bg=self.bg_tertiary,
                fg=self.accent_color,
                border=0,
                width=6,
                height=2,
                activebackground=self.accent_color,
                activeforeground=self.bg_secondary,
                cursor="hand2",
                command=lambda a=action: self.activate_button(btn, a)
            )
            btn.pack()
            
            tooltip = tk.Label(
                btn_frame,
                text=label,
                font=("Segoe UI", 8, "bold"),
                bg=self.bg_secondary,
                fg=self.text_secondary
            )
            tooltip.pack(pady=(5, 0))
            
            self.sidebar_buttons[label] = btn
    
    def activate_button(self, button, action):
        """Highlight active button and execute action"""
        # Reset previous button
        if self.active_button:
            self.active_button.config(bg=self.bg_tertiary, fg=self.accent_color)
        
        # Highlight current button
        button.config(bg=self.accent_color, fg=self.bg_secondary)
        self.active_button = button
        
        # Execute the action
        action()
    
    def show_adjustments(self):
        """Show adjustment controls"""
        messagebox.showinfo("Adjustments", "Brightness, Contrast, Saturation, Hue, Blur, Sharpen, Rotation, Zoom controls are displayed on the right panel.")
    
    def show_filters(self):
        """Show filter options"""
        if self.original_image is None:
            messagebox.showwarning("Warning", "Please load an image first")
            return
        messagebox.showinfo("Quick Filters", "Available filters:\n\n• Original\n• Vivid\n• Warm\n• Cool\n• B&W\n\nClick on any filter button in the Quick Filters section to apply!")
    
    def show_transform(self):
        """Show transform options"""
        if self.original_image is None:
            messagebox.showwarning("Warning", "Please load an image first")
            return
        messagebox.showinfo("Transform", "Use the following controls on the right:\n\n• Rotation: Rotate image (-180° to 180°)\n• Zoom: Zoom In/Out (50% to 300%)\n\nAdjust the sliders to transform your image!")
    
    def show_effects(self):
        """Show effects options"""
        if self.original_image is None:
            messagebox.showwarning("Warning", "Please load an image first")
            return
        messagebox.showinfo("Effects", "Available effects:\n\n• Gaussian Blur: Create blur effect\n• Sharpen: Enhance details\n\nAdjust the sliders on the right to apply effects!")
    
    def create_filters_section(self, parent):
        """Create quick filters section"""
        filters_label = tk.Label(
            parent,
            text="Quick Filters",
            font=("Segoe UI", 11, "bold"),
            bg=self.bg_secondary,
            fg=self.text_primary
        )
        filters_label.pack(anchor="w", padx=15, pady=(0, 10))
        
        filters_container = tk.Frame(parent, bg=self.bg_secondary)
        filters_container.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        for filter_name in list(self.filters.keys())[:4]:  # Show 4 filters
            self.create_filter_button(
                filters_container,
                filter_name,
                self.apply_filter
            )
    
    def create_filter_button(self, parent, name, command):
        """Create a filter preset button"""
        btn = tk.Button(
            parent,
            text=name,
            font=("Segoe UI", 9, "bold"),
            bg=self.bg_tertiary,
            fg=self.text_primary,
            padx=10,
            pady=8,
            border=0,
            activebackground=self.accent_color,
            activeforeground=self.bg_secondary,
            cursor="hand2",
            command=lambda: self.apply_filter_with_feedback(name, command)
        )
        btn.pack(side=tk.LEFT, padx=4, pady=3)
        return btn
    
    def apply_filter_with_feedback(self, name, command):
        """Apply filter with visual and audio feedback"""
        command(name)
        messagebox.showinfo("Filter Applied", f"✓ {name} filter has been applied!")
        self.update_preview()
    def create_thumbnail_button(self):
        """Create the 'Open Image' thumbnail button"""
        btn_frame = tk.Frame(self.thumb_frame, bg=self.bg_secondary)
        btn_frame.pack(side=tk.LEFT, padx=5, pady=5)
        
        btn = tk.Button(
            btn_frame,
            text="➕\nOpen\nImage",
            font=("Segoe UI", 10, "bold"),
            bg=self.bg_tertiary,
            fg=self.accent_color,
            width=12,
            height=5,
            border=0,
            activebackground=self.accent_color,
            activeforeground=self.bg_secondary,
            cursor="hand2",
            command=self.load_image
        )
        btn.pack()
        
        # Add hover effect
        btn.bind("<Enter>", lambda e: btn.config(bg=self.bg_tertiary))
        btn.bind("<Leave>", lambda e: btn.config(bg=self.bg_tertiary))
    
    def create_modern_button(self, parent, text, command, color, width=20, height=1):
        """Create a modern styled button"""
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=self.text_primary,
            font=("Segoe UI", 9, "bold"),
            padx=15,
            pady=10,
            width=width,
            height=height,
            border=0,
            activebackground=color,
            activeforeground=self.text_primary,
            cursor="hand2"
        )
        return btn
    
    def create_slider_control(self, parent, label, variable, min_val, max_val, emoji=""):
        """Create a modern slider control"""
        frame = tk.Frame(parent, bg=self.bg_secondary)
        frame.pack(fill=tk.X, padx=15, pady=10)
        
        # Label and value
        label_frame = tk.Frame(frame, bg=self.bg_secondary)
        label_frame.pack(fill=tk.X, pady=(0, 8))
        
        tk.Label(
            label_frame,
            text=f"{emoji} {label}",
            font=("Segoe UI", 10, "bold"),
            bg=self.bg_secondary,
            fg=self.text_primary,
            anchor="w"
        ).pack(side=tk.LEFT)
        
        value_label = tk.Label(
            label_frame,
            textvariable=variable,
            font=("Segoe UI", 9, "bold"),
            bg=self.bg_secondary,
            fg=self.accent_color
        )
        value_label.pack(side=tk.RIGHT)
        
        # Slider
        slider = tk.Scale(
            frame,
            from_=min_val,
            to=max_val,
            orient=tk.HORIZONTAL,
            variable=variable,
            command=lambda x: self.update_preview(),
            bg=self.bg_tertiary,
            fg=self.accent_color,
            highlightthickness=0,
            troughcolor=self.bg_primary,
            activebackground=self.accent_color
        )
        slider.pack(fill=tk.X)
    
    def load_image(self):
        """Load an image from the file system"""
        file_path = filedialog.askopenfilename(
            title="Select an image",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.gif"), ("All files", "*.*")]
        )
        
        if file_path:
            self.original_image = cv2.imread(file_path)
            
            if self.original_image is None:
                messagebox.showerror("Error", "Could not load image")
                return
            
            self.image_path = file_path
            self.reset_image()
            self.update_thumbnail_gallery(file_path)
            messagebox.showinfo("Success", "Image loaded successfully!")
    
    def update_thumbnail_gallery(self, file_path):
        """Update the thumbnail gallery with recent images"""
        if file_path not in self.recent_images:
            self.recent_images.insert(0, file_path)
            if len(self.recent_images) > 5:
                self.recent_images.pop()
    
    def reset_image(self):
        """Reset all sliders to defaults"""
        if self.original_image is None:
            messagebox.showwarning("Warning", "Please load an image first")
            return
        
        self.brightness_value.set(0)
        self.contrast_value.set(100)
        self.blur_value.set(0)
        self.rotation_value.set(0)
        self.zoom_value.set(100)
        self.sharpness_value.set(0)
        self.saturation_value.set(100)
        self.hue_value.set(0)
        
        self.current_image = self.original_image.copy()
        self.update_preview()
    
    def apply_filter(self, filter_name):
        """Apply a preset filter"""
        if self.original_image is None:
            messagebox.showwarning("Warning", "Please load an image first")
            return
        
        filter_settings = self.filters[filter_name]
        self.brightness_value.set(filter_settings["brightness"])
        self.contrast_value.set(filter_settings["contrast"])
        self.saturation_value.set(filter_settings["saturation"])
        self.hue_value.set(filter_settings["hue"])
    
    def update_preview(self):
        """Update the preview image with all applied effects"""
        if self.original_image is None:
            return
        
        # Start with original image
        img = self.original_image.copy()
        
        # 1. Brightness Adjustment
        brightness = self.brightness_value.get()
        if brightness != 0:
            img = cv2.convertScaleAbs(img, alpha=1, beta=brightness)
        
        # 2. Contrast Adjustment
        contrast = self.contrast_value.get() / 100.0
        img = cv2.convertScaleAbs(img, alpha=contrast, beta=0)
        
        # 3. Gaussian Blur
        blur = self.blur_value.get()
        if blur > 0:
            blur_size = blur * 2 + 1
            img = cv2.GaussianBlur(img, (blur_size, blur_size), 0)
        
        # 4. Zoom In / Zoom Out
        zoom = self.zoom_value.get() / 100.0
        if zoom != 1.0:
            h, w = img.shape[:2]
            new_h, new_w = int(h * zoom), int(w * zoom)
            img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
            
            if zoom < 1.0:
                # Zoom out - pad the image
                pad_h = (h - new_h) // 2
                pad_w = (w - new_w) // 2
                img = cv2.copyMakeBorder(img, pad_h, h - new_h - pad_h, pad_w, w - new_w - pad_w, 
                                        cv2.BORDER_CONSTANT, value=[0, 0, 0])
            else:
                # Zoom in - crop the image
                crop_h = (new_h - h) // 2
                crop_w = (new_w - w) // 2
                img = img[crop_h:crop_h+h, crop_w:crop_w+w]
        
        # 5. Image Rotation
        rotation = self.rotation_value.get()
        if rotation != 0:
            h, w = img.shape[:2]
            center = (w // 2, h // 2)
            rotation_matrix = cv2.getRotationMatrix2D(center, rotation, 1.0)
            img = cv2.warpAffine(img, rotation_matrix, (w, h), borderMode=cv2.BORDER_REFLECT)
        
        # 6. Image Sharpening
        sharpness = self.sharpness_value.get()
        if sharpness > 0:
            kernel = np.array([[-1, -1, -1],
                              [-1,  1 + sharpness/10, -1],
                              [-1, -1, -1]])
            img = cv2.filter2D(img, -1, kernel)
            img = np.clip(img, 0, 255).astype(np.uint8)
        
        # 7. Saturation Adjustment
        saturation = self.saturation_value.get() / 100.0
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 1] = hsv[:, :, 1] * saturation
        hsv[:, :, 1] = np.clip(hsv[:, :, 1], 0, 255)
        img = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
        
        # 8. Hue Adjustment
        hue_shift = self.hue_value.get()
        if hue_shift != 0:
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
            hsv[:, :, 0] = (hsv[:, :, 0] + hue_shift) % 180
            img = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
        
        self.current_image = img
        self.display_image(img)
    
    def display_image(self, img):
        """Display the image in the GUI"""
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        h, w = img_rgb.shape[:2]
        
        # Update size label
        self.img_size_label.config(text=f"{w} × {h}")
        
        # Resize for display
        max_width, max_height = 700, 480
        
        if w > max_width or h > max_height:
            ratio = min(max_width / w, max_height / h)
            new_w, new_h = int(w * ratio), int(h * ratio)
            img_rgb = cv2.resize(img_rgb, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        
        # Convert and display
        pil_image = Image.fromarray(img_rgb)
        photo = ImageTk.PhotoImage(pil_image)
        
        self.image_label.config(image=photo, text="")
        self.image_label.image = photo
    
    def save_image(self):
        """Save the processed image"""
        if self.current_image is None:
            messagebox.showwarning("Warning", "Please load and process an image first")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".jpg",
            filetypes=[("JPEG files", "*.jpg"), ("PNG files", "*.png"), ("BMP files", "*.bmp")]
        )
        
        if file_path:
            success = cv2.imwrite(file_path, self.current_image)
            if success:
                messagebox.showinfo("Success", f"Image saved successfully!\n{file_path}")
            else:
                messagebox.showerror("Error", "Could not save image")


def main():
    root = tk.Tk()
    app = ImageProcessorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
