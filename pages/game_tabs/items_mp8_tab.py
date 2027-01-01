# ============================================
# Mario Party Toolkit
# Author: Tabitha Hanegan (tabitha@tabs.gay)
# Date: 12/29/2026
# License: MIT
# ============================================

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from qfluentwidgets import SubtitleLabel, BodyLabel, LineEdit, PushButton, ScrollArea, CardWidget

from utils.resource_manager import ResourceManager
from utils.randomize_odds import apply_weights_to_entries, random_price, prompt_price_range

try:
    from events.marioParty8_items import itemsEvent_mp8
except ImportError:
    itemsEvent_mp8 = None


class ItemsMP8Tab(QWidget):
    def __init__(self, game_id):
        super().__init__()
        self.game_id = game_id
        self.setup_ui()

    def setup_ui(self):
        """Set up the items MP8 tab UI"""
        self.setObjectName(f"{self.game_id}ItemsMP8Tab")

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setStyleSheet("QWidget#marioParty8ItemsMP8Tab { background: transparent; }")

        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(16, 12, 16, 12)

        title = SubtitleLabel("Candy Mods")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        desc = BodyLabel("Set candy prices, shop odds, and drop odds. Leave a box blank to keep the original value.")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setWordWrap(True)
        layout.addWidget(desc)

        scroll_area = ScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setStyleSheet("ScrollArea { background: transparent; border: none; }")

        container = QWidget()
        container.setStyleSheet("QWidget { background: transparent; }")
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(20, 16, 20, 16)
        container_layout.setSpacing(16)

        candy_card = CardWidget()
        candy_card.setStyleSheet("CardWidget { background: rgba(255, 255, 255, 0.1); border: 1px solid rgba(255, 255, 255, 0.2); }")
        candy_card_layout = QVBoxLayout(candy_card)
        candy_card_layout.setContentsMargins(20, 16, 20, 16)
        candy_card_layout.setSpacing(16)

        candy_grid = QVBoxLayout()
        candy_grid.setSpacing(12)

        # Candy IDs 0x03 and 0x0B are unused in Mario Party 8.
        self.items = [
            ("Twice Candy", "assets/items/twice.png", "twice", 0x00),
            ("Thrice Candy", "assets/items/thrice.png", "thrice", 0x01),
            ("Slowgo Candy", "assets/items/slowgo.png", "slowgo", 0x02),
            ("Springo Candy", "assets/items/springo.png", "springo", 0x04),
            ("Cashzap Candy", "assets/items/cashzap.png", "cashzap", 0x05),
            ("Vampire Candy", "assets/items/vampire.png", "vampire", 0x06),
            ("Bitsize Candy", "assets/items/bitsize.png", "bitsize", 0x07),
            ("Bloway Candy", "assets/items/bloway.png", "bloway", 0x08),
            ("Bowlo Candy", "assets/items/bowlo.png", "bowlo", 0x09),
            ("Weeglee Candy", "assets/items/weeglee.png", "weeglee", 0x0A),
            ("Thwomp Candy", "assets/items/thwompCandy.png", "thwomp", 0x0C),
            ("Bullet Candy", "assets/items/bulletCandy.png", "bullet", 0x0D),
            ("Bowser Candy", "assets/items/bowserCandy.png", "bowser", 0x0E),
            ("Duelo Candy", "assets/items/duelo.png", "duelo", 0x0F),
        ]

        for item_name, icon_path, item_key, candy_id in self.items:
            item_group = self.create_item_group(item_name, icon_path, item_key)
            candy_grid.addWidget(item_group)

        candy_card_layout.addLayout(candy_grid)
        container_layout.addWidget(candy_card)

        scroll_area.setWidget(container)
        layout.addWidget(scroll_area)

        button_row = QHBoxLayout()
        button_row.setSpacing(8)

        randomize_btn = PushButton("Randomize Options")
        randomize_btn.clicked.connect(self.randomize_options)
        button_row.addWidget(randomize_btn)

        generate_btn = PushButton("Generate Codes")
        generate_btn.clicked.connect(self.generate_codes)
        button_row.addWidget(generate_btn)

        layout.addLayout(button_row)
        self.setLayout(layout)

    def create_item_group(self, item_name, icon_path, item_key):
        """Create a group for a single candy with all of its parameters"""
        group_card = CardWidget()
        group_card.setStyleSheet("CardWidget { background: rgba(255, 255, 255, 0.05); border: 1px solid rgba(255, 255, 255, 0.1); }")
        group_layout = QVBoxLayout(group_card)
        group_layout.setContentsMargins(16, 12, 16, 12)
        group_layout.setSpacing(8)

        title = BodyLabel(item_name)
        title.setStyleSheet("font-size: 14px; font-weight: 600; margin-bottom: 4px;")
        group_layout.addWidget(title)

        params_layout = QHBoxLayout()
        params_layout.setSpacing(8)

        icon = self.create_image_label(icon_path, 32, 32)
        params_layout.addWidget(icon)

        price_layout = QVBoxLayout()
        price_layout.setSpacing(4)
        price_label = BodyLabel("Prices:")
        price_label.setStyleSheet("font-size: 12px; font-weight: 600;")
        price_layout.addWidget(price_label)
        price_row = QHBoxLayout()
        price_row.setSpacing(4)
        for placeholder, suffix in (("1P", "_price1"), ("2P", "_price2"), ("34P", "_price34")):
            entry = self._make_entry(placeholder)
            price_row.addWidget(entry)
            setattr(self, f"{item_key}{suffix}", entry)
        price_layout.addLayout(price_row)
        params_layout.addLayout(price_layout)

        shop_layout = QVBoxLayout()
        shop_layout.setSpacing(4)
        shop_label = BodyLabel("Shop Odds:")
        shop_label.setStyleSheet("font-size: 12px; font-weight: 600;")
        shop_layout.addWidget(shop_label)
        shop_row = QHBoxLayout()
        shop_row.setSpacing(4)
        for placeholder, suffix in (("Early", "_shop_early"), ("Late", "_shop_late")):
            entry = self._make_entry(placeholder)
            shop_row.addWidget(entry)
            setattr(self, f"{item_key}{suffix}", entry)
        shop_layout.addLayout(shop_row)
        params_layout.addLayout(shop_layout)

        drop_layout = QVBoxLayout()
        drop_layout.setSpacing(4)
        drop_label = BodyLabel("Drop Odds:")
        drop_label.setStyleSheet("font-size: 12px; font-weight: 600;")
        drop_layout.addWidget(drop_label)
        drop_row = QHBoxLayout()
        drop_row.setSpacing(4)
        for placeholder, suffix in (("1P", "_drop1"), ("2P", "_drop2"), ("34P", "_drop34")):
            entry = self._make_entry(placeholder)
            drop_row.addWidget(entry)
            setattr(self, f"{item_key}{suffix}", entry)
        drop_layout.addLayout(drop_row)
        params_layout.addLayout(drop_layout)

        group_layout.addLayout(params_layout)
        return group_card

    def _make_entry(self, placeholder):
        entry = LineEdit()
        entry.setPlaceholderText(placeholder)
        entry.setFixedWidth(70)
        entry.setFixedHeight(30)
        return entry

    def create_image_label(self, image_path, width=32, height=32):
        """Create a QLabel with an image from the assets folder"""
        try:
            image_path = ResourceManager.get_resource_path(image_path)
            image_label = QLabel()
            pixmap = QPixmap(str(image_path))
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    int(width),
                    int(height),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                image_label.setPixmap(scaled_pixmap)
                image_label.setFixedSize(int(width), int(height))
                image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            else:
                image_label.setText("?")
                image_label.setFixedSize(int(width), int(height))
                image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                image_label.setStyleSheet("border: 1px solid gray; background: lightgray;")
            return image_label
        except Exception:
            fallback_label = QLabel("?")
            fallback_label.setFixedSize(width, height)
            fallback_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            fallback_label.setStyleSheet("border: 1px solid gray; background: lightgray;")
            return fallback_label

    def randomize_options(self):
        """Randomize prices and fill each odds column with weights that sum to 100."""
        price_range = prompt_price_range(self)
        if price_range is None:
            return
        min_price, max_price = price_range

        item_keys = [item_key for _, _, item_key, _ in self.items]

        for item_key in item_keys:
            for suffix in ("_price1", "_price2", "_price34"):
                entry = getattr(self, f"{item_key}{suffix}", None)
                if entry is None:
                    continue
                try:
                    entry.setText(str(random_price(min_price, max_price)))
                except RuntimeError:
                    continue

        for suffix in ("_shop_early", "_shop_late"):
            entries = []
            for item_key in item_keys:
                entry = getattr(self, f"{item_key}{suffix}", None)
                if entry is not None:
                    entries.append(entry)
            apply_weights_to_entries(entries)

        for suffix in ("_drop1", "_drop2", "_drop34"):
            entries = []
            for item_key in item_keys:
                entry = getattr(self, f"{item_key}{suffix}", None)
                if entry is not None:
                    entries.append(entry)
            apply_weights_to_entries(entries)

    def generate_codes(self):
        """Generate codes for candy modifications"""
        try:
            if itemsEvent_mp8 is None:
                self.show_error("Mario Party 8 candy modification not available")
                return

            candy_entries = {}
            field_suffixes = (
                "price1",
                "price2",
                "price34",
                "shop_early",
                "shop_late",
                "drop1",
                "drop2",
                "drop34",
            )
            for _, _, item_key, candy_id in self.items:
                fields = {}
                for suffix in field_suffixes:
                    entry = getattr(self, f"{item_key}_{suffix}", None)
                    fields[suffix] = entry.text() if entry is not None else ""
                candy_entries[candy_id] = fields

            itemsEvent_mp8(candy_entries)
        except Exception as e:
            self.show_error(f"Error generating codes: {str(e)}")

    def show_error(self, message):
        """Show error message to user"""
        QMessageBox.critical(self, "Error", message)
