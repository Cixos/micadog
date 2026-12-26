```python
import tkinter as tk
from PIL import Image, ImageTk, ImageOps
import random
import sys
import os
import math


# =============================================
# RESOURCE PATH (PYINSTALLER COMPATIBILITY)
# =============================================

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base_path, relative_path)


# =============================================
# DESKTOP DOG
# =============================================

class DesktopDog:

    def __init__(self):

        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.wm_attributes("-topmost", True)

        # Transparency color used by Windows
        self.transparent_color = "#ff00ff"

        self.root.wm_attributes(
            "-transparentcolor",
            self.transparent_color
        )

        self.root.config(bg=self.transparent_color)

        self.screen_w = self.root.winfo_screenwidth()
        self.screen_h = self.root.winfo_screenheight()

        # Load dog sprite sheet
        self.animations, self.dog_w, self.dog_h = self.load_sprites(
            resource_path("dog.png")
        )

        # Animation settings
        self.state = "idle"
        self.direction = 1
        self.frame_idx = 0
        self.state_timer = 24

        # Interaction settings
        self.follow_enabled = False
        self.dragging = False
        self.petting = False

        # Initial position
        self.x = random.randint(
            100,
            max(100, self.screen_w - self.dog_w - 100)
        )

        self.floor_y = self.screen_h - self.dog_h - 40
        self.y = self.floor_y

        # Dog display
        self.label = tk.Label(
            self.root,
            bg=self.transparent_color,
            bd=0,
            highlightthickness=0,
            padx=0,
            pady=0
        )

        self.label.pack()

        # Mouse interactions
        self.label.bind("<Button-1>", self.start_drag)
        self.label.bind("<B1-Motion>", self.on_drag)
        self.label.bind("<ButtonRelease-1>", self.stop_drag)
        self.label.bind("<Double-Button-1>", self.pet_dog)
        self.label.bind("<Button-3>", self.show_menu)

        # Start animation
        self.update()
        self.root.mainloop()

    # =============================================
    # LOAD SPRITES
    # =============================================

    def load_sprites(self, path):

        # Preserve the sprite sheet's original transparency
        sheet = Image.open(path).convert("RGBA")

        w, h = sheet.size

        # Sprite sheet layout
        cols = 4
        rows = 8

        cell_w = w // cols
        cell_h = h // rows

        # Dog display size
        target_w = 185
        target_h = int(
            target_w * (cell_h / cell_w) * 0.92
        )

        names = [
            "idle",
            "walk",
            "run",
            "sit",
            "sleep",
            "jump",
            "play",
            "stretch"
        ]

        anims = {}

        # Windows transparency key
        key_color = (255, 0, 255)

        for r, name in enumerate(names):

            right_frames = []
            left_frames = []

            for c in range(cols):

                crop = sheet.crop((
                    c * cell_w,
                    r * cell_h,
                    (c + 1) * cell_w,
                    (r + 1) * cell_h
                ))

                # Resize sprite
                crop = crop.resize(
                    (target_w, target_h),
                    Image.Resampling.NEAREST
                )

                # Keep transparent pixels fully transparent
                # and solid pixels fully visible
                alpha = crop.getchannel("A").point(
                    lambda a: 255 if a > 128 else 0
                )

                crop.putalpha(alpha)

                # Right-facing sprite
                bg_r = Image.new(
                    "RGBA",
                    crop.size,
                    (*key_color, 255)
                )

                bg_r.paste(
                    crop,
                    (0, 0),
                    crop.getchannel("A")
                )

                right_frames.append(
                    ImageTk.PhotoImage(
                        bg_r.convert("RGB")
                    )
                )

                # Left-facing sprite
                flipped = ImageOps.mirror(crop)

                bg_l = Image.new(
                    "RGBA",
                    flipped.size,
                    (*key_color, 255)
                )

                bg_l.paste(
                    flipped,
                    (0, 0),
                    flipped.getchannel("A")
                )

                left_frames.append(
                    ImageTk.PhotoImage(
                        bg_l.convert("RGB")
                    )
                )

            anims[name] = {
                1: right_frames,
                -1: left_frames
            }

        return anims, target_w, target_h

    # =============================================
    # DRAGGING
    # =============================================

    def start_drag(self, event):

        self.dragging = True
        self.petting = False

        self.drag_x = event.x
        self.drag_y = event.y

        self.state = "jump"
        self.frame_idx = 0

    def on_drag(self, event):

        self.x = self.root.winfo_x() + (
            event.x - self.drag_x
        )

        self.y = self.root.winfo_y() + (
            event.y - self.drag_y
        )

        self.root.geometry(
            f"{self.dog_w}x{self.dog_h}"
            f"+{int(self.x)}+{int(self.y)}"
        )

    def stop_drag(self, event):

        if self.petting:
            self.petting = False
            return

        self.dragging = False

        if not self.follow_enabled:
            self.y = self.floor_y

        self.state = "sit"
        self.state_timer = 18
        self.frame_idx = 0

    # =============================================
    # PETTING
    # =============================================

    def pet_dog(self, event):

        self.dragging = False
        self.petting = True

        self.state = "play"
        self.state_timer = 20
        self.frame_idx = 0

    # =============================================
    # RIGHT-CLICK MENU
    # =============================================

    def show_menu(self, event):

        menu = tk.Menu(
            self.root,
            tearoff=0
        )

        menu.add_command(
            label="Sit & Groom",
            command=lambda: self.set_state("sit", 24)
        )

        menu.add_command(
            label="Sleep",
            command=lambda: self.set_state("sleep", 48)
        )

        menu.add_command(
            label="Play",
            command=lambda: self.set_state("play", 24)
        )

        menu.add_command(
            label="Stretch",
            command=lambda: self.set_state("stretch", 16)
        )

        menu.add_separator()

        menu.add_checkbutton(
            label="Follow Mouse",
            command=self.toggle_follow
        )

        menu.add_separator()

        menu.add_command(
            label="Close Dog",
            command=self.root.destroy
        )

        try:
            menu.tk_popup(
                event.x_root,
                event.y_root
            )
        finally:
            menu.grab_release()

    # =============================================
    # FOLLOW MOUSE
    # =============================================

    def toggle_follow(self):

        self.follow_enabled = not self.follow_enabled

        self.frame_idx = 0
        self.state = "idle"

        if not self.follow_enabled:

            self.y = self.floor_y
            self.state_timer = 16

    def follow_cursor(self):

        mouse_x, mouse_y = self.root.winfo_pointerxy()

        cx = self.x + self.dog_w / 2
        cy = self.y + self.dog_h / 2

        dx = mouse_x - cx
        dy = mouse_y - cy

        dist = math.sqrt(
            dx * dx + dy * dy
        )

        # Stop when close to the cursor
        if dist <= 110:

            if self.state not in ["sit", "idle"]:
                self.state = "sit"
                self.frame_idx = 0

            return

        # Face the cursor
        self.direction = 1 if dx > 0 else -1

        # Choose movement speed
        if dist > 280:

            self.state = "run"
            speed = 13

        else:

            self.state = "walk"
            speed = 6.5

        # Move towards cursor
        self.x += (dx / dist) * speed
        self.y += (dy / dist) * speed

        # Keep dog inside the screen
        self.x = max(
            0,
            min(self.x, self.screen_w - self.dog_w)
        )

        self.y = max(
            0,
            min(self.y, self.screen_h - self.dog_h)
        )

    # =============================================
    # CHANGE ANIMATION STATE
    # =============================================

    def set_state(self, state, duration):

        self.state = state
        self.state_timer = duration
        self.frame_idx = 0

    # =============================================
    # MAIN ANIMATION LOOP
    # =============================================

    def update(self):

        bob_offset = 0

        if not self.dragging:

            if self.follow_enabled:

                self.follow_cursor()

                if self.state in ["walk", "run"]:

                    bob_offset = (
                        -4 if self.frame_idx % 2 == 1 else 0
                    )

            else:

                self.state_timer -= 1

                if self.state_timer <= 0:

                    self.state = random.choices(
                        [
                            "idle",
                            "walk",
                            "run",
                            "sit",
                            "sleep",
                            "jump",
                            "play",
                            "stretch"
                        ],
                        weights=[
                            18,
                            28,
                            12,
                            14,
                            10,
                            6,
                            6,
                            6
                        ]
                    )[0]

                    self.state_timer = random.randint(
                        14,
                        32
                    )

                    if self.state in [
                        "walk",
                        "run",
                        "jump"
                    ]:

                        self.direction = random.choice(
                            [-1, 1]
                        )

                    self.frame_idx = 0

                # Walking
                if self.state == "walk":

                    self.x += 6.5 * self.direction

                    bob_offset = (
                        -4 if self.frame_idx % 2 == 1 else 0
                    )

                # Running
                elif self.state == "run":

                    self.x += 13 * self.direction

                    bob_offset = (
                        -7 if self.frame_idx in (1, 2) else 0
                    )

                # Jumping
                elif self.state == "jump":

                    self.x += 8 * self.direction

                    jump_arc = [
                        0,
                        -18,
                        -28,
                        -8
                    ]

                    bob_offset = jump_arc[
                        self.frame_idx % 4
                    ]

                # Screen boundaries
                if self.x <= 10:

                    self.x = 10
                    self.direction = 1

                elif self.x >= self.screen_w - self.dog_w - 10:

                    self.x = self.screen_w - self.dog_w - 10
                    self.direction = -1

                self.y = self.floor_y

        # Get current animation frames
        frames = self.animations[self.state][self.direction]

        self.frame_idx = (
            self.frame_idx + 1
        ) % len(frames)

        # Display current frame
        self.label.config(
            image=frames[self.frame_idx]
        )

        # Update position
        self.root.geometry(
            f"{self.dog_w}x{self.dog_h}"
            f"+{int(self.x)}+{int(self.y + bob_offset)}"
        )

        # Animation speed
        self.root.after(
            185,
            self.update
        )


# =============================================
# START DESKTOP DOG
# =============================================

if __name__ == "__main__":

    DesktopDog()
```
