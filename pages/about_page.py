# ============================================
# Mario Party Toolkit
# Author: Tabitha Hanegan (tabitha@tabs.gay)
# Date: 09/30/2025
# License: MIT
# ============================================

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QGridLayout, QSizePolicy
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from qfluentwidgets import (
    SubtitleLabel, BodyLabel, TitleLabel, StrongBodyLabel,
    CardWidget, ScrollArea, TextEdit, PushButton, FluentIcon
)

from version import versionString


class AboutPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        """Set up the about page UI"""
        self.setObjectName("aboutPage")

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setStyleSheet("QWidget#aboutPage { background: transparent; }")

        main_scroll = ScrollArea(self)
        main_scroll.setWidgetResizable(True)
        main_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        main_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        main_scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")

        container = QWidget()
        container.setStyleSheet("QWidget { background: transparent; }")
        main_layout = QVBoxLayout(container)
        main_layout.setContentsMargins(40, 30, 40, 30)
        main_layout.setSpacing(24)

        self.create_header_section(main_layout)

        content_grid = QGridLayout()
        content_grid.setSpacing(20)
        content_grid.addWidget(self.create_features_card(), 0, 0, 1, 1)
        content_grid.addWidget(self.create_license_card(), 0, 1, 1, 1)
        content_grid.addWidget(self.create_credits_card(), 1, 0, 1, 2)
        main_layout.addLayout(content_grid)

        self.create_footer_section(main_layout)

        main_scroll.setWidget(container)

        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(main_scroll)

        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def create_header_section(self, layout):
        """Create the header section with title and description"""
        header_layout = QVBoxLayout()
        header_layout.setSpacing(8)
        header_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = TitleLabel("Mario Party Toolkit", self)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(title)

        version_label = StrongBodyLabel(f"Version {versionString}", self)
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(version_label)

        description = BodyLabel("Mario Party 1-9 and DS code generator.", self)
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)
        description.setWordWrap(True)
        header_layout.addWidget(description)

        layout.addLayout(header_layout)

    def create_features_card(self):
        """Create the features card"""
        card = CardWidget(self)
        card.setStyleSheet("CardWidget { background: rgba(255, 255, 255, 0.1); border: 1px solid rgba(255, 255, 255, 0.2); }")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(25, 20, 25, 20)
        card_layout.setSpacing(10)

        card_layout.addWidget(SubtitleLabel("Features", card))

        features_list = [
            "Mario Party 1-9 and DS",
            "Coin, item, shop, and minigame codes",
            "Code injection",
            "Light and dark themes",
        ]

        for feature in features_list:
            feature_label = BodyLabel(feature, card)
            feature_label.setWordWrap(True)
            card_layout.addWidget(feature_label)

        card_layout.addStretch()
        return card

    def create_license_card(self):
        """Create the license card with scrollable MIT license"""
        card = CardWidget(self)
        card.setStyleSheet("CardWidget { background: rgba(255, 255, 255, 0.1); border: 1px solid rgba(255, 255, 255, 0.2); }")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(25, 20, 25, 20)
        card_layout.setSpacing(15)

        card_layout.addWidget(SubtitleLabel("MIT License", card))

        license_text = """MIT License

Copyright (c) 2023 - 2026 Tabitha Hanegan (furtabs)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE."""

        license_scroll = TextEdit(card)
        license_scroll.setPlainText(license_text)
        license_scroll.setReadOnly(True)
        license_scroll.setMaximumHeight(300)
        license_scroll.setMinimumHeight(200)
        license_scroll.setStyleSheet("""
            TextEdit {
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.1);
            }
        """)
        card_layout.addWidget(license_scroll)

        return card

    def create_credits_card(self):
        """Create the credits card"""
        card = CardWidget(self)
        card.setStyleSheet("CardWidget { background: rgba(255, 255, 255, 0.1); border: 1px solid rgba(255, 255, 255, 0.2); }")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(25, 20, 25, 20)
        card_layout.setSpacing(12)

        card_layout.addWidget(SubtitleLabel("Credits", card))

        card_layout.addWidget(StrongBodyLabel("Main Developer", card))
        card_layout.addWidget(BodyLabel("Tabitha Hanegan (tabitha@tabs.gay)", card))

        card_layout.addWidget(StrongBodyLabel("Contributors", card))
        contributors_list = [
            "Rainchus - Mario Party research",
            "WolfGC64 - Helped me learn to write codes",
            "Ralf - Reference codes",
            "Dark - Helped me learn to write codes",
            "gamemasterplc - Foundational research",
        ]
        for contributor in contributors_list:
            contributor_label = BodyLabel(contributor, card)
            contributor_label.setWordWrap(True)
            card_layout.addWidget(contributor_label)

        card_layout.addWidget(StrongBodyLabel("Built with", card))
        card_layout.addWidget(BodyLabel("PyQt6 and Python", card))
        card_layout.addStretch()
        return card

    def create_footer_section(self, layout):
        """Create the footer section"""
        footer_layout = QVBoxLayout()
        footer_layout.setSpacing(12)
        footer_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        github_button = PushButton("View on GitHub", self)
        github_button.setIcon(FluentIcon.GITHUB)
        github_button.clicked.connect(self.open_github_repo)
        github_button.setFixedWidth(200)
        github_button.setFixedHeight(40)
        footer_layout.addWidget(github_button, alignment=Qt.AlignmentFlag.AlignCenter)

        support_info = BodyLabel("Issues and support on GitHub.", self)
        support_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        support_info.setWordWrap(True)
        footer_layout.addWidget(support_info)

        layout.addLayout(footer_layout)

    def open_github_repo(self):
        """Open the GitHub repository in the default browser"""
        github_url = QUrl("https://github.com/RainbowTabitha/Mario-Party-Toolkit")
        QDesktopServices.openUrl(github_url)
