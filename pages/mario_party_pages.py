# ============================================
# Mario Party Toolkit
# Author: Tabitha Hanegan (tabitha@tabs.gay)
# Date: 09/30/2025
# License: MIT
# ============================================

# ============================================
# Mario Party Pages Factory
# Creates game-specific pages with modification tabs
# ============================================

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTabWidget, QSizePolicy, QTabBar, QToolButton, QGraphicsOpacityEffect
from PyQt6.QtCore import Qt, QEvent, QTimer
from PyQt6.QtGui import QFont, QFontMetrics
from qfluentwidgets import BodyLabel, isDarkTheme, themeColor


class GameTabBar(QTabBar):
    """Tab bar that sizes each tab to its full label."""

    TAB_FONT_PX = 14

    def __init__(self, parent=None):
        super().__init__(parent)
        self._applying_font = False
        self._syncing_scroll = False
        self._left_button = None
        self._right_button = None
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAutoFillBackground(False)
        self.applyTabFont()

    def applyTabFont(self):
        if self._applying_font:
            return
        font = QFont(self.font())
        if font.pixelSize() == self.TAB_FONT_PX and font.weight() == QFont.Weight.Medium:
            return
        self._applying_font = True
        font.setPixelSize(self.TAB_FONT_PX)
        font.setWeight(QFont.Weight.Medium)
        self.setFont(font)
        self._applying_font = False
        self.updateGeometry()

    def showEvent(self, event):
        super().showEvent(event)
        self.applyTabFont()
        QTimer.singleShot(0, self.applyTabFont)
        QTimer.singleShot(0, self.layoutScrollButtons)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.layoutScrollButtons()

    def scrollButtons(self):
        left = self.findChild(QToolButton, "ScrollLeftButton")
        right = self.findChild(QToolButton, "ScrollRightButton")
        return left, right

    def sideButtonStyle(self):
        if isDarkTheme():
            text = "rgba(255, 255, 255, 0.86)"
            hover = "rgba(255, 255, 255, 0.10)"
            disabled = "rgba(255, 255, 255, 0.28)"
        else:
            text = "rgba(0, 0, 0, 0.78)"
            hover = "rgba(0, 0, 0, 0.08)"
            disabled = "rgba(0, 0, 0, 0.28)"
        return f"""
            QToolButton {{
                background: transparent;
                color: {text};
                border: none;
                border-radius: 4px;
            }}
            QToolButton:hover {{
                background: {hover};
            }}
            QToolButton:disabled {{
                color: {disabled};
                background: transparent;
            }}
        """

    def ensureSideButtons(self):
        host = self.parentWidget()
        if host is None or self._left_button is not None:
            return
        self._left_button = QToolButton(host)
        self._right_button = QToolButton(host)
        self._left_button.setArrowType(Qt.ArrowType.LeftArrow)
        self._right_button.setArrowType(Qt.ArrowType.RightArrow)
        self._left_button.setAutoRaise(True)
        self._right_button.setAutoRaise(True)
        self._left_button.setAutoRepeat(True)
        self._right_button.setAutoRepeat(True)
        self._left_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._right_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._left_button.clicked.connect(self.scrollTabsLeft)
        self._right_button.clicked.connect(self.scrollTabsRight)
        self._left_button.hide()
        self._right_button.hide()

    def refreshSideButtonStyle(self):
        style = self.sideButtonStyle()
        if self._left_button is not None:
            self._left_button.setStyleSheet(style)
            self._right_button.setStyleSheet(style)

    def hideNativeScrollButton(self, button):
        if button is None:
            return
        effect = button.graphicsEffect()
        if not isinstance(effect, QGraphicsOpacityEffect):
            effect = QGraphicsOpacityEffect(button)
            button.setGraphicsEffect(effect)
        effect.setOpacity(0.0)
        button.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)

    def clickNativeScrollButton(self, button):
        if button is None:
            return
        button.click()
        QTimer.singleShot(0, self.layoutScrollButtons)

    def scrollTabsLeft(self):
        left, _right = self.scrollButtons()
        self.clickNativeScrollButton(left)

    def scrollTabsRight(self):
        _left, right = self.scrollButtons()
        self.clickNativeScrollButton(right)

    def tabsOverflow(self, available_width):
        total = 0
        for index in range(self.count()):
            total += self.tabSizeHint(index).width()
        return total > available_width

    def layoutScrollButtons(self):
        if self._syncing_scroll:
            return
        host = self.parentWidget()
        if host is None:
            return
        self.ensureSideButtons()
        self.refreshSideButtonStyle()
        self._syncing_scroll = True
        try:
            native_left, native_right = self.scrollButtons()
            self.hideNativeScrollButton(native_left)
            self.hideNativeScrollButton(native_right)

            overflow = self.tabsOverflow(host.width())
            self._left_button.setVisible(overflow)
            self._right_button.setVisible(overflow)

            gutter = 40
            base_style = host.property("baseTabStyle")
            if not isinstance(base_style, str):
                base_style = host.styleSheet()
            target_style = base_style
            if overflow:
                bar_width = max(0, host.width() - (gutter * 2))
                target_style = (
                    base_style
                    + f"\nQTabWidget::tab-bar {{ left: {gutter}px; width: {bar_width}px; }}\n"
                )
            if host.styleSheet() != target_style:
                host.setStyleSheet(target_style)

            if not overflow:
                return

            bar_h = max(self.height(), 36)
            button_w = 28
            button_h = 28
            button_y = self.y() + max(0, (bar_h - button_h) // 2)
            self._left_button.setGeometry(2, button_y, button_w, button_h)
            self._right_button.setGeometry(host.width() - button_w - 2, button_y, button_w, button_h)
            self._left_button.setEnabled(native_left.isEnabled() if native_left is not None else False)
            self._right_button.setEnabled(native_right.isEnabled() if native_right is not None else True)
            self._left_button.raise_()
            self._right_button.raise_()
        finally:
            self._syncing_scroll = False

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() in (QEvent.Type.FontChange, QEvent.Type.StyleChange, QEvent.Type.Polish):
            QTimer.singleShot(0, self.applyTabFont)
            QTimer.singleShot(0, self.layoutScrollButtons)

    def tabSizeHint(self, index):
        hint = super().tabSizeHint(index)
        font = QFont(self.font())
        font.setPixelSize(self.TAB_FONT_PX)
        font.setWeight(QFont.Weight.Medium)
        metrics = QFontMetrics(font)
        text_width = metrics.horizontalAdvance(self.tabText(index))
        hint.setWidth(max(hint.width(), text_width + 40))
        hint.setHeight(max(hint.height(), 36))
        return hint

    def minimumTabSizeHint(self, index):
        return self.tabSizeHint(index)

from pages.game_tabs.coins_global_tab import CoinsTab
from pages.game_tabs.block_weights_mp1_tab import BlockWeightsTab
from pages.game_tabs.minigame_global_tab import MinigameTab
from pages.game_tabs.handicap_global_tab import HandicapTab
from pages.game_tabs.shop_mp2_mp3_tab import ItemsTab
from pages.game_tabs.item_replace_global_tab import ItemReplaceTab
from pages.game_tabs.bonus_star_global_tab import BonusStarTab
from pages.game_tabs.shop_mp4_prices_tab import ShopPricesTab
from pages.game_tabs.shop_mp4_odds_tab import ShopOddsTab
from pages.game_tabs.inital_items_global_tab import InitialItemsTab
from pages.game_tabs.item_bag_mp4_tab import ItemBagTab
from pages.game_tabs.space_replacement_global_tab import SpaceReplacementTab
from pages.game_tabs.lottery_rewards_mp4_tab import LotteryRewardsTab
from pages.game_tabs.capsule_mods_mp5_tab import CapsuleModsMp5Tab
from pages.game_tabs.board_specific_mp5_tab import BoardSpecificMp5Tab
from pages.game_tabs.board_specific_mp7_tab import BoardSpecificMp7Tab
from pages.game_tabs.board_specific_mp8_tab import BoardSpecificMp8Tab
from pages.game_tabs.items_mp7_tab import ItemsMP7Tab
from pages.game_tabs.items_mp8_tab import ItemsMP8Tab
from pages.game_tabs.battle_minigame_global_tab import BattleMinigameTab
from pages.game_tabs.items_mp6_tab import ItemsMP6Tab

class MarioPartyPages:
    def __init__(self):
        self.tab_factories = {
            'marioParty1': self.create_mp1_tabs,
            'marioParty2': self.create_mp2_tabs,
            'marioParty3': self.create_mp3_tabs,
            'marioParty4': self.create_mp4_tabs,
            'marioParty5': self.create_mp5_tabs,
            'marioParty6': self.create_mp6_tabs,
            'marioParty7': self.create_mp7_tabs,
            'marioParty8': self.create_mp8_tabs,
            'marioParty9': self.create_mp9_tabs,
            'marioPartyDS': self.create_mpds_tabs,
        }
        
        # Store references to all tabs for theme updates
        self.all_tabs = []
        self.tab_widgets = []

    def create_game_page(self, game_id, game_name):
        """Create a page for a specific Mario Party game"""
        page = QWidget()
        page.setObjectName(f"{game_id}Page")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)
        
        # Set size policy for the page to allow resizing
        page.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        # Create tab widget with modern styling
        tab_widget = QTabWidget()
        tab_widget.setTabBar(GameTabBar(tab_widget))
        tab_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        tab_widget.setDocumentMode(True)
        layout.addWidget(tab_widget)
        
        # Create tabs based on game
        if game_id in self.tab_factories:
            self.tab_factories[game_id](tab_widget)
        else:
            # Default placeholder for games not yet implemented
            placeholder_tab = QWidget()
            placeholder_layout = QVBoxLayout(placeholder_tab)
            placeholder_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder_layout.addWidget(BodyLabel(f"{game_name} - Coming Soon", placeholder_tab))
            tab_widget.addTab(placeholder_tab, "Coming Soon")

        self.apply_tab_style(tab_widget)
        self.tab_widgets.append(tab_widget)
        
        return page

    def get_tab_stylesheet(self):
        """Get the stylesheet for tab widgets"""
        accent = themeColor().name()
        if isDarkTheme():
            text = "rgba(255, 255, 255, 0.78)"
            hover_text = "#FFFFFF"
            hover_bg = "rgba(255, 255, 255, 0.08)"
            selected_text = "#FFFFFF"
            divider = "rgba(255, 255, 255, 0.10)"
            scroller_bg = "rgba(255, 255, 255, 0.08)"
            scroller_hover = "rgba(255, 255, 255, 0.14)"
        else:
            text = "rgba(0, 0, 0, 0.62)"
            hover_text = "rgba(0, 0, 0, 0.88)"
            hover_bg = "rgba(0, 0, 0, 0.06)"
            selected_text = "#111111"
            divider = "rgba(0, 0, 0, 0.10)"
            scroller_bg = "rgba(0, 0, 0, 0.06)"
            scroller_hover = "rgba(0, 0, 0, 0.12)"

        return f"""
            QTabWidget::pane {{
                border: none;
                background: transparent;
                margin: 0;
                padding: 8px 0 0 0;
            }}
            QTabWidget::tab-bar {{
                alignment: left;
            }}
            QTabBar {{
                background: transparent;
                border: none;
                border-bottom: 1px solid {divider};
            }}
            QTabBar::tab {{
                background: transparent;
                color: {text};
                border: none;
                border-bottom: 2px solid transparent;
                border-radius: 0;
                padding: 8px 16px 10px 16px;
                margin: 0 4px 0 0;
                min-height: 24px;
            }}
            QTabBar::tab:selected {{
                color: {selected_text};
                background: transparent;
                border-bottom: 2px solid {accent};
            }}
            QTabBar::tab:hover:!selected {{
                color: {hover_text};
                background: {hover_bg};
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
            }}
            QTabBar::scroller {{
                width: 64px;
            }}
            QTabBar QToolButton {{
                background: {scroller_bg};
                color: {text};
                border: none;
                border-radius: 4px;
                min-width: 28px;
                max-width: 28px;
                min-height: 28px;
                margin: 8px 2px;
            }}
            QTabBar QToolButton:hover {{
                background: {scroller_hover};
            }}
            QTabBar QToolButton:disabled {{
                background: transparent;
            }}
        """

    def apply_tab_style(self, tab_widget):
        tab_bar = tab_widget.tabBar()
        stylesheet = self.get_tab_stylesheet()
        tab_widget.setProperty("baseTabStyle", stylesheet)
        tab_widget.setStyleSheet(stylesheet)
        if hasattr(tab_bar, 'applyTabFont'):
            tab_bar.applyTabFont()
        tab_bar.setMovable(False)
        tab_bar.setUsesScrollButtons(True)
        tab_bar.setExpanding(False)
        tab_bar.setDrawBase(False)
        tab_bar.setElideMode(Qt.TextElideMode.ElideNone)
        tab_bar.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        if hasattr(tab_bar, 'layoutScrollButtons'):
            QTimer.singleShot(0, tab_bar.layoutScrollButtons)

    def create_mp1_tabs(self, tab_widget):
        """Create tabs for Mario Party 1"""
        # Coins Mods tab - MP1 only has 3 basic coin fields
        coins_global_tab = CoinsTab("marioParty1", "basic")
        tab_widget.addTab(coins_global_tab, "Coins Mods")
        self.all_tabs.append(coins_global_tab)
        
        # Block Weights tab
        block_tab = BlockWeightsTab("marioParty1")
        tab_widget.addTab(block_tab, "Block Weights")
        self.all_tabs.append(block_tab)
        
        # Minigame Replacement tab
        mg_tab = MinigameTab("marioParty1")
        tab_widget.addTab(mg_tab, "Minigame Replacement")
        self.all_tabs.append(mg_tab)
        
        # Star Handicaps tab
        handicap_global_tab = HandicapTab("marioParty1")
        tab_widget.addTab(handicap_global_tab, "Star Handicaps")
        self.all_tabs.append(handicap_global_tab)
    
    def update_all_tabs_theme(self):
        """Update theme for all tabs when theme changes"""
        for tab_widget in self.tab_widgets:
            self.apply_tab_style(tab_widget)
        for tab in self.all_tabs:
            if hasattr(tab, 'themeChanged'):
                tab.themeChanged()

    def create_mp2_tabs(self, tab_widget):
        """Create tabs for Mario Party 2 - Similar to MP1 but with Koopa Bank"""
        # Coins Mods tab - MP2 has basic coins + Koopa Bank
        coins_global_tab = CoinsTab("marioParty2", "basic")
        tab_widget.addTab(coins_global_tab, "Coins Mods")
        self.all_tabs.append(coins_global_tab)
        
        # Items tab - MP2 item price modifications
        shop_mp2_mp3_tab = ItemsTab("marioParty2")
        tab_widget.addTab(shop_mp2_mp3_tab, "Item Prices")
        self.all_tabs.append(shop_mp2_mp3_tab)
        
        # Item Replacement tab - MP2 item space replacement
        item_replace_global_tab = ItemReplaceTab("marioParty2")
        tab_widget.addTab(item_replace_global_tab, "Item Replacement")
        self.all_tabs.append(item_replace_global_tab)
        
        # Minigame Replacement tab
        mg_tab = MinigameTab("marioParty2")
        tab_widget.addTab(mg_tab, "Minigame Replacement")
        self.all_tabs.append(mg_tab)
        
        # Star Handicaps tab
        handicap_global_tab = HandicapTab("marioParty2")
        tab_widget.addTab(handicap_global_tab, "Star Handicaps")
        self.all_tabs.append(handicap_global_tab)
        
        # Bonus Star Replacement tab
        bonus_star_global_tab = BonusStarTab("marioParty2")
        tab_widget.addTab(bonus_star_global_tab, "Bonus Star Replacement")
        self.all_tabs.append(bonus_star_global_tab)

    def create_mp3_tabs(self, tab_widget):
        """Create tabs for Mario Party 3 - Advanced coin structure with Boo options"""
        # Coins Mods tab - MP3 has basic coins + Koopa Bank + Boo Coins/Stars
        coins_global_tab = CoinsTab("marioParty3", "basic")
        tab_widget.addTab(coins_global_tab, "Coins Mods")
        self.all_tabs.append(coins_global_tab)
        
        # Minigame Replacement tab
        mg_tab = MinigameTab("marioParty3")
        tab_widget.addTab(mg_tab, "Minigame Replacement")
        self.all_tabs.append(mg_tab)
        
        # Items tab - MP3 item price modifications
        shop_mp2_mp3_tab = ItemsTab("marioParty3")
        tab_widget.addTab(shop_mp2_mp3_tab, "Item Prices")
        self.all_tabs.append(shop_mp2_mp3_tab)
        
        # Item Replacement tab - MP3 item space replacement
        item_replace_global_tab = ItemReplaceTab("marioParty3")
        tab_widget.addTab(item_replace_global_tab, "Item Replacement")
        self.all_tabs.append(item_replace_global_tab)
        
        # Star Handicaps tab
        handicap_global_tab = HandicapTab("marioParty3")
        tab_widget.addTab(handicap_global_tab, "Star Handicaps")
        self.all_tabs.append(handicap_global_tab)

    def create_mp4_tabs(self, tab_widget):
        """Create tabs for Mario Party 4 - Complete feature set with complex item logic"""
        # Coins Mods tab - MP4 has many coin fields (11 total)
        coins_global_tab = CoinsTab("marioParty4", "advanced")
        tab_widget.addTab(coins_global_tab, "Coins Mods")
        self.all_tabs.append(coins_global_tab)

        # Minigame Replacement tab
        mg_tab = MinigameTab("marioParty4")
        tab_widget.addTab(mg_tab, "Minigame Replacement")
        self.all_tabs.append(mg_tab)

        # Shop Prices tab - Complex item pricing system
        shop_mp4_prices_tab = ShopPricesTab("marioParty4", "mp4")
        tab_widget.addTab(shop_mp4_prices_tab, "Shop Prices")
        self.all_tabs.append(shop_mp4_prices_tab)

        # Shop Odds tab - Item appearance odds
        shop_mp4_odds_tab = ShopOddsTab("marioParty4", "mp4")
        tab_widget.addTab(shop_mp4_odds_tab, "Shop Odds")
        self.all_tabs.append(shop_mp4_odds_tab)

        # Initial Items tab - Starting item selection
        inital_items_global_tab = InitialItemsTab("marioParty4")
        tab_widget.addTab(inital_items_global_tab, "Initial Items")
        self.all_tabs.append(inital_items_global_tab)

        # Space Replacement tab - Board space modifications
        space_replace_tab = SpaceReplacementTab("marioParty4")
        tab_widget.addTab(space_replace_tab, "Space Replacement")
        self.all_tabs.append(space_replace_tab)

        # Lottery Rewards tab - Lottery prize modifications
        lottery_tab = LotteryRewardsTab("marioParty4")
        tab_widget.addTab(lottery_tab, "Lottery Rewards")
        self.all_tabs.append(lottery_tab)

        # Battle Minigame tab - Battle minigame bounties
        battle_tab = BattleMinigameTab("marioParty4")
        tab_widget.addTab(battle_tab, "Battle Minigame")
        self.all_tabs.append(battle_tab)

        # Star Handicaps tab
        handicap_global_tab = HandicapTab("marioParty4")
        tab_widget.addTab(handicap_global_tab, "Star Handicaps")
        self.all_tabs.append(handicap_global_tab)

    def create_mp5_tabs(self, tab_widget):
        """Create tabs for Mario Party 5 - Advanced coin structure"""
        # Coins Mods tab - MP5 has advanced coin fields
        coins_global_tab = CoinsTab("marioParty5", "advanced")
        tab_widget.addTab(coins_global_tab, "Coins Mods")
        self.all_tabs.append(coins_global_tab)
        
        # Minigame Replacement tab
        mg_tab = MinigameTab("marioParty5")
        tab_widget.addTab(mg_tab, "Minigame Replacement")
        self.all_tabs.append(mg_tab)
        
        # Bonus Star Replace tab
        bonus_star_global_tab = BonusStarTab("marioParty5")
        tab_widget.addTab(bonus_star_global_tab, "Bonus Star Replacement")
        self.all_tabs.append(bonus_star_global_tab)

        # Battle Minigame tab
        battle_tab = BattleMinigameTab("marioParty5")
        tab_widget.addTab(battle_tab, "Battle Minigame")
        self.all_tabs.append(battle_tab)

        # Capsule Mods tab (custom for MP5)
        capsule_tab = CapsuleModsMp5Tab("marioParty5")
        tab_widget.addTab(capsule_tab, "Capsule Mods")
        self.all_tabs.append(capsule_tab)

        # Board Specific tab
        board_tab = BoardSpecificMp5Tab("marioParty5")
        tab_widget.addTab(board_tab, "Board Specific")
        self.all_tabs.append(board_tab)

        # Star Handicaps tab
        handicap_global_tab = HandicapTab("marioParty5")
        tab_widget.addTab(handicap_global_tab, "Star Handicaps")
        self.all_tabs.append(handicap_global_tab)

    def create_mp6_tabs(self, tab_widget):
        """Create tabs for Mario Party 6 - Advanced coin structure with Pink Boo"""
        # Coins Mods tab - MP6 has advanced coin fields + Pink Boo options
        coins_global_tab = CoinsTab("marioParty6", "advanced")
        tab_widget.addTab(coins_global_tab, "Coins Mods")
        
        # Minigame Replacement tab
        mg_tab = MinigameTab("marioParty6")
        tab_widget.addTab(mg_tab, "Minigame Replacement")
        
        # Item Mods tab (Orb Mods)
        item_tab = ItemsMP6Tab("marioParty6")
        tab_widget.addTab(item_tab, "Orb Mods")
        self.all_tabs.append(item_tab)

        # Space Replacement tab
        space_tab = SpaceReplacementTab("marioParty6")
        tab_widget.addTab(space_tab, "Space Replacement")
        
        # Initial Items tab
        initial_items_tab = InitialItemsTab("marioParty6")
        tab_widget.addTab(initial_items_tab, "Initial Orbs")
        
        # Battle Minigame tab
        battle_tab = BattleMinigameTab("marioParty6")
        tab_widget.addTab(battle_tab, "Battle Minigame")
        
        # Star Handicaps tab
        handicap_global_tab = HandicapTab("marioParty6")
        tab_widget.addTab(handicap_global_tab, "Star Handicaps")
        
        # Bonus Star Replacement tab
        bonus_star_tab = BonusStarTab("marioParty6")
        tab_widget.addTab(bonus_star_tab, "Bonus Star Replacement")

    def create_mp7_tabs(self, tab_widget):
        """Create tabs for Mario Party 7 - Advanced coin structure with Last 5 option"""
        # Coins Mods tab - MP7 has advanced coin fields + Last 5 star cost option
        coins_global_tab = CoinsTab("marioParty7", "advanced")
        tab_widget.addTab(coins_global_tab, "Coins Mods")
        self.all_tabs.append(coins_global_tab)
        
        # Minigame Replacement tab
        mg_tab = MinigameTab("marioParty7")
        tab_widget.addTab(mg_tab, "Minigame Replacement")
        self.all_tabs.append(mg_tab)
        
        # Item Mods tab (Orb Mods)
        item_tab = ItemsMP7Tab("marioParty7")
        tab_widget.addTab(item_tab, "Orb Mods")
        self.all_tabs.append(item_tab)
        
        # Space Replacement tab
        space_tab = SpaceReplacementTab("marioParty7")
        tab_widget.addTab(space_tab, "Space Replacement")
        self.all_tabs.append(space_tab)
        
        # Initial Items tab
        initial_items_tab = InitialItemsTab("marioParty7")
        tab_widget.addTab(initial_items_tab, "Initial Orbs")
        self.all_tabs.append(initial_items_tab)
        
        # Battle Minigame tab
        battle_tab = BattleMinigameTab("marioParty7")
        tab_widget.addTab(battle_tab, "Battle Minigame")
        self.all_tabs.append(battle_tab)
        
        # Star Handicaps tab
        handicap_global_tab = HandicapTab("marioParty7")
        tab_widget.addTab(handicap_global_tab, "Star Handicaps")
        self.all_tabs.append(handicap_global_tab)
        
        # Bonus Star Replacement tab
        bonus_star_tab = BonusStarTab("marioParty7")
        tab_widget.addTab(bonus_star_tab, "Bonus Star Replacement")
        self.all_tabs.append(bonus_star_tab)
        
        # Board Specific tab
        board_specific_tab = BoardSpecificMp7Tab("marioParty7")
        tab_widget.addTab(board_specific_tab, "Board Specific")
        self.all_tabs.append(board_specific_tab)

    def create_mp8_tabs(self, tab_widget):
        """Create tabs for Mario Party 8 - Basic coin structure with special features"""
        # Coins Mods tab - MP8 has basic coin fields + special features (Bitsize, Bowlo, Vampire)
        coins_global_tab = CoinsTab("marioParty8", "basic")
        tab_widget.addTab(coins_global_tab, "Coins Mods")
        self.all_tabs.append(coins_global_tab)
        
        # Minigame Replacement tab
        mg_tab = MinigameTab("marioParty8")
        tab_widget.addTab(mg_tab, "Minigame Replacement")
        self.all_tabs.append(mg_tab)

        # Candy Mods tab
        item_tab = ItemsMP8Tab("marioParty8")
        tab_widget.addTab(item_tab, "Candy Mods")
        self.all_tabs.append(item_tab)
        
        # Board Specific tab
        board_specific_tab = BoardSpecificMp8Tab("marioParty8")
        tab_widget.addTab(board_specific_tab, "Board Specific")
        self.all_tabs.append(board_specific_tab)
        
        # Star Handicaps tab
        handicap_global_tab = HandicapTab("marioParty8")
        tab_widget.addTab(handicap_global_tab, "Star Handicaps")
        self.all_tabs.append(handicap_global_tab)

        # Battle Minigame tab
        battle_tab = BattleMinigameTab("marioParty8")
        tab_widget.addTab(battle_tab, "Battle Minigame")
        self.all_tabs.append(battle_tab)

    def create_mp9_tabs(self, tab_widget):
        """Create tabs for Mario Party 9"""

        # Minigame Replacement tab
        mg_tab = MinigameTab("marioParty9")
        tab_widget.addTab(mg_tab, "Minigame Replacement")

    def create_mpds_tabs(self, tab_widget):
        """Create tabs for Mario Party DS"""

        # Minigame Replacement tab
        mg_tab = MinigameTab("marioPartyDS")
        tab_widget.addTab(mg_tab, "Minigame Replacement")