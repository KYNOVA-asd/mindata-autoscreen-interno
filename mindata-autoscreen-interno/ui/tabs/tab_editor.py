import os
import math
import tkinter as tk
from tkinter import filedialog, colorchooser
import customtkinter as ctk
from PIL import Image, ImageTk, ImageDraw
from core.capture import send_image_to_clipboard


class TabEditor:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app

        self.image_list = []
        self.current_img_index = -1
        self.current_pil_image = None
        self.edited_pil_image = None
        self.thumb_cache = []

        # Historial para Ctrl+Z / Ctrl+Y
        self.history = []
        self.redo_stack = []

        self.draw_tool = "pencil"
        self.color_map = {
            "🔴 Rojo": (255, 0, 0),
            "🟡 Amarillo": (255, 255, 0),
            "🟢 Verde": (0, 255, 0),
            "🔵 Azul": (0, 120, 255),
            "⚫ Negro": (0, 0, 0),
            "⚪ Blanco": (255, 255, 255),
        }
        self.current_color = (255, 0, 0)
        self.tk_color = "#ff0000"

        self.build_ui()
        self.setup_bindings()

    def build_ui(self):
        # 1. HERRAMIENTAS TOP
        tools_frame = ctk.CTkFrame(self.parent, height=45)
        tools_frame.pack(fill="x", padx=5, pady=(0, 5))

        self.tool_var = ctk.StringVar(value="pencil")
        ctk.CTkRadioButton(
            tools_frame,
            text="✏️ Libre",
            variable=self.tool_var,
            value="pencil",
            width=70,
        ).pack(side="left", padx=5, pady=10)
        ctk.CTkRadioButton(
            tools_frame,
            text="🟥 Rect",
            variable=self.tool_var,
            value="rectangle",
            width=70,
        ).pack(side="left", padx=5)
        ctk.CTkRadioButton(
            tools_frame, text="⭕ Óvalo", variable=self.tool_var, value="oval", width=70
        ).pack(side="left", padx=5)
        ctk.CTkRadioButton(
            tools_frame,
            text="↗️ Flecha",
            variable=self.tool_var,
            value="arrow",
            width=70,
        ).pack(side="left", padx=5)

        # Colores
        self.color_var = ctk.StringVar(value="🔴 Rojo")
        self.color_menu = ctk.CTkOptionMenu(
            tools_frame,
            values=list(self.color_map.keys()),
            variable=self.color_var,
            width=100,
            command=self.change_color,
        )
        self.color_menu.pack(side="left", padx=(10, 5))

        self.btn_custom_color = ctk.CTkButton(
            tools_frame,
            text="🎨 Avanzado",
            width=80,
            fg_color="#34495e",
            command=self.pick_custom_color,
        )
        self.btn_custom_color.pack(side="left", padx=5)

        # Grosor
        ctk.CTkLabel(tools_frame, text="Px:").pack(side="left", padx=(10, 0))
        self.thickness_var = ctk.DoubleVar(value=4)
        self.thickness_slider = ctk.CTkSlider(
            tools_frame, from_=1, to=20, variable=self.thickness_var, width=100
        )
        self.thickness_slider.pack(side="left", padx=5)

        # 2. LIENZO CENTRAL CON PLACEHOLDER VISUAL
        self.canvas_frame = ctk.CTkFrame(
            self.parent, fg_color="#1e272e", corner_radius=10
        )
        self.canvas_frame.pack(pady=2, padx=5, fill="both", expand=True)

        self.paint_canvas = tk.Canvas(
            self.canvas_frame, bg="#1e272e", highlightthickness=0
        )
        self.paint_canvas.pack(expand=True, fill="both", padx=2, pady=2)

        self.paint_canvas.bind("<ButtonPress-1>", self.start_draw)
        self.paint_canvas.bind("<B1-Motion>", self.drag_draw)
        self.paint_canvas.bind("<ButtonRelease-1>", self.end_draw)
        self.paint_canvas.bind("<Configure>", self.on_canvas_resize)

        # Inyectar texto explicativo/placeholder en el fondo gris del lienzo
        self.placeholder_text_id = self.paint_canvas.create_text(
            300,
            200,
            text="Presiona 'Cargar Galería' abajo para desplegar tus capturas.\nUsa las flechas ← / → de tu teclado para navegar rápidamente.",
            fill="#7f8c8d",
            font=("Arial", 11, "italic"),
            justify="center",
        )

        # 3. CONTENEDOR INFERIOR
        bottom_container = ctk.CTkFrame(self.parent, fg_color="transparent")
        bottom_container.pack(fill="x", side="bottom")

        # Acciones
        action_frame = ctk.CTkFrame(bottom_container, fg_color="transparent")
        action_frame.pack(fill="x", pady=5, padx=5)

        self.btn_load = ctk.CTkButton(
            action_frame,
            text="🔄 Cargar Galería",
            width=120,
            fg_color="#7f8c8d",
            command=self.start_gallery_load,
        )
        self.btn_load.pack(side="left")

        self.btn_undo = ctk.CTkButton(
            action_frame,
            text="↩️ Deshacer",
            width=40,
            fg_color="#34495e",
            command=self.undo,
        )
        self.btn_undo.pack(side="left", padx=(10, 0))
        self.btn_redo = ctk.CTkButton(
            action_frame,
            text="↪️ Rehacer",
            width=40,
            fg_color="#34495e",
            command=self.redo,
        )
        self.btn_redo.pack(side="left", padx=(5, 10))

        self.btn_copy = ctk.CTkButton(
            action_frame,
            text="📋 Copiar Doc",
            width=90,
            fg_color="#2ecc71",
            hover_color="#27ae60",
            command=self.copy_edited_to_clipboard,
        )
        self.btn_copy.pack(side="left", padx=5)

        self.btn_save = ctk.CTkButton(
            action_frame,
            text="💾 Guardar Como",
            width=120,
            fg_color="#3498db",
            command=self.save_as_drawing,
        )
        self.btn_save.pack(side="left")

        self.info_img_label = ctk.CTkLabel(
            action_frame,
            text="Ninguna captura en pantalla",
            text_color="gray",
            font=ctk.CTkFont(size=12, weight="bold"),
        )
        self.info_img_label.pack(side="right", padx=5)

        # Progreso
        self.progress_frame = ctk.CTkFrame(bottom_container, fg_color="transparent")
        self.progress_bar = ctk.CTkProgressBar(self.progress_frame, width=300)
        self.progress_bar.pack(side="left", padx=5, expand=True, fill="x")
        self.progress_label = ctk.CTkLabel(self.progress_frame, text="0/0", width=50)
        self.progress_label.pack(side="left")

        # Carrusel
        self.carrusel_frame = ctk.CTkScrollableFrame(
            bottom_container, height=85, orientation="horizontal", fg_color="#2d3436"
        )
        self.carrusel_frame.pack(fill="x", pady=(5, 0), padx=5)

    def setup_bindings(self):
        self.app.bind("<Left>", lambda e: self.navigate_gallery(-1))
        self.app.bind("<Right>", lambda e: self.navigate_gallery(1))
        self.app.bind("<Control-c>", lambda e: self.copy_edited_to_clipboard())
        self.app.bind("<Control-C>", lambda e: self.copy_edited_to_clipboard())
        self.app.bind("<Control-z>", lambda e: self.undo())
        self.app.bind("<Control-Z>", lambda e: self.undo())
        self.app.bind("<Control-y>", lambda e: self.redo())
        self.app.bind("<Control-Y>", lambda e: self.redo())

    def show_toast(self, message):
        self.info_img_label.configure(text=message, text_color="#f1c40f")
        if hasattr(self, "_toast_timer"):
            self.app.after_cancel(self._toast_timer)

        def revert_label():
            if self.image_list and self.current_img_index >= 0:
                filename = os.path.basename(self.image_list[self.current_img_index])
                self.info_img_label.configure(
                    text=f"[{self.current_img_index + 1}/{len(self.image_list)}] {filename[:12]}...",
                    text_color="gray",
                )
            else:
                self.info_img_label.configure(
                    text="Ninguna captura en pantalla", text_color="gray"
                )

        self._toast_timer = self.app.after(3000, revert_label)

    def change_color(self, choice):
        self.current_color = self.color_map[choice]
        self.tk_color = "#%02x%02x%02x" % self.current_color

    def pick_custom_color(self):
        color = colorchooser.askcolor(title="Barra de Paleta Personalizada")
        if color[0] and color[1]:
            self.current_color = tuple(map(int, color[0]))
            self.tk_color = color[1]
            self.color_var.set("🎨 Personalizado")
            self.show_toast("🎨 Color personalizado cargado")

    def save_state(self):
        if self.edited_pil_image:
            self.history.append(self.edited_pil_image.copy())
            if len(self.history) > 20:
                self.history.pop(0)
            self.redo_stack.clear()

    def undo(self):
        # CORREGIDO: Buscamos el estado real del Tabview a través de self.app.tabview
        if not self.history or self.app.tabview.get() != "Editor":
            return
        self.redo_stack.append(self.edited_pil_image.copy())
        self.edited_pil_image = self.history.pop()
        self.sync_pil_to_canvas()
        self.show_toast("↩️ Cambio revertido (Deshecho)")

    def redo(self):
        if not self.redo_stack or self.app.tabview.get() != "Editor":
            return
        self.history.append(self.edited_pil_image.copy())
        self.edited_pil_image = self.redo_stack.pop()
        self.sync_pil_to_canvas()
        self.show_toast("↪️ Cambio restaurado (Rehecho)")

    # --- LÓGICA DE GALERÍA (ORDEN MÁS RECIENTE PRIMERO) ---
    def start_gallery_load(self):
        save_path = self.app.config.get("save_path", "")
        if not os.path.exists(save_path):
            self.show_toast("⚠️ Error: Ruta de destino inválida")
            return

        self.btn_load.configure(state="disabled")
        files = [
            os.path.join(save_path, f)
            for f in os.listdir(save_path)
            if f.endswith(".png")
        ]

        # ARREGLO: Invertimos el orden (El más nuevo con fecha de modificación reciente va primero)
        files.sort(key=os.path.getmtime, reverse=True)

        if not files:
            self.show_toast("⚠️ Carpeta vacía sin capturas")
            self.btn_load.configure(state="normal")
            return

        self.image_list = files
        self.files_to_process = list(enumerate(files))
        self.total_files = len(files)
        self.loaded_count = 0

        self.carrusel_frame.pack_forget()
        self.progress_frame.pack(fill="x", padx=5, pady=2)
        self.carrusel_frame.pack(fill="x", pady=(5, 0), padx=5)

        for widget in self.carrusel_frame.winfo_children():
            widget.destroy()
        self.thumb_cache.clear()
        self.thumb_buttons = []

        self.progress_bar.set(0)
        self.progress_label.configure(text=f"0/{self.total_files}")
        self.show_toast(f"Indexando {self.total_files} archivos...")

        self.load_image_batch()

    def load_image_batch(self):
        batch_size = 6
        for _ in range(batch_size):
            if not self.files_to_process:
                self.progress_frame.pack_forget()
                self.btn_load.configure(state="normal")
                if self.image_list:
                    self.select_from_carrusel(
                        0
                    )  # Foco automático en la primera (la más reciente)
                self.show_toast("✅ Galería sincronizada al 100%")
                return

            idx, filepath = self.files_to_process.pop(0)
            try:
                thumb_img = Image.open(filepath)
                thumb_img.thumbnail((80, 60), Image.Resampling.NEAREST)
                tk_thumb = ImageTk.PhotoImage(thumb_img)
                self.thumb_cache.append(tk_thumb)

                btn_thumb = tk.Button(
                    self.carrusel_frame,
                    image=tk_thumb,
                    bg="#2c3e50",
                    command=lambda i=idx: self.select_from_carrusel(i),
                    borderwidth=2,
                )
                btn_thumb.pack(side="left", padx=3)
                self.thumb_buttons.append(btn_thumb)
            except Exception:
                pass

            self.loaded_count += 1

        progress_val = self.loaded_count / self.total_files
        self.progress_bar.set(progress_val)
        self.progress_label.configure(text=f"{self.loaded_count}/{self.total_files}")
        self.app.after(5, self.load_image_batch)

    def select_from_carrusel(self, index):
        self.current_img_index = index

        # ARREGLO: Borde rosa/fucsia neón de 5px super llamativo para saber dónde estás parado
        for i, btn in enumerate(self.thumb_buttons):
            if i == index:
                btn.config(highlightbackground="#ff007f", borderwidth=5)
            else:
                btn.config(highlightbackground="#1e272e", borderwidth=2)
        self.load_image_to_editor()

    def load_image_to_editor(self):
        if not self.image_list:
            return
        self.history.clear()
        self.redo_stack.clear()

        img_path = self.image_list[self.current_img_index]
        self.current_pil_image = Image.open(img_path).convert("RGB")
        self.edited_pil_image = self.current_pil_image.copy()

        self.show_toast("Captura desplegada")
        self.sync_pil_to_canvas()

    def on_canvas_resize(self, event):
        # Reposicionar el placeholder de texto si la ventana cambia de tamaño sin imágenes
        if not self.edited_pil_image:
            w = self.paint_canvas.winfo_width()
            h = self.paint_canvas.winfo_height()
            self.paint_canvas.coords(self.placeholder_text_id, w // 2, h // 2)
        else:
            self.sync_pil_to_canvas()

    def sync_pil_to_canvas(self):
        canvas_width = self.paint_canvas.winfo_width()
        canvas_height = self.paint_canvas.winfo_height()
        if canvas_width <= 1 or canvas_height <= 1:
            return

        img_w, img_h = self.edited_pil_image.size
        ratio = min(canvas_width / img_w, canvas_height / img_h)
        self.disp_w = int(img_w * ratio)
        self.disp_h = int(img_h * ratio)

        self.img_start_x = (canvas_width - self.disp_w) // 2
        self.img_start_y = (canvas_height - self.disp_h) // 2

        resized_img = self.edited_pil_image.resize(
            (self.disp_w, self.disp_h), Image.Resampling.LANCZOS
        )
        self.tk_image = ImageTk.PhotoImage(resized_img)

        self.paint_canvas.delete("all")
        self.paint_canvas.create_image(
            canvas_width // 2, canvas_height // 2, image=self.tk_image
        )

    def navigate_gallery(self, direction):
        if self.app.tabview.get() != "Editor" or not self.image_list:
            return
        new_index = self.current_img_index + direction
        if 0 <= new_index < len(self.image_list):
            self.select_from_carrusel(new_index)

    # --- DIBUJO ---
    def start_draw(self, event):
        if self.current_pil_image is None:
            return
        self.draw_tool = self.tool_var.get()
        self.start_x = event.x
        self.start_y = event.y
        self.last_x = event.x
        self.last_y = event.y
        self.temp_shape_id = None

        self.save_state()

    def drag_draw(self, event):
        if self.current_pil_image is None:
            return
        t = int(self.thickness_var.get())

        if self.draw_tool == "pencil":
            self.paint_canvas.create_line(
                self.last_x,
                self.last_y,
                event.x,
                event.y,
                fill=self.tk_color,
                width=t,
                capstyle=tk.ROUND,
                smooth=True,
            )
            self.stamp_shape_on_pil(
                self.last_x, self.last_y, event.x, event.y, is_final=False
            )
            self.last_x = event.x
            self.last_y = event.y
        else:
            if self.temp_shape_id:
                self.paint_canvas.delete(self.temp_shape_id)

            if self.draw_tool == "rectangle":
                self.temp_shape_id = self.paint_canvas.create_rectangle(
                    self.start_x,
                    self.start_y,
                    event.x,
                    event.y,
                    outline=self.tk_color,
                    width=t,
                )
            elif self.draw_tool == "oval":
                self.temp_shape_id = self.paint_canvas.create_oval(
                    self.start_x,
                    self.start_y,
                    event.x,
                    event.y,
                    outline=self.tk_color,
                    width=t,
                )
            elif self.draw_tool == "arrow":
                # CORREGIDO: Añadimos arrowshape explícito basado en el grosor para evitar rectángulos huérfanos en la punta
                self.temp_shape_id = self.paint_canvas.create_line(
                    self.start_x,
                    self.start_y,
                    event.x,
                    event.y,
                    fill=self.tk_color,
                    width=t,
                    arrow=tk.LAST,
                    arrowshape=(10 + t, 12 + t, 5 + t),
                )

    def end_draw(self, event):
        if self.current_pil_image is None:
            return
        if self.draw_tool != "pencil":
            if self.temp_shape_id:
                self.paint_canvas.delete(self.temp_shape_id)
            self.stamp_shape_on_pil(
                self.start_x, self.start_y, event.x, event.y, is_final=True
            )
            self.sync_pil_to_canvas()

    def stamp_shape_on_pil(self, x1, y1, x2, y2, is_final=False):
        rx1 = int(
            (x1 - self.img_start_x) * (self.current_pil_image.size[0] / self.disp_w)
        )
        ry1 = int(
            (y1 - self.img_start_y) * (self.current_pil_image.size[1] / self.disp_h)
        )
        rx2 = int(
            (x2 - self.img_start_x) * (self.current_pil_image.size[0] / self.disp_w)
        )
        ry2 = int(
            (y2 - self.img_start_y) * (self.current_pil_image.size[1] / self.disp_h)
        )

        draw = ImageDraw.Draw(self.edited_pil_image)
        t = int(self.thickness_var.get())

        if self.draw_tool == "pencil":
            draw.line([rx1, ry1, rx2, ry2], fill=self.current_color, width=t)
        elif self.draw_tool == "rectangle" and is_final:
            draw.rectangle(
                [min(rx1, rx2), min(ry1, ry2), max(rx1, rx2), max(ry1, ry2)],
                outline=self.current_color,
                width=t,
            )
        elif self.draw_tool == "oval" and is_final:
            draw.ellipse(
                [min(rx1, rx2), min(ry1, ry2), max(rx1, rx2), max(ry1, ry2)],
                outline=self.current_color,
                width=t,
            )
        elif self.draw_tool == "arrow" and is_final:
            # Línea del cuerpo de la flecha
            draw.line([rx1, ry1, rx2, ry2], fill=self.current_color, width=t)

            # CORREGIDO: Rediseño trigonométrico exacto para la punta.
            # Dibujamos un polígono cerrado limpio sin polígonos huérfanos.
            angle = math.atan2(ry2 - ry1, rx2 - rx1)
            head_len = max(12, t * 4)
            head_angle = math.pi / 6  # 30 grados

            p1_x = rx2 - head_len * math.cos(angle - head_angle)
            p1_y = ry2 - head_len * math.sin(angle - head_angle)
            p2_x = rx2 - head_len * math.cos(angle + head_angle)
            p2_y = ry2 - head_len * math.sin(angle + head_angle)

            draw.polygon(
                [(rx2, ry2), (int(p1_x), int(p1_y)), (int(p2_x), int(p2_y))],
                fill=self.current_color,
            )

    # --- ACCIONES FINALES ---
    def copy_edited_to_clipboard(self):
        if self.app.tabview.get() != "Editor" or self.edited_pil_image is None:
            return
        send_image_to_clipboard(self.edited_pil_image)
        self.show_toast("📋 Captura copiada al portapapeles")

    def save_as_drawing(self):
        if self.edited_pil_image is None:
            return

        original_path = self.image_list[self.current_img_index]
        base_name = os.path.basename(original_path)
        name_without_ext = os.path.splitext(base_name)[0]
        suggested_name = f"{name_without_ext}_reporte.png"

        save_path = filedialog.asksaveasfilename(
            initialdir=self.app.config.get("save_path", ""),
            initialfile=suggested_name,
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
            title="Exportar imagen de reporte...",
        )

        if save_path:
            self.edited_pil_image.save(save_path, "PNG")
            self.show_toast("💾 Archivo exportado correctamente")
