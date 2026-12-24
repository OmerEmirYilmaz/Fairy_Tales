#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FAIRY TALES — Büyük Masal Kitabı'nın Çalınan 4 Mührü
Tek Dosyalık 2D Fantezi Kart-RPG Oyunu (Sadece Python Standart Kütüphaneleri)

Çalıştırma:
    python fairy_tales.py

Mimari Bölümler:
    1. Sabitler, 4 Biyom Renk Paletleri ve Veri Sınıfları
    2. İçerik Veritabanı: Kartlar (36+), Yadigarlar, İksirler, Düşmanlar, Bosslar
    3. Hikaye, 10 Yan Görev, 24 Benzersiz NPC & Diyalog Ağaçları
    4. 4 Aşamalı Dünya Haritaları, Çarpışma Engelleri ve 20 Gizli Loot
    5. Prosedürel Vektör Çizim, Karakter, Portre, Kart ve Parçacık Motoru
    6. Sıra Tabanlı Kart Savaş Motoru, Yapay Zeka ve Görsel Efektler (Game Juice)
    7. Arayüz Ekranları, JSON Kayıt/Yükleme ve Ana Oyun Döngüsü (60 FPS)
"""

import tkinter as tk
import math
import random
import time
import json
import os
import copy
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple, Any

# =============================================================================
# BÖLÜM 1: SABİTLER, RENK PALETLERİ VE VERİ SINIFLARI
# =============================================================================

WINDOW_W = 1280
WINDOW_H = 760
FPS_MS = 16
SAVE_FILE = "fairy_tales_save.json"

FONT_FAMILY = "Georgia"
UI_FONT = "Segoe UI"


class GameState(Enum):
    MAIN_MENU = "main_menu"
    EXPLORE = "explore"
    DIALOGUE = "dialogue"
    COMBAT = "combat"
    REWARD = "reward"
    SHOP = "shop"
    DECK = "deck"
    QUESTS = "quests"
    INVENTORY = "inventory"
    WORLD_MAP = "world_map"
    PAUSE = "pause"
    CONTROLS = "controls"
    GAME_OVER = "game_over"
    VICTORY_ENDING = "victory_ending"


class CardType(Enum):
    ATTACK = "Saldırı"
    DEFENSE = "Savunma"
    SKILL = "Büyü"
    POWER = "Güç"
    CURSE = "Lanet"


class Rarity(Enum):
    COMMON = "Sıradan"
    RARE = "Nadir"
    EPIC = "Destansı"
    LEGENDARY = "Efsanevi"


class NPCRole(Enum):
    MAIN_QUEST = "main_quest"
    SIDE_QUEST = "side_quest"
    MERCHANT = "merchant"
    BLACKSMITH = "blacksmith"
    HEALER = "healer"
    AMBIENT = "ambient"


CARD_TYPE_COLORS = {
    CardType.ATTACK: ("#8b2635", "#d94e5a", "#3d1218"),
    CardType.DEFENSE: ("#244c7a", "#4e94d4", "#11243b"),
    CardType.SKILL: ("#5e2d82", "#a564d9", "#2a133d"),
    CardType.POWER: ("#966c19", "#e8b948", "#3d2a08"),
    CardType.CURSE: ("#3d3345", "#7a6887", "#1e1824"),
}

RARITY_COLORS = {
    Rarity.COMMON: "#cfd8dc",
    Rarity.RARE: "#4fc3f7",
    Rarity.EPIC: "#ce93d8",
    Rarity.LEGENDARY: "#ffd54f",
}

BIOME_PALETTES = {
    1: {
        "name": "Fısıldayan Zümrüt Orman ve Meşe Limanı",
        "short_name": "Zümrüt Orman",
        "difficulty": 1.0,
        "ground": "#2f5d3a",
        "ground_alt": "#366942",
        "path": "#8c7250",
        "path_edge": "#6b5539",
        "plaza": "#918c7d",
        "water": "#2b7a8c",
        "water_hi": "#60b8cc",
        "tree_dark": "#1b3d24",
        "tree_mid": "#2b6337",
        "tree_hi": "#4ea155",
        "trunk": "#573b26",
        "ambient_tint": "#ffd97d",
        "particle_colors": ["#fff1a8", "#d7ff99", "#ffe680"],
        "particle_type": "pollen",
        "combat_bg_top": "#173322",
        "combat_bg_bot": "#264d32",
        "combat_floor": "#3d5e3c",
        "minimap_bg": "#1e3d26",
    },
    2: {
        "name": "Ay Işığı Bataklığı ve Batık Harabeler",
        "short_name": "Ay Bataklığı",
        "difficulty": 1.6,
        "ground": "#1c3342",
        "ground_alt": "#223e4f",
        "path": "#4e5c66",
        "path_edge": "#37424a",
        "plaza": "#556873",
        "water": "#164e5c",
        "water_hi": "#4de1d1",
        "tree_dark": "#11222e",
        "tree_mid": "#1e3d4a",
        "tree_hi": "#346b73",
        "trunk": "#383842",
        "ambient_tint": "#69f0e4",
        "particle_colors": ["#64ffda", "#a7ffeb", "#80d8ff"],
        "particle_type": "firefly",
        "combat_bg_top": "#0d1b2a",
        "combat_bg_bot": "#1b3a4b",
        "combat_floor": "#294857",
        "minimap_bg": "#122530",
    },
    3: {
        "name": "Kor Alevli Kül Zirveleri",
        "short_name": "Kül Zirveleri",
        "difficulty": 2.3,
        "ground": "#2b2427",
        "ground_alt": "#362c30",
        "path": "#544745",
        "path_edge": "#3b3130",
        "plaza": "#5e504e",
        "water": "#c93814",
        "water_hi": "#ffae2b",
        "tree_dark": "#1f181a",
        "tree_mid": "#3b2826",
        "tree_hi": "#6e3929",
        "trunk": "#291f20",
        "ambient_tint": "#ff7a33",
        "particle_colors": ["#ff9800", "#ff5722", "#ffd54f"],
        "particle_type": "ember",
        "combat_bg_top": "#211010",
        "combat_bg_bot": "#421d15",
        "combat_floor": "#3d2a26",
        "minimap_bg": "#24191b",
    },
    4: {
        "name": "Gölgeli Masal Kalesi",
        "short_name": "Masal Kalesi",
        "difficulty": 3.2,
        "ground": "#251c33",
        "ground_alt": "#2f2442",
        "path": "#4c3b63",
        "path_edge": "#332645",
        "plaza": "#5c4a75",
        "water": "#3c1d5e",
        "water_hi": "#d59eff",
        "tree_dark": "#171024",
        "tree_mid": "#2f1e47",
        "tree_hi": "#5d3a8a",
        "trunk": "#2b2038",
        "ambient_tint": "#d19cff",
        "particle_colors": ["#e0aaff", "#ffd166", "#c77dff"],
        "particle_type": "rune",
        "combat_bg_top": "#160d24",
        "combat_bg_bot": "#2e1a47",
        "combat_floor": "#3a2852",
        "minimap_bg": "#1a1226",
    },
}


@dataclass
class CardDef:
    card_id: str
    name: str
    card_type: CardType
    rarity: Rarity
    cost: int
    desc: str
    upgraded_desc: str
    damage: int = 0
    upgraded_damage: int = 0
    hits: int = 1
    block: int = 0
    upgraded_block: int = 0
    draw: int = 0
    upgraded_draw: int = 0
    energy_gain: int = 0
    upgraded_energy_gain: int = 0
    heal: int = 0
    upgraded_heal: int = 0
    poison: int = 0
    upgraded_poison: int = 0
    burn: int = 0
    upgraded_burn: int = 0
    vulnerable: int = 0
    upgraded_vulnerable: int = 0
    weak: int = 0
    upgraded_weak: int = 0
    strength: int = 0
    upgraded_strength: int = 0
    regen: int = 0
    upgraded_regen: int = 0
    thorns: int = 0
    upgraded_thorns: int = 0
    freeze: bool = False
    aoe: bool = False
    double_block: bool = False
    lifesteal: bool = False
    exhaust: bool = False
    unplayable: bool = False
    self_damage: int = 0
    icon: str = "sword"
    price: int = 45


@dataclass
class CardInstance:
    card_id: str
    upgraded: bool = False
    uid: int = 0

    def to_dict(self) -> dict:
        return {"card_id": self.card_id, "upgraded": self.upgraded}


@dataclass
class RelicDef:
    relic_id: str
    name: str
    desc: str
    color: str
    icon: str
    max_hp_bonus: int = 0
    max_energy_bonus: int = 0
    start_block: int = 0
    start_strength: int = 0
    start_draw: int = 0
    heal_after_combat: int = 0
    gold_bonus_pct: float = 0.0
    poison_bonus: int = 0
    burn_bonus: int = 0


@dataclass
class PotionDef:
    potion_id: str
    name: str
    desc: str
    color: str
    heal: int = 0
    block: int = 0
    energy: int = 0
    damage_all: int = 0
    price: int = 30


@dataclass
class EnemyIntent:
    kind: str  # "attack", "multi_attack", "defend", "buff", "debuff", "poison", "burn", "curse", "heal"
    value: int = 0
    hits: int = 1
    secondary: int = 0
    label: str = ""


@dataclass
class EnemyDef:
    enemy_id: str
    name: str
    stage: int
    max_hp: int
    is_boss: bool
    gold_min: int
    gold_max: int
    xp: int
    sprite_type: str
    primary_color: str
    accent_color: str
    intents: List[EnemyIntent]
    phase2_intents: Optional[List[EnemyIntent]] = None
    phase2_quote: str = ""


@dataclass
class CombatEnemy:
    enemy_def: EnemyDef
    hp: int
    max_hp: int
    display_hp: float
    block: int = 0
    statuses: Dict[str, int] = field(default_factory=dict)
    intent_idx: int = 0
    current_intent: Optional[EnemyIntent] = None
    phase: int = 1
    x: float = 0.0
    y: float = 0.0
    hit_flash: float = 0.0
    recoil_x: float = 0.0
    anim_offset: float = 0.0


@dataclass
class QuestDef:
    quest_id: str
    title: str
    stage: int
    is_main: bool
    giver_npc: str
    turnin_npc: str
    description: str
    objective_type: str  # "kill", "talk", "boss", "loot_count"
    target_id: str
    target_count: int
    reward_gold: int
    reward_xp: int
    reward_card: Optional[str] = None
    reward_relic: Optional[str] = None
    unlocks_stage: Optional[int] = None


@dataclass
class DialogueChoice:
    text: str
    next_node: Optional[str] = None
    action: Optional[str] = None
    action_arg: Optional[str] = None


@dataclass
class DialogueNode:
    text: str
    choices: List[DialogueChoice]


@dataclass
class NPCDef:
    npc_id: str
    name: str
    title: str
    stage: int
    x: float
    y: float
    role: NPCRole
    appearance: Dict[str, str]
    quest_id: Optional[str] = None
    ambient_lines: List[str] = field(default_factory=list)
    dialogues: Dict[str, DialogueNode] = field(default_factory=dict)
    shop_cards: List[str] = field(default_factory=list)
    shop_potions: List[str] = field(default_factory=list)


@dataclass
class SecretLootDef:
    loot_id: str
    stage: int
    x: float
    y: float
    prop_type: str  # "hollow_tree", "mushroom_ring", "bush", "cracked_wall", "sunken_altar", "obsidian_crack", "fake_bookshelf", "shadow_mirror", "moss_stump", "scorched_anvil"
    name: str
    hint_label: str
    gold: int = 0
    reward_card: Optional[str] = None
    reward_relic: Optional[str] = None
    reward_potion: Optional[str] = None


@dataclass
class MapEnemySpawn:
    spawn_id: str
    stage: int
    x: float
    y: float
    enemy_ids: List[str]
    is_boss: bool = False
    patrol_radius: float = 75.0
    home_x: float = 0.0
    home_y: float = 0.0
    vx: float = 0.0
    vy: float = 0.0
    defeated: bool = False
    respawn_timer: float = 0.0


@dataclass
class PortalDef:
    portal_id: str
    stage: int
    x: float
    y: float
    target_stage: int
    target_x: float
    target_y: float
    label: str
    required_stage_unlock: int


@dataclass
class MapProp:
    kind: str  # "tree", "pine", "house", "inn", "pillar", "ruin_arch", "rock", "volcano_rock", "forge", "bookshelf", "throne", "lamp", "well", "statue", "crystal"
    x: float
    y: float
    w: float
    h: float
    collidable: bool = True
    color_variant: int = 0


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float
    size: float
    color: str
    kind: str = "dot"  # "dot", "spark", "ring", "rune", "dust", "leaf", "star"


@dataclass
class FloatingText:
    x: float
    y: float
    text: str
    color: str
    life: float = 1.15
    max_life: float = 1.15
    size: int = 16


# =============================================================================
# BÖLÜM 2: KART (36 ADET), YADİGAR, İKSİR VE DÜŞMAN VERİTABANI
# =============================================================================

CARD_DB: Dict[str, CardDef] = {}


def _reg_card(c: CardDef):
    CARD_DB[c.card_id] = c


def _init_cards():
    cards = [
        # --- BAŞLANGIÇ & SALDIRI KARTLARI (KIRMIZI) ---
        CardDef("strike", "Masal Kılıcı", CardType.ATTACK, Rarity.COMMON, 1,
                "6 hasar verir.", "9 hasar verir.",
                damage=6, upgraded_damage=9, icon="sword", price=35),
        CardDef("quick_slash", "Çevik Kesik", CardType.ATTACK, Rarity.COMMON, 0,
                "4 hasar verir. 1 kart çek.", "6 hasar verir. 1 kart çek.",
                damage=4, upgraded_damage=6, draw=1, upgraded_draw=1, icon="dagger", price=45),
        CardDef("heavy_cleave", "Dev Darbesi", CardType.ATTACK, Rarity.COMMON, 2,
                "14 hasar verir. 1 Savunmasız uygular.", "19 hasar verir. 2 Savunmasız uygular.",
                damage=14, upgraded_damage=19, vulnerable=1, upgraded_vulnerable=2, icon="axe", price=55),
        CardDef("twin_fang", "İkiz Pençe", CardType.ATTACK, Rarity.COMMON, 1,
                "2 kez 4 hasar verir.", "2 kez 6 hasar verir.",
                damage=4, upgraded_damage=6, hits=2, icon="claw", price=50),
        CardDef("thorn_volley", "Diken Yağmuru", CardType.ATTACK, Rarity.RARE, 1,
                "Tüm düşmanlara 7 hasar verir.", "Tüm düşmanlara 11 hasar verir.",
                damage=7, upgraded_damage=11, aoe=True, icon="thorn", price=70),
        CardDef("venom_blade", "Zehirli Hançer", CardType.ATTACK, Rarity.COMMON, 1,
                "5 hasar ve 4 Zehir uygular.", "7 hasar ve 6 Zehir uygular.",
                damage=5, upgraded_damage=7, poison=4, upgraded_poison=6, icon="poison", price=55),
        CardDef("ember_strike", "Kor Vuruşu", CardType.ATTACK, Rarity.COMMON, 1,
                "6 hasar ve 4 Yanma uygular.", "9 hasar ve 6 Yanma uygular.",
                damage=6, upgraded_damage=9, burn=4, upgraded_burn=6, icon="fire", price=55),
        CardDef("frost_lance", "Buz Mızrağı", CardType.ATTACK, Rarity.EPIC, 2,
                "11 hasar verir ve hedefi 1 tur Dondurur.", "15 hasar verir ve hedefi 1 tur Dondurur.",
                damage=11, upgraded_damage=15, freeze=True, icon="frost", price=110),
        CardDef("vampiric_bite", "Kızıl Emme", CardType.ATTACK, Rarity.RARE, 2,
                "10 hasar verir, verilen hasar kadar Can yeniler.", "14 hasar verir, verilen hasar kadar Can yeniler.",
                damage=10, upgraded_damage=14, lifesteal=True, icon="fang", price=85),
        CardDef("meteor_slam", "Yıldız Düşüşü", CardType.ATTACK, Rarity.EPIC, 2,
                "Tüm düşmanlara 13 hasar ve 4 Yanma uygular.", "Tüm düşmanlara 18 hasar ve 6 Yanma uygular.",
                damage=13, upgraded_damage=18, burn=4, upgraded_burn=6, aoe=True, icon="meteor", price=115),
        CardDef("shadow_flurry", "Gölge Fırtınası", CardType.ATTACK, Rarity.EPIC, 1,
                "3 kez 4 hasar verir.", "3 kez 6 hasar verir.",
                damage=4, upgraded_damage=6, hits=3, icon="shadow", price=100),
        CardDef("shield_bash", "Kalkan Çarpması", CardType.ATTACK, Rarity.RARE, 1,
                "7 hasar verir ve 6 Kalkan kazan.", "10 hasar verir ve 9 Kalkan kazan.",
                damage=7, upgraded_damage=10, block=6, upgraded_block=9, icon="shield_sword", price=70),
        CardDef("story_finale", "Destanın Sonu", CardType.ATTACK, Rarity.LEGENDARY, 3,
                "30 hasar verir, 2 Savunmasız uygular. Tükenir.", "42 hasar verir, 3 Savunmasız uygular. Tükenir.",
                damage=30, upgraded_damage=42, vulnerable=2, upgraded_vulnerable=3, exhaust=True, icon="crown_sword", price=160),
        CardDef("plague_scythe", "Veba Tırpanı", CardType.ATTACK, Rarity.RARE, 2,
                "Tüm düşmanlara 8 hasar ve 5 Zehir uygular.", "Tüm düşmanlara 12 hasar ve 7 Zehir uygular.",
                damage=8, upgraded_damage=12, poison=5, upgraded_poison=7, aoe=True, icon="scythe", price=90),

        # --- SAVUNMA KARTLARI (MAVİ) ---
        CardDef("defend", "Meşe Kalkanı", CardType.DEFENSE, Rarity.COMMON, 1,
                "5 Kalkan kazan.", "8 Kalkan kazan.",
                block=5, upgraded_block=8, icon="shield", price=35),
        CardDef("iron_ward", "Demir Siper", CardType.DEFENSE, Rarity.COMMON, 2,
                "13 Kalkan kazan.", "18 Kalkan kazan.",
                block=13, upgraded_block=18, icon="tower_shield", price=55),
        CardDef("fairy_aegis", "Peri Koruması", CardType.DEFENSE, Rarity.RARE, 1,
                "8 Kalkan kazan ve 1 kart çek.", "11 Kalkan kazan ve 2 kart çek.",
                block=8, upgraded_block=11, draw=1, upgraded_draw=2, icon="wings", price=75),
        CardDef("mirror_barrier", "Ayna Bariyeri", CardType.DEFENSE, Rarity.EPIC, 1,
                "Mevcut Kalkanını İKİYE KATLAR.", "5 Kalkan kazanır ve Kalkanını İKİYE KATLAR.",
                block=0, upgraded_block=5, double_block=True, icon="mirror", price=110),
        CardDef("briar_armor", "Dikenli Zırh", CardType.DEFENSE, Rarity.RARE, 1,
                "7 Kalkan ve 3 Diken (Hasar yansıtma) kazan.", "10 Kalkan ve 5 Diken kazan.",
                block=7, upgraded_block=10, thorns=3, upgraded_thorns=5, icon="briar", price=80),
        CardDef("moon_veil", "Ay Örtüsü", CardType.DEFENSE, Rarity.RARE, 1,
                "9 Kalkan kazan ve düşmana 2 Zayıflık uygular.", "12 Kalkan kazan ve 3 Zayıflık uygular.",
                block=9, upgraded_block=12, weak=2, upgraded_weak=3, icon="moon", price=80),
        CardDef("sanctuary", "Kutsal Sığınak", CardType.DEFENSE, Rarity.LEGENDARY, 2,
                "20 Kalkan ve 6 Can yenile. Tükenir.", "28 Kalkan ve 10 Can yenile. Tükenir.",
                block=20, upgraded_block=28, heal=6, upgraded_heal=10, exhaust=True, icon="sanctuary", price=150),
        CardDef("swift_dodge", "Rüzgar Kaçışı", CardType.DEFENSE, Rarity.COMMON, 0,
                "4 Kalkan kazan.", "7 Kalkan kazan.",
                block=4, upgraded_block=7, icon="wind", price=45),

        # --- BÜYÜ / SKILL KARTLARI (MOR) ---
        CardDef("arcane_page", "Kayıp Sayfa", CardType.SKILL, Rarity.COMMON, 1,
                "3 kart çek.", "4 kart çek.",
                draw=3, upgraded_draw=4, icon="book", price=55),
        CardDef("mana_bloom", "Mana Çiçeği", CardType.SKILL, Rarity.RARE, 0,
                "+2 Enerji kazan. Tükenir.", "+3 Enerji kazan. Tükenir.",
                energy_gain=2, upgraded_energy_gain=3, exhaust=True, icon="flower", price=85),
        CardDef("toxic_mist", "Zehir Sisi", CardType.SKILL, Rarity.RARE, 1,
                "Tüm düşmanlara 6 Zehir ve 1 Zayıflık uygular.", "Tüm düşmanlara 9 Zehir ve 2 Zayıflık uygular.",
                poison=6, upgraded_poison=9, weak=1, upgraded_weak=2, aoe=True, icon="cloud", price=80),
        CardDef("wildfire_hex", "Yaban Ateşi", CardType.SKILL, Rarity.RARE, 1,
                "Tüm düşmanlara 7 Yanma ve 1 Savunmasız uygular.", "Tüm düşmanlara 10 Yanma ve 2 Savunmasız uygular.",
                burn=7, upgraded_burn=10, vulnerable=1, upgraded_vulnerable=2, aoe=True, icon="flame", price=80),
        CardDef("healing_dew", "Şifa Çiyi", CardType.SKILL, Rarity.RARE, 1,
                "10 Can yenile ve 2 Yenilenme kazan. Tükenir.", "15 Can yenile ve 3 Yenilenme kazan. Tükenir.",
                heal=10, upgraded_heal=15, regen=2, upgraded_regen=3, exhaust=True, icon="potion", price=85),
        CardDef("time_ripple", "Zaman Dalgalanması", CardType.SKILL, Rarity.EPIC, 1,
                "2 kart çek ve +1 Enerji kazan.", "3 kart çek ve +2 Enerji kazan.",
                draw=2, upgraded_draw=3, energy_gain=1, upgraded_energy_gain=2, icon="hourglass", price=120),
        CardDef("blood_ink", "Kan Mürekkebi", CardType.SKILL, Rarity.RARE, 0,
                "3 Can harca: +2 Enerji ve 2 kart çek.", "3 Can harca: +2 Enerji ve 3 kart çek.",
                self_damage=3, energy_gain=2, upgraded_energy_gain=2, draw=2, upgraded_draw=3, icon="ink", price=75),
        CardDef("curse_shatter", "Büyü Kırıcı", CardType.SKILL, Rarity.COMMON, 1,
                "Hedefe 2 Savunmasız ve 2 Zayıflık uygula. 1 kart çek.", "3 Savunmasız, 3 Zayıflık uygula. 1 kart çek.",
                vulnerable=2, upgraded_vulnerable=3, weak=2, upgraded_weak=3, draw=1, upgraded_draw=1, icon="shatter", price=60),

        # --- GÜÇ / PASİF KARTLAR (ALTIN) ---
        CardDef("heroic_spirit", "Kahraman Ruhu", CardType.POWER, Rarity.RARE, 1,
                "Savaş boyunca +2 Güç kazan. Tükenir.", "Savaş boyunca +4 Güç kazan. Tükenir.",
                strength=2, upgraded_strength=4, exhaust=True, icon="crown", price=90),
        CardDef("forest_blessing", "Ormanın Lütfu", CardType.POWER, Rarity.EPIC, 1,
                "Her tur başında iyileştiren 4 Yenilenme kazan. Tükenir.", "6 Yenilenme ve 6 Kalkan kazan. Tükenir.",
                regen=4, upgraded_regen=6, block=0, upgraded_block=6, exhaust=True, icon="leaf", price=110),
        CardDef("thorn_aura", "Yosun Zırhı", CardType.POWER, Rarity.RARE, 1,
                "5 Diken ve 5 Kalkan kazan. Tükenir.", "8 Diken ve 8 Kalkan kazan. Tükenir.",
                thorns=5, upgraded_thorns=8, block=5, upgraded_block=8, exhaust=True, icon="aura", price=85),
        CardDef("phoenix_pact", "Anka Yemini", CardType.POWER, Rarity.LEGENDARY, 2,
                "+3 Güç, +4 Yenilenme ve 10 Kalkan kazan. Tükenir.", "+5 Güç, +6 Yenilenme ve 14 Kalkan kazan. Tükenir.",
                strength=3, upgraded_strength=5, regen=4, upgraded_regen=6, block=10, upgraded_block=14, exhaust=True, icon="phoenix", price=175),
        CardDef("arcane_mastery", "Masal Ustalığı", CardType.POWER, Rarity.LEGENDARY, 2,
                "+2 Güç, +2 Enerji ve 2 kart çek. Tükenir.", "+3 Güç, +3 Enerji ve 3 kart çek. Tükenir.",
                strength=2, upgraded_strength=3, energy_gain=2, upgraded_energy_gain=3, draw=2, upgraded_draw=3, exhaust=True, icon="star", price=170),

        # --- LANET / DURUM KARTLARI ---
        CardDef("shadow_curse", "Gölge Mürekkebi", CardType.CURSE, Rarity.COMMON, 1,
                "Oynanamaz lanet! Tur sonunda elde kalırsa 3 hasar verir.",
                "Oynanamaz lanet! Tur sonunda elde kalırsa 3 hasar verir.",
                unplayable=True, icon="curse", price=0),
    ]
    for c in cards:
        _reg_card(c)


_init_cards()

RELIC_DB: Dict[str, RelicDef] = {
    "oak_heart": RelicDef(
        "oak_heart", "Meşe Kalbi", "Maksimum Can +15. Her savaş sonunda 5 Can yeniler.",
        "#4caf50", "heart", max_hp_bonus=15, heal_after_combat=5
    ),
    "moon_lantern": RelicDef(
        "moon_lantern", "Ay Feneri", "Her savaşın ilk turunda +1 ek kart çeker ve 6 Kalkan verir.",
        "#4dd0e1", "lantern", start_draw=1, start_block=6
    ),
    "ember_core": RelicDef(
        "ember_core", "Kor Çekirdeği", "Her savaşa +2 Güç ile başlar ve Yanma etkilerini +2 artırır.",
        "#ff7043", "flame", start_strength=2, burn_bonus=2
    ),
    "venom_vial": RelicDef(
        "venom_vial", "Zümrüt Zehir Şişesi", "Uygulanan tüm Zehir etkilerini +2 artırır.",
        "#8bc34a", "vial", poison_bonus=2
    ),
    "golden_quill": RelicDef(
        "golden_quill", "Altın Masal Tüyü", "Maksimum Enerji +1! Tüm savaşlardan %30 fazla Altın kazan.",
        "#ffd54f", "quill", max_energy_bonus=1, gold_bonus_pct=0.30
    ),
    "ancient_shield": RelicDef(
        "ancient_shield", "Kadim Muhafız Mührü", "Her savaşa 10 Kalkan ve +10 Maksimum Can ile başla.",
        "#64b5f6", "shield", start_block=10, max_hp_bonus=10
    ),
    "mirror_shard": RelicDef(
        "mirror_shard", "Ayna Parçası", "Her savaşa +1 Güç ve +1 ek kart çekimi ile başla.",
        "#ce93d8", "shard", start_strength=1, start_draw=1
    ),
    "royal_bookmark": RelicDef(
        "royal_bookmark", "Kraliyet Ayracı", "Maksimum Can +20 ve her savaş sonrası 8 Can yenile.",
        "#ffb74d", "book", max_hp_bonus=20, heal_after_combat=8
    ),
    "fairy_bell": RelicDef(
        "fairy_bell", "Peri Çanı", "Her savaşa 8 Kalkan ile başla ve %20 fazla Altın kazan.",
        "#f48fb1", "bell", start_block=8, gold_bonus_pct=0.20
    ),
    "forge_charm": RelicDef(
        "forge_charm", "Cüce Örs Tılsımı", "Her savaşa +2 Güç ve 6 Kalkan ile başla.",
        "#ffab91", "anvil", start_strength=2, start_block=6
    ),
}

POTION_DB: Dict[str, PotionDef] = {
    "heal_potion": PotionDef(
        "heal_potion", "Kızıl Şifa İksiri", "Anında 28 Can yeniler (keşifte H tuşu ile kullanılabilir).",
        "#e53935", heal=28, price=30
    ),
    "greater_heal": PotionDef(
        "greater_heal", "Büyük Masal İksiri", "Anında 55 Can yeniler.",
        "#ff1744", heal=55, price=60
    ),
    "shield_potion": PotionDef(
        "shield_potion", "Taş Deri İksiri", "Savaşta anında 18 Kalkan verir.",
        "#42a5f5", block=18, price=35
    ),
    "energy_potion": PotionDef(
        "energy_potion", "Yıldız Özü İksiri", "Savaşta anında +2 Enerji kazandırır.",
        "#ab47bc", energy=2, price=45
    ),
    "fire_flask": PotionDef(
        "fire_flask", "Ejder Ateşi Şişesi", "Savaşta tüm düşmanlara anında 20 hasar verir.",
        "#ff7043", damage_all=20, price=50
    ),
}

ENEMY_DB: Dict[str, EnemyDef] = {
    # --- AŞAMA 1 (1.0x) ---
    "thorn_wolf": EnemyDef(
        "thorn_wolf", "Dikenli Orman Kurdu", 1, 34, False, 16, 24, 25,
        "wolf", "#5c6b57", "#a4d47c",
        [
            EnemyIntent("attack", 8, label="8 Saldırı"),
            EnemyIntent("multi_attack", 4, hits=2, label="4x2 Pençe"),
            EnemyIntent("defend", 7, label="7 Kalkan"),
        ]
    ),
    "thief_goblin": EnemyDef(
        "thief_goblin", "Hırsız Goblin", 1, 30, False, 22, 34, 24,
        "goblin", "#4f7d3a", "#e6c24c",
        [
            EnemyIntent("attack", 7, label="7 Hançer"),
            EnemyIntent("debuff", 2, label="Zayıflat"),
            EnemyIntent("attack", 10, label="10 Sinsi Darbe"),
        ]
    ),
    "toxic_shroom": EnemyDef(
        "toxic_shroom", "Zehirli Mantar Ruhu", 1, 38, False, 18, 28, 28,
        "shroom", "#8c3b6b", "#7be06c",
        [
            EnemyIntent("poison", 4, secondary=4, label="4 Hasar + 4 Zehir"),
            EnemyIntent("defend", 8, label="8 Spor Kalkanı"),
            EnemyIntent("attack", 9, label="9 Spor Patlaması"),
        ]
    ),
    "boss_thornbark": EnemyDef(
        "boss_thornbark", "Kadim Yosun Muhafızı Thornbark", 1, 115, True, 90, 110, 120,
        "boss_tree", "#2e5232", "#9be05a",
        [
            EnemyIntent("attack", 12, label="12 Kök Darbesi"),
            EnemyIntent("defend", 14, secondary=2, label="14 Kalkan + Güç"),
            EnemyIntent("poison", 5, secondary=8, label="8 Hasar + 5 Zehir"),
            EnemyIntent("multi_attack", 7, hits=2, label="7x2 Diken Kırbacı"),
        ]
    ),

    # --- AŞAMA 2 (1.6x) ---
    "swamp_wraith": EnemyDef(
        "swamp_wraith", "Bataklık Hayaleti", 2, 54, False, 30, 42, 42,
        "wraith", "#2f6c78", "#7cf7e4",
        [
            EnemyIntent("attack", 12, label="12 Ruh Çığlığı"),
            EnemyIntent("debuff", 2, label="Lanetli Sis"),
            EnemyIntent("multi_attack", 6, hits=2, label="6x2 Soğuk Dokunuş"),
        ]
    ),
    "stone_golem": EnemyDef(
        "stone_golem", "Çatlak Taş Golem", 2, 72, False, 32, 45, 48,
        "golem", "#576570", "#59e3d5",
        [
            EnemyIntent("defend", 15, label="15 Taş Zırh"),
            EnemyIntent("attack", 17, label="17 Kaya Ezmesi"),
            EnemyIntent("buff", 3, label="+3 Güçlenme"),
        ]
    ),
    "mist_witch": EnemyDef(
        "mist_witch", "Sis Cadısı", 2, 56, False, 34, 48, 46,
        "witch", "#3b3263", "#69f0ae",
        [
            EnemyIntent("poison", 6, secondary=7, label="7 Hasar + 6 Zehir"),
            EnemyIntent("curse", 1, label="Gölge Laneti"),
            EnemyIntent("attack", 14, label="14 Cadı Şimşeği"),
        ]
    ),
    "boss_melisande": EnemyDef(
        "boss_melisande", "Sisin Hanımı Melisande", 2, 185, True, 145, 175, 200,
        "boss_mist", "#1d4a5c", "#80ffea",
        [
            EnemyIntent("poison", 6, secondary=11, label="11 Hasar + 6 Zehir"),
            EnemyIntent("defend", 18, secondary=2, label="18 Sis Örtüsü"),
            EnemyIntent("multi_attack", 9, hits=2, label="9x2 Ay Kılıcı"),
            EnemyIntent("curse", 1, label="Unutuş Laneti"),
            EnemyIntent("attack", 21, label="21 Batık Girdap"),
        ]
    ),

    # --- AŞAMA 3 (2.3x) ---
    "ash_knight": EnemyDef(
        "ash_knight", "Kül Şövalyesi", 3, 88, False, 48, 64, 70,
        "knight", "#4a3c3c", "#ff7043",
        [
            EnemyIntent("defend", 16, label="16 Kül Kalkanı"),
            EnemyIntent("attack", 20, label="20 Kor Kılıcı"),
            EnemyIntent("multi_attack", 10, hits=2, label="10x2 Çift Vuruş"),
        ]
    ),
    "magma_elemental": EnemyDef(
        "magma_elemental", "Magma Elementali", 3, 94, False, 50, 68, 74,
        "elemental", "#8c2711", "#ffd54f",
        [
            EnemyIntent("burn", 6, secondary=13, label="13 Hasar + 6 Yanma"),
            EnemyIntent("buff", 3, label="Lav Patlaması (+3 Güç)"),
            EnemyIntent("attack", 23, label="23 Magma Dalgası"),
        ]
    ),
    "flame_cultist": EnemyDef(
        "flame_cultist", "Alev Kültisti", 3, 76, False, 46, 62, 68,
        "cultist", "#631e24", "#ff9800",
        [
            EnemyIntent("buff", 4, label="Kül Ayini (+4 Güç)"),
            EnemyIntent("burn", 5, secondary=11, label="11 Hasar + 5 Yanma"),
            EnemyIntent("attack", 18, label="18 Alev Mızrağı"),
        ]
    ),
    "boss_ignis": EnemyDef(
        "boss_ignis", "Kül Kanatlı İgnis", 3, 270, True, 210, 260, 320,
        "boss_dragon", "#7a1f14", "#ffca28",
        [
            EnemyIntent("burn", 7, secondary=16, label="16 Hasar + 7 Yanma"),
            EnemyIntent("multi_attack", 12, hits=2, label="12x2 Alev Kanadı"),
            EnemyIntent("defend", 24, secondary=3, label="24 Obsidyen Pul + Güç"),
            EnemyIntent("attack", 28, label="28 Volkan Nefesi"),
        ]
    ),

    # --- AŞAMA 4 (3.2x) ---
    "corrupted_knight": EnemyDef(
        "corrupted_knight", "Bozulmuş Masal Şövalyesi", 4, 122, False, 70, 92, 105,
        "dark_knight", "#36244f", "#d580ff",
        [
            EnemyIntent("attack", 26, label="26 Gölge Mızrağı"),
            EnemyIntent("defend", 22, label="22 Lanetli Zırh"),
            EnemyIntent("multi_attack", 14, hits=2, label="14x2 Kırık Yemin"),
        ]
    ),
    "mirror_mage": EnemyDef(
        "mirror_mage", "Ayna Büyücüsü", 4, 108, False, 72, 96, 100,
        "mage", "#4a2a6b", "#80d8ff",
        [
            EnemyIntent("curse", 1, label="Kırık Ayna Laneti"),
            EnemyIntent("attack", 24, label="24 Prizma Işını"),
            EnemyIntent("debuff", 3, label="Zihin Bükülmesi"),
            EnemyIntent("multi_attack", 11, hits=3, label="11x3 Yankı Oku"),
        ]
    ),
    "shadow_warden": EnemyDef(
        "shadow_warden", "Gölge Gardiyanı", 4, 136, False, 78, 104, 115,
        "warden", "#221730", "#ffd54f",
        [
            EnemyIntent("defend", 26, label="26 Gölge Duvarı"),
            EnemyIntent("buff", 4, label="Karanlık Yükseliş (+4 Güç)"),
            EnemyIntent("attack", 30, label="30 Mürekkep Balyozu"),
        ]
    ),
    "boss_malakor": EnemyDef(
        "boss_malakor", "Hikayeleri Yutan Kral Malakor", 4, 420, True, 450, 550, 600,
        "boss_malakor", "#2d1247", "#ffd54f",
        [
            EnemyIntent("attack", 26, label="26 Kraliyet Asası"),
            EnemyIntent("curse", 1, label="Sayfayı Yırt (Lanet)"),
            EnemyIntent("defend", 28, secondary=3, label="28 Masal Kalkanı + Güç"),
            EnemyIntent("multi_attack", 14, hits=2, label="14x2 Karanlık Ferman"),
        ],
        phase2_intents=[
            EnemyIntent("multi_attack", 13, hits=3, label="13x3 GÖLGE KIYAMETİ"),
            EnemyIntent("burn", 8, secondary=22, label="22 Hasar + 8 Yakan Mürekkep"),
            EnemyIntent("defend", 32, secondary=4, label="32 Hiçlik Zırhı + Güç"),
            EnemyIntent("attack", 38, label="38 SON HİKAYE"),
        ],
        phase2_quote="YETER! Tüm masallar benim gölgemde eriyecek! İKİNCİ FAZ: GÖLGE KIYAMETİ!"
    ),
}


# =============================================================================
# BÖLÜM 3: ANA HİKAYE, 10 YAN GÖREV VE 24 BENZERSİZ NPC VERİTABANI
# =============================================================================

QUEST_DB: Dict[str, QuestDef] = {
    # --- 4 AŞAMALI ANA HİKAYE GÖREVLERİ ---
    "main_1": QuestDef(
        "main_1", "I. Mühür: Zümrüt Ormanın Kalbi", 1, True, "npc_elder_alric", "npc_elder_alric",
        "Büyük Masal Kitabı'nın ilk mührü olan Doğa Mührü, yozlaşmış Kadim Yosun Muhafızı Thornbark tarafından alıkonuldu. Ormanın kuzeydoğusundaki açıklığa gidip onu yen.",
        "boss", "boss_thornbark", 1, 120, 120,
        reward_card="forest_blessing", reward_relic="oak_heart", unlocks_stage=2
    ),
    "main_2": QuestDef(
        "main_2", "II. Mühür: Sisin Altındaki Ay", 2, True, "npc_sage_lyra", "npc_sage_lyra",
        "İkinci mühür olan Ay Mührü, Batık Harabelerin derinliklerindeki Sisin Hanımı Melisande'nin elinde. Bataklığın doğu tapınağında onunla yüzleş.",
        "boss", "boss_melisande", 1, 200, 210,
        reward_card="frost_lance", reward_relic="moon_lantern", unlocks_stage=3
    ),
    "main_3": QuestDef(
        "main_3", "III. Mühür: Kül ve Ateşin Yemini", 3, True, "npc_captain_torin", "npc_captain_torin",
        "Üçüncü mühür olan Kor Mührü, Kül Kanatlı İgnis'in volkanik yuvasında saklı. Lav köprülerini geçip ejderhayı alt et.",
        "boss", "boss_ignis", 1, 300, 320,
        reward_card="phoenix_pact", reward_relic="ember_core", unlocks_stage=4
    ),
    "main_4": QuestDef(
        "main_4", "IV. Mühür: Hikayelerin Sonu ve Başlangıcı", 4, True, "npc_archivist_orion", "npc_archivist_orion",
        "Son mühür olan Masal Mührü, taht salonunda Hikayeleri Yutan Kral Malakor'un elinde. Onu yenerek Büyük Masal Kitabı'nı kurtar!",
        "boss", "boss_malakor", 1, 500, 500,
        reward_card="story_finale", reward_relic="royal_bookmark", unlocks_stage=None
    ),

    # --- 10 DETAYLI YAN GÖREV (SIDE QUESTS) ---
    "side_1_goblin": QuestDef(
        "side_1_goblin", "Çalınan Meşe Madalyonu", 1, False, "npc_miller_bram", "npc_miller_bram",
        "Hırsız Goblinler değirmenci Bram'ın aile madalyonunu çaldı. Ormanda 3 Hırsız Goblin yenerek madalyonu geri al.",
        "kill", "thief_goblin", 3, 75, 70, reward_card="twin_fang"
    ),
    "side_1_shroom": QuestDef(
        "side_1_shroom", "Şifalı Mantar Özütü", 1, False, "npc_healer_elara", "npc_healer_elara",
        "Şifacı Elara'nın panzehir hazırlaması için 3 Zehirli Mantar Ruhu yenip saf spor toplaması gerekiyor.",
        "kill", "toxic_shroom", 3, 80, 75, reward_card="healing_dew", reward_relic="venom_vial"
    ),
    "side_1_frog": QuestDef(
        "side_1_frog", "Kurbağanın Kayıp Şiiri", 1, False, "npc_bard_finn", "npc_bard_finn",
        "Ozan Finn, nehir kenarındaki filozof kurbağa Barnaby'nin unutulmuş bir dörtlük bildiğini duydu. Barnaby ile konuş ve Finn'e dön.",
        "talk", "npc_frog_barnaby", 1, 65, 60, reward_card="fairy_aegis"
    ),
    "side_2_wraith": QuestDef(
        "side_2_wraith", "Huzursuz Ruhların Ağıtı", 2, False, "npc_widow_selene", "npc_widow_selene",
        "Bataklıktaki 3 Bataklık Hayaletini yenerek eski tapınak nöbetçilerinin ruhlarını özgür bırak.",
        "kill", "swamp_wraith", 3, 120, 115, reward_card="moon_veil"
    ),
    "side_2_golem": QuestDef(
        "side_2_golem", "Batık Harabe Çekirdeği", 2, False, "npc_archaeologist_mira", "npc_archaeologist_mira",
        "Arkeolog Mira harabe tarihini çözmek istiyor. 2 Çatlak Taş Golem yenerek antik rün çekirdeklerini getir.",
        "kill", "stone_golem", 2, 130, 125, reward_card="mirror_barrier", reward_relic="ancient_shield"
    ),
    "side_2_witch": QuestDef(
        "side_2_witch", "Sis Cadılarının Kazanı", 2, False, "npc_hunter_rowan", "npc_hunter_rowan",
        "Avcı Rowan'ın yolu sis büyüsüyle kapandı. 2 Sis Cadısı alt ederek bataklık geçidini güvenli hale getir.",
        "kill", "mist_witch", 2, 140, 130, reward_card="plague_scythe"
    ),
    "side_3_magma": QuestDef(
        "side_3_magma", "Efsanevi Örs İçin Magma", 3, False, "npc_smith_borin", "npc_smith_borin",
        "Cüce Demirci Borin'in ocağı sönmek üzere. 3 Magma Elementali yenip saf kor özütü topla.",
        "kill", "magma_elemental", 3, 180, 175, reward_card="meteor_slam", reward_relic="forge_charm"
    ),
    "side_3_cultist": QuestDef(
        "side_3_cultist", "Kül Kültünün Yasak Tomarı", 3, False, "npc_scout_kael", "npc_scout_kael",
        "Gözcü Kael, Alev Kültistlerinin kaleye gizli mesaj gönderdiğini fark etti. 3 Alev Kültisti yenerek planlarını boz.",
        "kill", "flame_cultist", 3, 175, 170, reward_card="time_ripple"
    ),
    "side_4_mirror": QuestDef(
        "side_4_mirror", "Kırık Aynaların Yankısı", 4, False, "npc_librarian_vesper", "npc_librarian_vesper",
        "Kütüphaneci Vesper'in yasak arşivi illüzyonlarla dolu. 3 Ayna Büyücüsü yenerek gerçekliği geri getir.",
        "kill", "mirror_mage", 3, 240, 230, reward_card="arcane_mastery", reward_relic="mirror_shard"
    ),
    "side_4_warden": QuestDef(
        "side_4_warden", "Eski Muhafızın Onuru", 4, False, "npc_ghost_roland", "npc_ghost_roland",
        "Eski kale muhafızı Roland'ın hayaleti, yozlaşmış 2 Gölge Gardiyanının yenilmesini ve kılıcının onurlandırılmasını istiyor.",
        "kill", "shadow_warden", 2, 260, 250, reward_card="sanctuary"
    ),
}


def _make_quest_dialogue(intro: str, accept_txt: str, progress_txt: str, complete_txt: str, after_txt: str, quest_id: str) -> Dict[str, DialogueNode]:
    return {
        "offer": DialogueNode(
            intro,
            [
                DialogueChoice(accept_txt, next_node="accepted", action="accept_quest", action_arg=quest_id),
                DialogueChoice("Şimdilik hazırlanmam gerek, sonra döneceğim.", next_node=None),
            ]
        ),
        "accepted": DialogueNode(
            "Cesaretin masallara layık! Görevi tamamladığında yanıma dön.",
            [DialogueChoice("Hemen yola koyuluyorum.", next_node=None)]
        ),
        "progress": DialogueNode(
            progress_txt,
            [DialogueChoice("Anlaşıldı, devam ediyorum.", next_node=None)]
        ),
        "ready": DialogueNode(
            complete_txt,
            [DialogueChoice("Ödülü al ve görevi tamamla!", next_node="done", action="complete_quest", action_arg=quest_id)]
        ),
        "done": DialogueNode(
            "Ellerine sağlık kahraman! Masal Kitabı senin adını altın harflerle yazacak.",
            [DialogueChoice("Görüşürüz.", next_node=None)]
        ),
        "after": DialogueNode(
            after_txt,
            [DialogueChoice("Yoluma devam edeyim.", next_node=None)]
        ),
    }


NPC_DB: Dict[str, NPCDef] = {
    # ==================== AŞAMA 1 NPC'LERİ (7 ADET) ====================
    "npc_elder_alric": NPCDef(
        "npc_elder_alric", "Bilge Alric", "Meşe Limanı Köyü Yaşlısı", 1, 470, 520,
        NPCRole.MAIN_QUEST,
        {"cloak": "#2c5e4f", "hair": "#e0e0e0", "skin": "#f0c8a0", "hat": "wizard", "accent": "#ffd54f"},
        quest_id="main_1",
        dialogues=_make_quest_dialogue(
            "Hoş geldin genç Masal Gezgini... Korkunç bir felaket baş gösterdi! Karanlık Kral Malakor, Büyük Masal Kitabı'nın 4 Mührünü çaldı. İlk mühür olan Doğa Mührü, kuzeydoğudaki Kadim Yosun Muhafızı Thornbark'ı çıldırttı. Onu durdurup mührü geri getirebilir misin?",
            "Elbette! İlk mührü kurtaracağım.",
            "Thornbark ormanın kuzeydoğu açıklığında bekliyor. Önce ormandaki canavarlarla savaşıp desteni güçlendirmeni ve F tuşuyla gizli hazineleri aramanı öneririm!",
            "İnanılmaz! Doğa Mührü yeniden parlıyor! Batıdaki ay geçidi artık açıldı — Ay Işığı Bataklığı'na gidip Bilge Lyra'yı bulmalısın.",
            "Doğa Mührü sayesinde Meşe Limanı yeniden huzur buldu. Yolun açık olsun kahraman!",
            "main_1"
        )
    ),
    "npc_miller_bram": NPCDef(
        "npc_miller_bram", "Değirmenci Bram", "Köy Değirmencisi", 1, 320, 690,
        NPCRole.SIDE_QUEST,
        {"cloak": "#795548", "hair": "#5d4037", "skin": "#ebc19a", "hat": "cap", "accent": "#d7ccc8"},
        quest_id="side_1_goblin",
        dialogues=_make_quest_dialogue(
            "Ah, şu sinsi Hırsız Goblinler! Dün gece değirmene girip büyükannemin Meşe Madalyonunu çaldılar. Ormanda 3 Hırsız Goblin haklayıp madalyonumu bulabilir misin?",
            "Merak etme Bram, goblinlere gününü göstereceğim.",
            "Goblinler genellikle nehrin doğusundaki orman patikalarında pusu kurar.",
            "Madalyonum! Çok teşekkürler gezgin, işte sakladığım nadide savaş kartı ve altınların!",
            "Değirmen yeniden huzurla dönüyor. Ne zaman istersen uğra!",
            "side_1_goblin"
        )
    ),
    "npc_healer_elara": NPCDef(
        "npc_healer_elara", "Şifacı Elara", "Bitki Uzmanı & Şifacı", 1, 610, 460,
        NPCRole.HEALER,
        {"cloak": "#388e3c", "hair": "#a1502b", "skin": "#f5d0b5", "hat": "hood", "accent": "#a5d6a7"},
        quest_id="side_1_shroom",
        shop_potions=["heal_potion", "shield_potion", "energy_potion"],
        dialogues={
            "root": DialogueNode(
                "Hoş geldin gezgin! Ormanın şifalı otlarıyla yaralarını sarabilirim ya da iksirlerimden alabilirsin. Ayrıca mantar sporları konusunda bir ricam var...",
                [
                    DialogueChoice("Yaralarımı tamamen iyileştir (Ücretsiz Dinlenme)", next_node="healed", action="full_heal"),
                    DialogueChoice("İksir tezgahına göz at", next_node=None, action="open_shop", action_arg="npc_healer_elara"),
                    DialogueChoice("Mantar sporları görevi hakkında konuş", next_node="quest_bridge"),
                    DialogueChoice("Şimdilik teşekkürler.", next_node=None),
                ]
            ),
            "healed": DialogueNode(
                "Zümrüt çayı içini ısıttı! Canın tamamen yenilendi.",
                [DialogueChoice("Harika hissediyorum, sağ ol Elara!", next_node=None)]
            ),
            **_make_quest_dialogue(
                "Ormanın güneyindeki Zehirli Mantar Ruhları çoğaldı. 3 tanesini yenip saf özütlerini bana getirirsen sana eşsiz bir şifa kartı ve zehir tılsımı vereceğim.",
                "Görevi kabul ediyorum, 3 Mantar Ruhu avlayacağım.",
                "Zehirli Mantar Ruhları güney ormanında ve nehir kıyısında bulunur. Zehirlerine dikkat et!",
                "Harika özütler! İşte Şifa Çiyi kartı ve Zümrüt Zehir Şişesi yadigarı senin olsun.",
                "Senin sayende köyün bütün panzehir stokları doldu!",
                "side_1_shroom"
            )
        }
    ),
    "npc_merchant_pip": NPCDef(
        "npc_merchant_pip", "Tüccar Pip", "Gezgin Kart Satıcısı", 1, 560, 660,
        NPCRole.MERCHANT,
        {"cloak": "#8e24aa", "hair": "#ffb300", "skin": "#f0c8a0", "hat": "feather", "accent": "#ffd54f"},
        shop_cards=["quick_slash", "venom_blade", "thorn_volley", "briar_armor", "arcane_page", "heroic_spirit"],
        shop_potions=["heal_potion", "shield_potion"],
        dialogues={
            "root": DialogueNode(
                "Taze kartlar, parlayan iksirler, nadir masal sayfaları! Ayrıca eski kartlarını + seviyesine de yükseltebilirim!",
                [
                    DialogueChoice("Dükkanı Aç (Kart & İksir Satın Al / Kart Yükselt)", next_node=None, action="open_shop", action_arg="npc_merchant_pip"),
                    DialogueChoice("Ormanda gizli hazine var mı?", next_node="rumor"),
                    DialogueChoice("Belki sonra uğrarım.", next_node=None),
                ]
            ),
            "rumor": DialogueNode(
                "Fısıltılara göre köyün kuzeybatısındaki oyuk yaşlı ağaçta ve güneydeki parlayan mantar halkasının tam ortasında eski gezginler hazine saklamış! F tuşuna basıp Masal Sezini kullanmayı unutma!",
                [DialogueChoice("İyi ipucu, sağ ol Pip!", next_node=None)]
            ),
        }
    ),
    "npc_bard_finn": NPCDef(
        "npc_bard_finn", "Ozan Finn", "Meşe Hanı Şairi", 1, 390, 390,
        NPCRole.SIDE_QUEST,
        {"cloak": "#c62828", "hair": "#4e342e", "skin": "#f2c9a2", "hat": "feather", "accent": "#ffcc80"},
        quest_id="side_1_frog",
        dialogues=_make_quest_dialogue(
            "Yeni destanım için bir kafiye eksik! Nehir kıyısında oturan o bilge kurbağa Barnaby, kadim bir orman şiiri biliyormuş. Onunla konuşup dizeleri bana getirir misin?",
            "Filozof bir kurbağayla sohbet etmek mi? Kesinlikle giderim!",
            "Barnaby genelde köprünün güneyindeki nehir kenarında nilüferlere bakıp düşünür.",
            "Vrak-tastik dizeler! 'Kökler unutsa da yaprak hatırlar...' İşte sana teşekkür olarak Peri Koruması kartı!",
            "Han her akşam senin kahramanlık şarkınla çınlıyor!",
            "side_1_frog"
        )
    ),
    "npc_baker_marta": NPCDef(
        "npc_baker_marta", "Fırıncı Marta", "Köy Fırıncısı", 1, 270, 500,
        NPCRole.AMBIENT,
        {"cloak": "#d84315", "hair": "#6d4c41", "skin": "#f5cba7", "hat": "chef", "accent": "#fff8e1"},
        ambient_lines=[
            "Taze tarçınlı meşe çöreği! Ah, şu goblinler yüzünden ormandan böğürtlen toplayamaz olduk...",
            "Duydun mu? Köy meydanının doğusundaki sık böğürtlen çalılarının arkasında eski bir kese parlıyormuş!",
            "Bilge Alric gece boyunca kulesinde fener yaktı. Malakor'un gölgesi gerçekten de yakın olmalı.",
            "Senin şu desten harika görünüyor evlat, ama aç karnına ejderha yenilmez! Bir lokma ekmek kapmadan çıkma.",
        ]
    ),
    "npc_frog_barnaby": NPCDef(
        "npc_frog_barnaby", "Filozof Barnaby", "Düşünür Kurbağa", 1, 1020, 960,
        NPCRole.AMBIENT,
        {"cloak": "#43a047", "hair": "#2e7d32", "skin": "#7cb342", "hat": "crown_tiny", "accent": "#ffee58"},
        ambient_lines=[
            "Vrak... Eğer bir masal kimse tarafından okunmazsa, yine de yaşanmış sayılır mı? Ozan Finn'e şu dizeyi ilet: 'Kökler unutsa da yaprak hatırlar, suyun aynasında yıldızlar parlar!'",
            "Vrak! İnsanlar hep hızlı koşar ama nilüferin üstündeki çiy damlasını görmezler. F tuşuna basıp etrafı dinlersen, nehrin kuzeyindeki yosunlu kütüğün sırrını duyarsın.",
            "Bazen en büyük kalkan, doğru zamanda beklemektir... Vrak!",
            "Thornbark eskiden çok nazik bir ağaçtı. Gölgeler onun rüyalarını zehirledi.",
        ]
    ),

    # ==================== AŞAMA 2 NPC'LERİ (6 ADET) ====================
    "npc_sage_lyra": NPCDef(
        "npc_sage_lyra", "Bilge Lyra", "Ay Tapınağı Gözcüsü", 2, 340, 680,
        NPCRole.MAIN_QUEST,
        {"cloak": "#1565c0", "hair": "#b3e5fc", "skin": "#f0d4c2", "hat": "hood", "accent": "#80deea"},
        quest_id="main_2",
        dialogues=_make_quest_dialogue(
            "Meşe Limanı'ndan gelen ışık sensin demek! Ay Işığı Bataklığı sis altında boğuluyor. Sisin Hanımı Melisande, ikinci mühür olan Ay Mührünü batık tapınağın doğusunda saklıyor. Onu yenip mührü geri almalısın.",
            "Melisande'yi bulup Ay Mührünü kurtaracağım.",
            "Melisande haritanın doğusundaki batık tapınak meydanında bekliyor. Sis Cadılarının lanet kartlarına karşı desteni hazır tut!",
            "Ay ışığı yeniden suya yansıdı! Üçüncü geçit — Kor Alevli Kül Zirveleri yolu — artık açıldı. Kaptan Torin seni orada bekliyor.",
            "Bataklık hâlâ gizemli ama artık karanlık değil. Teşekkürler Masal Gezgini.",
            "main_2"
        )
    ),
    "npc_widow_selene": NPCDef(
        "npc_widow_selene", "Ağıtçı Selene", "Harabe Bekçisi", 2, 520, 480,
        NPCRole.SIDE_QUEST,
        {"cloak": "#37474f", "hair": "#cfd8dc", "skin": "#e8d5c8", "hat": "veil", "accent": "#80cbc4"},
        quest_id="side_2_wraith",
        dialogues=_make_quest_dialogue(
            "Geceleri suyun üstünden gelen fısıltıları duyuyor musun? Eski tapınak muhafızları Bataklık Hayaletine dönüştü. 3 Bataklık Hayaletini yenerek ruhlarını huzura kavuşturur musun?",
            "Ruhlarını özgür bırakacağım Selene.",
            "Hayaletler bataklığın kuzey ve orta sularının kıyısında dolaşır.",
            "Sislerin arasından bir şükran nefesi yükseldi... İşte Ay Örtüsü kartı ve teşekkür ödülün.",
            "Artık geceleri yalnızca ateşböceklerinin sessiz dansı var.",
            "side_2_wraith"
        )
    ),
    "npc_archaeologist_mira": NPCDef(
        "npc_archaeologist_mira", "Arkeolog Mira", "Harabe Kaşifi", 2, 740, 960,
        NPCRole.SIDE_QUEST,
        {"cloak": "#6d4c41", "hair": "#3e2723", "skin": "#ebc09b", "hat": "cap", "accent": "#ffd54f"},
        quest_id="side_2_golem",
        dialogues=_make_quest_dialogue(
            "Bu batık sütunlar üç yüz yıllık! Ama Çatlak Taş Golemler yüzünden yazıtlara yaklaşamıyorum. 2 Çatlak Taş Golem yenip enerji çekirdeklerini inceler misin?",
            "Taş golemleri halledip çekirdekleri getireceğim.",
            "Golemlerin zırhı çok kalındır; Savunmasız veya Zehir uygulayan kartlar harika iş görür!",
            "Muazzam bir keşif! Bu eski kalıntıdan çıkardığım Ayna Bariyeri kartı ve Kadim Muhafız Mührü senin olsun!",
            "Notlarım tamamlandı! Batık harabenin tüm tarihi artık güvende.",
            "side_2_golem"
        )
    ),
    "npc_hunter_rowan": NPCDef(
        "npc_hunter_rowan", "Avcı Rowan", "Bataklık İz Sürücüsü", 2, 480, 940,
        NPCRole.SIDE_QUEST,
        {"cloak": "#2e473b", "hair": "#452719", "skin": "#d9a982", "hat": "hood", "accent": "#9ccc65"},
        quest_id="side_2_witch",
        dialogues=_make_quest_dialogue(
            "Sis Cadıları güney geçidini zehirli dumanla kapattı. 2 Sis Cadısını ortadan kaldırabilirsen hem kervanlar geçer hem de benim özel Veba Tırpanı kartım senin olur.",
            "Sis Cadılarıyla ben ilgilenirim.",
            "Sis Cadıları genelde haritanın güney ve doğu harabelerinde gezer.",
            "Temiz iş çıkardın! Veba Tırpanı senin elinde çok daha ölümcül olacak.",
            "Güney patikası yeniden açıldı, sağ olasın dostum!",
            "side_2_witch"
        )
    ),
    "npc_ferryman_corvus": NPCDef(
        "npc_ferryman_corvus", "Kayıkçı Corvus", "Bataklık Tüccarı & Şifacı", 2, 620, 720,
        NPCRole.MERCHANT,
        {"cloak": "#263238", "hair": "#90a4ae", "skin": "#d7ccc8", "hat": "hood", "accent": "#4dd0e1"},
        shop_cards=["vampiric_bite", "toxic_mist", "mana_bloom", "iron_ward", "shield_bash", "curse_shatter"],
        shop_potions=["heal_potion", "greater_heal", "shield_potion", "energy_potion"],
        dialogues={
            "root": DialogueNode(
                "Sisler içinden nadir mallar toplarım... İstersen desteni güçlendirelim, istersen kayığımda biraz soluklanıp yaralarını sar.",
                [
                    DialogueChoice("Tezgahı Aç (Kart / İksir / Yükseltme)", next_node=None, action="open_shop", action_arg="npc_ferryman_corvus"),
                    DialogueChoice("Kayıkta Dinlen (Tam Can Yenile)", next_node="rested", action="full_heal"),
                    DialogueChoice("Bataklıkta gizli bir şey gördün mü?", next_node="hint"),
                    DialogueChoice("Yoluma devam edeyim.", next_node=None),
                ]
            ),
            "rested": DialogueNode(
                "Sıcak bitki çorbası ve ay ışığı seni yeniledi. Canın tamamen doldu!",
                [DialogueChoice("Çok sağ ol Corvus.", next_node=None)]
            ),
            "hint": DialogueNode(
                "Kuzeydoğudaki çatlak harabe duvarının ve güneybatıdaki batık sunağın yanında ateşböcekleri hep daire çizer... F tuşuyla sezini açarsan parıltıyı kaçırmazsın.",
                [DialogueChoice("Aklımda tutacağım!", next_node=None)]
            ),
        }
    ),
    "npc_guard_tobias": NPCDef(
        "npc_guard_tobias", "Uyuklayan Bekçi Tobias", "Eski Sınır Muhafızı", 2, 260, 560,
        NPCRole.AMBIENT,
        {"cloak": "#455a64", "hair": "#8d6e63", "skin": "#f0c8a0", "hat": "helmet", "accent": "#b0bec5"},
        ambient_lines=[
            "*Esneme*... Ha? Kim var orada! Merak etme, ben uyumuyordum, sadece göz kapaklarımın içini nöbet tutuyordum.",
            "Geçen gün suyun kenarında dev bir taş golem gördüm. Kıpırdamadan bekledim, beni heykel sandı herhalde!",
            "Söylentiye göre kuzeydeki yaşlı söğüt ağacının kovuğunda parlak bir şey saklıymış. Ama ben buradan ayrılmam, nöbet kutsaldır... *horultu*",
            "Melisande'nin sesi o kadar ürpertici ki, zırhımın içi buz tutuyor.",
        ]
    ),

    # ==================== AŞAMA 3 NPC'LERİ (6 ADET) ====================
    "npc_captain_torin": NPCDef(
        "npc_captain_torin", "Kaptan Torin", "Cüce Karakolu Komutanı", 3, 360, 680,
        NPCRole.MAIN_QUEST,
        {"cloak": "#bf360c", "hair": "#ff8f00", "skin": "#e6b89c", "hat": "helmet", "accent": "#ffd54f"},
        quest_id="main_3",
        dialogues=_make_quest_dialogue(
            "Kül Zirveleri'ne hoş geldin cesur yolcu! Kül Kanatlı İgnis, Kor Mührünü çaldığından beri dağ hiç durmadan lav kusuyor. Doğu zirvesindeki kraterde onu alt edip üçüncü mührü kurtarmalısın!",
            "İgnis'in alevlerinden korkmuyorum! Kor Mührünü alacağım.",
            "İgnis haritanın en doğusundaki volkanik arenada bekliyor. Borin'in ocağında kartlarını + seviyesine yükseltmeden gitme!",
            "Ejderha düştü! Kor Mührü artık senin elinde! Gölgeli Masal Kalesi'nin obsidyen kapısı nihayet açıldı. Son savaş seni bekliyor!",
            "Cüce karakolu senin adını asırlarca anacak! Demir gibi sağlam ol kahraman!",
            "main_3"
        )
    ),
    "npc_smith_borin": NPCDef(
        "npc_smith_borin", "Demirci Borin", "Usta Cüce Demirci", 3, 560, 520,
        NPCRole.BLACKSMITH,
        {"cloak": "#4e342e", "hair": "#d84315", "skin": "#e8b496", "hat": "cap", "accent": "#ffab40"},
        quest_id="side_3_magma",
        shop_cards=["ember_strike", "heavy_cleave", "wildfire_hex", "shadow_flurry", "blood_ink", "thorn_aura"],
        shop_potions=["greater_heal", "fire_flask", "shield_potion", "energy_potion"],
        dialogues={
            "root": DialogueNode(
                "Çekicim her zaman hazır! Kartlarını burada güçlendirebilir, ateşli kartlar alabilir ya da ocağım için bana yardım edebilirsin.",
                [
                    DialogueChoice("Demirci Dükkanını Aç (Kart / İksir / Kart Yükseltme)", next_node=None, action="open_shop", action_arg="npc_smith_borin"),
                    DialogueChoice("Sıcak Ocak Başında Dinlen (Tam Can Yenile)", next_node="healed", action="full_heal"),
                    DialogueChoice("Magma özütü görevi hakkında konuş", next_node="quest_bridge"),
                    DialogueChoice("Sonra görüşürüz Borin.", next_node=None),
                ]
            ),
            "healed": DialogueNode(
                "Cüce balı ve sıcak ateş bütün yorgunluğunu aldı! Canın tam!",
                [DialogueChoice("Teşekkürler usta!", next_node=None)]
            ),
            **_make_quest_dialogue(
                "Ocağımın ateşi zayıfladı. Lav nehirlerinin etrafındaki 3 Magma Elementalini yenip saf kor getirirsen sana Yıldız Düşüşü kartını ve Cüce Örs Tılsımını hediye ederim!",
                "3 Magma Elementali mi? Hemen hallederim!",
                "Magma Elementalleri yanma hasarı verir, bol Kalkan kartı bulundur!",
                "Şu korların parlaklığına bak! İşte Yıldız Düşüşü kartı ve Cüce Örs Tılsımı!",
                "Ocağım yeniden güneş gibi harlıyor!",
                "side_3_magma"
            )
        }
    ),
    "npc_scout_kael": NPCDef(
        "npc_scout_kael", "Gözcü Kael", "Kül Geçidi İzci Lideri", 3, 680, 950,
        NPCRole.SIDE_QUEST,
        {"cloak": "#3e2723", "hair": "#212121", "skin": "#d7a98c", "hat": "hood", "accent": "#ff7043"},
        quest_id="side_3_cultist",
        dialogues=_make_quest_dialogue(
            "Alev Kültistleri Malakor için karanlık bir ayin düzenliyor. 3 Alev Kültistini durdurursan hem planlarını bozarız hem de ele geçirdiğim Zaman Dalgalanması kartını sana veririm.",
            "Kültistlerin ayinini bozacağım!",
            "Kültistler her tur güçlenir; onları hızlıca alt etmek çok önemli!",
            "Ayin bozuldu! Bu Zaman Dalgalanması kartı senin stratejine hız katacak.",
            "Zirvelerdeki gözetleme kuleleri artık güvende.",
            "side_3_cultist"
        )
    ),
    "npc_miner_durn": NPCDef(
        "npc_miner_durn", "Emekli Madenci Durn", "Kül Ocağı Eskisi", 3, 450, 860,
        NPCRole.AMBIENT,
        {"cloak": "#5d4037", "hair": "#bdbdbd", "skin": "#deb195", "hat": "helmet", "accent": "#ffca28"},
        ambient_lines=[
            "Gençliğimde bu kayalardan saf yakut kazardık. Şimdi lavların arasından sadece öfkeli elementaller çıkıyor!",
            "Dinle evlat: kuzeydeki obsidyen yarığında ve güneydeki yanık eski örsün altında cücelerin sakladığı acil durum zulaları duruyor. Masal Sezini açmayı unutma!",
            "Kül Şövalyeleri ağır zırhlıdır ama büyü ve zehir onlara vız gelir... yok, tam tersi, zırhı delip geçer!",
            "Sakalım üç kez tutuştu ama bu dağdan vazgeçmedim!",
        ]
    ),
    "npc_apprentice_pippa": NPCDef(
        "npc_apprentice_pippa", "Çırak Pippa", "Korkmuş Demirci Çırağı", 3, 620, 440,
        NPCRole.AMBIENT,
        {"cloak": "#8d6e63", "hair": "#ff7043", "skin": "#f5d0b5", "hat": "none", "accent": "#ffe082"},
        ambient_lines=[
            "U-usta Borin az önce çekici lavın içine düşürdüğümü fark etmedi, değil mi?! Lütfen söyleme!",
            "Gökyüzündeki kıvılcımlar bazen küçük ateş perilerine benziyor... ama değiller, cübbemi yaktılar.",
            "İgnis kükrediğinde karakoldaki bütün tencereler tangırdıyor!",
            "Bir gün ben de senin gibi destesi parlayan bir Masal Gezgini olmak istiyorum!",
        ]
    ),
    "npc_wanderer_zephyr": NPCDef(
        "npc_wanderer_zephyr", "Yaşlı Gezgin Zephyr", "Bilmeceler Ustası", 3, 1180, 480,
        NPCRole.AMBIENT,
        {"cloak": "#4a148c", "hair": "#e1bee7", "skin": "#e8c4a8", "hat": "wizard", "accent": "#ffd54f"},
        ambient_lines=[
            "Bilmecemi dinle yolcu: 'Ateşin kenarında kara cam yarılır, içine bakan altın tüy bulur.' Güneydoğu lav kıyısında F tuşuna bas!",
            "Dört mühür dört mevsim gibidir: Büyüme, Yansıma, Arınma ve Son... Hangisi eksikse kitap susar.",
            "Kral Malakor bir zamanlar en iyi hikaye anlatıcısıydı. Kendi hikayesi bitmesin diye başkalarınınkini çalmaya başladı.",
            "Kartlarını sadece eklemek yetmez; C tuşuyla desteni ince ve keskin tutmak gerçek ustalıktır!",
        ]
    ),

    # ==================== AŞAMA 4 NPC'LERİ (5 ADET) ====================
    "npc_archivist_orion": NPCDef(
        "npc_archivist_orion", "Baş Arşivci Orion", "Masal Kalesi Muhafızı", 4, 340, 760,
        NPCRole.MAIN_QUEST,
        {"cloak": "#311b92", "hair": "#ede7f6", "skin": "#edd0be", "hat": "wizard", "accent": "#ffd54f"},
        quest_id="main_4",
        dialogues=_make_quest_dialogue(
            "Sonunda Gölgeli Masal Kalesi'ne ulaştın! Üç mühür seninle parlıyor. Hikayeleri Yutan Kral Malakor doğudaki Büyük Taht Salonu'nda bekliyor. Dikkatli ol — canı yarıya indiğinde gerçek gölge formuna bürünür!",
            "Tüm masalları kurtarmak için Malakor ile yüzleşeceğim!",
            "Taht salonu en doğuda. Kütüphanedeki gizli kitaplıklara ve tüccar Isolde'ye uğramadan son savaşa girme!",
            "BAŞARDIN! Dört Mühür yeniden Büyük Masal Kitabı'na kavuştu! Karanlık dağıldı, masallar yeniden nefes alıyor!",
            "Efsaneler seni sonsuza dek Büyük Masal Kurtarıcısı olarak anacak! Kaleyi ve önceki diyarları özgürce keşfetmeye devam edebilirsin.",
            "main_4"
        )
    ),
    "npc_librarian_vesper": NPCDef(
        "npc_librarian_vesper", "Kütüphaneci Vesper", "Yasak Arşiv Sorumlusu", 4, 620, 460,
        NPCRole.SIDE_QUEST,
        {"cloak": "#4a148c", "hair": "#b39ddb", "skin": "#f0d4c8", "hat": "hood", "accent": "#ffca28"},
        quest_id="side_4_mirror",
        dialogues=_make_quest_dialogue(
            "Ayna Büyücüleri kütüphanedeki tüm kitapların yansımalarını gerçeğe dönüştürdü! 3 Ayna Büyücüsü yenerek arşivi kurtarırsan, en güçlü efsanevi kartlarımdan biri olan Masal Ustalığı'nı sana vereceğim.",
            "Ayna Büyücülerini durduracağım!",
            "Ayna Büyücüleri destene lanet kartları ekleyebilir; kart çekme ve hızlı bitirme komboları kullan!",
            "Arşiv kurtuldu! İşte Masal Ustalığı kartı ve Ayna Parçası yadigarı senin olsun!",
            "Raflar yeniden düzenine kavuştu. Sahte kitaplıklara da göz atmayı unutma, hihi!",
            "side_4_mirror"
        )
    ),
    "npc_ghost_roland": NPCDef(
        "npc_ghost_roland", "Hayalet Şövalye Roland", "Kraliyet Eski Muhafızı", 4, 640, 1060,
        NPCRole.SIDE_QUEST,
        {"cloak": "#283593", "hair": "#c5cae9", "skin": "#cfd8dc", "hat": "helmet", "accent": "#80d8ff"},
        quest_id="side_4_warden",
        dialogues=_make_quest_dialogue(
            "Ben bir zamanlar bu kalenin şerefli muhafızıydım... Eski silah arkadaşlarım şimdi Gölge Gardiyanlarına dönüştü. 2 Gölge Gardiyanını yenip onlara huzur ver, Kutsal Sığınak kartım senin olsun.",
            "Onurlarına yakışır bir son vereceğim Sör Roland.",
            "Gölge Gardiyanları devasa kalkanlar kurar; Zehir, Yanma veya Savunmasız efektleri çok etkilidir.",
            "Teşekkürler genç kahraman... Artık ben de huzurla masallara karışabilirim. Kutsal Sığınak seni korusun!",
            "Kılıcın hep aydınlıkta parlasın!",
            "side_4_warden"
        )
    ),
    "npc_merchant_isolde": NPCDef(
        "npc_merchant_isolde", "Kraliyet Tüccarı Isolde", "Gölge Pazarı & Şifacı", 4, 480, 620,
        NPCRole.MERCHANT,
        {"cloak": "#6a1b9a", "hair": "#ffd54f", "skin": "#f2d2be", "hat": "crown_tiny", "accent": "#ffca28"},
        shop_cards=["frost_lance", "meteor_slam", "mirror_barrier", "time_ripple", "sanctuary", "story_finale"],
        shop_potions=["greater_heal", "shield_potion", "energy_potion", "fire_flask"],
        dialogues={
            "root": DialogueNode(
                "Final savaşı öncesi son durak! Efsanevi kartlar, iksirler, kart yükseltme ve ücretsiz şifa burada!",
                [
                    DialogueChoice("Kraliyet Dükkanını Aç (Kart / İksir / Yükseltme)", next_node=None, action="open_shop", action_arg="npc_merchant_isolde"),
                    DialogueChoice("Kraliyet Çeşmesinde Dinlen (Tam Can Yenile)", next_node="healed", action="full_heal"),
                    DialogueChoice("Kalede gizli geçit veya hazine var mı?", next_node="hint"),
                    DialogueChoice("Hazırım, teşekkürler.", next_node=None),
                ]
            ),
            "healed": DialogueNode(
                "Büyülü çeşmenin suyu yaralarını tamamen kapattı! Malakor'a hazırsın!",
                [DialogueChoice("Teşekkürler Isolde!", next_node=None)]
            ),
            "hint": DialogueNode(
                "Kuzey kütüphanesindeki sahte kitaplığı ve güney koridorundaki gölge aynayı mutlaka F tuşuyla kontrol et. Kraliyet hazineleri hâlâ orada!",
                [DialogueChoice("Mutlaka bakacağım!", next_node=None)]
            ),
        }
    ),
    "npc_jester_pippin": NPCDef(
        "npc_jester_pippin", "Saray Soytarısı Pippin", "Kalenin Son Neşesi", 4, 430, 920,
        NPCRole.AMBIENT,
        {"cloak": "#ad1457", "hair": "#ffd54f", "skin": "#f5d0b5", "hat": "jester", "accent": "#00e5ff"},
        ambient_lines=[
            "Şıngır mıngır! Kral Malakor bütün hikayeleri yuttu ama benim kötü şakalarımı yutamadı — midesi bozuldu!",
            "Sana bir sır vereyim mi? Taht salonuna girmeden önce güneydeki kraliyet halısının ucuna ve kuzeydeki kırık aynaya Masal Sezisiyle bak!",
            "Malakor yarı canda sinirlenip ikinci faza geçermiş! Eh, benim de sabah kahvem dökülünce ikinci fazım açılıyor!",
            "Eğer bu masalı kazanırsan, son sayfaya benim için de kocaman bir pasta çiz, tamam mı?",
        ]
    ),
}


# =============================================================================
# BÖLÜM 4: 4 AŞAMALI DÜNYA HARİTALARI VE 20 GİZLİ LOOT
# =============================================================================

MAP_W = 2200
MAP_H = 1550

STAGE_START_POS = {
    1: (460.0, 620.0),
    2: (260.0, 740.0),
    3: (260.0, 740.0),
    4: (250.0, 760.0),
}

SECRET_LOOT_DB: List[SecretLootDef] = [
    # --- AŞAMA 1 (5 Gizli Loot) ---
    SecretLootDef("loot_1_1", 1, 210, 260, "hollow_tree", "Oyuk Kadim Meşe", "Kuzeybatı Oyuk Ağaç",
                  gold=55, reward_card="quick_slash", reward_potion="heal_potion"),
    SecretLootDef("loot_1_2", 1, 880, 1260, "mushroom_ring", "Parlayan Mantar Halkası", "Güney Mantar Çemberi",
                  gold=45, reward_relic="fairy_bell"),
    SecretLootDef("loot_1_3", 1, 790, 560, "bush", "Sık Böğürtlen Çalısı", "Meydan Doğusu Çalı",
                  gold=60, reward_card="swift_dodge", reward_potion="shield_potion"),
    SecretLootDef("loot_1_4", 1, 1140, 310, "moss_stump", "Yosunlu Kadim Kütük", "Nehir Kuzeyi Kütük",
                  gold=70, reward_card="shield_bash"),
    SecretLootDef("loot_1_5", 1, 1840, 1220, "hollow_tree", "Unutulmuş Avcı Kovuğu", "Güneydoğu Orman Kovuğu",
                  gold=80, reward_card="mana_bloom", reward_potion="energy_potion"),

    # --- AŞAMA 2 (5 Gizli Loot) ---
    SecretLootDef("loot_2_1", 2, 1340, 250, "cracked_wall", "Çatlak Harabe Duvarı", "Kuzeydoğu Harabe Çatlağı",
                  gold=95, reward_card="vampiric_bite"),
    SecretLootDef("loot_2_2", 2, 310, 1240, "sunken_altar", "Batık Ay Sunağı", "Güneybatı Batık Sunak",
                  gold=85, reward_card="healing_dew", reward_potion="greater_heal"),
    SecretLootDef("loot_2_3", 2, 820, 260, "hollow_tree", "Sisli Yaşlı Söğüt", "Kuzey Söğüt Kovuğu",
                  gold=90, reward_card="toxic_mist"),
    SecretLootDef("loot_2_4", 2, 1460, 1250, "mushroom_ring", "Ay Işığı Mantarları", "Güneydoğu Bataklık Mantarı",
                  gold=100, reward_card="briar_armor", reward_potion="energy_potion"),
    SecretLootDef("loot_2_5", 2, 1920, 340, "cracked_wall", "Tapınak Gizli Bölmesi", "Tapınak Arkası Çatlak",
                  gold=115, reward_card="shadow_flurry"),

    # --- AŞAMA 3 (5 Gizli Loot) ---
    SecretLootDef("loot_3_1", 3, 860, 250, "obsidian_crack", "Kuzey Obsidyen Yarığı", "Kuzey Lav Yarığı",
                  gold=135, reward_card="wildfire_hex", reward_potion="fire_flask"),
    SecretLootDef("loot_3_2", 3, 520, 1280, "scorched_anvil", "Yanık Cüce Örsü", "Güney Eski Örs",
                  gold=140, reward_card="iron_ward", reward_potion="greater_heal"),
    SecretLootDef("loot_3_3", 3, 1520, 1260, "obsidian_crack", "Altın Damarlı Lav Yarığı", "Güneydoğu Lav Kıyısı",
                  gold=120, reward_relic="golden_quill"),
    SecretLootDef("loot_3_4", 3, 1380, 260, "cracked_wall", "Kül Şövalyesi Zulası", "Kuzeydoğu Yanık Duvar",
                  gold=150, reward_card="blood_ink"),
    SecretLootDef("loot_3_5", 3, 1980, 1140, "scorched_anvil", "Ejderha Krateri Hazinesi", "Krater Güneyi Örs",
                  gold=165, reward_card="time_ripple", reward_potion="energy_potion"),

    # --- AŞAMA 4 (5 Gizli Loot) ---
    SecretLootDef("loot_4_1", 4, 840, 240, "fake_bookshelf", "Sahte Yasak Kitaplık", "Kuzey Kütüphane Gizli Rafı",
                  gold=190, reward_card="arcane_mastery"),
    SecretLootDef("loot_4_2", 4, 860, 1300, "shadow_mirror", "Gölge Aynası", "Güney Koridor Aynası",
                  gold=185, reward_card="mirror_barrier", reward_potion="greater_heal"),
    SecretLootDef("loot_4_3", 4, 1380, 260, "shadow_mirror", "Kırık Vitray Aynası", "Kuzeydoğu Vitray Köşesi",
                  gold=200, reward_card="frost_lance", reward_potion="fire_flask"),
    SecretLootDef("loot_4_4", 4, 1420, 1280, "fake_bookshelf", "Kraliyet Gizli Kasası", "Güney Kraliyet Rafı",
                  gold=210, reward_card="phoenix_pact"),
    SecretLootDef("loot_4_5", 4, 1960, 320, "fake_bookshelf", "Malakor'un Eski Günlüğü", "Taht Salonu Yan Rafı",
                  gold=250, reward_card="sanctuary", reward_potion="greater_heal"),
]

PORTAL_DB: List[PortalDef] = [
    PortalDef("p_1_to_2", 1, 2060, 760, 2, 260, 740, "Ay Işığı Bataklığı Geçidi", 2),
    PortalDef("p_2_to_1", 2, 130, 740, 1, 1940, 760, "Meşe Limanı Dönüş Geçidi", 1),
    PortalDef("p_2_to_3", 2, 2060, 760, 3, 260, 740, "Kor Alevli Kül Zirveleri Geçidi", 3),
    PortalDef("p_3_to_2", 3, 130, 740, 2, 1940, 760, "Ay Işığı Bataklığı Dönüş Geçidi", 2),
    PortalDef("p_3_to_4", 3, 2060, 760, 4, 250, 760, "Gölgeli Masal Kalesi Kapısı", 4),
    PortalDef("p_4_to_3", 4, 130, 760, 3, 1940, 760, "Kül Zirveleri Dönüş Kapısı", 3),
]


def build_stage_layout(stage: int) -> dict:
    """Her 4 aşama için deterministik, zengin mimarili ve çarpışma dostu harita düzeni üretir."""
    rng = random.Random(1000 + stage * 77)
    props: List[MapProp] = []
    water_rects: List[Tuple[int, int, int, int]] = []
    bridges: List[Tuple[int, int, int, int]] = []
    paths: List[Tuple[int, int, int, int]] = []
    plazas: List[Tuple[int, int, int, int]] = []
    decorations: List[Tuple[str, float, float, str]] = []

    if stage == 1:
        # Köy meydanı ve yollar
        plazas.append((250, 350, 450, 420))
        paths.extend([
            (460, 560, 1580, 90),
            (460, 250, 80, 950),
            (1320, 320, 90, 920),
            (1320, 320, 560, 90),
        ])
        # Nehir (x=1040..1150) ve 2 ahşap köprü
        water_rects.append((1040, 60, 110, 1430))
        bridges.extend([
            (1025, 545, 140, 120),
            (1025, 1120, 140, 110),
        ])
        # Köy evleri, han ve kuyu
        props.extend([
            MapProp("inn", 330, 310, 140, 95, True, 0),
            MapProp("house", 210, 460, 110, 80, True, 1),
            MapProp("house", 600, 380, 110, 80, True, 2),
            MapProp("house", 260, 760, 110, 80, True, 0),
            MapProp("well", 480, 595, 44, 44, True, 0),
            MapProp("lamp", 410, 500, 18, 42, False, 0),
            MapProp("lamp", 560, 500, 18, 42, False, 0),
            MapProp("lamp", 990, 540, 18, 42, False, 0),
            MapProp("lamp", 1190, 540, 18, 42, False, 0),
        ])
        # Orman ağaçları (yollar, köy, boss ve NPC alanları korunarak)
        tree_candidates = [
            (140, 140), (310, 160), (580, 180), (820, 190), (940, 250),
            (130, 940), (260, 1080), (420, 1240), (680, 1020), (860, 980),
            (740, 1340), (1240, 180), (1480, 170), (1680, 180), (1950, 210),
            (1260, 440), (1260, 840), (1540, 840), (1760, 940), (1980, 1040),
            (1480, 1140), (1680, 1340), (1240, 1350), (910, 420), (850, 760),
            (1560, 480), (1940, 520), (2060, 380), (2060, 1180), (170, 1310),
        ]
        for idx, (tx, ty) in enumerate(tree_candidates):
            props.append(MapProp("tree" if idx % 3 != 0 else "pine", tx, ty, 64, 72, True, idx % 3))
        for _ in range(95):
            dx, dy = rng.randint(120, MAP_W - 120), rng.randint(120, MAP_H - 120)
            if not (1030 <= dx <= 1160):
                decorations.append((rng.choice(["flower", "grass", "pebble", "flower"]), dx, dy, rng.choice(["#ffd54f", "#f48fb1", "#fff59d", "#81c784"])))

    elif stage == 2:
        # Batık Harabeler
        plazas.extend([(260, 560, 420, 380), (1660, 560, 340, 400)])
        paths.extend([
            (150, 710, 1920, 85),
            (580, 300, 85, 960),
            (1220, 300, 85, 960),
        ])
        # Su göletleri
        water_rects.extend([
            (860, 140, 260, 480),
            (860, 880, 260, 520),
            (1440, 160, 180, 440),
            (1440, 910, 180, 480),
        ])
        bridges.extend([
            (845, 700, 290, 105),
            (1425, 700, 210, 105),
        ])
        # Harabe sütunları, kemerler ve söğütler
        ruin_spots = [
            ("ruin_arch", 420, 410, 110, 70),
            ("ruin_arch", 1620, 520, 110, 70),
            ("ruin_arch", 1620, 960, 110, 70),
            ("pillar", 720, 420, 42, 76),
            ("pillar", 720, 1040, 42, 76),
            ("pillar", 1180, 440, 42, 76),
            ("pillar", 1180, 1060, 42, 76),
            ("pillar", 1840, 520, 42, 76),
            ("pillar", 1840, 960, 42, 76),
            ("statue", 440, 780, 54, 72),
            ("crystal", 640, 620, 36, 56),
            ("crystal", 1360, 630, 36, 56),
            ("crystal", 1740, 460, 36, 56),
        ]
        for k, x, y, w, h in ruin_spots:
            props.append(MapProp(k, x, y, w, h, True, 0))
        swamp_trees = [
            (180, 220), (360, 200), (660, 210), (1240, 180), (1760, 210),
            (2010, 240), (190, 1060), (420, 1340), (740, 1340), (1260, 1360),
            (1760, 1340), (2020, 1220), (320, 400), (1340, 420), (1340, 1100),
        ]
        for idx, (tx, ty) in enumerate(swamp_trees):
            props.append(MapProp("tree", tx, ty, 64, 74, True, idx % 3))
        for _ in range(90):
            dx, dy = rng.randint(120, MAP_W - 120), rng.randint(120, MAP_H - 120)
            decorations.append((rng.choice(["puddle", "pebble", "rune_floor"]), dx, dy, rng.choice(["#4dd0e1", "#80cbc4", "#455a64"])))

    elif stage == 3:
        # Kor Alevli Kül Zirveleri
        plazas.extend([(260, 540, 440, 420), (1680, 520, 340, 460)])
        paths.extend([
            (150, 705, 1920, 90),
            (580, 260, 90, 1020),
            (1260, 260, 90, 1020),
        ])
        # Lav nehirleri ve taş köprüler
        water_rects.extend([
            (930, 80, 140, 1390),
            (1500, 80, 120, 1390),
        ])
        bridges.extend([
            (910, 695, 180, 110),
            (910, 320, 180, 95),
            (1480, 695, 160, 110),
            (1480, 1100, 160, 95),
        ])
        # Cüce demirci karakolu ve volkanik kayalar
        props.extend([
            MapProp("forge", 520, 420, 130, 90, True, 0),
            MapProp("house", 300, 430, 110, 80, True, 1),
            MapProp("pillar", 740, 600, 44, 74, True, 0),
            MapProp("pillar", 740, 860, 44, 74, True, 0),
            MapProp("pillar", 1680, 520, 44, 74, True, 0),
            MapProp("pillar", 1680, 960, 44, 74, True, 0),
            MapProp("lamp", 440, 650, 18, 42, False, 0),
            MapProp("lamp", 640, 650, 18, 42, False, 0),
            MapProp("lamp", 1120, 660, 18, 42, False, 0),
        ])
        rocks = [
            (180, 200), (380, 210), (740, 200), (1180, 190), (1380, 410),
            (1760, 210), (2020, 260), (200, 1140), (380, 1320), (760, 1220),
            (1180, 1320), (1380, 1120), (1780, 1320), (2020, 1260), (1180, 920),
            (760, 400), (1180, 560), (1860, 380),
        ]
        for idx, (rx, ry) in enumerate(rocks):
            props.append(MapProp("volcano_rock", rx, ry, 72, 62, True, idx % 3))
        for _ in range(90):
            dx, dy = rng.randint(120, MAP_W - 120), rng.randint(120, MAP_H - 120)
            decorations.append((rng.choice(["crack", "ember_spot", "pebble"]), dx, dy, rng.choice(["#ff7043", "#ffab40", "#5d4037"])))

    else:
        # Aşama 4: Gölgeli Masal Kalesi
        plazas.extend([(220, 520, 480, 480), (1560, 460, 480, 600)])
        paths.extend([
            (150, 710, 1920, 100),
            (620, 240, 100, 1060),
            (1160, 240, 100, 1060),
        ])
        # Büyülü karanlık mürekkep havuzları
        water_rects.extend([
            (840, 440, 190, 200),
            (840, 880, 190, 200),
        ])
        # Gotik sütunlar, kitaplıklar, heykeller ve kral tahtı
        castle_props = [
            ("bookshelf", 520, 320, 100, 68),
            ("bookshelf", 720, 320, 100, 68),
            ("bookshelf", 1040, 320, 100, 68),
            ("bookshelf", 520, 1180, 100, 68),
            ("bookshelf", 1040, 1180, 100, 68),
            ("pillar", 380, 520, 44, 84),
            ("pillar", 380, 980, 44, 84),
            ("pillar", 1100, 580, 44, 84),
            ("pillar", 1100, 940, 44, 84),
            ("pillar", 1480, 520, 44, 84),
            ("pillar", 1480, 980, 44, 84),
            ("pillar", 1740, 460, 44, 84),
            ("pillar", 1740, 1040, 44, 84),
            ("statue", 1360, 580, 54, 78),
            ("statue", 1360, 940, 54, 78),
            ("throne", 1930, 760, 90, 110),
            ("crystal", 620, 640, 38, 60),
            ("crystal", 620, 880, 38, 60),
            ("crystal", 1580, 600, 38, 60),
            ("crystal", 1580, 920, 38, 60),
        ]
        for k, x, y, w, h in castle_props:
            props.append(MapProp(k, x, y, w, h, True, 0))
        for _ in range(85):
            dx, dy = rng.randint(140, MAP_W - 140), rng.randint(140, MAP_H - 140)
            decorations.append((rng.choice(["rune_floor", "stained_beam", "crack"]), dx, dy, rng.choice(["#ce93d8", "#ffd54f", "#7e57c2"])))

    return {
        "props": props,
        "water_rects": water_rects,
        "bridges": bridges,
        "paths": paths,
        "plazas": plazas,
        "decorations": decorations,
    }


def create_initial_enemy_spawns() -> Dict[int, List[MapEnemySpawn]]:
    """4 aşama için dengeli düşman devriyeleri ve aşama Boss yerleşimleri."""
    def sp(sid, st, x, y, eids, boss=False):
        return MapEnemySpawn(sid, st, x, y, eids, is_boss=boss, patrol_radius=0.0 if boss else 75.0, home_x=x, home_y=y)

    return {
        1: [
            sp("e1_1", 1, 820, 340, ["thorn_wolf"]),
            sp("e1_2", 1, 860, 860, ["thief_goblin"]),
            sp("e1_3", 1, 660, 1180, ["toxic_shroom"]),
            sp("e1_4", 1, 1340, 620, ["thief_goblin", "thorn_wolf"]),
            sp("e1_5", 1, 1460, 1040, ["toxic_shroom", "thief_goblin"]),
            sp("e1_6", 1, 1680, 760, ["thorn_wolf", "toxic_shroom"]),
            sp("e1_boss", 1, 1820, 360, ["boss_thornbark"], boss=True),
        ],
        2: [
            sp("e2_1", 2, 620, 360, ["swamp_wraith"]),
            sp("e2_2", 2, 740, 1160, ["stone_golem"]),
            sp("e2_3", 2, 1260, 440, ["mist_witch"]),
            sp("e2_4", 2, 1260, 1080, ["swamp_wraith", "mist_witch"]),
            sp("e2_5", 2, 1520, 740, ["stone_golem", "swamp_wraith"]),
            sp("e2_6", 2, 1680, 1140, ["mist_witch", "swamp_wraith"]),
            sp("e2_boss", 2, 1820, 760, ["boss_melisande"], boss=True),
        ],
        3: [
            sp("e3_1", 3, 760, 320, ["ash_knight"]),
            sp("e3_2", 3, 780, 1080, ["magma_elemental"]),
            sp("e3_3", 3, 1280, 460, ["flame_cultist", "ash_knight"]),
            sp("e3_4", 3, 1280, 1040, ["magma_elemental", "flame_cultist"]),
            sp("e3_5", 3, 1320, 740, ["ash_knight", "magma_elemental"]),
            sp("e3_6", 3, 1700, 1160, ["flame_cultist", "magma_elemental"]),
            sp("e3_boss", 3, 1840, 740, ["boss_ignis"], boss=True),
        ],
        4: [
            sp("e4_1", 4, 720, 740, ["corrupted_knight"]),
            sp("e4_2", 4, 1020, 380, ["mirror_mage"]),
            sp("e4_3", 4, 1020, 1140, ["shadow_warden"]),
            sp("e4_4", 4, 1240, 740, ["corrupted_knight", "mirror_mage"]),
            sp("e4_5", 4, 1460, 400, ["mirror_mage", "shadow_warden"]),
            sp("e4_6", 4, 1460, 1120, ["shadow_warden", "corrupted_knight"]),
            sp("e4_boss", 4, 1800, 760, ["boss_malakor"], boss=True),
        ],
    }


# =============================================================================
# BÖLÜM 5: PROSEDÜREL VEKTÖR GRAFİK, KARAKTER, PORTRE VE KART ÇİZİM MOTORU
# =============================================================================

class ArtRenderer:
    """Tkinter Canvas üzerinde yüksek estetikli çok katmanlı prosedürel çizim motoru."""

    @staticmethod
    def draw_shadow(c: tk.Canvas, x: float, y: float, rx: float, ry: float):
        c.create_oval(x - rx, y - ry, x + rx, y + ry, fill="#111618", outline="", stipple="gray50")

    @staticmethod
    def draw_portal(c: tk.Canvas, x: float, y: float, t: float, unlocked: bool, label: str):
        ArtRenderer.draw_shadow(c, x, y + 26, 36, 12)
        outer = "#4fc3f7" if unlocked else "#546e7a"
        inner = "#b3e5fc" if unlocked else "#37474f"
        core = "#ffffff" if unlocked else "#263238"
        pulse = math.sin(t * 4.0) * 4.0 if unlocked else 0.0
        # Taş kemer
        c.create_arc(x - 36, y - 48, x + 36, y + 32, start=0, extent=180, fill="#455a64", outline="#263238", width=3)
        c.create_rectangle(x - 36, y - 8, x - 24, y + 26, fill="#546e7a", outline="#263238", width=2)
        c.create_rectangle(x + 24, y - 8, x + 36, y + 26, fill="#546e7a", outline="#263238", width=2)
        # Büyü girdabı
        c.create_oval(x - 24 - pulse * 0.5, y - 34 - pulse * 0.5, x + 24 + pulse * 0.5, y + 24, fill=outer, outline="")
        c.create_oval(x - 16, y - 24 + pulse * 0.4, x + 16, y + 18, fill=inner, outline="")
        if unlocked:
            c.create_oval(x - 8, y - 12, x + 8, y + 8, fill=core, outline="")
            for i in range(4):
                ang = t * 2.5 + i * 1.57
                px = x + math.cos(ang) * 20
                py = y - 6 + math.sin(ang) * 20
                c.create_oval(px - 3, py - 3, px + 3, py + 3, fill="#fff9c4", outline="")
        else:
            # Kilit ikonu
            c.create_rectangle(x - 8, y - 4, x + 8, y + 10, fill="#ffd54f", outline="#5d4037", width=2)
            c.create_arc(x - 6, y - 14, x + 6, y, start=0, extent=180, style=tk.ARC, outline="#ffd54f", width=2)
        # Etiket
        tag_col = "#e1f5fe" if unlocked else "#b0bec5"
        c.create_text(x, y - 56, text=label if unlocked else f"🔒 {label}",
                      fill=tag_col, font=(UI_FONT, 9, "bold"))

    @staticmethod
    def draw_prop(c: tk.Canvas, prop: MapProp, sx: float, sy: float, stage: int, t: float):
        pal = BIOME_PALETTES[stage]
        k = prop.kind
        if k == "tree":
            ArtRenderer.draw_shadow(c, sx, sy + 20, 34, 14)
            c.create_rectangle(sx - 9, sy - 14, sx + 9, sy + 22, fill=pal["trunk"], outline="#1a120b", width=2)
            c.create_oval(sx - 36, sy - 50, sx + 36, sy + 6, fill=pal["tree_dark"], outline="")
            c.create_oval(sx - 30, sy - 64, sx + 28, sy - 4, fill=pal["tree_mid"], outline="")
            c.create_oval(sx - 18, sy - 68, sx + 24, sy - 22, fill=pal["tree_hi"], outline="")
        elif k == "pine":
            ArtRenderer.draw_shadow(c, sx, sy + 22, 28, 12)
            c.create_rectangle(sx - 7, sy - 6, sx + 7, sy + 22, fill=pal["trunk"], outline="#1a120b", width=2)
            for layer, (dy, rw, col) in enumerate([(8, 34, pal["tree_dark"]), (-12, 28, pal["tree_mid"]), (-32, 20, pal["tree_hi"])]):
                c.create_polygon(sx, sy + dy - 38, sx - rw, sy + dy, sx + rw, sy + dy, fill=col, outline="#122618")
        elif k in ("house", "inn"):
            w, h = prop.w, prop.h
            ArtRenderer.draw_shadow(c, sx, sy + h * 0.42, w * 0.56, 18)
            wall_col = "#d7c3a3" if k == "house" else "#e0c097"
            roof_col = "#8b3a2b" if k == "house" else "#2c5e4f"
            if stage == 3:
                wall_col, roof_col = "#5d4e4b", "#3e2723"
            # Duvar
            c.create_rectangle(sx - w / 2, sy - h * 0.25, sx + w / 2, sy + h * 0.4, fill=wall_col, outline="#3e2723", width=2)
            # Ahşap kirişler
            c.create_line(sx - w / 2, sy + 4, sx + w / 2, sy + 4, fill="#5d4037", width=3)
            # Kapı
            c.create_rectangle(sx - 12, sy + 8, sx + 12, sy + h * 0.4, fill="#5d4037", outline="#2e1b12", width=2)
            c.create_oval(sx + 5, sy + 22, sx + 9, sy + 26, fill="#ffd54f", outline="")
            # Pencereler (sıcak ışık)
            for wx in (-w * 0.28, w * 0.28):
                c.create_rectangle(sx + wx - 10, sy - 12, sx + wx + 10, sy + 6, fill="#ffca28", outline="#4e342e", width=2)
                c.create_line(sx + wx, sy - 12, sx + wx, sy + 6, fill="#4e342e")
                c.create_line(sx + wx - 10, sy - 3, sx + wx + 10, sy - 3, fill="#4e342e")
            # Çatı
            c.create_polygon(sx - w * 0.58, sy - h * 0.22, sx, sy - h * 0.78, sx + w * 0.58, sy - h * 0.22,
                             fill=roof_col, outline="#261612", width=2)
            # Baca
            c.create_rectangle(sx + w * 0.2, sy - h * 0.68, sx + w * 0.34, sy - h * 0.36, fill="#6d4c41", outline="#3e2723", width=2)
            if k == "inn":
                c.create_rectangle(sx - 28, sy - h * 0.35, sx + 28, sy - h * 0.16, fill="#4e342e", outline="#ffd54f", width=1)
                c.create_text(sx, sy - h * 0.26, text="MEŞE HANI", fill="#ffe082", font=(UI_FONT, 7, "bold"))
        elif k == "forge":
            w, h = prop.w, prop.h
            ArtRenderer.draw_shadow(c, sx, sy + 36, w * 0.55, 18)
            c.create_rectangle(sx - w / 2, sy - 20, sx + w / 2, sy + 34, fill="#4e3c38", outline="#261c1a", width=2)
            c.create_polygon(sx - w * 0.56, sy - 18, sx, sy - 62, sx + w * 0.56, sy - 18, fill="#3b2622", outline="#1a110f", width=2)
            # Ocak ateşi
            glow = 2 + math.sin(t * 9) * 3
            c.create_arc(sx - 24, sy - 8, sx + 24, sy + 38, start=0, extent=180, fill="#ff5722", outline="#211614", width=2)
            c.create_oval(sx - 12 - glow * 0.4, sy + 2, sx + 12 + glow * 0.4, sy + 26, fill="#ffd54f", outline="")
            c.create_text(sx, sy - 30, text="CÜCE OCAĞI", fill="#ffab40", font=(UI_FONT, 7, "bold"))
        elif k == "well":
            ArtRenderer.draw_shadow(c, sx, sy + 14, 24, 10)
            c.create_oval(sx - 20, sy - 6, sx + 20, sy + 16, fill="#78909c", outline="#37474f", width=2)
            c.create_oval(sx - 14, sy - 2, sx + 14, sy + 10, fill="#29b6f6", outline="#0277bd")
            c.create_line(sx - 16, sy, sx - 16, sy - 28, fill="#5d4037", width=3)
            c.create_line(sx + 16, sy, sx + 16, sy - 28, fill="#5d4037", width=3)
            c.create_polygon(sx - 22, sy - 26, sx, sy - 42, sx + 22, sy - 26, fill="#8d4e3b", outline="#3e2723", width=2)
        elif k == "lamp":
            ArtRenderer.draw_shadow(c, sx, sy + 16, 10, 5)
            c.create_line(sx, sy + 16, sx, sy - 24, fill="#37474f", width=4)
            glow = 14 + math.sin(t * 5 + sx) * 2
            c.create_oval(sx - glow, sy - 28 - glow * 0.6, sx + glow, sy - 28 + glow * 0.6,
                          fill="#ffe082", outline="", stipple="gray25")
            c.create_oval(sx - 5, sy - 33, sx + 5, sy - 23, fill="#fff59d", outline="#f57f17")
        elif k == "pillar":
            ArtRenderer.draw_shadow(c, sx, sy + 26, 24, 10)
            col_main = "#607d8b" if stage == 2 else ("#5c4a47" if stage == 3 else "#5e4b7a")
            col_hi = "#90a4ae" if stage == 2 else ("#8d6e63" if stage == 3 else "#9575cd")
            c.create_rectangle(sx - 14, sy - 44, sx + 14, sy + 24, fill=col_main, outline="#221c29", width=2)
            c.create_rectangle(sx - 18, sy - 50, sx + 18, sy - 40, fill=col_hi, outline="#221c29", width=2)
            c.create_rectangle(sx - 18, sy + 18, sx + 18, sy + 28, fill=col_hi, outline="#221c29", width=2)
            c.create_line(sx - 5, sy - 38, sx - 5, sy + 16, fill=col_hi, width=2)
        elif k == "ruin_arch":
            ArtRenderer.draw_shadow(c, sx, sy + 20, 52, 14)
            c.create_rectangle(sx - 48, sy - 36, sx - 30, sy + 22, fill="#546e7a", outline="#263238", width=2)
            c.create_rectangle(sx + 30, sy - 36, sx + 48, sy + 22, fill="#546e7a", outline="#263238", width=2)
            c.create_arc(sx - 48, sy - 66, sx + 48, sy - 6, start=0, extent=180, fill="#607d8b", outline="#263238", width=2)
        elif k == "volcano_rock":
            ArtRenderer.draw_shadow(c, sx, sy + 18, 34, 13)
            c.create_polygon(sx - 34, sy + 16, sx - 24, sy - 18, sx + 2, sy - 30, sx + 30, sy - 10, sx + 34, sy + 16,
                             fill="#3d3030", outline="#1c1414", width=2)
            c.create_line(sx - 10, sy - 12, sx + 8, sy + 4, fill="#ff5722", width=2)
            c.create_line(sx + 8, sy + 4, sx + 2, sy + 12, fill="#ffab40", width=1)
        elif k == "bookshelf":
            ArtRenderer.draw_shadow(c, sx, sy + 24, 48, 12)
            c.create_rectangle(sx - 44, sy - 40, sx + 44, sy + 24, fill="#4e342e", outline="#231410", width=2)
            book_cols = ["#c62828", "#1565c0", "#2e7d32", "#f9a825", "#6a1b9a", "#00838f"]
            for row in range(3):
                ry = sy - 32 + row * 19
                c.create_line(sx - 42, ry + 15, sx + 42, ry + 15, fill="#2e1b16", width=2)
                for b in range(9):
                    bx = sx - 38 + b * 9
                    c.create_rectangle(bx, ry + 2, bx + 7, ry + 14, fill=book_cols[(row * 5 + b) % len(book_cols)], outline="#1b1210")
        elif k == "statue":
            ArtRenderer.draw_shadow(c, sx, sy + 24, 26, 11)
            c.create_rectangle(sx - 20, sy + 6, sx + 20, sy + 26, fill="#607d8b", outline="#263238", width=2)
            c.create_polygon(sx - 14, sy + 6, sx - 10, sy - 28, sx + 10, sy - 28, sx + 14, sy + 6, fill="#78909c", outline="#37474f", width=2)
            c.create_oval(sx - 10, sy - 46, sx + 10, sy - 26, fill="#90a4ae", outline="#37474f", width=2)
        elif k == "crystal":
            ArtRenderer.draw_shadow(c, sx, sy + 16, 18, 8)
            col = "#4dd0e1" if stage == 2 else "#ce93d8"
            hi = "#e0f7fa" if stage == 2 else "#f3e5f5"
            c.create_polygon(sx, sy - 36, sx - 14, sy - 4, sx - 8, sy + 16, sx + 8, sy + 16, sx + 14, sy - 4,
                             fill=col, outline="#ffffff", width=1)
            c.create_polygon(sx, sy - 34, sx - 5, sy - 4, sx, sy + 10, fill=hi, outline="")
        elif k == "throne":
            ArtRenderer.draw_shadow(c, sx, sy + 40, 48, 16)
            c.create_rectangle(sx - 38, sy - 62, sx + 38, sy + 32, fill="#2c1747", outline="#ffd54f", width=3)
            c.create_polygon(sx - 38, sy - 62, sx - 20, sy - 86, sx, sy - 68, sx + 20, sy - 86, sx + 38, sy - 62,
                             fill="#4a148c", outline="#ffd54f", width=2)
            c.create_rectangle(sx - 24, sy - 10, sx + 24, sy + 22, fill="#880e4f", outline="#ffd54f", width=2)

    @staticmethod
    def draw_secret_loot(c: tk.Canvas, loot: SecretLootDef, sx: float, sy: float, opened: bool, sense_glow: float, t: float):
        pt = loot.prop_type
        if pt == "hollow_tree":
            ArtRenderer.draw_shadow(c, sx, sy + 18, 30, 12)
            c.create_rectangle(sx - 12, sy - 18, sx + 12, sy + 20, fill="#4e342e", outline="#1e120d", width=2)
            c.create_oval(sx - 6, sy - 6, sx + 6, sy + 8, fill="#1a110e" if opened else "#2b1b12", outline="#3e2723")
            c.create_oval(sx - 32, sy - 54, sx + 32, sy - 4, fill="#255431", outline="")
            c.create_oval(sx - 22, sy - 60, sx + 24, sy - 18, fill="#3c8049", outline="")
        elif pt == "mushroom_ring":
            for i in range(6):
                ang = i * (math.pi / 3)
                mx, my = sx + math.cos(ang) * 20, sy + math.sin(ang) * 14
                c.create_rectangle(mx - 2, my, mx + 2, my + 7, fill="#e0d5c1", outline="")
                c.create_arc(mx - 7, my - 6, mx + 7, my + 6, start=0, extent=180,
                             fill="#78909c" if opened else "#ba68c8", outline="#4a148c")
        elif pt == "bush":
            ArtRenderer.draw_shadow(c, sx, sy + 12, 24, 9)
            c.create_oval(sx - 24, sy - 14, sx + 24, sy + 14, fill="#245931", outline="#16381e", width=2)
            c.create_oval(sx - 16, sy - 20, sx + 16, sy + 4, fill="#357a44", outline="")
            if not opened:
                for bx, by in [(-8, -4), (6, -8), (10, 2), (-4, 5)]:
                    c.create_oval(sx + bx - 2, sy + by - 2, sx + bx + 2, sy + by + 2, fill="#e91e63", outline="")
        elif pt == "moss_stump":
            ArtRenderer.draw_shadow(c, sx, sy + 12, 22, 8)
            c.create_rectangle(sx - 16, sy - 8, sx + 16, sy + 12, fill="#5d4037", outline="#2e1b16", width=2)
            c.create_oval(sx - 16, sy - 14, sx + 16, sy - 2, fill="#8d6e63", outline="#3e2723", width=2)
            c.create_oval(sx - 10, sy - 10, sx + 4, sy - 4, fill="#4caf50", outline="")
        elif pt == "cracked_wall":
            ArtRenderer.draw_shadow(c, sx, sy + 16, 28, 10)
            c.create_rectangle(sx - 26, sy - 24, sx + 26, sy + 16, fill="#546e7a", outline="#263238", width=2)
            c.create_line(sx - 4, sy - 22, sx + 4, sy - 4, sx - 6, sy + 14, fill="#102027", width=3)
        elif pt == "sunken_altar":
            ArtRenderer.draw_shadow(c, sx, sy + 14, 26, 10)
            c.create_rectangle(sx - 22, sy - 10, sx + 22, sy + 14, fill="#455a64", outline="#263238", width=2)
            c.create_oval(sx - 10, sy - 18, sx + 10, sy - 4, fill="#263238" if opened else "#4dd0e1", outline="#80deea")
        elif pt == "obsidian_crack":
            c.create_polygon(sx - 24, sy + 10, sx - 12, sy - 16, sx + 14, sy - 14, sx + 24, sy + 12,
                             fill="#211a1d", outline="#0f0b0d", width=2)
            c.create_line(sx - 10, sy - 8, sx + 2, sy + 2, sx + 12, sy - 6,
                          fill="#424242" if opened else "#ff9100", width=3)
        elif pt == "scorched_anvil":
            ArtRenderer.draw_shadow(c, sx, sy + 12, 22, 8)
            c.create_polygon(sx - 20, sy - 8, sx + 20, sy - 8, sx + 12, sy + 2, sx + 16, sy + 12, sx - 16, sy + 12, sx - 12, sy + 2,
                             fill="#424242", outline="#1c1c1c", width=2)
        elif pt == "fake_bookshelf":
            ArtRenderer.draw_shadow(c, sx, sy + 20, 36, 10)
            c.create_rectangle(sx - 34, sy - 34, sx + 34, sy + 20, fill="#4a2c2a", outline="#1e1010", width=2)
            for row in range(3):
                ry = sy - 28 + row * 16
                for b in range(6):
                    bx = sx - 28 + b * 9
                    col = "#ffd54f" if (not opened and row == 1 and b == 3) else "#5c3c6e"
                    c.create_rectangle(bx, ry, bx + 7, ry + 12, fill=col, outline="#1c121f")
        elif pt == "shadow_mirror":
            ArtRenderer.draw_shadow(c, sx, sy + 20, 22, 9)
            c.create_oval(sx - 16, sy - 32, sx + 16, sy + 16, fill="#21162e" if opened else "#7c4dff", outline="#ffd54f", width=3)
            c.create_line(sx - 6, sy - 20, sx + 6, sy - 4, fill="#e1bee7", width=2)

        # Masal Sezisi aktifse ve henüz açılmamışsa parlat!
        if not opened and sense_glow > 0:
            r = 26 + math.sin(t * 10) * 6
            c.create_oval(sx - r, sy - r, sx + r, sy + r, outline="#ffe082", width=3)
            c.create_oval(sx - r * 0.65, sy - r * 0.65, sx + r * 0.65, sy + r * 0.65, outline="#80f0ff", width=2)
            for i in range(4):
                ang = t * 5 + i * 1.57
                px, py = sx + math.cos(ang) * (r + 4), sy + math.sin(ang) * (r + 4)
                c.create_polygon(px, py - 5, px + 4, py, px, py + 5, px - 4, py, fill="#fff59d", outline="")
            c.create_text(sx, sy - 46, text="✦ GİZLİ HAZİNE [E]", fill="#fff59d", font=(UI_FONT, 9, "bold"))
        elif opened:
            c.create_text(sx, sy - 36, text="✓ Keşfedildi", fill="#90a4ae", font=(UI_FONT, 7))

    @staticmethod
    def draw_player(c: tk.Canvas, sx: float, sy: float, facing: str, moving: bool, t: float, scale: float = 1.0):
        bob = math.sin(t * (12 if moving else 3.2)) * (3.5 if moving else 1.5) * scale
        leg_swing = math.sin(t * 14) * 5 * scale if moving else 0.0
        cape_sway = math.sin(t * (10 if moving else 2.5)) * (5 if moving else 2) * scale

        ArtRenderer.draw_shadow(c, sx, sy + 18 * scale, 18 * scale, 8 * scale)

        # Pelerin
        c.create_polygon(
            sx - 12 * scale, sy - 10 * scale + bob,
            sx + 12 * scale, sy - 10 * scale + bob,
            sx + (16 + cape_sway) * scale, sy + 15 * scale + bob * 0.5,
            sx - (16 - cape_sway) * scale, sy + 15 * scale + bob * 0.5,
            fill="#1e4b85", outline="#0d2342", width=max(1, int(2 * scale))
        )
        # Çizmeler
        c.create_oval(sx - 10 * scale, sy + 10 * scale + leg_swing, sx - 2 * scale, sy + 19 * scale + leg_swing,
                      fill="#4e342e", outline="#261712")
        c.create_oval(sx + 2 * scale, sy + 10 * scale - leg_swing, sx + 10 * scale, sy + 19 * scale - leg_swing,
                      fill="#4e342e", outline="#261712")
        # Gövde & zırh
        c.create_rectangle(sx - 11 * scale, sy - 12 * scale + bob, sx + 11 * scale, sy + 12 * scale + bob,
                           fill="#3975b8", outline="#153257", width=max(1, int(2 * scale)))
        # Altın kemer ve omuz süsü
        c.create_line(sx - 11 * scale, sy + 2 * scale + bob, sx + 11 * scale, sy + 2 * scale + bob,
                      fill="#ffd54f", width=max(2, int(3 * scale)))
        c.create_oval(sx - 14 * scale, sy - 14 * scale + bob, sx - 6 * scale, sy - 5 * scale + bob,
                      fill="#ffd54f", outline="#7a5b10")
        c.create_oval(sx + 6 * scale, sy - 14 * scale + bob, sx + 14 * scale, sy - 5 * scale + bob,
                      fill="#ffd54f", outline="#7a5b10")

        # Büyülü Masal Asası
        staff_x = sx + (16 if facing != "left" else -16) * scale
        c.create_line(staff_x, sy + 14 * scale, staff_x, sy - 24 * scale + bob,
                      fill="#795548", width=max(2, int(3 * scale)))
        c.create_oval(staff_x - 5 * scale, sy - 30 * scale + bob, staff_x + 5 * scale, sy - 20 * scale + bob,
                      fill="#4fc3f7", outline="#e1f5fe", width=1)

        # Kafa
        c.create_oval(sx - 11 * scale, sy - 32 * scale + bob, sx + 11 * scale, sy - 10 * scale + bob,
                      fill="#f5cba7", outline="#6d4c41", width=max(1, int(2 * scale)))
        # Saç
        c.create_arc(sx - 12 * scale, sy - 35 * scale + bob, sx + 12 * scale, sy - 14 * scale + bob,
                     start=0, extent=180, fill="#4e342e", outline="#2b1b17")
        # Gözler
        if facing != "up":
            ex_off = -3 * scale if facing == "left" else (3 * scale if facing == "right" else 0)
            c.create_oval(sx - 5 * scale + ex_off, sy - 23 * scale + bob, sx - 2 * scale + ex_off, sy - 19 * scale + bob, fill="#1a1a2e")
            c.create_oval(sx + 2 * scale + ex_off, sy - 23 * scale + bob, sx + 5 * scale + ex_off, sy - 19 * scale + bob, fill="#1a1a2e")

    @staticmethod
    def draw_npc(c: tk.Canvas, npc: NPCDef, sx: float, sy: float, t: float, badge: str = ""):
        bob = math.sin(t * 2.8 + sx * 0.05) * 2.0
        app = npc.appearance
        ArtRenderer.draw_shadow(c, sx, sy + 18, 17, 7)

        # Özel Filozof Kurbağa Barnaby çizimi
        if npc.npc_id == "npc_frog_barnaby":
            c.create_oval(sx - 20, sy + 4, sx + 20, sy + 20, fill="#2e7d32", outline="#1b5e20", width=2)
            c.create_oval(sx - 14, sy - 12 + bob, sx + 14, sy + 12 + bob, fill="#7cb342", outline="#33691e", width=2)
            c.create_oval(sx - 10, sy - 19 + bob, sx - 2, sy - 10 + bob, fill="#fff9c4", outline="#33691e")
            c.create_oval(sx + 2, sy - 19 + bob, sx + 10, sy - 10 + bob, fill="#fff9c4", outline="#33691e")
            c.create_oval(sx - 7, sy - 16 + bob, sx - 4, sy - 13 + bob, fill="#1b1b1b")
            c.create_oval(sx + 4, sy - 16 + bob, sx + 7, sy - 13 + bob, fill="#1b1b1b")
            # Minik altın taç
            c.create_polygon(sx - 6, sy - 18 + bob, sx - 4, sy - 26 + bob, sx, sy - 21 + bob,
                             sx + 4, sy - 26 + bob, sx + 6, sy - 18 + bob, fill="#ffd54f", outline="#b28704")
        else:
            # Pelerin / cübbe
            c.create_polygon(sx - 13, sy - 10 + bob, sx + 13, sy - 10 + bob,
                             sx + 16, sy + 16, sx - 16, sy + 16,
                             fill=app["cloak"], outline="#14141c", width=2)
            c.create_line(sx, sy - 8 + bob, sx, sy + 15, fill=app["accent"], width=2)
            # Kafa
            c.create_oval(sx - 10, sy - 30 + bob, sx + 10, sy - 10 + bob,
                          fill=app["skin"], outline="#3e2723", width=2)
            # Saç
            c.create_arc(sx - 11, sy - 32 + bob, sx + 11, sy - 14 + bob,
                         start=0, extent=180, fill=app["hair"], outline="")
            # Gözler
            c.create_oval(sx - 5, sy - 22 + bob, sx - 2, sy - 19 + bob, fill="#1a1a2e")
            c.create_oval(sx + 2, sy - 22 + bob, sx + 5, sy - 19 + bob, fill="#1a1a2e")
            # Şapka / başlık çeşitliliği
            hat = app.get("hat", "none")
            if hat == "wizard":
                c.create_polygon(sx - 15, sy - 27 + bob, sx, sy - 50 + bob, sx + 15, sy - 27 + bob,
                                 fill=app["cloak"], outline=app["accent"], width=2)
            elif hat == "hood":
                c.create_arc(sx - 13, sy - 35 + bob, sx + 13, sy - 12 + bob, start=0, extent=180,
                             fill=app["cloak"], outline=app["accent"], width=2)
            elif hat == "helmet":
                c.create_arc(sx - 12, sy - 34 + bob, sx + 12, sy - 14 + bob, start=0, extent=180,
                             fill="#90a4ae", outline="#37474f", width=2)
            elif hat == "feather":
                c.create_oval(sx - 13, sy - 33 + bob, sx + 13, sy - 25 + bob, fill=app["cloak"], outline="#212121")
                c.create_line(sx + 6, sy - 30 + bob, sx + 16, sy - 44 + bob, fill=app["accent"], width=3)
            elif hat == "chef":
                c.create_oval(sx - 11, sy - 42 + bob, sx + 11, sy - 26 + bob, fill="#ffffff", outline="#bdbdbd")
            elif hat == "jester":
                c.create_polygon(sx - 12, sy - 28 + bob, sx - 20, sy - 42 + bob, sx - 2, sy - 30 + bob, fill="#ad1457", outline="#ffd54f")
                c.create_polygon(sx + 12, sy - 28 + bob, sx + 20, sy - 42 + bob, sx + 2, sy - 30 + bob, fill="#00acc1", outline="#ffd54f")
            elif hat == "crown_tiny":
                c.create_polygon(sx - 8, sy - 28 + bob, sx - 6, sy - 38 + bob, sx, sy - 32 + bob,
                                 sx + 6, sy - 38 + bob, sx + 8, sy - 28 + bob, fill="#ffd54f", outline="#795548")

        # İsim etiketi
        c.create_text(sx, sy + 29, text=npc.name, fill="#f5f5f5", font=(UI_FONT, 8, "bold"))

        # Üst rol/görev göstergesi
        if badge:
            by = sy - 54 + math.sin(t * 5) * 3
            if badge in ("!", "?"):
                bg = "#ffd54f" if npc.role == NPCRole.MAIN_QUEST else "#4fc3f7"
                c.create_oval(sx - 11, by - 11, sx + 11, by + 11, fill=bg, outline="#1c1c24", width=2)
                c.create_text(sx, by, text=badge, fill="#1a1a24", font=(UI_FONT, 11, "bold"))
            elif badge == "SHOP":
                c.create_oval(sx - 12, by - 11, sx + 12, by + 11, fill="#ffb300", outline="#3e2723", width=2)
                c.create_text(sx, by, text="⚖", fill="#2e1b12", font=(UI_FONT, 10, "bold"))
            elif badge == "HEAL":
                c.create_oval(sx - 11, by - 11, sx + 11, by + 11, fill="#66bb6a", outline="#1b5e20", width=2)
                c.create_text(sx, by, text="✚", fill="#ffffff", font=(UI_FONT, 10, "bold"))
            elif badge == "...":
                c.create_oval(sx - 12, by - 9, sx + 12, by + 9, fill="#eceff1", outline="#455a64", width=1)
                c.create_text(sx, by - 1, text="...", fill="#263238", font=(UI_FONT, 9, "bold"))

    @staticmethod
    def draw_npc_portrait(c: tk.Canvas, npc: NPCDef, cx: float, cy: float, size: float = 110):
        """Diyalog penceresi sol tarafında prosedürel NPC portresi çizer."""
        half = size / 2
        app = npc.appearance
        c.create_rectangle(cx - half, cy - half, cx + half, cy + half, fill="#1f1b2e", outline="#d4af37", width=3)
        c.create_rectangle(cx - half + 4, cy - half + 4, cx + half - 4, cy + half - 4, fill="#2d2645", outline="#6d5630", width=1)
        # Parıltılı arka daire
        c.create_oval(cx - 38, cy - 38, cx + 38, cy + 38, fill="#3c315c", outline="")

        if npc.npc_id == "npc_frog_barnaby":
            c.create_oval(cx - 32, cy - 12, cx + 32, cy + 36, fill="#7cb342", outline="#33691e", width=2)
            c.create_oval(cx - 22, cy - 30, cx - 4, cy - 10, fill="#fff9c4", outline="#33691e", width=2)
            c.create_oval(cx + 4, cy - 30, cx + 22, cy - 10, fill="#fff9c4", outline="#33691e", width=2)
            c.create_oval(cx - 16, cy - 23, cx - 10, cy - 17, fill="#1a1a1a")
            c.create_oval(cx + 10, cy - 23, cx + 16, cy - 17, fill="#1a1a1a")
            c.create_arc(cx - 18, cy, cx + 18, cy + 20, start=200, extent=140, style=tk.ARC, outline="#1b5e20", width=3)
            c.create_polygon(cx - 14, cy - 28, cx - 10, cy - 44, cx, cy - 34, cx + 10, cy - 44, cx + 14, cy - 28,
                             fill="#ffd54f", outline="#b28704", width=2)
            return

        # Omuzlar / Pelerin
        c.create_arc(cx - 46, cy + 8, cx + 46, cy + 88, start=0, extent=180, fill=app["cloak"], outline="#14111c", width=2)
        c.create_polygon(cx - 12, cy + 16, cx + 12, cy + 16, cx, cy + 44, fill=app["accent"], outline="")
        # Boyun ve kafa
        c.create_rectangle(cx - 8, cy + 4, cx + 8, cy + 20, fill=app["skin"], outline="")
        c.create_oval(cx - 24, cy - 30, cx + 24, cy + 16, fill=app["skin"], outline="#4e342e", width=2)
        # Saç
        c.create_arc(cx - 26, cy - 34, cx + 26, cy + 4, start=0, extent=180, fill=app["hair"], outline="")
        # Gözler & ifade
        c.create_oval(cx - 12, cy - 10, cx - 5, cy - 3, fill="#1a1a2e")
        c.create_oval(cx + 5, cy - 10, cx + 12, cy - 3, fill="#1a1a2e")
        c.create_oval(cx - 10, cy - 9, cx - 8, cy - 7, fill="#ffffff", outline="")
        c.create_oval(cx + 7, cy - 9, cx + 9, cy - 7, fill="#ffffff", outline="")
        c.create_arc(cx - 8, cy - 2, cx + 8, cy + 9, start=200, extent=140, style=tk.ARC, outline="#5d4037", width=2)
        # Başlık
        hat = app.get("hat", "none")
        if hat == "wizard":
            c.create_polygon(cx - 32, cy - 22, cx, cy - 52, cx + 32, cy - 22, fill=app["cloak"], outline=app["accent"], width=2)
        elif hat == "helmet":
            c.create_arc(cx - 27, cy - 36, cx + 27, cy + 2, start=0, extent=180, fill="#90a4ae", outline="#37474f", width=2)
        elif hat == "hood":
            c.create_arc(cx - 30, cy - 38, cx + 30, cy + 14, start=0, extent=180, style=tk.ARC, outline=app["cloak"], width=9)
        elif hat == "crown_tiny":
            c.create_polygon(cx - 16, cy - 28, cx - 12, cy - 44, cx, cy - 34, cx + 12, cy - 44, cx + 16, cy - 28,
                             fill="#ffd54f", outline="#8d6e63", width=2)
        elif hat == "jester":
            c.create_polygon(cx - 24, cy - 22, cx - 42, cy - 44, cx - 4, cy - 28, fill="#ad1457", outline="#ffd54f", width=2)
            c.create_polygon(cx + 24, cy - 22, cx + 42, cy - 44, cx + 4, cy - 28, fill="#00acc1", outline="#ffd54f", width=2)

    @staticmethod
    def draw_enemy_sprite(c: tk.Canvas, edef: EnemyDef, sx: float, sy: float, t: float, scale: float = 1.0,
                          hit_flash: float = 0.0, phase: int = 1):
        bob = math.sin(t * 3.5 + sx * 0.03) * 4 * scale
        prim = "#ffffff" if hit_flash > 0 else edef.primary_color
        acc = "#ffffff" if hit_flash > 0 else edef.accent_color
        st = edef.sprite_type

        ArtRenderer.draw_shadow(c, sx, sy + 24 * scale, 26 * scale, 10 * scale)

        # Malakor 2. Faz özel dramatik aura
        if st == "boss_malakor" and phase == 2 and hit_flash <= 0:
            for i in range(3):
                r = (48 + i * 14 + math.sin(t * 6 + i) * 5) * scale
                c.create_oval(sx - r, sy - r * 0.85, sx + r, sy + r * 0.75,
                              outline="#ff1744" if i % 2 == 0 else "#d500f9", width=3)

        if st == "wolf":
            c.create_oval(sx - 24 * scale, sy - 8 * scale + bob, sx + 22 * scale, sy + 18 * scale + bob, fill=prim, outline="#1c241b", width=2)
            c.create_polygon(sx - 24 * scale, sy - 6 * scale + bob, sx - 32 * scale, sy - 20 * scale + bob, sx - 12 * scale, sy - 14 * scale + bob, fill=prim, outline="#1c241b")
            c.create_polygon(sx - 24 * scale, sy - 12 * scale + bob, sx - 16 * scale, sy - 26 * scale + bob, sx - 10 * scale, sy - 12 * scale + bob, fill=acc, outline="#1c241b")
            c.create_oval(sx - 22 * scale, sy - 10 * scale + bob, sx - 16 * scale, sy - 4 * scale + bob, fill="#ffeb3b")
        elif st == "goblin":
            c.create_rectangle(sx - 12 * scale, sy - 6 * scale + bob, sx + 12 * scale, sy + 18 * scale + bob, fill="#6d4c41", outline="#261712", width=2)
            c.create_oval(sx - 14 * scale, sy - 28 * scale + bob, sx + 14 * scale, sy - 2 * scale + bob, fill=prim, outline="#1b3314", width=2)
            c.create_polygon(sx - 14 * scale, sy - 18 * scale + bob, sx - 28 * scale, sy - 24 * scale + bob, sx - 12 * scale, sy - 10 * scale + bob, fill=prim, outline="#1b3314")
            c.create_polygon(sx + 14 * scale, sy - 18 * scale + bob, sx + 28 * scale, sy - 24 * scale + bob, sx + 12 * scale, sy - 10 * scale + bob, fill=prim, outline="#1b3314")
            c.create_oval(sx - 7 * scale, sy - 18 * scale + bob, sx - 2 * scale, sy - 13 * scale + bob, fill="#ff5252")
            c.create_oval(sx + 2 * scale, sy - 18 * scale + bob, sx + 7 * scale, sy - 13 * scale + bob, fill="#ff5252")
        elif st == "shroom":
            c.create_rectangle(sx - 10 * scale, sy - 4 * scale + bob, sx + 10 * scale, sy + 20 * scale + bob, fill="#d7ccc8", outline="#4e342e", width=2)
            c.create_arc(sx - 26 * scale, sy - 34 * scale + bob, sx + 26 * scale, sy + 8 * scale + bob, start=0, extent=180, fill=prim, outline="#381028", width=2)
            for dx, dy in [(-12, -20), (8, -22), (0, -14)]:
                c.create_oval(sx + (dx - 4) * scale, sy + (dy - 4) * scale + bob, sx + (dx + 4) * scale, sy + (dy + 4) * scale + bob, fill=acc, outline="")
            c.create_oval(sx - 6 * scale, sy + 2 * scale + bob, sx - 2 * scale, sy + 6 * scale + bob, fill="#76ff03")
            c.create_oval(sx + 2 * scale, sy + 2 * scale + bob, sx + 6 * scale, sy + 6 * scale + bob, fill="#76ff03")
        elif st == "boss_tree":
            c.create_rectangle(sx - 24 * scale, sy - 26 * scale + bob, sx + 24 * scale, sy + 26 * scale + bob, fill="#4e342e", outline="#1f120d", width=3)
            c.create_oval(sx - 44 * scale, sy - 64 * scale + bob, sx + 44 * scale, sy - 8 * scale + bob, fill=prim, outline="#162e18", width=3)
            c.create_oval(sx - 30 * scale, sy - 74 * scale + bob, sx + 30 * scale, sy - 24 * scale + bob, fill=acc, outline="")
            c.create_oval(sx - 14 * scale, sy - 14 * scale + bob, sx - 4 * scale, sy - 4 * scale + bob, fill="#ccff90")
            c.create_oval(sx + 4 * scale, sy - 14 * scale + bob, sx + 14 * scale, sy - 4 * scale + bob, fill="#ccff90")
        elif st in ("wraith", "boss_mist"):
            s = 1.35 if st == "boss_mist" else 1.0
            c.create_polygon(sx - 22 * s * scale, sy + 22 * s * scale + bob, sx - 16 * s * scale, sy - 28 * s * scale + bob,
                             sx, sy - 42 * s * scale + bob, sx + 16 * s * scale, sy - 28 * s * scale + bob,
                             sx + 22 * s * scale, sy + 22 * s * scale + bob, sx, sy + 12 * s * scale + bob,
                             fill=prim, outline=acc, width=2)
            c.create_oval(sx - 9 * s * scale, sy - 20 * s * scale + bob, sx - 3 * s * scale, sy - 13 * s * scale + bob, fill=acc)
            c.create_oval(sx + 3 * s * scale, sy - 20 * s * scale + bob, sx + 9 * s * scale, sy - 13 * s * scale + bob, fill=acc)
            if st == "boss_mist":
                c.create_polygon(sx - 16 * scale, sy - 40 * scale + bob, sx, sy - 62 * scale + bob, sx + 16 * scale, sy - 40 * scale + bob,
                                 fill=acc, outline="#ffffff", width=2)
        elif st == "golem":
            c.create_rectangle(sx - 24 * scale, sy - 26 * scale + bob, sx + 24 * scale, sy + 22 * scale + bob, fill=prim, outline="#263238", width=3)
            c.create_rectangle(sx - 14 * scale, sy - 44 * scale + bob, sx + 14 * scale, sy - 22 * scale + bob, fill=prim, outline="#263238", width=2)
            c.create_line(sx - 12 * scale, sy - 10 * scale + bob, sx + 12 * scale, sy + 8 * scale + bob, fill=acc, width=3)
            c.create_oval(sx - 8 * scale, sy - 36 * scale + bob, sx - 2 * scale, sy - 30 * scale + bob, fill=acc)
            c.create_oval(sx + 2 * scale, sy - 36 * scale + bob, sx + 8 * scale, sy - 30 * scale + bob, fill=acc)
        elif st in ("witch", "cultist", "mage"):
            c.create_polygon(sx - 18 * scale, sy + 22 * scale + bob, sx - 12 * scale, sy - 18 * scale + bob,
                             sx + 12 * scale, sy - 18 * scale + bob, sx + 18 * scale, sy + 22 * scale + bob,
                             fill=prim, outline=acc, width=2)
            c.create_oval(sx - 11 * scale, sy - 36 * scale + bob, sx + 11 * scale, sy - 14 * scale + bob, fill="#d7ccc8", outline="#212121")
            c.create_polygon(sx - 20 * scale, sy - 32 * scale + bob, sx, sy - 58 * scale + bob, sx + 20 * scale, sy - 32 * scale + bob,
                             fill=prim, outline=acc, width=2)
            c.create_oval(sx - 6 * scale, sy - 27 * scale + bob, sx - 2 * scale, sy - 23 * scale + bob, fill=acc)
            c.create_oval(sx + 2 * scale, sy - 27 * scale + bob, sx + 6 * scale, sy - 23 * scale + bob, fill=acc)
        elif st == "elemental":
            c.create_polygon(sx, sy - 42 * scale + bob, sx - 26 * scale, sy + 14 * scale + bob,
                             sx, sy + 26 * scale + bob, sx + 26 * scale, sy + 14 * scale + bob,
                             fill=prim, outline=acc, width=3)
            c.create_polygon(sx, sy - 26 * scale + bob, sx - 14 * scale, sy + 8 * scale + bob,
                             sx + 14 * scale, sy + 8 * scale + bob, fill=acc, outline="")
            c.create_oval(sx - 8 * scale, sy - 14 * scale + bob, sx - 3 * scale, sy - 9 * scale + bob, fill="#ffffff")
            c.create_oval(sx + 3 * scale, sy - 14 * scale + bob, sx + 8 * scale, sy - 9 * scale + bob, fill="#ffffff")
        elif st == "boss_dragon":
            # Kanatlar
            wing_flap = math.sin(t * 5) * 10 * scale
            c.create_polygon(sx - 12 * scale, sy - 16 * scale + bob, sx - 64 * scale, sy - 48 * scale + wing_flap,
                             sx - 50 * scale, sy + 12 * scale + bob, fill="#4e140c", outline=acc, width=2)
            c.create_polygon(sx + 12 * scale, sy - 16 * scale + bob, sx + 64 * scale, sy - 48 * scale + wing_flap,
                             sx + 50 * scale, sy + 12 * scale + bob, fill="#4e140c", outline=acc, width=2)
            # Gövde ve ejder başı
            c.create_oval(sx - 26 * scale, sy - 28 * scale + bob, sx + 26 * scale, sy + 26 * scale + bob, fill=prim, outline=acc, width=3)
            c.create_polygon(sx - 18 * scale, sy - 48 * scale + bob, sx, sy - 24 * scale + bob, sx + 18 * scale, sy - 48 * scale + bob, fill=acc, outline="")
            c.create_oval(sx - 11 * scale, sy - 20 * scale + bob, sx - 4 * scale, sy - 12 * scale + bob, fill="#fff176")
            c.create_oval(sx + 4 * scale, sy - 20 * scale + bob, sx + 11 * scale, sy - 12 * scale + bob, fill="#fff176")
        elif st == "boss_malakor":
            # Hikayeleri Yutan Kral Malakor
            cloak_col = "#1a082b" if phase == 1 else "#4a001f"
            crown_col = "#ffd54f" if phase == 1 else "#ff1744"
            if hit_flash > 0:
                cloak_col = crown_col = "#ffffff"
            c.create_polygon(sx - 36 * scale, sy + 30 * scale + bob, sx - 24 * scale, sy - 34 * scale + bob,
                             sx + 24 * scale, sy - 34 * scale + bob, sx + 36 * scale, sy + 30 * scale + bob,
                             fill=cloak_col, outline=crown_col, width=3)
            # Göğüs mühür rünü
            c.create_polygon(sx, sy - 14 * scale + bob, sx + 12 * scale, sy + 4 * scale + bob,
                             sx, sy + 20 * scale + bob, sx - 12 * scale, sy + 4 * scale + bob,
                             fill="#7c4dff" if phase == 1 else "#ff5252", outline=crown_col, width=2)
            # Kafa & Taç
            c.create_oval(sx - 18 * scale, sy - 58 * scale + bob, sx + 18 * scale, sy - 24 * scale + bob,
                          fill="#12081c" if hit_flash <= 0 else "#ffffff", outline=crown_col, width=2)
            c.create_polygon(sx - 20 * scale, sy - 52 * scale + bob, sx - 16 * scale, sy - 76 * scale + bob,
                             sx - 6 * scale, sy - 58 * scale + bob, sx, sy - 82 * scale + bob,
                             sx + 6 * scale, sy - 58 * scale + bob, sx + 16 * scale, sy - 76 * scale + bob,
                             sx + 20 * scale, sy - 52 * scale + bob, fill=crown_col, outline="#ffffff", width=1)
            eye_col = "#e040fb" if phase == 1 else "#ffea00"
            c.create_oval(sx - 10 * scale, sy - 44 * scale + bob, sx - 3 * scale, sy - 38 * scale + bob, fill=eye_col)
            c.create_oval(sx + 3 * scale, sy - 44 * scale + bob, sx + 10 * scale, sy - 38 * scale + bob, fill=eye_col)
        else:
            # Zırhlı şövalyeler & gardiyanlar
            c.create_rectangle(sx - 18 * scale, sy - 20 * scale + bob, sx + 18 * scale, sy + 22 * scale + bob, fill=prim, outline=acc, width=2)
            c.create_oval(sx - 14 * scale, sy - 42 * scale + bob, sx + 14 * scale, sy - 16 * scale + bob, fill=prim, outline=acc, width=2)
            c.create_line(sx - 8 * scale, sy - 29 * scale + bob, sx + 8 * scale, sy - 29 * scale + bob, fill=acc, width=3)
            # Kılıç
            c.create_line(sx + 22 * scale, sy + 14 * scale + bob, sx + 28 * scale, sy - 34 * scale + bob, fill="#cfd8dc", width=max(2, int(4 * scale)))

    @staticmethod
    def draw_card(c: tk.Canvas, card_inst: CardInstance, x: float, y: float, w: float = 136, h: float = 192,
                  hovered: bool = False, playable: bool = True, selected: bool = False):
        cdef = CARD_DB[card_inst.card_id]
        bg, border, dark = CARD_TYPE_COLORS[cdef.card_type]
        rar_col = RARITY_COLORS[cdef.rarity]
        x1, y1, x2, y2 = x - w / 2, y - h / 2, x + w / 2, y + h / 2

        if hovered or selected:
            c.create_rectangle(x1 - 5, y1 - 5, x2 + 5, y2 + 5, fill="", outline="#ffe082" if playable else "#ff5252", width=4)

        # Kart gölgesi ve gövdesi
        c.create_rectangle(x1 + 4, y1 + 6, x2 + 4, y2 + 6, fill="#0c0a12", outline="")
        c.create_rectangle(x1, y1, x2, y2, fill=bg if playable else dark, outline=rar_col if hovered else border, width=3)
        c.create_rectangle(x1 + 5, y1 + 5, x2 - 5, y2 - 5, fill=dark, outline=border, width=1)

        # Sanat kutusu
        art_y1, art_y2 = y1 + 30, y1 + 98
        c.create_rectangle(x1 + 10, art_y1, x2 - 10, art_y2, fill="#191626", outline=border, width=1)
        ArtRenderer._draw_card_art(c, cdef.icon, x, (art_y1 + art_y2) / 2, border, rar_col)

        # İsim şeridi
        name_txt = cdef.name + ("+" if card_inst.upgraded else "")
        name_col = "#a5ff9c" if card_inst.upgraded else "#ffffff"
        c.create_rectangle(x1 + 8, y1 + 7, x2 - 8, y1 + 27, fill=bg, outline="")
        c.create_text(x + 6, y1 + 17, text=name_txt, fill=name_col, font=(UI_FONT, 8, "bold"), width=w - 30)

        # Maliyet Küresi (sol üst)
        c.create_oval(x1 - 6, y1 - 6, x1 + 22, y1 + 22, fill="#1e88e5" if playable else "#455a64", outline="#ffd54f", width=2)
        c.create_text(x1 + 8, y1 + 8, text="✕" if cdef.unplayable else str(cdef.cost),
                      fill="#ffffff", font=(UI_FONT, 10, "bold"))

        # Tür & Nadirlik bandı
        c.create_rectangle(x1 + 12, art_y2 + 4, x2 - 12, art_y2 + 20, fill=bg, outline="")
        c.create_text(x, art_y2 + 12, text=f"{cdef.card_type.value} • {cdef.rarity.value}",
                      fill=rar_col, font=(UI_FONT, 7, "bold"))

        # Açıklama
        desc = cdef.upgraded_desc if card_inst.upgraded else cdef.desc
        c.create_text(x, art_y2 + 54, text=desc, fill="#eceff1", font=(UI_FONT, 8), width=w - 22, justify=tk.CENTER)

    @staticmethod
    def _draw_card_art(c: tk.Canvas, icon: str, cx: float, cy: float, col: str, accent: str):
        if icon in ("sword", "dagger", "axe", "crown_sword", "shield_sword"):
            c.create_line(cx - 18, cy + 20, cx + 18, cy - 20, fill="#eceff1", width=5)
            c.create_line(cx - 14, cy + 8, cx - 2, cy + 20, fill="#ffd54f", width=4)
            c.create_oval(cx - 22, cy + 16, cx - 14, cy + 24, fill=accent, outline="")
            if icon == "crown_sword":
                c.create_polygon(cx - 12, cy - 12, cx - 8, cy - 26, cx, cy - 18, cx + 8, cy - 26, cx + 12, cy - 12, fill="#ffd54f")
        elif icon in ("shield", "tower_shield", "mirror", "briar", "sanctuary", "wings"):
            c.create_polygon(cx, cy - 24, cx + 22, cy - 14, cx + 16, cy + 12, cx, cy + 24, cx - 16, cy + 12, cx - 22, cy - 14,
                             fill=col, outline="#e1f5fe", width=2)
            c.create_oval(cx - 7, cy - 7, cx + 7, cy + 7, fill=accent, outline="")
        elif icon in ("fire", "flame", "meteor", "phoenix"):
            c.create_oval(cx - 18, cy - 10, cx + 18, cy + 22, fill="#ff5722", outline="")
            c.create_polygon(cx - 16, cy + 4, cx, cy - 26, cx + 16, cy + 4, fill="#ff9800", outline="")
            c.create_polygon(cx - 8, cy + 8, cx, cy - 14, cx + 8, cy + 8, fill="#fff176", outline="")
        elif icon in ("poison", "cloud", "scythe"):
            for dx, dy, r in [(-10, 4, 12), (10, 4, 12), (0, -8, 14)]:
                c.create_oval(cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r, fill="#66bb6a", outline="#1b5e20")
            c.create_oval(cx - 5, cy - 2, cx + 5, cy + 8, fill="#ccff90", outline="")
        elif icon == "frost":
            for ang in range(0, 180, 45):
                rad = math.radians(ang)
                c.create_line(cx - math.cos(rad) * 22, cy - math.sin(rad) * 22,
                              cx + math.cos(rad) * 22, cy + math.sin(rad) * 22, fill="#80deea", width=3)
            c.create_oval(cx - 6, cy - 6, cx + 6, cy + 6, fill="#ffffff", outline="#4fc3f7")
        elif icon in ("book", "ink", "hourglass", "star", "crown", "flower", "leaf", "moon", "potion"):
            c.create_oval(cx - 20, cy - 20, cx + 20, cy + 20, fill=col, outline=accent, width=2)
            c.create_polygon(cx, cy - 16, cx + 5, cy - 4, cx + 16, cy, cx + 5, cy + 4,
                             cx, cy + 16, cx - 5, cy + 4, cx - 16, cy, cx - 5, cy - 4,
                             fill="#fff59d", outline="")
        else:
            c.create_oval(cx - 18, cy - 18, cx + 18, cy + 18, fill=col, outline=accent, width=2)
            c.create_line(cx - 12, cy - 12, cx + 12, cy + 12, fill="#ffffff", width=3)
            c.create_line(cx + 12, cy - 12, cx - 12, cy + 12, fill="#ffffff", width=3)


# =============================================================================
# BÖLÜM 6: OYUNCU DURUMU, KAYIT/YÜKLEME VE SIRA TABANLI KART SAVAŞ MOTORU
# =============================================================================

class PlayerState:
    def __init__(self):
        self._uid_counter = 1
        self.reset_new_game()

    def next_uid(self) -> int:
        self._uid_counter += 1
        return self._uid_counter

    def reset_new_game(self):
        self._uid_counter = 1
        self.name = "Masal Gezgini"
        self.level = 1
        self.xp = 0
        self.xp_next = 80
        self.base_max_hp = 72
        self.hp = 72
        self.gold = 65
        self.stage = 1
        self.x, self.y = STAGE_START_POS[1]
        self.facing = "down"
        self.unlocked_stages = [1]
        self.relics: List[str] = []
        self.potions: Dict[str, int] = {"heal_potion": 2, "shield_potion": 1}
        self.opened_loots: List[str] = []
        self.defeated_bosses: List[str] = []
        # Görev durumları: quest_id -> {"status": "active"|"ready"|"completed", "progress": int}
        self.quests: Dict[str, Dict[str, Any]] = {}
        self.talked_npcs: List[str] = []
        self.ending_seen = False

        # Başlangıç Aktif Destesi (12 kart: dengeli ve keyifli)
        starter_ids = [
            "strike", "strike", "strike", "strike",
            "defend", "defend", "defend", "defend",
            "quick_slash", "ember_strike", "venom_blade", "arcane_page"
        ]
        self.active_deck: List[CardInstance] = [CardInstance(cid, False, self.next_uid()) for cid in starter_ids]
        self.collection: List[CardInstance] = []

    @property
    def max_hp(self) -> int:
        bonus = sum(RELIC_DB[r].max_hp_bonus for r in self.relics if r in RELIC_DB)
        return self.base_max_hp + bonus

    @property
    def max_energy(self) -> int:
        bonus = sum(RELIC_DB[r].max_energy_bonus for r in self.relics if r in RELIC_DB)
        return 3 + bonus

    def add_card(self, card_id: str, upgraded: bool = False) -> bool:
        """Aktif deste < 20 ise desteye, değilse koleksiyona ekler."""
        if card_id not in CARD_DB:
            return False
        inst = CardInstance(card_id, upgraded, self.next_uid())
        if len(self.active_deck) < 20:
            self.active_deck.append(inst)
            return True
        self.collection.append(inst)
        return False

    def add_relic(self, relic_id: str) -> bool:
        if relic_id in RELIC_DB and relic_id not in self.relics:
            self.relics.append(relic_id)
            if RELIC_DB[relic_id].max_hp_bonus > 0:
                self.hp = min(self.max_hp, self.hp + RELIC_DB[relic_id].max_hp_bonus)
            return True
        return False

    def add_potion(self, potion_id: str, count: int = 1):
        if potion_id in POTION_DB:
            self.potions[potion_id] = self.potions.get(potion_id, 0) + count

    def heal(self, amount: int) -> int:
        old = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - old

    def gain_xp(self, amount: int) -> bool:
        self.xp += amount
        leveled = False
        while self.xp >= self.xp_next:
            self.xp -= self.xp_next
            self.level += 1
            self.xp_next = int(self.xp_next * 1.45) + 25
            self.base_max_hp += 10
            self.hp = self.max_hp
            leveled = True
        return leveled

    def accept_quest(self, quest_id: str):
        if quest_id in QUEST_DB and quest_id not in self.quests:
            q = QUEST_DB[quest_id]
            init_prog = 0
            # Eğer hedef zaten yapılmışsa (ör. boss yenilmiş veya NPC ile konuşulmuş)
            if q.objective_type == "boss" and q.target_id in self.defeated_bosses:
                init_prog = q.target_count
            elif q.objective_type == "talk" and q.target_id in self.talked_npcs:
                init_prog = q.target_count
            status = "ready" if init_prog >= q.target_count else "active"
            self.quests[quest_id] = {"status": status, "progress": init_prog}

    def update_quest_progress(self, obj_type: str, target_id: str, amount: int = 1) -> List[str]:
        """İlerleme kaydedilen ve yeni hazır hale gelen görev başlıklarını döndürür."""
        newly_ready = []
        for qid, qdata in self.quests.items():
            if qdata["status"] != "active":
                continue
            qdef = QUEST_DB[qid]
            if qdef.objective_type == obj_type and qdef.target_id == target_id:
                qdata["progress"] = min(qdef.target_count, qdata["progress"] + amount)
                if qdata["progress"] >= qdef.target_count:
                    qdata["status"] = "ready"
                    newly_ready.append(qdef.title)
        return newly_ready

    def complete_quest(self, quest_id: str) -> Optional[QuestDef]:
        if quest_id not in self.quests or self.quests[quest_id]["status"] != "ready":
            return None
        q = QUEST_DB[quest_id]
        self.quests[quest_id]["status"] = "completed"
        self.gold += q.reward_gold
        self.gain_xp(q.reward_xp)
        if q.reward_card:
            self.add_card(q.reward_card)
        if q.reward_relic:
            self.add_relic(q.reward_relic)
        if q.unlocks_stage and q.unlocks_stage not in self.unlocked_stages:
            self.unlocked_stages.append(q.unlocks_stage)
            self.unlocked_stages.sort()
        return q

    def to_dict(self) -> dict:
        return {
            "level": self.level,
            "xp": self.xp,
            "xp_next": self.xp_next,
            "base_max_hp": self.base_max_hp,
            "hp": self.hp,
            "gold": self.gold,
            "stage": self.stage,
            "x": self.x,
            "y": self.y,
            "unlocked_stages": self.unlocked_stages,
            "relics": self.relics,
            "potions": self.potions,
            "opened_loots": self.opened_loots,
            "defeated_bosses": self.defeated_bosses,
            "quests": self.quests,
            "talked_npcs": self.talked_npcs,
            "ending_seen": self.ending_seen,
            "active_deck": [c.to_dict() for c in self.active_deck],
            "collection": [c.to_dict() for c in self.collection],
        }

    def load_dict(self, data: dict):
        self.reset_new_game()
        self.level = data.get("level", 1)
        self.xp = data.get("xp", 0)
        self.xp_next = data.get("xp_next", 80)
        self.base_max_hp = data.get("base_max_hp", 72)
        self.hp = min(self.max_hp, data.get("hp", 72))
        self.gold = data.get("gold", 65)
        self.stage = data.get("stage", 1)
        self.x = float(data.get("x", STAGE_START_POS[self.stage][0]))
        self.y = float(data.get("y", STAGE_START_POS[self.stage][1]))
        self.unlocked_stages = data.get("unlocked_stages", [1])
        self.relics = [r for r in data.get("relics", []) if r in RELIC_DB]
        self.potions = {k: v for k, v in data.get("potions", {}).items() if k in POTION_DB and v > 0}
        self.opened_loots = data.get("opened_loots", [])
        self.defeated_bosses = data.get("defeated_bosses", [])
        self.quests = data.get("quests", {})
        self.talked_npcs = data.get("talked_npcs", [])
        self.ending_seen = data.get("ending_seen", False)
        deck_raw = data.get("active_deck", [])
        if deck_raw:
            self.active_deck = [
                CardInstance(d["card_id"], d.get("upgraded", False), self.next_uid())
                for d in deck_raw if d.get("card_id") in CARD_DB
            ]
        self.collection = [
            CardInstance(d["card_id"], d.get("upgraded", False), self.next_uid())
            for d in data.get("collection", []) if d.get("card_id") in CARD_DB
        ]
        self.hp = min(self.max_hp, max(1, self.hp))


@dataclass
class FlyingCardFX:
    card_inst: CardInstance
    sx: float
    sy: float
    tx: float
    ty: float
    progress: float = 0.0
    duration: float = 0.24


class CombatEngine:
    """Sıra tabanlı kart destesi savaş motoru, AI ve görsel efekt yöneticisi."""

    def __init__(self, player: PlayerState):
        self.player = player
        self.active = False
        self.enemies: List[CombatEnemy] = []
        self.selected_enemy_idx = 0
        self.source_spawn_id: Optional[str] = None
        self.is_boss_fight = False

        self.energy = 3
        self.max_energy = 3
        self.player_block = 0
        self.player_display_hp = float(player.hp)
        self.player_statuses: Dict[str, int] = {}
        self.player_hit_flash = 0.0
        self.player_recoil_x = 0.0

        self.draw_pile: List[CardInstance] = []
        self.hand: List[CardInstance] = []
        self.discard_pile: List[CardInstance] = []
        self.exhaust_pile: List[CardInstance] = []

        self.turn_number = 1
        self.phase = "player"  # "player", "enemy_wait", "victory", "defeat"
        self.enemy_action_timer = 0.0
        self.enemy_action_index = 0
        self.hovered_card_idx = -1
        self.pile_viewer: Optional[str] = None  # "draw" veya "discard"

        self.banner_text = ""
        self.banner_timer = 0.0
        self.floating_texts: List[FloatingText] = []
        self.particles: List[Particle] = []
        self.flying_fx: List[FlyingCardFX] = []
        self.shake_callback = None

        # Zafer ödülü verileri
        self.reward_gold = 0
        self.reward_xp = 0
        self.reward_cards: List[CardInstance] = []
        self.leveled_up = False
        self.defeated_enemy_ids: List[str] = []

    def start_combat(self, enemy_ids: List[str], spawn_id: Optional[str] = None, is_boss: bool = False):
        self.active = True
        self.source_spawn_id = spawn_id
        self.is_boss_fight = is_boss
        self.enemies = []
        self.defeated_enemy_ids = []
        self.floating_texts.clear()
        self.particles.clear()
        self.flying_fx.clear()
        self.pile_viewer = None

        count = len(enemy_ids)
        for idx, eid in enumerate(enemy_ids):
            edef = ENEMY_DB[eid]
            ex = 870.0 if count == 1 else (760.0 + idx * 230.0)
            ey = 305.0 if count == 1 else (290.0 + (idx % 2) * 35.0)
            ce = CombatEnemy(
                enemy_def=edef,
                hp=edef.max_hp,
                max_hp=edef.max_hp,
                display_hp=float(edef.max_hp),
                x=ex,
                y=ey,
                anim_offset=idx * 1.4,
            )
            self._set_next_intent(ce)
            self.enemies.append(ce)

        self.selected_enemy_idx = 0
        self.max_energy = self.player.max_energy
        self.energy = self.max_energy
        self.player_block = 0
        self.player_display_hp = float(self.player.hp)
        self.player_statuses = {}
        self.player_hit_flash = 0.0
        self.player_recoil_x = 0.0
        self.turn_number = 1
        self.phase = "player"

        # Yadigar başlangıç etkileri
        start_draw_bonus = 0
        for rid in self.player.relics:
            r = RELIC_DB[rid]
            if r.start_block > 0:
                self.player_block += r.start_block
            if r.start_strength > 0:
                self.player_statuses["strength"] = self.player_statuses.get("strength", 0) + r.start_strength
            start_draw_bonus += r.start_draw

        # Deste kopyala ve karıştır
        self.draw_pile = [CardInstance(c.card_id, c.upgraded, c.uid) for c in self.player.active_deck]
        random.shuffle(self.draw_pile)
        self.hand = []
        self.discard_pile = []
        self.exhaust_pile = []

        self.draw_cards(5 + start_draw_bonus)
        self.show_banner("SAVAŞ BAŞLADI! — 1. TUR", 1.5)

    def show_banner(self, text: str, duration: float = 1.6):
        self.banner_text = text
        self.banner_timer = duration

    def add_float_text(self, x: float, y: float, text: str, color: str, size: int = 18):
        self.floating_texts.append(FloatingText(x + random.uniform(-16, 16), y, text, color, size=size))

    def spawn_burst(self, x: float, y: float, colors: List[str], count: int = 18, speed: float = 160.0):
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(speed * 0.35, speed)
            self.particles.append(Particle(
                x, y, math.cos(ang) * spd, math.sin(ang) * spd - 35,
                life=random.uniform(0.35, 0.75), max_life=0.75,
                size=random.uniform(3, 7), color=random.choice(colors), kind="spark"
            ))

    def _set_next_intent(self, enemy: CombatEnemy):
        pool = enemy.enemy_def.phase2_intents if (enemy.phase == 2 and enemy.enemy_def.phase2_intents) else enemy.enemy_def.intents
        enemy.current_intent = pool[enemy.intent_idx % len(pool)]
        enemy.intent_idx += 1

    def draw_cards(self, count: int):
        for _ in range(count):
            if len(self.hand) >= 9:
                break
            if not self.draw_pile:
                if not self.discard_pile:
                    break
                self.draw_pile = self.discard_pile[:]
                self.discard_pile.clear()
                random.shuffle(self.draw_pile)
            self.hand.append(self.draw_pile.pop())

    def get_alive_enemies(self) -> List[CombatEnemy]:
        return [e for e in self.enemies if e.hp > 0]

    def ensure_valid_target(self):
        alive_idxs = [i for i, e in enumerate(self.enemies) if e.hp > 0]
        if not alive_idxs:
            return
        if self.selected_enemy_idx not in alive_idxs:
            self.selected_enemy_idx = alive_idxs[0]

    def can_play_card(self, hand_idx: int) -> bool:
        if self.phase != "player" or not (0 <= hand_idx < len(self.hand)):
            return False
        cdef = CARD_DB[self.hand[hand_idx].card_id]
        if cdef.unplayable:
            return False
        return self.energy >= cdef.cost

    def play_card(self, hand_idx: int, start_xy: Tuple[float, float] = (640, 620)) -> bool:
        if not self.can_play_card(hand_idx):
            return False
        self.ensure_valid_target()
        alive = self.get_alive_enemies()
        if not alive:
            return False

        card_inst = self.hand.pop(hand_idx)
        cdef = CARD_DB[card_inst.card_id]
        up = card_inst.upgraded
        self.energy -= cdef.cost

        target = self.enemies[self.selected_enemy_idx]
        targets = alive if cdef.aoe else [target]

        # Uçan kart görsel efekti
        tx = target.x if cdef.card_type == CardType.ATTACK or cdef.poison > 0 or cdef.burn > 0 else 280.0
        ty = target.y if cdef.card_type == CardType.ATTACK or cdef.poison > 0 or cdef.burn > 0 else 320.0
        self.flying_fx.append(FlyingCardFX(card_inst, start_xy[0], start_xy[1], tx, ty))

        # Kendi canını harcama (Kan Mürekkebi)
        if cdef.self_damage > 0:
            self.player.hp = max(1, self.player.hp - cdef.self_damage)
            self.add_float_text(280, 260, f"-{cdef.self_damage} Can", "#ff5252")

        # Saldırı hasarı
        dmg_base = cdef.upgraded_damage if up else cdef.damage
        if dmg_base > 0:
            str_bonus = self.player_statuses.get("strength", 0)
            weak_mult = 0.75 if self.player_statuses.get("weak", 0) > 0 else 1.0
            total_lifesteal = 0
            for t_enemy in targets:
                vuln_mult = 1.5 if t_enemy.statuses.get("vulnerable", 0) > 0 else 1.0
                for _ in range(cdef.hits):
                    if t_enemy.hp <= 0:
                        break
                    raw = int(max(1, (dmg_base + str_bonus) * weak_mult * vuln_mult))
                    dealt = self._damage_enemy(t_enemy, raw)
                    total_lifesteal += dealt
            if cdef.lifesteal and total_lifesteal > 0:
                healed = self.player.heal(total_lifesteal)
                if healed > 0:
                    self.add_float_text(280, 250, f"+{healed} Can", "#69f0ae")

        # Kalkan & Kalkan Katlama
        blk = cdef.upgraded_block if up else cdef.block
        if blk > 0:
            self.player_block += blk
            self.add_float_text(280, 270, f"+{blk} Kalkan", "#4fc3f7")
            self.spawn_burst(280, 310, ["#4fc3f7", "#b3e5fc", "#ffffff"], 12, 110)
        if cdef.double_block and self.player_block > 0:
            gain = self.player_block
            self.player_block *= 2
            self.add_float_text(280, 240, f"KALKAN x2 (+{gain})", "#80d8ff", size=20)
            self.spawn_burst(280, 310, ["#80d8ff", "#ffffff"], 18, 130)

        # İyileşme
        heal_v = cdef.upgraded_heal if up else cdef.heal
        if heal_v > 0:
            healed = self.player.heal(heal_v)
            self.add_float_text(280, 255, f"+{healed} Can", "#69f0ae")
            self.spawn_burst(280, 310, ["#69f0ae", "#b9f6ca"], 14, 100)

        # Enerji
        en_v = cdef.upgraded_energy_gain if up else cdef.energy_gain
        if en_v > 0:
            self.energy += en_v
            self.add_float_text(280, 235, f"+{en_v} Enerji", "#ffd54f")

        # Oyuncu buffları
        str_v = cdef.upgraded_strength if up else cdef.strength
        if str_v > 0:
            self.player_statuses["strength"] = self.player_statuses.get("strength", 0) + str_v
            self.add_float_text(280, 245, f"+{str_v} Güç", "#ffab40")
        reg_v = cdef.upgraded_regen if up else cdef.regen
        if reg_v > 0:
            self.player_statuses["regen"] = self.player_statuses.get("regen", 0) + reg_v
            self.add_float_text(280, 230, f"+{reg_v} Yenilenme", "#81c784")
        th_v = cdef.upgraded_thorns if up else cdef.thorns
        if th_v > 0:
            self.player_statuses["thorns"] = self.player_statuses.get("thorns", 0) + th_v
            self.add_float_text(280, 230, f"+{th_v} Diken", "#aed581")

        # Düşman debuffları
        poison_bonus = sum(RELIC_DB[r].poison_bonus for r in self.player.relics if r in RELIC_DB)
        burn_bonus = sum(RELIC_DB[r].burn_bonus for r in self.player.relics if r in RELIC_DB)
        pois_v = (cdef.upgraded_poison if up else cdef.poison)
        burn_v = (cdef.upgraded_burn if up else cdef.burn)
        vuln_v = (cdef.upgraded_vulnerable if up else cdef.vulnerable)
        weak_v = (cdef.upgraded_weak if up else cdef.weak)

        for t_enemy in targets:
            if t_enemy.hp <= 0:
                continue
            if pois_v > 0:
                tot = pois_v + poison_bonus
                t_enemy.statuses["poison"] = t_enemy.statuses.get("poison", 0) + tot
                self.add_float_text(t_enemy.x, t_enemy.y - 50, f"+{tot} Zehir", "#76ff03")
                self.spawn_burst(t_enemy.x, t_enemy.y, ["#76ff03", "#4caf50"], 14, 120)
            if burn_v > 0:
                tot = burn_v + burn_bonus
                t_enemy.statuses["burn"] = t_enemy.statuses.get("burn", 0) + tot
                self.add_float_text(t_enemy.x, t_enemy.y - 50, f"+{tot} Yanma", "#ff9100")
                self.spawn_burst(t_enemy.x, t_enemy.y, ["#ff5722", "#ffd54f"], 16, 140)
            if vuln_v > 0:
                t_enemy.statuses["vulnerable"] = t_enemy.statuses.get("vulnerable", 0) + vuln_v
                self.add_float_text(t_enemy.x, t_enemy.y - 36, f"Savunmasız ({vuln_v})", "#ff8a65")
            if weak_v > 0:
                t_enemy.statuses["weak"] = t_enemy.statuses.get("weak", 0) + weak_v
                self.add_float_text(t_enemy.x, t_enemy.y - 36, f"Zayıflık ({weak_v})", "#ce93d8")
            if cdef.freeze:
                t_enemy.statuses["freeze"] = 1
                self.add_float_text(t_enemy.x, t_enemy.y - 60, "❄ DONDU!", "#80deea", size=20)
                self.spawn_burst(t_enemy.x, t_enemy.y, ["#80deea", "#ffffff", "#4fc3f7"], 22, 160)

        # Kart çek
        drw = cdef.upgraded_draw if up else cdef.draw
        if drw > 0:
            self.draw_cards(drw)

        # Atık veya Tükenme destesine gönder
        if cdef.exhaust:
            self.exhaust_pile.append(card_inst)
        else:
            self.discard_pile.append(card_inst)

        self._check_boss_phase2()
        self._check_combat_end()
        return True

    def use_potion(self, potion_id: str) -> bool:
        if self.phase != "player" or self.player.potions.get(potion_id, 0) <= 0:
            return False
        p = POTION_DB[potion_id]
        self.player.potions[potion_id] -= 1
        if self.player.potions[potion_id] <= 0:
            del self.player.potions[potion_id]

        if p.heal > 0:
            h = self.player.heal(p.heal)
            self.add_float_text(280, 260, f"+{h} Can", "#69f0ae", size=20)
            self.spawn_burst(280, 310, ["#69f0ae", "#ffffff"], 18, 120)
        if p.block > 0:
            self.player_block += p.block
            self.add_float_text(280, 260, f"+{p.block} Kalkan", "#4fc3f7", size=20)
        if p.energy > 0:
            self.energy += p.energy
            self.add_float_text(280, 260, f"+{p.energy} Enerji", "#ffd54f", size=20)
        if p.damage_all > 0:
            for e in self.get_alive_enemies():
                self._damage_enemy(e, p.damage_all)
                self.spawn_burst(e.x, e.y, ["#ff5722", "#ffd54f"], 20, 170)
            self._check_boss_phase2()
            self._check_combat_end()
        return True

    def _damage_enemy(self, enemy: CombatEnemy, amount: int) -> int:
        blocked = min(enemy.block, amount)
        enemy.block -= blocked
        hp_dmg = amount - blocked
        enemy.hp = max(0, enemy.hp - hp_dmg)
        enemy.hit_flash = 0.14
        enemy.recoil_x = 18.0
        if self.shake_callback:
            self.shake_callback(7.0 if hp_dmg >= 12 else 4.0)
        if hp_dmg > 0:
            self.add_float_text(enemy.x, enemy.y - 44, f"-{hp_dmg}", "#ff5252", size=20 if hp_dmg >= 15 else 17)
            self.spawn_burst(enemy.x, enemy.y, ["#ff5252", "#ffab40", "#ffffff"], 14, 150)
        else:
            self.add_float_text(enemy.x, enemy.y - 44, "ENGELLENDİ!", "#90caf9", size=15)
        if enemy.hp == 0 and enemy.enemy_def.enemy_id not in self.defeated_enemy_ids:
            self.defeated_enemy_ids.append(enemy.enemy_def.enemy_id)
        return hp_dmg

    def _damage_player(self, amount: int):
        blocked = min(self.player_block, amount)
        self.player_block -= blocked
        hp_dmg = amount - blocked
        if hp_dmg > 0:
            self.player.hp = max(0, self.player.hp - hp_dmg)
            self.player_hit_flash = 0.16
            self.player_recoil_x = -16.0
            if self.shake_callback:
                self.shake_callback(8.0)
            self.add_float_text(280, 260, f"-{hp_dmg}", "#ff1744", size=21)
            self.spawn_burst(280, 310, ["#ff1744", "#ff8a80"], 15, 140)
        else:
            self.add_float_text(280, 260, f"Kalkan ({blocked})", "#4fc3f7", size=16)
            self.spawn_burst(280, 310, ["#4fc3f7", "#ffffff"], 10, 100)

    def _check_boss_phase2(self):
        for e in self.enemies:
            if e.hp > 0 and e.phase == 1 and e.enemy_def.phase2_intents and e.hp <= e.max_hp * 0.5:
                e.phase = 2
                e.intent_idx = 0
                e.block += 25
                e.statuses["strength"] = e.statuses.get("strength", 0) + 3
                self._set_next_intent(e)
                self.show_banner(e.enemy_def.phase2_quote, 3.2)
                self.spawn_burst(e.x, e.y, ["#d500f9", "#ff1744", "#ffd54f"], 40, 230)
                if self.shake_callback:
                    self.shake_callback(14.0)

    def end_player_turn(self):
        if self.phase != "player":
            return
        # Eldeki lanet kartları hasar verir
        for c in list(self.hand):
            if CARD_DB[c.card_id].unplayable:
                self._damage_player(3)
                self.add_float_text(280, 225, "Lanet -3!", "#ce93d8")
        # El atık destesine gider
        self.discard_pile.extend(self.hand)
        self.hand.clear()

        if self._check_combat_end():
            return

        self.phase = "enemy_wait"
        self.enemy_action_index = 0
        self.enemy_action_timer = 0.45

    def _execute_enemy_turn_step(self):
        while self.enemy_action_index < len(self.enemies) and self.enemies[self.enemy_action_index].hp <= 0:
            self.enemy_action_index += 1

        if self.enemy_action_index >= len(self.enemies):
            # Tüm düşmanlar oynadı -> Yeni oyuncu turu
            self._start_next_player_turn()
            return

        enemy = self.enemies[self.enemy_action_index]
        self.enemy_action_index += 1
        enemy.block = 0

        # Zehir & Yanma etkileri
        if enemy.statuses.get("poison", 0) > 0:
            p = enemy.statuses["poison"]
            enemy.hp = max(0, enemy.hp - p)
            enemy.statuses["poison"] = max(0, p - 1)
            self.add_float_text(enemy.x, enemy.y - 60, f"-{p} Zehir", "#76ff03")
        if enemy.hp > 0 and enemy.statuses.get("burn", 0) > 0:
            b = enemy.statuses["burn"]
            enemy.hp = max(0, enemy.hp - b)
            enemy.statuses["burn"] = max(0, b - 2)
            self.add_float_text(enemy.x, enemy.y - 40, f"-{b} Yanma", "#ff9100")

        if enemy.hp <= 0:
            if enemy.enemy_def.enemy_id not in self.defeated_enemy_ids:
                self.defeated_enemy_ids.append(enemy.enemy_def.enemy_id)
            self._check_combat_end()
            self.enemy_action_timer = 0.35
            return

        self._check_boss_phase2()

        # Donma kontrolü
        if enemy.statuses.get("freeze", 0) > 0:
            enemy.statuses["freeze"] = 0
            self.add_float_text(enemy.x, enemy.y - 55, "Donduğu için saldıramadı!", "#80deea", size=15)
        else:
            intent = enemy.current_intent
            if intent:
                str_b = enemy.statuses.get("strength", 0)
                weak_m = 0.75 if enemy.statuses.get("weak", 0) > 0 else 1.0
                p_vuln = 1.5 if self.player_statuses.get("vulnerable", 0) > 0 else 1.0

                if intent.kind in ("attack", "multi_attack"):
                    for _ in range(intent.hits):
                        dmg = int(max(1, (intent.value + str_b) * weak_m * p_vuln))
                        self._damage_player(dmg)
                        if self.player_statuses.get("thorns", 0) > 0 and enemy.hp > 0:
                            th = self.player_statuses["thorns"]
                            self._damage_enemy(enemy, th)
                            self.add_float_text(enemy.x, enemy.y - 20, f"Diken -{th}", "#aed581", size=14)
                elif intent.kind == "defend":
                    enemy.block += intent.value
                    self.add_float_text(enemy.x, enemy.y - 50, f"+{intent.value} Kalkan", "#4fc3f7")
                    if intent.secondary > 0:
                        enemy.statuses["strength"] = enemy.statuses.get("strength", 0) + intent.secondary
                        self.add_float_text(enemy.x, enemy.y - 30, f"+{intent.secondary} Güç", "#ffab40")
                elif intent.kind == "buff":
                    enemy.statuses["strength"] = enemy.statuses.get("strength", 0) + intent.value
                    self.add_float_text(enemy.x, enemy.y - 50, f"+{intent.value} Güç!", "#ffab40")
                elif intent.kind == "debuff":
                    self.player_statuses["weak"] = self.player_statuses.get("weak", 0) + intent.value
                    self.player_statuses["vulnerable"] = self.player_statuses.get("vulnerable", 0) + 1
                    self.add_float_text(280, 240, "Zayıflatıldın!", "#ce93d8")
                elif intent.kind == "poison":
                    if intent.secondary > 0:
                        dmg = int(max(1, (intent.secondary + str_b) * weak_m * p_vuln))
                        self._damage_player(dmg)
                    self.player_statuses["poison"] = self.player_statuses.get("poison", 0) + intent.value
                    self.add_float_text(280, 235, f"+{intent.value} Zehir", "#76ff03")
                elif intent.kind == "burn":
                    if intent.secondary > 0:
                        dmg = int(max(1, (intent.secondary + str_b) * weak_m * p_vuln))
                        self._damage_player(dmg)
                    self.player_statuses["burn"] = self.player_statuses.get("burn", 0) + intent.value
                    self.add_float_text(280, 235, f"+{intent.value} Yanma", "#ff9100")
                elif intent.kind == "curse":
                    self.discard_pile.append(CardInstance("shadow_curse", False, self.player.next_uid()))
                    self.add_float_text(280, 235, "Destene Lanet Eklendi!", "#ba68c8", size=16)

        # Düşman tur sonu debuff azaltma
        for k in ("weak", "vulnerable"):
            if enemy.statuses.get(k, 0) > 0:
                enemy.statuses[k] -= 1
        self._set_next_intent(enemy)
        self._check_combat_end()
        self.enemy_action_timer = 0.5

    def _start_next_player_turn(self):
        if self._check_combat_end():
            return
        self.turn_number += 1
        self.phase = "player"
        self.player_block = 0
        self.energy = self.max_energy

        # Oyuncu tur başı etkileri (Yenilenme, Zehir, Yanma)
        if self.player_statuses.get("regen", 0) > 0:
            r = self.player_statuses["regen"]
            h = self.player.heal(r)
            self.player_statuses["regen"] = max(0, r - 1)
            if h > 0:
                self.add_float_text(280, 245, f"+{h} Yenilenme", "#69f0ae")
        if self.player_statuses.get("poison", 0) > 0:
            p = self.player_statuses["poison"]
            self.player.hp = max(0, self.player.hp - p)
            self.player_statuses["poison"] = max(0, p - 1)
            self.add_float_text(280, 265, f"-{p} Zehir", "#76ff03")
        if self.player_statuses.get("burn", 0) > 0:
            b = self.player_statuses["burn"]
            self.player.hp = max(0, self.player.hp - b)
            self.player_statuses["burn"] = max(0, b - 2)
            self.add_float_text(280, 265, f"-{b} Yanma", "#ff9100")
        for k in ("weak", "vulnerable"):
            if self.player_statuses.get(k, 0) > 0:
                self.player_statuses[k] -= 1

        if self._check_combat_end():
            return

        self.draw_cards(5)
        self.show_banner(f"SENİN TURUN — {self.turn_number}. TUR", 1.1)

    def _check_combat_end(self) -> bool:
        if self.player.hp <= 0:
            self.phase = "defeat"
            return True
        if not self.get_alive_enemies():
            self.phase = "victory"
            self._prepare_rewards()
            return True
        self.ensure_valid_target()
        return False

    def _prepare_rewards(self):
        gold_mult = 1.0 + sum(RELIC_DB[r].gold_bonus_pct for r in self.player.relics if r in RELIC_DB)
        base_gold = sum(random.randint(e.enemy_def.gold_min, e.enemy_def.gold_max) for e in self.enemies)
        self.reward_gold = int(base_gold * gold_mult)
        self.reward_xp = sum(e.enemy_def.xp for e in self.enemies)
        self.player.gold += self.reward_gold
        self.leveled_up = self.player.gain_xp(self.reward_xp)

        # Savaş sonrası yadigar şifası
        post_heal = sum(RELIC_DB[r].heal_after_combat for r in self.player.relics if r in RELIC_DB)
        if post_heal > 0:
            self.player.heal(post_heal)

        # 3 benzersiz ödül kartı üret (nadirlik aşamaya göre ölçeklenir)
        stage = self.player.stage
        pool = [c for c in CARD_DB.values() if c.card_type != CardType.CURSE and c.card_id not in ("strike", "defend")]
        weights = []
        for c in pool:
            if c.rarity == Rarity.COMMON:
                w = 45 if stage <= 2 else 22
            elif c.rarity == Rarity.RARE:
                w = 35 if stage <= 2 else 38
            elif c.rarity == Rarity.EPIC:
                w = 14 + stage * 5
            else:
                w = (8 + stage * 6) if self.is_boss_fight else (3 + stage * 3)
            weights.append(w)

        chosen_ids = []
        while len(chosen_ids) < 3 and len(chosen_ids) < len(pool):
            pick = random.choices(pool, weights=weights, k=1)[0]
            if pick.card_id not in chosen_ids:
                chosen_ids.append(pick.card_id)
        up_chance = 0.25 if self.is_boss_fight else (0.05 * stage)
        self.reward_cards = [
            CardInstance(cid, random.random() < up_chance, self.player.next_uid())
            for cid in chosen_ids
        ]

    def update(self, dt: float):
        if self.banner_timer > 0:
            self.banner_timer = max(0.0, self.banner_timer - dt)

        # Gecikmeli azalan can barı
        self.player_display_hp += (self.player.hp - self.player_display_hp) * min(1.0, dt * 6.0)
        if self.player_hit_flash > 0:
            self.player_hit_flash = max(0.0, self.player_hit_flash - dt)
        self.player_recoil_x *= max(0.0, 1.0 - dt * 12.0)

        for e in self.enemies:
            e.display_hp += (e.hp - e.display_hp) * min(1.0, dt * 5.5)
            if e.hit_flash > 0:
                e.hit_flash = max(0.0, e.hit_flash - dt)
            e.recoil_x *= max(0.0, 1.0 - dt * 12.0)

        # Uçan kartlar
        for fx in list(self.flying_fx):
            fx.progress += dt / fx.duration
            if fx.progress >= 1.0:
                self.flying_fx.remove(fx)

        # Parçacıklar ve yüzen yazılar
        for p in list(self.particles):
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.vy += 220 * dt
            p.life -= dt
            if p.life <= 0:
                self.particles.remove(p)

        for ft in list(self.floating_texts):
            ft.y -= 42 * dt
            ft.life -= dt
            if ft.life <= 0:
                self.floating_texts.remove(ft)

        # Düşman turu zamanlayıcısı
        if self.phase == "enemy_wait":
            self.enemy_action_timer -= dt
            if self.enemy_action_timer <= 0:
                self._execute_enemy_turn_step()


# =============================================================================
# BÖLÜM 7: ANA OYUN UYGULAMASI, KEŞİF MOTORU VE ARAYÜZ SİSTEMİ
# =============================================================================

class FairyTalesGame:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Fairy Tales — Büyük Masal Kitabı'nın 4 Mührü")
        self.root.geometry(f"{WINDOW_W}x{WINDOW_H}")
        self.root.resizable(False, False)
        self.root.configure(bg="#0d0b14")

        self.canvas = tk.Canvas(root, width=WINDOW_W, height=WINDOW_H, bg="#0d0b14", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.player = PlayerState()
        self.combat = CombatEngine(self.player)
        self.combat.shake_callback = self.trigger_shake

        self.state = GameState.MAIN_MENU
        self.prev_state = GameState.EXPLORE
        self.t = 0.0
        self.last_time = time.perf_counter()

        # Harita düzenleri ve düşmanlar
        self.layouts = {s: build_stage_layout(s) for s in (1, 2, 3, 4)}
        self.enemy_spawns = create_initial_enemy_spawns()

        # Kamera & efektler
        self.cam_x = self.player.x - WINDOW_W / 2
        self.cam_y = self.player.y - WINDOW_H / 2
        self.shake_mag = 0.0
        self.transition_alpha = 0.0
        self.grace_timer = 0.0

        # Keşif parçacıkları & Masal Sezisi (F)
        self.world_particles: List[Particle] = []
        self.menu_stars = [
            [random.uniform(0, WINDOW_W), random.uniform(0, WINDOW_H * 0.68),
             random.uniform(1.0, 3.2), random.uniform(0.5, 2.5)]
            for _ in range(70)
        ]
        self.sense_timer = 0.0
        self.sense_cooldown = 0.0
        self.sense_wave_radius = 0.0

        # Bildirim kuyruğu (Toast)
        self.toasts: List[List[Any]] = []  # [text, color, timer]

        # Klavye & Fare durumu
        self.keys_down = set()
        self.mouse_x = 0
        self.mouse_y = 0
        self.ui_buttons: List[Tuple[int, int, int, int, Any]] = []  # (x1,y1,x2,y2,callback)

        # Diyalog durumu
        self.dlg_npc: Optional[NPCDef] = None
        self.dlg_node_key: str = "root"
        self.dlg_text_full: str = ""
        self.dlg_text_shown: float = 0.0
        self.dlg_choices: List[DialogueChoice] = []
        self.ambient_idx_map: Dict[str, int] = {}

        # Menü filtre / sekme durumları
        self.shop_npc: Optional[NPCDef] = None
        self.shop_tab: str = "buy"  # "buy" | "upgrade"
        self.deck_filter: str = "ALL"
        self.deck_scroll: int = 0
        self.quest_tab: str = "active"  # "active" | "completed"

        self._bind_events()
        self._seed_biome_particles()
        self.game_loop()

    # -------------------------------------------------------------------------
    # GİRDİ VE OLAY BAĞLAMA
    # -------------------------------------------------------------------------
    def _bind_events(self):
        self.root.bind("<KeyPress>", self._on_key_down)
        self.root.bind("<KeyRelease>", self._on_key_up)
        self.canvas.bind("<Motion>", self._on_mouse_move)
        self.canvas.bind("<Button-1>", self._on_mouse_click)
        self.canvas.bind("<MouseWheel>", self._on_mouse_wheel)

    def _on_key_down(self, event):
        k = event.keysym.lower()
        self.keys_down.add(k)

        if self.state == GameState.EXPLORE:
            if k in ("e", "space"):
                self._try_interact()
            elif k == "f":
                self._activate_arcane_sense()
            elif k == "q":
                self.state = GameState.QUESTS
            elif k == "c":
                self.deck_scroll = 0
                self.state = GameState.DECK
            elif k == "i":
                self.state = GameState.INVENTORY
            elif k in ("m", "tab"):
                self.state = GameState.WORLD_MAP
            elif k == "h":
                self._quick_heal_explore()
            elif k == "escape":
                self.state = GameState.PAUSE

        elif self.state == GameState.DIALOGUE:
            if k in ("space", "e", "return"):
                if self.dlg_text_shown < len(self.dlg_text_full):
                    self.dlg_text_shown = float(len(self.dlg_text_full))
                elif len(self.dlg_choices) == 1:
                    self._select_dialogue_choice(0)
            elif k in ("1", "2", "3", "4"):
                idx = int(k) - 1
                if idx < len(self.dlg_choices):
                    self._select_dialogue_choice(idx)
            elif k == "escape":
                self.state = GameState.EXPLORE

        elif self.state == GameState.COMBAT:
            if self.combat.pile_viewer:
                if k in ("escape", "d", "x"):
                    self.combat.pile_viewer = None
                return
            if k in ("1", "2", "3", "4", "5", "6", "7", "8", "9"):
                idx = int(k) - 1
                if idx < len(self.combat.hand):
                    self.combat.play_card(idx)
            elif k in ("return", "space"):
                self.combat.end_player_turn()
            elif k == "d":
                self.combat.pile_viewer = "draw"
            elif k == "x":
                self.combat.pile_viewer = "discard"
            elif k == "tab":
                alive = [i for i, e in enumerate(self.combat.enemies) if e.hp > 0]
                if len(alive) > 1:
                    pos = alive.index(self.combat.selected_enemy_idx) if self.combat.selected_enemy_idx in alive else 0
                    self.combat.selected_enemy_idx = alive[(pos + 1) % len(alive)]

        elif self.state in (GameState.DECK, GameState.QUESTS, GameState.INVENTORY,
                            GameState.WORLD_MAP, GameState.SHOP, GameState.PAUSE):
            if k == "escape":
                self.state = GameState.EXPLORE
            elif k == "c" and self.state == GameState.DECK:
                self.state = GameState.EXPLORE
            elif k == "q" and self.state == GameState.QUESTS:
                self.state = GameState.EXPLORE
            elif k == "i" and self.state == GameState.INVENTORY:
                self.state = GameState.EXPLORE
            elif k in ("m", "tab") and self.state == GameState.WORLD_MAP:
                self.state = GameState.EXPLORE

        elif self.state == GameState.CONTROLS:
            if k == "escape":
                self.state = self.prev_state

        elif self.state == GameState.VICTORY_ENDING:
            if k in ("escape", "space", "return"):
                self.state = GameState.EXPLORE

    def _on_key_up(self, event):
        self.keys_down.discard(event.keysym.lower())

    def _on_mouse_move(self, event):
        self.mouse_x, self.mouse_y = event.x, event.y

    def _on_mouse_wheel(self, event):
        if self.state == GameState.DECK:
            self.deck_scroll = max(0, self.deck_scroll - (1 if event.delta > 0 else -1))

    def _on_mouse_click(self, event):
        mx, my = event.x, event.y
        # Önce kayıtlı arayüz butonlarını kontrol et (en üstten geriye doğru)
        for x1, y1, x2, y2, cb in reversed(self.ui_buttons):
            if x1 <= mx <= x2 and y1 <= my <= y2:
                cb()
                return

        if self.state == GameState.DIALOGUE:
            if self.dlg_text_shown < len(self.dlg_text_full):
                self.dlg_text_shown = float(len(self.dlg_text_full))

    # -------------------------------------------------------------------------
    # BİLDİRİM, SARSINTI, KAYIT / YÜKLEME
    # -------------------------------------------------------------------------
    def add_toast(self, text: str, color: str = "#ffe082", duration: float = 3.2):
        self.toasts.append([text, color, duration])
        if len(self.toasts) > 5:
            self.toasts.pop(0)

    def trigger_shake(self, mag: float):
        self.shake_mag = max(self.shake_mag, mag)

    def save_game(self):
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(self.player.to_dict(), f, ensure_ascii=False, indent=2)
            self.add_toast("Oyun kaydedildi! (fairy_tales_save.json)", "#80e27e")
        except Exception as exc:
            self.add_toast(f"Kayıt hatası: {exc}", "#ff5252")

    def load_game(self) -> bool:
        if not os.path.exists(SAVE_FILE):
            self.add_toast("Kayıt dosyası bulunamadı!", "#ff8a65")
            return False
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.player.load_dict(data)
            self.enemy_spawns = create_initial_enemy_spawns()
            # Yenilmiş bossları haritada pasifleştir
            for st, sp_list in self.enemy_spawns.items():
                for sp in sp_list:
                    if sp.is_boss and sp.enemy_ids[0] in self.player.defeated_bosses:
                        sp.defeated = True
            self.cam_x = self.player.x - WINDOW_W / 2
            self.cam_y = self.player.y - WINDOW_H / 2
            self._seed_biome_particles()
            self.state = GameState.EXPLORE
            self.add_toast("Masal kaldığı yerden yüklendi!", "#80deea")
            return True
        except Exception as exc:
            self.add_toast(f"Yükleme hatası: {exc}", "#ff5252")
            return False

    def start_new_game(self):
        self.player.reset_new_game()
        self.enemy_spawns = create_initial_enemy_spawns()
        self.cam_x = self.player.x - WINDOW_W / 2
        self.cam_y = self.player.y - WINDOW_H / 2
        self.sense_timer = 0.0
        self.sense_cooldown = 0.0
        self.grace_timer = 1.0
        self._seed_biome_particles()
        self.state = GameState.EXPLORE
        self.add_toast("Meşe Limanı'na hoş geldin! Bilge Alric ile konuş [E].", "#ffd54f", 4.5)

    # -------------------------------------------------------------------------
    # KEŞİF SİSTEMİ: FİZİK, ÇARPIŞMA, ETKİLEŞİM, MASAL SEZİSİ
    # -------------------------------------------------------------------------
    def _seed_biome_particles(self):
        self.world_particles.clear()
        pal = BIOME_PALETTES[self.player.stage]
        for _ in range(42):
            self.world_particles.append(Particle(
                random.uniform(0, MAP_W), random.uniform(0, MAP_H),
                random.uniform(-16, 16), random.uniform(-22, -6) if pal["particle_type"] == "ember" else random.uniform(-12, 12),
                random.uniform(2.0, 6.0), 6.0, random.uniform(2.5, 5.0),
                random.choice(pal["particle_colors"]), pal["particle_type"]
            ))

    def _is_point_blocked(self, x: float, y: float) -> bool:
        if x < 70 or x > MAP_W - 70 or y < 70 or y > MAP_H - 70:
            return True
        layout = self.layouts[self.player.stage]
        # Köprü üstündeyse su/lav engellemez
        on_bridge = any(bx <= x <= bx + bw and by <= y <= by + bh for bx, by, bw, bh in layout["bridges"])
        if not on_bridge:
            for wx, wy, ww, wh in layout["water_rects"]:
                if wx + 6 <= x <= wx + ww - 6 and wy + 6 <= y <= wy + wh - 6:
                    return True
        # Katı engeller (prop alt gövdesi ile çarpışma)
        for p in layout["props"]:
            if not p.collidable:
                continue
            hw = p.w * 0.38
            hh = p.h * 0.28
            if abs(x - p.x) < hw + 12 and abs(y - (p.y + 8)) < hh + 10:
                return True
        return False

    def _activate_arcane_sense(self):
        if self.sense_cooldown > 0:
            self.add_toast(f"Masal Sezisi hazırlanıyor ({self.sense_cooldown:.1f} sn)", "#b0bec5", 1.5)
            return
        self.sense_timer = 5.5
        self.sense_cooldown = 7.5
        self.sense_wave_radius = 10.0
        self.trigger_shake(2.5)
        nearby = [
            l for l in SECRET_LOOT_DB
            if l.stage == self.player.stage and l.loot_id not in self.player.opened_loots
            and math.hypot(l.x - self.player.x, l.y - self.player.y) < 620
        ]
        if nearby:
            self.add_toast(f"✦ Masal Sezisi: Yakında {len(nearby)} gizli hazine parlıyor!", "#ffe082", 3.5)
        else:
            self.add_toast("✦ Masal Sezisi: Bu civarda gizli bir parıltı yok.", "#80deea", 2.5)

    def _quick_heal_explore(self):
        for pid in ("heal_potion", "greater_heal"):
            if self.player.potions.get(pid, 0) > 0:
                if self.player.hp >= self.player.max_hp:
                    self.add_toast("Canın zaten tamamen dolu!", "#a5d6a7", 2.0)
                    return
                p = POTION_DB[pid]
                self.player.potions[pid] -= 1
                if self.player.potions[pid] <= 0:
                    del self.player.potions[pid]
                healed = self.player.heal(p.heal)
                self.add_toast(f"{p.name} içildi: +{healed} Can!", "#69f0ae", 2.5)
                return
        self.add_toast("Çantanda Şifa İksiri yok! (Tüccardan alabilirsin)", "#ffab91", 2.4)

    def _try_interact(self):
        px, py = self.player.x, self.player.y
        # 1. Yakındaki NPC
        best_npc, best_d = None, 86.0
        for npc in NPC_DB.values():
            if npc.stage != self.player.stage:
                continue
            d = math.hypot(npc.x - px, npc.y - py)
            if d < best_d:
                best_npc, best_d = npc, d
        if best_npc:
            self._open_dialogue(best_npc)
            return

        # 2. Yakındaki Gizli Loot
        for loot in SECRET_LOOT_DB:
            if loot.stage != self.player.stage or loot.loot_id in self.player.opened_loots:
                continue
            if math.hypot(loot.x - px, loot.y - py) < 78.0:
                self._collect_secret_loot(loot)
                return

        # 3. Yakındaki Portal
        for portal in PORTAL_DB:
            if portal.stage != self.player.stage:
                continue
            if math.hypot(portal.x - px, portal.y - py) < 82.0:
                if portal.required_stage_unlock in self.player.unlocked_stages:
                    self.travel_to_stage(portal.target_stage, portal.target_x, portal.target_y)
                else:
                    self.add_toast("Bu geçit kilitli! Önce bu bölgenin Ana Görevini ve Boss'unu tamamla.", "#ffab40", 3.5)
                return

    def _collect_secret_loot(self, loot: SecretLootDef):
        self.player.opened_loots.append(loot.loot_id)
        self.trigger_shake(4.5)
        parts = []
        if loot.gold > 0:
            self.player.gold += loot.gold
            parts.append(f"+{loot.gold} Altın")
        if loot.reward_card:
            self.player.add_card(loot.reward_card)
            parts.append(f"Kart: {CARD_DB[loot.reward_card].name}")
        if loot.reward_relic:
            self.player.add_relic(loot.reward_relic)
            parts.append(f"Yadigar: {RELIC_DB[loot.reward_relic].name}")
        if loot.reward_potion:
            self.player.add_potion(loot.reward_potion, 1)
            parts.append(f"İksir: {POTION_DB[loot.reward_potion].name}")
        for _ in range(24):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(40, 140)
            self.world_particles.append(Particle(
                loot.x, loot.y, math.cos(ang) * spd, math.sin(ang) * spd,
                0.8, 0.8, 5, random.choice(["#ffd54f", "#80f0ff", "#ffffff"]), "star"
            ))
        self.add_toast(f"✦ GİZLİ HAZİNE ({loot.name}): " + ", ".join(parts), "#ffd54f", 4.5)

    def travel_to_stage(self, stage: int, tx: Optional[float] = None, ty: Optional[float] = None):
        if stage not in self.player.unlocked_stages:
            return
        self.player.stage = stage
        if tx is None or ty is None:
            tx, ty = STAGE_START_POS[stage]
        self.player.x, self.player.y = tx, ty
        self.cam_x = tx - WINDOW_W / 2
        self.cam_y = ty - WINDOW_H / 2
        self.transition_alpha = 1.0
        self.grace_timer = 1.2
        self._seed_biome_particles()
        self.state = GameState.EXPLORE
        self.add_toast(f"Bölgeye girildi: {BIOME_PALETTES[stage]['name']}", "#80deea", 3.2)

    # -------------------------------------------------------------------------
    # DİYALOG SİSTEMİ
    # -------------------------------------------------------------------------
    def _npc_badge(self, npc: NPCDef) -> str:
        if npc.quest_id:
            qdata = self.player.quests.get(npc.quest_id)
            if qdata is None:
                return "!"
            if qdata["status"] == "ready":
                return "?"
        if npc.role in (NPCRole.MERCHANT, NPCRole.BLACKSMITH):
            return "SHOP"
        if npc.role == NPCRole.HEALER:
            return "HEAL"
        if npc.role == NPCRole.AMBIENT:
            return "..."
        return ""

    def _open_dialogue(self, npc: NPCDef):
        self.dlg_npc = npc
        if npc.npc_id not in self.player.talked_npcs:
            self.player.talked_npcs.append(npc.npc_id)
        ready_q = self.player.update_quest_progress("talk", npc.npc_id, 1)
        for qtitle in ready_q:
            self.add_toast(f"Görev Hazır: {qtitle}!", "#80e27e", 3.5)

        if npc.role == NPCRole.AMBIENT:
            idx = self.ambient_idx_map.get(npc.npc_id, 0)
            line = npc.ambient_lines[idx % len(npc.ambient_lines)]
            self.ambient_idx_map[npc.npc_id] = idx + 1
            self.dlg_text_full = line
            self.dlg_choices = [DialogueChoice("Hoş sohbetti, görüşürüz.", next_node=None)]
        elif "root" in npc.dialogues:
            self._set_dialogue_node("root")
        elif npc.quest_id:
            self._set_dialogue_node(self._quest_node_for(npc.quest_id))
        else:
            self.dlg_text_full = "Yolun açık olsun gezgin."
            self.dlg_choices = [DialogueChoice("Teşekkürler.", next_node=None)]

        self.dlg_text_shown = 0.0
        self.state = GameState.DIALOGUE

    def _quest_node_for(self, quest_id: str) -> str:
        qdata = self.player.quests.get(quest_id)
        if qdata is None:
            return "offer"
        if qdata["status"] == "active":
            return "progress"
        if qdata["status"] == "ready":
            return "ready"
        return "after"

    def _set_dialogue_node(self, node_key: str):
        assert self.dlg_npc is not None
        if node_key == "quest_bridge" and self.dlg_npc.quest_id:
            node_key = self._quest_node_for(self.dlg_npc.quest_id)
        node = self.dlg_npc.dialogues[node_key]
        self.dlg_node_key = node_key
        self.dlg_text_full = node.text
        self.dlg_text_shown = 0.0
        self.dlg_choices = node.choices

    def _select_dialogue_choice(self, idx: int):
        if idx >= len(self.dlg_choices):
            return
        ch = self.dlg_choices[idx]
        if ch.action == "accept_quest" and ch.action_arg:
            self.player.accept_quest(ch.action_arg)
            q = QUEST_DB[ch.action_arg]
            self.add_toast(f"Yeni Görev: {q.title}", "#ffd54f", 3.5)
        elif ch.action == "complete_quest" and ch.action_arg:
            q = self.player.complete_quest(ch.action_arg)
            if q:
                msg = f"Görev Tamamlandı! +{q.reward_gold} Altın, +{q.reward_xp} XP"
                if q.reward_card:
                    msg += f", Kart: {CARD_DB[q.reward_card].name}"
                if q.reward_relic:
                    msg += f", Yadigar: {RELIC_DB[q.reward_relic].name}"
                self.add_toast(msg, "#69f0ae", 4.5)
                if q.unlocks_stage:
                    self.add_toast(f"✦ Yeni Aşama Açıldı: {BIOME_PALETTES[q.unlocks_stage]['name']}!", "#4fc3f7", 5.0)
                if q.quest_id == "main_4" and not self.player.ending_seen:
                    self.player.ending_seen = True
                    self.state = GameState.VICTORY_ENDING
                    return
        elif ch.action == "full_heal":
            self.player.hp = self.player.max_hp
            self.add_toast("Canın tamamen yenilendi!", "#69f0ae", 2.5)
        elif ch.action == "open_shop" and ch.action_arg:
            self.shop_npc = NPC_DB[ch.action_arg]
            self.shop_tab = "buy"
            self.state = GameState.SHOP
            return

        if ch.next_node:
            self._set_dialogue_node(ch.next_node)
        else:
            self.state = GameState.EXPLORE

    # -------------------------------------------------------------------------
    # ANA OYUN DÖNGÜSÜ (60 FPS)
    # -------------------------------------------------------------------------
    def game_loop(self):
        now = time.perf_counter()
        dt = min(0.05, max(0.001, now - self.last_time))
        self.last_time = now
        self.t += dt

        self._update(dt)
        self._render()
        self.root.after(FPS_MS, self.game_loop)

    def _update(self, dt: float):
        if self.shake_mag > 0:
            self.shake_mag = max(0.0, self.shake_mag - dt * 28.0)
        if self.transition_alpha > 0:
            self.transition_alpha = max(0.0, self.transition_alpha - dt * 2.2)
        if self.grace_timer > 0:
            self.grace_timer = max(0.0, self.grace_timer - dt)

        for toast in list(self.toasts):
            toast[2] -= dt
            if toast[2] <= 0:
                self.toasts.remove(toast)

        if self.state == GameState.MAIN_MENU:
            for star in self.menu_stars:
                star[0] = (star[0] + star[3] * 8 * dt) % WINDOW_W
        elif self.state == GameState.EXPLORE:
            self._update_explore(dt)
        elif self.state == GameState.DIALOGUE:
            self.dlg_text_shown = min(float(len(self.dlg_text_full)), self.dlg_text_shown + dt * 52.0)
        elif self.state == GameState.COMBAT:
            self.combat.update(dt)
            if self.combat.phase == "victory":
                self._on_combat_victory()
            elif self.combat.phase == "defeat":
                self.state = GameState.GAME_OVER

    def _update_explore(self, dt: float):
        # Masal Sezisi zamanlayıcıları
        if self.sense_timer > 0:
            self.sense_timer = max(0.0, self.sense_timer - dt)
            self.sense_wave_radius = min(650.0, self.sense_wave_radius + dt * 540.0)
        if self.sense_cooldown > 0:
            self.sense_cooldown = max(0.0, self.sense_cooldown - dt)

        # Oyuncu 8 yönlü hareket
        dx = dy = 0.0
        if "w" in self.keys_down or "up" in self.keys_down:
            dy -= 1.0
        if "s" in self.keys_down or "down" in self.keys_down:
            dy += 1.0
        if "a" in self.keys_down or "left" in self.keys_down:
            dx -= 1.0
        if "d" in self.keys_down or "right" in self.keys_down:
            dx += 1.0

        sprinting = ("shift_l" in self.keys_down or "shift_r" in self.keys_down)
        speed = 290.0 if sprinting else 195.0
        self._player_moving = (dx != 0.0 or dy != 0.0)
        if self._player_moving:
            mag = math.hypot(dx, dy)
            dx, dy = dx / mag, dy / mag
            if abs(dx) > abs(dy):
                self.player.facing = "right" if dx > 0 else "left"
            else:
                self.player.facing = "down" if dy > 0 else "up"

            nx = self.player.x + dx * speed * dt
            ny = self.player.y + dy * speed * dt
            if not self._is_point_blocked(nx, self.player.y):
                self.player.x = nx
            if not self._is_point_blocked(self.player.x, ny):
                self.player.y = ny

            # Koşarken toz parçacıkları
            if sprinting and random.random() < 0.35:
                self.world_particles.append(Particle(
                    self.player.x + random.uniform(-6, 6), self.player.y + 16,
                    -dx * 30 + random.uniform(-12, 12), -dy * 30 + random.uniform(-10, 10),
                    0.4, 0.4, random.uniform(3, 5), "#d7ccc8", "dust"
                ))

        # Yumuşak kamera takibi (lerp)
        target_cx = max(0.0, min(MAP_W - WINDOW_W, self.player.x - WINDOW_W / 2))
        target_cy = max(0.0, min(MAP_H - WINDOW_H, self.player.y - WINDOW_H / 2))
        self.cam_x += (target_cx - self.cam_x) * min(1.0, dt * 7.5)
        self.cam_y += (target_cy - self.cam_y) * min(1.0, dt * 7.5)

        # Düşman devriye & temas kontrolü
        for sp in self.enemy_spawns[self.player.stage]:
            if sp.defeated:
                if not sp.is_boss:
                    sp.respawn_timer -= dt
                    if sp.respawn_timer <= 0:
                        sp.defeated = False
                        sp.x, sp.y = sp.home_x, sp.home_y
                continue
            if not sp.is_boss:
                ang = self.t * 0.8 + hash(sp.spawn_id) % 10
                tx = sp.home_x + math.cos(ang) * sp.patrol_radius
                ty = sp.home_y + math.sin(ang * 0.7) * sp.patrol_radius * 0.65
                sp.x += (tx - sp.x) * dt * 1.5
                sp.y += (ty - sp.y) * dt * 1.5

            dist = math.hypot(sp.x - self.player.x, sp.y - self.player.y)
            trigger_r = 56.0 if sp.is_boss else 42.0
            if dist < trigger_r and self.grace_timer <= 0:
                self.combat.start_combat(sp.enemy_ids, sp.spawn_id, sp.is_boss)
                self.transition_alpha = 0.85
                self.state = GameState.COMBAT
                return

        # Biyom atmosfer parçacıkları
        pal = BIOME_PALETTES[self.player.stage]
        for p in list(self.world_particles):
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.life -= dt
            if p.kind == "firefly":
                p.vx += random.uniform(-30, 30) * dt
                p.vy += random.uniform(-30, 30) * dt
            if p.life <= 0:
                self.world_particles.remove(p)

        while len(self.world_particles) < 42:
            self.world_particles.append(Particle(
                self.cam_x + random.uniform(-60, WINDOW_W + 60),
                self.cam_y + random.uniform(-60, WINDOW_H + 60),
                random.uniform(-14, 14),
                random.uniform(-32, -12) if pal["particle_type"] == "ember" else random.uniform(-10, 10),
                random.uniform(2.5, 6.0), 6.0, random.uniform(2.5, 5.2),
                random.choice(pal["particle_colors"]), pal["particle_type"]
            ))

    def _on_combat_victory(self):
        # Harita düşmanını işaretle
        sid = self.combat.source_spawn_id
        for sp in self.enemy_spawns[self.player.stage]:
            if sp.spawn_id == sid:
                sp.defeated = True
                sp.respawn_timer = 26.0

        # Görev ve Boss ilerlemelerini kaydet
        for eid in self.combat.defeated_enemy_ids:
            edef = ENEMY_DB[eid]
            if edef.is_boss:
                if eid not in self.player.defeated_bosses:
                    self.player.defeated_bosses.append(eid)
                for qt in self.player.update_quest_progress("boss", eid, 1):
                    self.add_toast(f"Ana Görev Hazır: {qt}! NPC'ye dön.", "#ffd54f", 4.5)
                # Boss doğrudan yenildiğinde sonraki aşamayı da açabilsin diye ana görev teslimiyle açılır;
                # ama oyuncu ana görevi almadan boss yendiyse hemen görevini tamamlayabilmesi için bildirim ver!
                if eid == "boss_thornbark" and 2 not in self.player.unlocked_stages:
                    self.player.unlocked_stages.append(2)
                    self.add_toast("✦ Doğa Mührü kurtarıldı! Ay Işığı Bataklığı geçidi açıldı!", "#4fc3f7", 5.0)
                elif eid == "boss_melisande" and 3 not in self.player.unlocked_stages:
                    self.player.unlocked_stages.append(3)
                    self.add_toast("✦ Ay Mührü kurtarıldı! Kül Zirveleri geçidi açıldı!", "#ffab40", 5.0)
                elif eid == "boss_ignis" and 4 not in self.player.unlocked_stages:
                    self.player.unlocked_stages.append(4)
                    self.add_toast("✦ Kor Mührü kurtarıldı! Gölgeli Masal Kalesi açıldı!", "#ce93d8", 5.0)
                elif eid == "boss_malakor":
                    self.add_toast("✦ SON MÜHÜR KURTARILDI! Baş Arşivci Orion'a dön!", "#ffd54f", 5.5)
            else:
                for qt in self.player.update_quest_progress("kill", eid, 1):
                    self.add_toast(f"Görev Hazır: {qt}!", "#69f0ae", 3.8)

        self.grace_timer = 1.6
        self.state = GameState.REWARD

    # -------------------------------------------------------------------------
    # ANA ÇİZİM YÖNLENDİRİCİSİ
    # -------------------------------------------------------------------------
    def _render(self):
        self.canvas.delete("all")
        self.ui_buttons.clear()

        if self.state == GameState.MAIN_MENU:
            self._render_main_menu()
        elif self.state in (GameState.EXPLORE, GameState.DIALOGUE, GameState.DECK,
                            GameState.QUESTS, GameState.INVENTORY, GameState.WORLD_MAP,
                            GameState.SHOP, GameState.PAUSE):
            self._render_world()
            self._render_hud()
            if self.state == GameState.DIALOGUE:
                self._render_dialogue_overlay()
            elif self.state == GameState.DECK:
                self._render_deck_overlay()
            elif self.state == GameState.QUESTS:
                self._render_quests_overlay()
            elif self.state == GameState.INVENTORY:
                self._render_inventory_overlay()
            elif self.state == GameState.WORLD_MAP:
                self._render_world_map_overlay()
            elif self.state == GameState.SHOP:
                self._render_shop_overlay()
            elif self.state == GameState.PAUSE:
                self._render_pause_overlay()
        elif self.state == GameState.COMBAT:
            self._render_combat()
        elif self.state == GameState.REWARD:
            self._render_combat()
            self._render_reward_overlay()
        elif self.state == GameState.CONTROLS:
            self._render_controls_screen()
        elif self.state == GameState.GAME_OVER:
            self._render_game_over()
        elif self.state == GameState.VICTORY_ENDING:
            self._render_victory_ending()

        # Toast bildirimleri (her ekranda en üstte)
        self._render_toasts()

        # Geçiş flaşı
        if self.transition_alpha > 0.05:
            self.canvas.create_rectangle(0, 0, WINDOW_W, WINDOW_H, fill="#0c0814", outline="", stipple="gray50")

    def _draw_button(self, x1: int, y1: int, x2: int, y2: int, text: str, cb,
                     bg: str = "#2d2442", hover_bg: str = "#433463", border: str = "#d4af37",
                     text_col: str = "#fff8e1", font_size: int = 12, enabled: bool = True):
        hovered = enabled and (x1 <= self.mouse_x <= x2 and y1 <= self.mouse_y <= y2)
        fill = (hover_bg if hovered else bg) if enabled else "#1f1d26"
        out = "#fff176" if hovered else (border if enabled else "#455a64")
        tcol = text_col if enabled else "#78909c"
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline=out, width=2)
        self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=text, fill=tcol,
                                font=(UI_FONT, font_size, "bold"))
        if enabled:
            self.ui_buttons.append((x1, y1, x2, y2, cb))

    # -------------------------------------------------------------------------
    # KEŞİF DÜNYASI KATMANLI ÇİZİMİ (Zemin -> Detay -> Su/Köprü -> Y-Sort -> Parçacık -> Işık)
    # -------------------------------------------------------------------------
    def _render_world(self):
        c = self.canvas
        stage = self.player.stage
        pal = BIOME_PALETTES[stage]
        layout = self.layouts[stage]

        shx = random.uniform(-self.shake_mag, self.shake_mag) if self.shake_mag > 0 else 0.0
        shy = random.uniform(-self.shake_mag, self.shake_mag) if self.shake_mag > 0 else 0.0
        ox = self.cam_x + shx
        oy = self.cam_y + shy

        # 1. Zemin dokusu
        c.create_rectangle(0, 0, WINDOW_W, WINDOW_H, fill=pal["ground"], outline="")
        tile = 96
        sx0 = int(ox // tile) * tile
        sy0 = int(oy // tile) * tile
        for gx in range(sx0, int(ox + WINDOW_W) + tile, tile):
            for gy in range(sy0, int(oy + WINDOW_H) + tile, tile):
                if ((gx // tile) + (gy // tile)) % 2 == 0:
                    c.create_rectangle(gx - ox, gy - oy, gx - ox + tile, gy - oy + tile,
                                       fill=pal["ground_alt"], outline="")

        # Meydanlar & Patikalar
        for px, py, pw, ph in layout["plazas"]:
            c.create_rectangle(px - ox, py - oy, px + pw - ox, py + ph - oy,
                               fill=pal["plaza"], outline=pal["path_edge"], width=4)
        for px, py, pw, ph in layout["paths"]:
            c.create_rectangle(px - ox, py - oy, px + pw - ox, py + ph - oy,
                               fill=pal["path"], outline=pal["path_edge"], width=2)

        # Su / Lav nehirleri & animasyonlu dalgalar
        for wx, wy, ww, wh in layout["water_rects"]:
            c.create_rectangle(wx - ox, wy - oy, wx + ww - ox, wy + wh - oy,
                               fill=pal["water"], outline=pal["path_edge"], width=3)
            wave_off = (self.t * 24) % 48
            for wy_line in range(wy + 16, wy + wh - 10, 48):
                ly = wy_line + wave_off - 24
                if wy < ly < wy + wh:
                    c.create_line(wx + 14 - ox, ly - oy, wx + ww - 14 - ox, ly - oy,
                                  fill=pal["water_hi"], width=2, dash=(10, 12))

        # Köprüler
        for bx, by, bw, bh in layout["bridges"]:
            bcol = "#795548" if stage == 1 else "#546e7a"
            c.create_rectangle(bx - ox, by - oy, bx + bw - ox, by + bh - oy,
                               fill=bcol, outline="#2b1b16", width=3)
            for plank in range(bx + 16, bx + bw, 20):
                c.create_line(plank - ox, by - oy, plank - ox, by + bh - oy, fill="#3e2723", width=1)

        # 2. Dekoratif zemin detayları
        for kind, dx, dy, col in layout["decorations"]:
            sx, sy = dx - ox, dy - oy
            if -40 <= sx <= WINDOW_W + 40 and -40 <= sy <= WINDOW_H + 40:
                if kind == "flower":
                    c.create_oval(sx - 4, sy - 4, sx + 4, sy + 4, fill=col, outline="")
                    c.create_oval(sx - 1.5, sy - 1.5, sx + 1.5, sy + 1.5, fill="#ffffff", outline="")
                elif kind == "grass":
                    c.create_line(sx, sy, sx - 4, sy - 8, fill="#66bb6a", width=2)
                    c.create_line(sx, sy, sx + 4, sy - 7, fill="#81c784", width=2)
                elif kind == "pebble":
                    c.create_oval(sx - 5, sy - 3, sx + 5, sy + 3, fill="#78909c", outline="#455a64")
                elif kind == "puddle":
                    c.create_oval(sx - 16, sy - 9, sx + 16, sy + 9, fill=pal["water"], outline=pal["water_hi"])
                elif kind == "crack":
                    c.create_line(sx - 10, sy - 4, sx, sy + 2, sx + 12, sy - 6, fill="#1a1214", width=2)
                elif kind == "ember_spot":
                    c.create_oval(sx - 6, sy - 4, sx + 6, sy + 4, fill="#ff5722", outline="")
                elif kind == "rune_floor":
                    c.create_oval(sx - 12, sy - 12, sx + 12, sy + 12, outline=col, width=1)
                    c.create_line(sx - 8, sy, sx + 8, sy, fill=col)
                elif kind == "stained_beam":
                    c.create_polygon(sx - 24, sy - 12, sx + 24, sy - 12, sx + 40, sy + 28, sx - 8, sy + 28,
                                     fill=col, outline="", stipple="gray25")

        # 3. Portallar
        for portal in PORTAL_DB:
            if portal.stage == stage:
                sx, sy = portal.x - ox, portal.y - oy
                if -120 <= sx <= WINDOW_W + 120 and -120 <= sy <= WINDOW_H + 120:
                    ArtRenderer.draw_portal(c, sx, sy, self.t, portal.required_stage_unlock in self.player.unlocked_stages, portal.label)

        # 4. Y-Sorted Varlıklar (Props, Secret Loots, NPCs, Enemies, Player)
        drawables = []
        for p in layout["props"]:
            sx, sy = p.x - ox, p.y - oy
            if -160 <= sx <= WINDOW_W + 160 and -160 <= sy <= WINDOW_H + 160:
                drawables.append((p.y, "prop", p, sx, sy))
        for loot in SECRET_LOOT_DB:
            if loot.stage == stage:
                sx, sy = loot.x - ox, loot.y - oy
                if -100 <= sx <= WINDOW_W + 100 and -100 <= sy <= WINDOW_H + 100:
                    drawables.append((loot.y, "loot", loot, sx, sy))
        for npc in NPC_DB.values():
            if npc.stage == stage:
                sx, sy = npc.x - ox, npc.y - oy
                if -100 <= sx <= WINDOW_W + 100 and -100 <= sy <= WINDOW_H + 100:
                    drawables.append((npc.y, "npc", npc, sx, sy))
        for sp in self.enemy_spawns[stage]:
            if not sp.defeated:
                sx, sy = sp.x - ox, sp.y - oy
                if -120 <= sx <= WINDOW_W + 120 and -120 <= sy <= WINDOW_H + 120:
                    drawables.append((sp.y, "enemy", sp, sx, sy))

        psx, psy = self.player.x - ox, self.player.y - oy
        drawables.append((self.player.y, "player", None, psx, psy))
        drawables.sort(key=lambda item: item[0])

        for _, kind, obj, sx, sy in drawables:
            if kind == "prop":
                ArtRenderer.draw_prop(c, obj, sx, sy, stage, self.t)
            elif kind == "loot":
                opened = obj.loot_id in self.player.opened_loots
                d_to_p = math.hypot(obj.x - self.player.x, obj.y - self.player.y)
                glow = self.sense_timer if d_to_p < 650 else 0.0
                ArtRenderer.draw_secret_loot(c, obj, sx, sy, opened, glow, self.t)
            elif kind == "npc":
                ArtRenderer.draw_npc(c, obj, sx, sy, self.t, self._npc_badge(obj))
                if math.hypot(obj.x - self.player.x, obj.y - self.player.y) < 86:
                    c.create_text(sx, sy - 74, text="[E] Konuş", fill="#fff59d", font=(UI_FONT, 9, "bold"))
            elif kind == "enemy":
                edef = ENEMY_DB[obj.enemy_ids[0]]
                sc = 1.15 if obj.is_boss else 0.78
                ArtRenderer.draw_enemy_sprite(c, edef, sx, sy, self.t, scale=sc)
                tag = f"👑 {edef.name}" if obj.is_boss else (edef.name if len(obj.enemy_ids) == 1 else f"{edef.name} +{len(obj.enemy_ids)-1}")
                c.create_text(sx, sy - (68 if obj.is_boss else 42), text=tag,
                              fill="#ff8a80" if obj.is_boss else "#ffccbc", font=(UI_FONT, 9 if obj.is_boss else 8, "bold"))
            elif kind == "player":
                ArtRenderer.draw_player(c, sx, sy, self.player.facing, getattr(self, "_player_moving", False), self.t, 1.0)

        # 5. Parçacıklar & Masal Sezisi Işık Dalgası
        for p in self.world_particles:
            sx, sy = p.x - ox, p.y - oy
            if -20 <= sx <= WINDOW_W + 20 and -20 <= sy <= WINDOW_H + 20:
                r = p.size * (0.5 + 0.5 * (p.life / p.max_life))
                if p.kind == "rune":
                    c.create_text(sx, sy, text="✦", fill=p.color, font=(UI_FONT, int(r * 2.4)))
                else:
                    c.create_oval(sx - r, sy - r, sx + r, sy + r, fill=p.color, outline="")

        if self.sense_timer > 0 and self.sense_wave_radius < 640:
            r = self.sense_wave_radius
            c.create_oval(psx - r, psy - r, psx + r, psy + r, outline="#ffe082", width=4)
            c.create_oval(psx - r * 0.88, psy - r * 0.88, psx + r * 0.88, psy + r * 0.88, outline="#80f0ff", width=2)

    # -------------------------------------------------------------------------
    # HUD & CANLI MİNİ-HARİTA
    # -------------------------------------------------------------------------
    def _render_hud(self):
        c = self.canvas
        p = self.player
        pal = BIOME_PALETTES[p.stage]

        # Sol üst durum paneli
        c.create_rectangle(14, 14, 345, 134, fill="#161224", outline="#d4af37", width=2)
        c.create_text(26, 28, anchor="w", text=f"{p.name}  •  Sv.{p.level}", fill="#fff8e1", font=(FONT_FAMILY, 11, "bold"))
        c.create_text(333, 28, anchor="e", text=f"🪙 {p.gold} Altın", fill="#ffd54f", font=(UI_FONT, 10, "bold"))

        # Can barı
        c.create_rectangle(26, 44, 240, 62, fill="#2b141a", outline="#7f2b3a", width=1)
        hp_w = max(0, int(214 * (p.hp / max(1, p.max_hp))))
        c.create_rectangle(26, 44, 26 + hp_w, 62, fill="#d93b4b", outline="")
        c.create_text(133, 53, text=f"♥ {p.hp} / {p.max_hp}", fill="#ffffff", font=(UI_FONT, 9, "bold"))

        # İksir sayısı
        heal_cnt = p.potions.get("heal_potion", 0) + p.potions.get("greater_heal", 0)
        c.create_text(252, 53, anchor="w", text=f"🧪 {heal_cnt} [H]", fill="#ff8a80", font=(UI_FONT, 9, "bold"))

        # XP barı
        c.create_rectangle(26, 68, 332, 78, fill="#1e1b2e", outline="#4a3d6e")
        xp_w = int(306 * min(1.0, p.xp / max(1, p.xp_next)))
        c.create_rectangle(26, 68, 26 + xp_w, 78, fill="#7c4dff", outline="")
        c.create_text(179, 73, text=f"XP {p.xp}/{p.xp_next}", fill="#ede7f6", font=(UI_FONT, 7, "bold"))

        # Bölge ve Aktif Görev Özeti
        c.create_text(26, 94, anchor="w", text=f"Aşama {p.stage}/4: {pal['short_name']} ({pal['difficulty']}x)",
                      fill="#80deea", font=(UI_FONT, 9, "bold"))
        active_q_txt = self._get_hud_quest_summary()
        c.create_text(26, 114, anchor="w", text=active_q_txt, fill="#ffe082", font=(UI_FONT, 8), width=310)

        # Sağ üst CANLI MİNİ-HARİTA
        mm_w, mm_h = 200, 140
        mm_x, mm_y = WINDOW_W - mm_w - 14, 14
        c.create_rectangle(mm_x - 3, mm_y - 3, mm_x + mm_w + 3, mm_y + mm_h + 22, fill="#161224", outline="#d4af37", width=2)
        c.create_rectangle(mm_x, mm_y, mm_x + mm_w, mm_y + mm_h, fill=pal["minimap_bg"], outline="#37474f")
        sx_scale = mm_w / MAP_W
        sy_scale = mm_h / MAP_H
        layout = self.layouts[p.stage]
        for wx, wy, ww, wh in layout["water_rects"]:
            c.create_rectangle(mm_x + wx * sx_scale, mm_y + wy * sy_scale,
                               mm_x + (wx + ww) * sx_scale, mm_y + (wy + wh) * sy_scale, fill=pal["water"], outline="")
        for portal in PORTAL_DB:
            if portal.stage == p.stage:
                px, py = mm_x + portal.x * sx_scale, mm_y + portal.y * sy_scale
                c.create_rectangle(px - 4, py - 4, px + 4, py + 4, fill="#4fc3f7", outline="#ffffff")
        for loot in SECRET_LOOT_DB:
            if loot.stage == p.stage and loot.loot_id in p.opened_loots:
                lx, ly = mm_x + loot.x * sx_scale, mm_y + loot.y * sy_scale
                c.create_oval(lx - 3, ly - 3, lx + 3, ly + 3, fill="#ffd54f", outline="")
        for npc in NPC_DB.values():
            if npc.stage == p.stage:
                nx, ny = mm_x + npc.x * sx_scale, mm_y + npc.y * sy_scale
                ncol = "#ffd54f" if npc.role == NPCRole.MAIN_QUEST else ("#4fc3f7" if npc.role == NPCRole.SIDE_QUEST else "#69f0ae")
                c.create_oval(nx - 3, ny - 3, nx + 3, ny + 3, fill=ncol, outline="")
        for sp in self.enemy_spawns[p.stage]:
            if not sp.defeated:
                ex, ey = mm_x + sp.x * sx_scale, mm_y + sp.y * sy_scale
                r = 5 if sp.is_boss else 3
                c.create_oval(ex - r, ey - r, ex + r, ey + r, fill="#ff1744" if sp.is_boss else "#ff7043", outline="")
        # Oyuncu noktası
        plx, ply = mm_x + p.x * sx_scale, mm_y + p.y * sy_scale
        c.create_oval(plx - 4, ply - 4, plx + 4, ply + 4, fill="#ffffff", outline="#00e5ff", width=2)
        found_cnt = sum(1 for l in SECRET_LOOT_DB if l.stage == p.stage and l.loot_id in p.opened_loots)
        c.create_text(mm_x + mm_w / 2, mm_y + mm_h + 11, text=f"MİNİ-HARİTA  •  Gizli Loot: {found_cnt}/5",
                      fill="#cfd8dc", font=(UI_FONT, 8, "bold"))

        # Alt kısayol çubuğu
        c.create_rectangle(14, WINDOW_H - 42, WINDOW_W - 14, WINDOW_H - 10, fill="#161224", outline="#6d5630", width=1)
        sense_st = "HAZIR" if self.sense_cooldown <= 0 else f"{self.sense_cooldown:.0f}s"
        c.create_text(
            WINDOW_W / 2, WINDOW_H - 26,
            text=f"[WASD] Hareket   [Shift] Koş   [E] Etkileşim   [F] Masal Sezisi ({sense_st})   [C] Deste ({len(p.active_deck)})   [Q] Görevler   [I] Çanta   [M] Harita   [Esc] Menü",
            fill="#e0d7f5", font=(UI_FONT, 9, "bold")
        )

    def _get_hud_quest_summary(self) -> str:
        # Önce aktif veya hazır ana görevi göster
        for qid in (f"main_{self.player.stage}", "main_1", "main_2", "main_3", "main_4"):
            qd = self.player.quests.get(qid)
            if qd and qd["status"] in ("active", "ready"):
                q = QUEST_DB[qid]
                st = "Teslime Hazır!" if qd["status"] == "ready" else f"{qd['progress']}/{q.target_count}"
                return f"★ {q.title} ({st})"
        # Yoksa aktif yan görev
        for qid, qd in self.player.quests.items():
            if qd["status"] in ("active", "ready"):
                q = QUEST_DB[qid]
                return f"◆ {q.title} ({qd['progress']}/{q.target_count})"
        return "★ Bölgedeki Altın (!) NPC ile konuşarak ana görevi al."

    def _render_toasts(self):
        c = self.canvas
        y = 148
        for txt, col, _ in self.toasts:
            w = min(680, max(260, len(txt) * 8 + 36))
            x1 = (WINDOW_W - w) / 2
            c.create_rectangle(x1, y, x1 + w, y + 32, fill="#1a1528", outline=col, width=2)
            c.create_text(WINDOW_W / 2, y + 16, text=txt, fill=col, font=(UI_FONT, 10, "bold"))
            y += 38

    # -------------------------------------------------------------------------
    # DİYALOG ARAYÜZÜ (Portreli, Daktilo Animasyonlu, Seçenekli)
    # -------------------------------------------------------------------------
    def _render_dialogue_overlay(self):
        c = self.canvas
        npc = self.dlg_npc
        if not npc:
            return
        bx1, by1, bx2, by2 = 110, WINDOW_H - 258, WINDOW_W - 110, WINDOW_H - 26
        c.create_rectangle(bx1, by1, bx2, by2, fill="#161124", outline="#d4af37", width=3)
        c.create_rectangle(bx1 + 6, by1 + 6, bx2 - 6, by2 - 6, fill="#1f1933", outline="#6d5630", width=1)

        # Sol tarafta Prosedürel Portre
        ArtRenderer.draw_npc_portrait(c, npc, bx1 + 78, by1 + 88, 114)
        c.create_text(bx1 + 78, by1 + 160, text=npc.name, fill="#ffd54f", font=(FONT_FAMILY, 10, "bold"), width=136)
        c.create_text(bx1 + 78, by1 + 182, text=npc.title, fill="#b0bec5", font=(UI_FONT, 8), width=136)

        # Metin (Daktilo efekti)
        shown = self.dlg_text_full[:int(self.dlg_text_shown)]
        c.create_text(bx1 + 162, by1 + 26, anchor="nw", text=shown, fill="#f5f5f5",
                      font=(FONT_FAMILY, 12), width=bx2 - bx1 - 190)

        # Seçenek butonları
        cy = by1 + 114
        for idx, ch in enumerate(self.dlg_choices):
            self._draw_button(
                bx1 + 162, cy, bx2 - 26, cy + 27,
                f"[{idx + 1}]  {ch.text}",
                lambda i=idx: self._select_dialogue_choice(i),
                bg="#2b2245", hover_bg="#42336b", border="#8d6e63", font_size=10
            )
            cy += 31

    # -------------------------------------------------------------------------
    # SIRA TABANLI KART SAVAŞ EKRANI
    # -------------------------------------------------------------------------
    def _render_combat(self):
        c = self.canvas
        cb = self.combat
        pal = BIOME_PALETTES[self.player.stage]

        shx = random.uniform(-self.shake_mag, self.shake_mag) if self.shake_mag > 0 else 0.0
        shy = random.uniform(-self.shake_mag, self.shake_mag) if self.shake_mag > 0 else 0.0

        # Arka plan (Biyom atmosferli arena)
        c.create_rectangle(0, 0, WINDOW_W, 430, fill=pal["combat_bg_top"], outline="")
        c.create_rectangle(0, 260, WINDOW_W, 455, fill=pal["combat_bg_bot"], outline="")
        c.create_oval(-120 + shx, 340 + shy, WINDOW_W + 120 + shx, 540 + shy, fill=pal["combat_floor"], outline="#1a1624", width=3)
        c.create_rectangle(0, 445, WINDOW_W, WINDOW_H, fill="#130f1e", outline="#6d5630", width=2)

        # Üst savaş başlığı
        c.create_text(WINDOW_W / 2, 26, text=f"⚔ {pal['name']} — {cb.turn_number}. TUR ⚔",
                      fill="#ffd54f", font=(FONT_FAMILY, 14, "bold"))

        # Oyuncu karakteri + gecikmeli can barı + durumlar
        px = 280 + cb.player_recoil_x + shx
        py = 325 + shy
        ArtRenderer.draw_player(c, px, py, "right", False, self.t, scale=1.65)
        if cb.player_hit_flash > 0:
            c.create_oval(px - 36, py - 58, px + 36, py + 32, fill="#ffffff", outline="", stipple="gray50")
        self._draw_combat_bars(px, py + 54, self.player.hp, cb.player_display_hp, self.player.max_hp,
                               cb.player_block, cb.player_statuses, self.player.name)

        # Düşmanlar + niyet göstergesi + hedef seçimi
        for idx, e in enumerate(cb.enemies):
            if e.hp <= 0:
                continue
            ex = e.x + e.recoil_x + shx
            ey = e.y + shy
            selected = (idx == cb.selected_enemy_idx)
            if selected:
                c.create_oval(ex - 54, ey + 18, ex + 54, ey + 52, outline="#ffd54f", width=3, dash=(8, 5))
            sc = 1.65 if e.enemy_def.is_boss else 1.35
            ArtRenderer.draw_enemy_sprite(c, e.enemy_def, ex, ey, self.t + e.anim_offset, scale=sc,
                                          hit_flash=e.hit_flash, phase=e.phase)
            # Düşmana tıklayarak hedef seçme
            self.ui_buttons.append((int(ex - 65), int(ey - 85), int(ex + 65), int(ey + 65),
                                    lambda i=idx: setattr(cb, "selected_enemy_idx", i)))
            # Niyet göstergesi (Intent)
            if e.statuses.get("freeze", 0) > 0:
                itxt, icol = "❄ DONDU (Tur Kaybı)", "#80deea"
            elif e.current_intent:
                it = e.current_intent
                icon_map = {
                    "attack": "⚔", "multi_attack": "⚔", "defend": "🛡",
                    "buff": "🔥", "debuff": "☠", "poison": "☠", "burn": "🔥", "curse": "✦"
                }
                col_map = {
                    "attack": "#ff5252", "multi_attack": "#ff5252", "defend": "#4fc3f7",
                    "buff": "#ffab40", "debuff": "#ce93d8", "poison": "#76ff03", "burn": "#ff7043", "curse": "#ba68c8"
                }
                itxt = f"{icon_map.get(it.kind, '✦')} {it.label}"
                icol = col_map.get(it.kind, "#ffffff")
            else:
                itxt, icol = "", "#ffffff"
            c.create_rectangle(ex - 84, ey - 118, ex + 84, ey - 90, fill="#1a1428", outline=icol, width=2)
            c.create_text(ex, ey - 104, text=itxt, fill=icol, font=(UI_FONT, 9, "bold"))

            title = e.enemy_def.name + (" [FAZ II]" if e.phase == 2 else "")
            self._draw_combat_bars(ex, ey + 64, e.hp, e.display_hp, e.max_hp, e.block, e.statuses, title)

        # Uçan kart efektleri
        for fx in cb.flying_fx:
            t_p = fx.progress
            cx = fx.sx + (fx.tx - fx.sx) * t_p
            cy = fx.sy + (fx.ty - fx.sy) * t_p - math.sin(t_p * math.pi) * 120
            ArtRenderer.draw_card(c, fx.card_inst, cx, cy, w=90, h=126, hovered=True, playable=True)

        # Parçacıklar ve yüzen hasar/iyileşme yazıları
        for p in cb.particles:
            r = p.size * (p.life / p.max_life)
            c.create_oval(p.x - r, p.y - r, p.x + r, p.y + r, fill=p.color, outline="")
        for ft in cb.floating_texts:
            c.create_text(ft.x + 2, ft.y + 2, text=ft.text, fill="#000000", font=(UI_FONT, ft.size, "bold"))
            c.create_text(ft.x, ft.y, text=ft.text, fill=ft.color, font=(UI_FONT, ft.size, "bold"))

        # Enerji küresi (sol alt)
        c.create_oval(32, 468, 114, 550, fill="#1565c0", outline="#ffd54f", width=4)
        c.create_text(73, 502, text=f"{cb.energy}/{cb.max_energy}", fill="#ffffff", font=(FONT_FAMILY, 18, "bold"))
        c.create_text(73, 526, text="ENERJİ", fill="#b3e5fc", font=(UI_FONT, 8, "bold"))

        # Çekme & Atık Destesi butonları
        self._draw_button(26, 574, 124, 620, f"Çekme ({len(cb.draw_pile)}) [D]",
                          lambda: setattr(cb, "pile_viewer", "draw"), bg="#24304a", border="#4fc3f7", font_size=9)
        self._draw_button(26, 632, 124, 678, f"Atık ({len(cb.discard_pile)}) [X]",
                          lambda: setattr(cb, "pile_viewer", "discard"), bg="#332440", border="#ce93d8", font_size=9)

        # Turu Bitir butonu (sağ alt)
        self._draw_button(WINDOW_W - 156, 480, WINDOW_W - 24, 538, "TURU BİTİR\n[Space / Enter]",
                          cb.end_player_turn, bg="#8b2635", hover_bg="#b83347", border="#ffd54f",
                          font_size=10, enabled=(cb.phase == "player"))

        # Savaş İksirleri çubuğu (sağ alt)
        py_pot = 556
        for pid, cnt in list(self.player.potions.items())[:3]:
            pdef = POTION_DB[pid]
            self._draw_button(WINDOW_W - 156, py_pot, WINDOW_W - 24, py_pot + 34,
                              f"🧪 {pdef.name[:13]} ({cnt})",
                              lambda p_id=pid: cb.use_potion(p_id),
                              bg="#241c36", hover_bg="#3a2c57", border=pdef.color, font_size=8,
                              enabled=(cb.phase == "player"))
            py_pot += 40

        # Eldeki Kartlar (yelpaze düzeni + fare üstünde yükselme)
        n = len(cb.hand)
        if n > 0:
            spacing = min(132, 860 // max(1, n))
            start_x = WINDOW_W / 2 - (spacing * (n - 1)) / 2
            hovered_idx = -1
            for i in range(n - 1, -1, -1):
                cx = start_x + i * spacing
                cy = 626
                if abs(self.mouse_x - cx) <= 64 and abs(self.mouse_y - cy) <= 98:
                    hovered_idx = i
                    break
            cb.hovered_card_idx = hovered_idx
            # Önce hover olmayanları, en son hover olanı öne çiz
            order = [i for i in range(n) if i != hovered_idx] + ([hovered_idx] if hovered_idx != -1 else [])
            for i in order:
                cx = start_x + i * spacing
                is_hov = (i == hovered_idx)
                cy = 588 if is_hov else 630
                w_c, h_c = (154, 214) if is_hov else (130, 184)
                playable = cb.can_play_card(i)
                ArtRenderer.draw_card(c, cb.hand[i], cx, cy, w=w_c, h=h_c, hovered=is_hov, playable=playable)
                c.create_text(cx, cy + h_c / 2 - 9, text=f"[{i + 1}]", fill="#ffd54f", font=(UI_FONT, 8, "bold"))
                if playable and not cb.pile_viewer:
                    self.ui_buttons.append((int(cx - w_c / 2), int(cy - h_c / 2), int(cx + w_c / 2), int(cy + h_c / 2),
                                            lambda idx=i, sx=cx, sy=cy: cb.play_card(idx, (sx, sy))))

        # Banner (Tur başlangıcı veya Boss Faz 2)
        if cb.banner_timer > 0 and cb.banner_text:
            c.create_rectangle(WINDOW_W / 2 - 360, 118, WINDOW_W / 2 + 360, 162, fill="#190e29", outline="#ffd54f", width=2)
            c.create_text(WINDOW_W / 2, 140, text=cb.banner_text, fill="#fff59d", font=(FONT_FAMILY, 13, "bold"))

        # Deste inceleme penceresi (D veya X)
        if cb.pile_viewer:
            self._render_pile_viewer()

    def _draw_combat_bars(self, x: float, y: float, hp: int, disp_hp: float, max_hp: int,
                          block: int, statuses: Dict[str, int], name: str):
        c = self.canvas
        bw = 156
        c.create_text(x, y - 16, text=name, fill="#fff8e1", font=(UI_FONT, 10, "bold"))
        c.create_rectangle(x - bw / 2, y - 4, x + bw / 2, y + 14, fill="#24131a", outline="#6d4c41", width=2)
        # Gecikmeli azalan sarı/beyaz iz barı
        dw = int(bw * max(0.0, min(1.0, disp_hp / max(1, max_hp))))
        c.create_rectangle(x - bw / 2 + 1, y - 3, x - bw / 2 + dw, y + 13, fill="#ffd54f", outline="")
        hw = int(bw * max(0.0, min(1.0, hp / max(1, max_hp))))
        c.create_rectangle(x - bw / 2 + 1, y - 3, x - bw / 2 + hw, y + 13, fill="#e53935", outline="")
        c.create_text(x, y + 5, text=f"{hp} / {max_hp}", fill="#ffffff", font=(UI_FONT, 9, "bold"))
        if block > 0:
            c.create_oval(x - bw / 2 - 28, y - 10, x - bw / 2 - 2, y + 16, fill="#1e88e5", outline="#e1f5fe", width=2)
            c.create_text(x - bw / 2 - 15, y + 3, text=f"{block}", fill="#ffffff", font=(UI_FONT, 9, "bold"))

        # Durum efekti ikonları ve sayaçları
        status_meta = {
            "strength": ("💪", "#ffab40"),
            "poison": ("☠", "#76ff03"),
            "burn": ("🔥", "#ff7043"),
            "vulnerable": ("💔", "#ff8a65"),
            "weak": ("⬇", "#ce93d8"),
            "regen": ("✚", "#69f0ae"),
            "thorns": ("✳", "#aed581"),
            "freeze": ("❄", "#80deea"),
        }
        active_st = [(k, v) for k, v in statuses.items() if v > 0 and k in status_meta]
        if active_st:
            sx = x - (len(active_st) - 1) * 26
            for k, v in active_st:
                ico, col = status_meta[k]
                c.create_rectangle(sx - 22, y + 20, sx + 22, y + 40, fill="#1a1426", outline=col, width=1)
                c.create_text(sx, y + 30, text=f"{ico}{v}", fill=col, font=(UI_FONT, 8, "bold"))
                sx += 52

    def _render_pile_viewer(self):
        c = self.canvas
        pile = self.combat.draw_pile if self.combat.pile_viewer == "draw" else self.combat.discard_pile
        title = "ÇEKME DESTESİ" if self.combat.pile_viewer == "draw" else "ATIK DESTESİ"
        c.create_rectangle(110, 70, WINDOW_W - 110, WINDOW_H - 70, fill="#161126", outline="#d4af37", width=3)
        c.create_text(WINDOW_W / 2, 102, text=f"{title} ({len(pile)} Kart)", fill="#ffd54f", font=(FONT_FAMILY, 16, "bold"))
        self._draw_button(WINDOW_W - 220, 84, WINDOW_W - 128, 118, "Kapat [Esc]",
                          lambda: setattr(self.combat, "pile_viewer", None), bg="#6d2331", font_size=10)
        for idx, card in enumerate(pile[:12]):
            col = idx % 6
            row = idx // 6
            ArtRenderer.draw_card(c, card, 215 + col * 170, 240 + row * 230, w=136, h=190)


    # -------------------------------------------------------------------------
    # ANA MENÜ VE TÜM ARAYÜZ PENCERELERİ
    # -------------------------------------------------------------------------
    def _render_main_menu(self):
        c = self.canvas
        # Gece masal gökyüzü
        c.create_rectangle(0, 0, WINDOW_W, WINDOW_H, fill="#0f0b1e", outline="")
        c.create_rectangle(0, 360, WINDOW_W, WINDOW_H, fill="#191230", outline="")
        # Parlayan Dolunay
        c.create_oval(930, 70, 1110, 250, fill="#2e2352", outline="")
        c.create_oval(955, 95, 1085, 225, fill="#fff3b0", outline="#ffd54f", width=3)

        # Yıldızlar ve peri ışıkları
        for sx, sy, sr, spd in self.menu_stars:
            tw = sr * (0.7 + 0.35 * math.sin(self.t * 3 * spd + sx))
            c.create_oval(sx - tw, sy - tw, sx + tw, sy + tw, fill="#fff59d", outline="")

        # Masal Kalesi silüeti
        c.create_polygon(0, 560, 180, 440, 380, 520, 620, 460, 880, 510, 1120, 430, WINDOW_W, 530,
                         WINDOW_W, WINDOW_H, 0, WINDOW_H, fill="#120c21", outline="")
        for tx, tw, th in [(840, 44, 150), (910, 58, 210), (990, 44, 165), (1055, 36, 130)]:
            c.create_rectangle(tx, 520 - th, tx + tw, 520, fill="#1c1433", outline="#3c2b66")
            c.create_polygon(tx - 8, 520 - th, tx + tw / 2, 520 - th - 54, tx + tw + 8, 520 - th,
                             fill="#271c47", outline="#ffd54f")
            c.create_rectangle(tx + tw / 2 - 5, 520 - th + 30, tx + tw / 2 + 5, 520 - th + 48, fill="#ffd54f", outline="")

        # Başlık
        bob = math.sin(self.t * 2.2) * 5
        c.create_text(440, 165 + bob, text="FAIRY TALES", fill="#3d270a", font=(FONT_FAMILY, 54, "bold"))
        c.create_text(436, 160 + bob, text="FAIRY TALES", fill="#ffd54f", font=(FONT_FAMILY, 54, "bold"))
        c.create_text(436, 224 + bob, text="✦  Büyük Masal Kitabı'nın Çalınan 4 Mührü  ✦",
                      fill="#e1bee7", font=(FONT_FAMILY, 16, "italic"))

        # Menü Butonları
        has_save = os.path.exists(SAVE_FILE)
        bx1, bx2 = 260, 610
        self._draw_button(bx1, 300, bx2, 356, "✦  YENİ MASAL BAŞLAT", self.start_new_game,
                          bg="#2f214f", hover_bg="#49337a", border="#ffd54f", font_size=14)
        self._draw_button(bx1, 376, bx2, 432, "📖  DEVAM ET (Kayıttan Yükle)", self.load_game,
                          bg="#1f344d", hover_bg="#2d4c70", border="#4fc3f7", font_size=13, enabled=has_save)
        self._draw_button(bx1, 452, bx2, 508, "🎮  KONTROLLER & REHBER",
                          lambda: self._open_controls(GameState.MAIN_MENU),
                          bg="#27223d", hover_bg="#3e3661", border="#ce93d8", font_size=13)
        self._draw_button(bx1, 528, bx2, 584, "✕  ÇIKIŞ", self.root.destroy,
                          bg="#421c27", hover_bg="#662b3c", border="#ff8a80", font_size=13)

        c.create_text(435, 650, text="4 Biyom • 36 Benzersiz Kart • 24 NPC • 10 Yan Görev • 20 Gizli Hazine",
                      fill="#9fa8da", font=(UI_FONT, 10, "bold"))

    def _open_controls(self, back_state: GameState):
        self.prev_state = back_state
        self.state = GameState.CONTROLS

    def _render_reward_overlay(self):
        c = self.canvas
        cb = self.combat
        c.create_rectangle(150, 74, WINDOW_W - 150, WINDOW_H - 74, fill="#161126", outline="#ffd54f", width=3)
        c.create_text(WINDOW_W / 2, 118, text="✦  ZAFER!  ✦", fill="#ffd54f", font=(FONT_FAMILY, 28, "bold"))

        lvl_txt = f"  •  🎉 SEVİYE ATLADIN! (Sv.{self.player.level})" if cb.leveled_up else ""
        c.create_text(WINDOW_W / 2, 162, text=f"🪙 +{cb.reward_gold} Altın    ★ +{cb.reward_xp} XP{lvl_txt}",
                      fill="#a5ff9c", font=(UI_FONT, 13, "bold"))
        c.create_text(WINDOW_W / 2, 200, text="Destene eklemek için 3 karttan 1'ini seç:",
                      fill="#e0d7f5", font=(FONT_FAMILY, 13))

        for i, card in enumerate(cb.reward_cards):
            cx = 390 + i * 250
            cy = 375
            hov = abs(self.mouse_x - cx) <= 85 and abs(self.mouse_y - cy) <= 115
            ArtRenderer.draw_card(c, card, cx, cy - (10 if hov else 0), w=164, h=226, hovered=hov, playable=True)
            self.ui_buttons.append((cx - 85, cy - 120, cx + 85, cy + 120,
                                    lambda ci=card: self._pick_reward_card(ci)))

        self._draw_button(WINDOW_W // 2 - 150, 560, WINDOW_W // 2 + 150, 610,
                          "Kartı Atla (+20 Bonus Altın Al)", self._skip_reward_card,
                          bg="#2c2440", hover_bg="#423661", border="#90a4ae", font_size=11)

    def _pick_reward_card(self, card: CardInstance):
        in_deck = self.player.add_card(card.card_id, card.upgraded)
        cdef = CARD_DB[card.card_id]
        where = "Aktif Desteye" if in_deck else "Koleksiyona"
        self.add_toast(f"'{cdef.name}{' +' if card.upgraded else ''}' {where} eklendi!", "#ffd54f", 3.2)
        self.state = GameState.EXPLORE

    def _skip_reward_card(self):
        self.player.gold += 20
        self.add_toast("Kart atlandı: +20 Altın kazanıldı!", "#ffd54f", 2.5)
        self.state = GameState.EXPLORE

    def _render_shop_overlay(self):
        c = self.canvas
        npc = self.shop_npc
        if not npc:
            return
        c.create_rectangle(70, 50, WINDOW_W - 70, WINDOW_H - 50, fill="#161126", outline="#d4af37", width=3)
        c.create_text(105, 86, anchor="w", text=f"⚖  {npc.name} — {npc.title}", fill="#ffd54f", font=(FONT_FAMILY, 17, "bold"))
        c.create_text(WINDOW_W - 260, 86, anchor="e", text=f"🪙 Altının: {self.player.gold}", fill="#ffe082", font=(UI_FONT, 13, "bold"))
        self._draw_button(WINDOW_W - 210, 66, WINDOW_W - 96, 104, "Kapat [Esc]",
                          lambda: setattr(self, "state", GameState.EXPLORE), bg="#6d2331", font_size=10)

        # Sekmeler: Satın Al | Kart Yükselt (+)
        self._draw_button(105, 122, 310, 160, "🛒 Kart & İksir Satın Al",
                          lambda: setattr(self, "shop_tab", "buy"),
                          bg="#3c2b66" if self.shop_tab == "buy" else "#221b33", border="#ffd54f", font_size=11)
        self._draw_button(325, 122, 575, 160, "⚒ Kart Yükselt (+ Seviye • 55 Altın)",
                          lambda: setattr(self, "shop_tab", "upgrade"),
                          bg="#3c2b66" if self.shop_tab == "upgrade" else "#221b33", border="#69f0ae", font_size=11)

        if self.shop_tab == "buy":
            # Satılık Kartlar
            c.create_text(110, 188, anchor="w", text="SATILIK KARTLAR:", fill="#b3e5fc", font=(UI_FONT, 11, "bold"))
            for i, cid in enumerate(npc.shop_cards[:6]):
                cdef = CARD_DB[cid]
                cx = 175 + i * 185
                cy = 315
                can_buy = self.player.gold >= cdef.price
                hov = abs(self.mouse_x - cx) <= 72 and abs(self.mouse_y - cy) <= 100
                ArtRenderer.draw_card(c, CardInstance(cid, False, 0), cx, cy, w=140, h=196, hovered=hov, playable=can_buy)
                self._draw_button(cx - 64, cy + 108, cx + 64, cy + 138, f"🪙 {cdef.price} Al",
                                  lambda card_id=cid, cost=cdef.price: self._buy_card(card_id, cost),
                                  bg="#26543a", hover_bg="#367a54", border="#ffd54f", font_size=10, enabled=can_buy)

            # Satılık İksirler
            c.create_text(110, 494, anchor="w", text="SATILIK İKSİRLER:", fill="#a5d6a7", font=(UI_FONT, 11, "bold"))
            for i, pid in enumerate(npc.shop_potions[:4]):
                pdef = POTION_DB[pid]
                px1 = 110 + i * 265
                py1 = 516
                can_buy = self.player.gold >= pdef.price
                c.create_rectangle(px1, py1, px1 + 245, py1 + 148, fill="#221b36", outline=pdef.color, width=2)
                c.create_text(px1 + 122, py1 + 24, text=f"🧪 {pdef.name}", fill=pdef.color, font=(UI_FONT, 11, "bold"))
                c.create_text(px1 + 122, py1 + 66, text=pdef.desc, fill="#eceff1", font=(UI_FONT, 9), width=220, justify=tk.CENTER)
                self._draw_button(px1 + 45, py1 + 106, px1 + 200, py1 + 136, f"🪙 {pdef.price} Satın Al",
                                  lambda pot_id=pid, cost=pdef.price: self._buy_potion(pot_id, cost),
                                  bg="#2b4f6e", hover_bg="#3b6e99", border="#ffd54f", font_size=10, enabled=can_buy)
        else:
            c.create_text(110, 188, anchor="w", text="AKTİF DESTEDEN YÜKSELTİLEBİLİR KARTLAR (Her yükseltme 55 Altın):",
                          fill="#a5ff9c", font=(UI_FONT, 11, "bold"))
            upgradable = [ci for ci in self.player.active_deck if not ci.upgraded and CARD_DB[ci.card_id].card_type != CardType.CURSE]
            if not upgradable:
                c.create_text(WINDOW_W / 2, 380, text="Aktif destendeki tüm kartlar zaten + seviyesinde!", fill="#ffd54f", font=(FONT_FAMILY, 16))
            for idx, ci in enumerate(upgradable[:12]):
                col = idx % 6
                row = idx // 6
                cx = 180 + col * 182
                cy = 315 + row * 238
                can_up = self.player.gold >= 55
                hov = abs(self.mouse_x - cx) <= 68 and abs(self.mouse_y - cy) <= 95
                ArtRenderer.draw_card(c, ci, cx, cy, w=132, h=184, hovered=hov, playable=can_up)
                self._draw_button(cx - 60, cy + 98, cx + 60, cy + 124, "⚒ Yükselt (55)",
                                  lambda inst=ci: self._upgrade_card(inst),
                                  bg="#2d5938", hover_bg="#3e7d4e", border="#a5ff9c", font_size=9, enabled=can_up)

    def _buy_card(self, card_id: str, cost: int):
        if self.player.gold < cost:
            return
        self.player.gold -= cost
        in_deck = self.player.add_card(card_id)
        self.add_toast(f"{CARD_DB[card_id].name} satın alındı ({'Destede' if in_deck else 'Koleksiyonda'})!", "#ffd54f")

    def _buy_potion(self, potion_id: str, cost: int):
        if self.player.gold < cost:
            return
        self.player.gold -= cost
        self.player.add_potion(potion_id, 1)
        self.add_toast(f"{POTION_DB[potion_id].name} çantana eklendi!", "#69f0ae")

    def _upgrade_card(self, card_inst: CardInstance):
        if self.player.gold < 55 or card_inst.upgraded:
            return
        self.player.gold -= 55
        card_inst.upgraded = True
        self.add_toast(f"⚒ {CARD_DB[card_inst.card_id].name}+ seviyesine yükseltildi!", "#a5ff9c")

    def _render_deck_overlay(self):
        c = self.canvas
        p = self.player
        c.create_rectangle(52, 42, WINDOW_W - 52, WINDOW_H - 42, fill="#151024", outline="#d4af37", width=3)
        c.create_text(82, 76, anchor="w",
                      text=f"🃏 KART DESTESİ YÖNETİMİ  •  Aktif Deste: {len(p.active_deck)}/24 (Min 10)  •  Koleksiyon: {len(p.collection)}",
                      fill="#ffd54f", font=(FONT_FAMILY, 15, "bold"))
        self._draw_button(WINDOW_W - 190, 56, WINDOW_W - 76, 94, "Kapat [C / Esc]",
                          lambda: setattr(self, "state", GameState.EXPLORE), bg="#6d2331", font_size=10)

        # Filtre butonları
        filters = [("ALL", "Tümü"), ("ATTACK", "Saldırı"), ("DEFENSE", "Savunma"), ("SKILL", "Büyü"), ("POWER", "Güç")]
        for i, (fkey, flab) in enumerate(filters):
            self._draw_button(82 + i * 116, 108, 188 + i * 116, 140, flab,
                              lambda fk=fkey: (setattr(self, "deck_filter", fk), setattr(self, "deck_scroll", 0)),
                              bg="#43326e" if self.deck_filter == fkey else "#231c38", border="#ffd54f", font_size=10)

        def match_f(ci: CardInstance) -> bool:
            if self.deck_filter == "ALL":
                return True
            return CARD_DB[ci.card_id].card_type.name == self.deck_filter

        # Üst bölüm: Aktif Deste (Tıkla -> Koleksiyona çıkar)
        c.create_text(82, 162, anchor="w", text="AKTİF DESTE (Koleksiyona çıkarmak için karta tıkla):",
                      fill="#80deea", font=(UI_FONT, 10, "bold"))
        act_list = [ci for ci in p.active_deck if match_f(ci)]
        for idx, ci in enumerate(act_list[:8]):
            cx = 148 + idx * 140
            cy = 270
            hov = abs(self.mouse_x - cx) <= 64 and abs(self.mouse_y - cy) <= 92
            ArtRenderer.draw_card(c, ci, cx, cy - (6 if hov else 0), w=126, h=176, hovered=hov, playable=True)
            self.ui_buttons.append((cx - 64, cy - 92, cx + 64, cy + 92,
                                    lambda inst=ci: self._move_card_to_collection(inst)))
        if len(act_list) > 8:
            c.create_text(82, 372, anchor="w", text=f"(+{len(act_list) - 8} kart daha aktif destede — görmek için tür filtresi kullan)",
                          fill="#90a4ae", font=(UI_FONT, 9))

        # Alt bölüm: Koleksiyon (Tıkla -> Aktif Desteye ekle)
        c.create_line(74, 392, WINDOW_W - 74, 392, fill="#4e3d73", width=2)
        c.create_text(82, 412, anchor="w", text="KOLEKSİYON (Aktif desteye eklemek için karta tıkla):",
                      fill="#a5ff9c", font=(UI_FONT, 10, "bold"))
        col_list = [ci for ci in p.collection if match_f(ci)]
        if not col_list:
            c.create_text(WINDOW_W / 2, 540, text="Bu filtrede koleksiyonda bekleyen kart yok.", fill="#78909c", font=(FONT_FAMILY, 13))
        for idx, ci in enumerate(col_list[:8]):
            cx = 148 + idx * 140
            cy = 528
            hov = abs(self.mouse_x - cx) <= 64 and abs(self.mouse_y - cy) <= 92
            ArtRenderer.draw_card(c, ci, cx, cy - (6 if hov else 0), w=126, h=176, hovered=hov, playable=True)
            self.ui_buttons.append((cx - 64, cy - 92, cx + 64, cy + 92,
                                    lambda inst=ci: self._move_card_to_deck(inst)))

    def _move_card_to_collection(self, ci: CardInstance):
        if len(self.player.active_deck) <= 10:
            self.add_toast("Aktif destede en az 10 kart bulunmalıdır!", "#ff8a65", 2.5)
            return
        if ci in self.player.active_deck:
            self.player.active_deck.remove(ci)
            self.player.collection.append(ci)

    def _move_card_to_deck(self, ci: CardInstance):
        if len(self.player.active_deck) >= 24:
            self.add_toast("Aktif deste en fazla 24 kart alabilir!", "#ff8a65", 2.5)
            return
        if ci in self.player.collection:
            self.player.collection.remove(ci)
            self.player.active_deck.append(ci)

    def _render_quests_overlay(self):
        c = self.canvas
        c.create_rectangle(100, 56, WINDOW_W - 100, WINDOW_H - 56, fill="#151024", outline="#d4af37", width=3)
        c.create_text(135, 92, anchor="w", text="📜 GÖREV GÜNLÜĞÜ — Büyük Masal Kitabı'nın 4 Mührü",
                      fill="#ffd54f", font=(FONT_FAMILY, 17, "bold"))
        self._draw_button(WINDOW_W - 240, 72, WINDOW_W - 124, 110, "Kapat [Q / Esc]",
                          lambda: setattr(self, "state", GameState.EXPLORE), bg="#6d2331", font_size=10)

        self._draw_button(135, 126, 330, 162, "Aktif Görevler", lambda: setattr(self, "quest_tab", "active"),
                          bg="#43326e" if self.quest_tab == "active" else "#231c38", font_size=11)
        self._draw_button(345, 126, 550, 162, "Tamamlanan Görevler", lambda: setattr(self, "quest_tab", "completed"),
                          bg="#43326e" if self.quest_tab == "completed" else "#231c38", font_size=11)

        items = [
            (qid, qd) for qid, qd in self.player.quests.items()
            if (self.quest_tab == "active" and qd["status"] in ("active", "ready"))
            or (self.quest_tab == "completed" and qd["status"] == "completed")
        ]
        # Ana görevler önce
        items.sort(key=lambda pair: (not QUEST_DB[pair[0]].is_main, QUEST_DB[pair[0]].stage))

        if not items:
            msg = "Henüz aktif görevin yok! Haritadaki Altın (!) veya Mavi (!) NPC'lerle konuş." if self.quest_tab == "active" else "Henüz tamamlanmış görev yok."
            c.create_text(WINDOW_W / 2, 370, text=msg, fill="#b0bec5", font=(FONT_FAMILY, 14))
            return

        y = 186
        for qid, qd in items[:5]:
            q = QUEST_DB[qid]
            border = "#ffd54f" if q.is_main else "#4fc3f7"
            c.create_rectangle(135, y, WINDOW_W - 135, y + 92, fill="#221b38", outline=border, width=2)
            tag = "★ ANA GÖREV" if q.is_main else "◆ YAN GÖREV"
            st_txt = "✓ TAMAMLANDI" if qd["status"] == "completed" else (
                "✦ TESLİME HAZIR!" if qd["status"] == "ready" else f"İlerleme: {qd['progress']} / {q.target_count}"
            )
            st_col = "#69f0ae" if qd["status"] in ("ready", "completed") else "#ffe082"
            c.create_text(154, y + 20, anchor="w", text=f"[{tag}]  {q.title}  (Aşama {q.stage})",
                          fill=border, font=(FONT_FAMILY, 12, "bold"))
            c.create_text(WINDOW_W - 154, y + 20, anchor="e", text=st_txt, fill=st_col, font=(UI_FONT, 10, "bold"))
            c.create_text(154, y + 48, anchor="w", text=q.description, fill="#e0e0e0", font=(UI_FONT, 9), width=WINDOW_W - 320)
            rew = f"Ödül: 🪙 {q.reward_gold} Altın, ★ {q.reward_xp} XP"
            if q.reward_card:
                rew += f", Kart: {CARD_DB[q.reward_card].name}"
            if q.reward_relic:
                rew += f", Yadigar: {RELIC_DB[q.reward_relic].name}"
            c.create_text(154, y + 76, anchor="w", text=rew, fill="#b3e5fc", font=(UI_FONT, 8, "bold"))
            y += 102

    def _render_inventory_overlay(self):
        c = self.canvas
        p = self.player
        c.create_rectangle(100, 56, WINDOW_W - 100, WINDOW_H - 56, fill="#151024", outline="#d4af37", width=3)
        c.create_text(135, 92, anchor="w", text=f"🎒 ENVANTER, YADİGARLAR VE İKSİRLER  •  🪙 {p.gold} Altın",
                      fill="#ffd54f", font=(FONT_FAMILY, 17, "bold"))
        self._draw_button(WINDOW_W - 240, 72, WINDOW_W - 124, 110, "Kapat [I / Esc]",
                          lambda: setattr(self, "state", GameState.EXPLORE), bg="#6d2331", font_size=10)

        # Sol taraf: Yadigarlar
        c.create_text(135, 144, anchor="w", text=f"✦ YADİGARLAR ({len(p.relics)}):", fill="#ffe082", font=(UI_FONT, 12, "bold"))
        if not p.relics:
            c.create_text(350, 270, text="Henüz yadigar bulmadın.\nGizli hazineleri (F) veya görevleri tamamla!",
                          fill="#90a4ae", font=(FONT_FAMILY, 12), justify=tk.CENTER)
        ry = 172
        for rid in p.relics[:7]:
            r = RELIC_DB[rid]
            c.create_rectangle(135, ry, 620, ry + 66, fill="#221b38", outline=r.color, width=2)
            c.create_oval(148, ry + 15, 184, ry + 51, fill=r.color, outline="#ffffff", width=2)
            c.create_text(200, ry + 22, anchor="w", text=r.name, fill=r.color, font=(FONT_FAMILY, 11, "bold"))
            c.create_text(200, ry + 45, anchor="w", text=r.desc, fill="#eceff1", font=(UI_FONT, 9), width=405)
            ry += 74

        # Sağ taraf: İksirler
        c.create_text(660, 144, anchor="w", text="🧪 İKSİRLER:", fill="#80deea", font=(UI_FONT, 12, "bold"))
        py = 172
        if not p.potions:
            c.create_text(880, 270, text="Çantanda iksir yok.", fill="#90a4ae", font=(FONT_FAMILY, 12))
        for pid, cnt in list(p.potions.items()):
            pot = POTION_DB[pid]
            c.create_rectangle(660, py, WINDOW_W - 135, py + 76, fill="#221b38", outline=pot.color, width=2)
            c.create_text(678, py + 22, anchor="w", text=f"🧪 {pot.name}  (x{cnt})", fill=pot.color, font=(UI_FONT, 11, "bold"))
            c.create_text(678, py + 48, anchor="w", text=pot.desc, fill="#e0e0e0", font=(UI_FONT, 9), width=320)
            if pot.heal > 0:
                self._draw_button(WINDOW_W - 255, py + 20, WINDOW_W - 150, py + 56, "İç",
                                  lambda p_id=pid: self._drink_inventory_potion(p_id),
                                  bg="#26593a", hover_bg="#357d52", border="#69f0ae", font_size=10)
            py += 86

    def _drink_inventory_potion(self, pid: str):
        if self.player.potions.get(pid, 0) <= 0:
            return
        if self.player.hp >= self.player.max_hp:
            self.add_toast("Canın zaten tamamen dolu!", "#a5d6a7")
            return
        self.player.potions[pid] -= 1
        if self.player.potions[pid] <= 0:
            del self.player.potions[pid]
        h = self.player.heal(POTION_DB[pid].heal)
        self.add_toast(f"+{h} Can yenilendi!", "#69f0ae")

    def _render_world_map_overlay(self):
        c = self.canvas
        c.create_rectangle(84, 52, WINDOW_W - 84, WINDOW_H - 52, fill="#140f24", outline="#d4af37", width=3)
        c.create_text(WINDOW_W / 2, 92, text="🗺  DÜNYA HARİTASI VE HIZLI SEYAHAT (4 AŞAMA)",
                      fill="#ffd54f", font=(FONT_FAMILY, 19, "bold"))
        self._draw_button(WINDOW_W - 230, 70, WINDOW_W - 108, 108, "Kapat [M / Esc]",
                          lambda: setattr(self, "state", GameState.EXPLORE), bg="#6d2331", font_size=10)

        # Bağlantı yolu çizgisi
        c.create_line(220, 360, 1060, 360, fill="#6d5630", width=6, dash=(12, 8))

        boss_by_stage = {1: "boss_thornbark", 2: "boss_melisande", 3: "boss_ignis", 4: "boss_malakor"}
        seal_names = {1: "Doğa Mührü", 2: "Ay Mührü", 3: "Kor Mührü", 4: "Masal Mührü"}

        for st in (1, 2, 3, 4):
            pal = BIOME_PALETTES[st]
            unlocked = st in self.player.unlocked_stages
            current = (st == self.player.stage)
            boss_done = boss_by_stage[st] in self.player.defeated_bosses
            loots_found = sum(1 for l in SECRET_LOOT_DB if l.stage == st and l.loot_id in self.player.opened_loots)

            cx = 225 + (st - 1) * 276
            cy = 365
            x1, y1, x2, y2 = cx - 120, cy - 190, cx + 120, cy + 215
            border = "#ffd54f" if current else (pal["ambient_tint"] if unlocked else "#455a64")
            c.create_rectangle(x1, y1, x2, y2, fill=pal["combat_bg_top"] if unlocked else "#1a1822", outline=border, width=3)

            c.create_text(cx, y1 + 28, text=f"AŞAMA {st} ({pal['difficulty']}x)", fill=border, font=(UI_FONT, 10, "bold"))
            c.create_text(cx, y1 + 66, text=pal["name"], fill="#ffffff" if unlocked else "#78909c",
                          font=(FONT_FAMILY, 11, "bold"), width=210, justify=tk.CENTER)

            # Biyom görsel simgesi
            c.create_oval(cx - 42, cy - 68, cx + 42, cy + 16, fill=pal["ground"] if unlocked else "#263238", outline=border, width=2)
            ico = ["🌲", "🌙", "🌋", "🏰"][st - 1]
            c.create_text(cx, cy - 26, text=ico if unlocked else "🔒", fill="#ffffff", font=(UI_FONT, 26))

            c.create_text(cx, cy + 44, text=f"Mühür: {seal_names[st]}", fill="#ffe082" if boss_done else "#b0bec5", font=(UI_FONT, 9, "bold"))
            c.create_text(cx, cy + 68, text="✓ Boss Yenildi" if boss_done else "⚔ Boss Bekliyor",
                          fill="#69f0ae" if boss_done else "#ff8a80", font=(UI_FONT, 9, "bold"))
            c.create_text(cx, cy + 94, text=f"✦ Gizli Hazine: {loots_found} / 5", fill="#ffd54f", font=(UI_FONT, 9))

            if current:
                c.create_rectangle(cx - 86, y2 - 58, cx + 86, y2 - 18, fill="#2e593d", outline="#69f0ae", width=2)
                c.create_text(cx, y2 - 38, text="BURADASIN", fill="#a5ff9c", font=(UI_FONT, 10, "bold"))
            elif unlocked:
                self._draw_button(cx - 86, y2 - 58, cx + 86, y2 - 18, "✦ Hızlı Seyahat",
                                  lambda s=st: self.travel_to_stage(s),
                                  bg="#2d3b66", hover_bg="#425896", border="#80deea", font_size=10)
            else:
                c.create_text(cx, y2 - 38, text="🔒 Kilitli Bölge", fill="#78909c", font=(UI_FONT, 10, "bold"))

        total_loots = len(self.player.opened_loots)
        c.create_text(WINDOW_W / 2, WINDOW_H - 86,
                      text=f"Toplam Keşfedilen Gizli Hazine: {total_loots} / {len(SECRET_LOOT_DB)}   •   Kurtarılan Mühür: {len(self.player.defeated_bosses)} / 4",
                      fill="#e0d7f5", font=(UI_FONT, 11, "bold"))

    def _render_pause_overlay(self):
        c = self.canvas
        c.create_rectangle(WINDOW_W / 2 - 220, 140, WINDOW_W / 2 + 220, 610, fill="#151024", outline="#ffd54f", width=3)
        c.create_text(WINDOW_W / 2, 188, text="DURAKLATILDI", fill="#ffd54f", font=(FONT_FAMILY, 24, "bold"))
        bx1, bx2 = WINDOW_W // 2 - 160, WINDOW_W // 2 + 160
        self._draw_button(bx1, 232, bx2, 282, "▶  Oyuna Devam Et", lambda: setattr(self, "state", GameState.EXPLORE), font_size=12)
        self._draw_button(bx1, 298, bx2, 348, "💾  İlerlemeyi Kaydet (JSON)", self.save_game, bg="#1f4534", hover_bg="#2e664d", border="#69f0ae", font_size=12)
        self._draw_button(bx1, 364, bx2, 414, "📂  Kayıttan Yükle", self.load_game, bg="#1f344d", hover_bg="#2d4c70", border="#4fc3f7", font_size=12)
        self._draw_button(bx1, 430, bx2, 480, "🎮  Kontroller Rehberi", lambda: self._open_controls(GameState.PAUSE), font_size=12)
        self._draw_button(bx1, 496, bx2, 546, "🏠  Ana Menüye Dön", lambda: setattr(self, "state", GameState.MAIN_MENU),
                          bg="#4a1e2a", hover_bg="#6e2c3e", border="#ff8a80", font_size=12)

    def _render_controls_screen(self):
        c = self.canvas
        c.create_rectangle(0, 0, WINDOW_W, WINDOW_H, fill="#120d21", outline="")
        c.create_rectangle(90, 52, WINDOW_W - 90, WINDOW_H - 52, fill="#19132e", outline="#d4af37", width=3)
        c.create_text(WINDOW_W / 2, 96, text="🎮  FAIRY TALES — KONTROLLER VE OYNANIŞ REHBERİ",
                      fill="#ffd54f", font=(FONT_FAMILY, 20, "bold"))

        left_lines = [
            "KEŞİF KONTROLLERİ:",
            "  • W / A / S / D veya Yön Tuşları : 8 yönlü hareket",
            "  • Shift : Hızlı Koşu (Sprint)",
            "  • E veya Space : NPC konuşma, Gizli Loot, Portal",
            "  • F : Masal Sezisi (Yakındaki gizli hazineleri parlatır!)",
            "  • Q : Görev Günlüğü (Ana ve Yan Görevler)",
            "  • C : Kart Destesi ve Koleksiyon Yönetimi",
            "  • I : Envanter, Yadigarlar ve İksirler",
            "  • M veya Tab : Dünya Haritası & 4 Aşama Hızlı Seyahat",
            "  • H : Hızlı Şifa İksiri Kullan",
            "  • Esc : Duraklatma / Kayıt Menüsü",
        ]
        right_lines = [
            "KART SAVAŞI KONTROLLERİ:",
            "  • Fare ile Karta Tıkla veya 1-9 Tuşları : Kart Oyna",
            "  • Düşmana Tıkla veya Tab : Hedef Değiştir",
            "  • Enter veya Space : Turu Bitir",
            "  • D / X : Çekme ve Atık Destelerini İncele",
            "",
            "İPUÇLARI:",
            "  • Altın (!) Ana Görev, Mavi (!) Yan Görev NPC'sidir.",
            "  • Sivil NPC'ler gizli hazineler hakkında ipucu verir!",
            "  • Tüccarlarda kartlarını '+' seviyesine yükseltebilirsin.",
            "  • Final Boss Malakor %50 canda 2. Faza geçer!",
        ]
        y = 154
        for line in left_lines:
            col = "#ffd54f" if line.endswith(":") else "#eceff1"
            c.create_text(130, y, anchor="w", text=line, fill=col, font=(UI_FONT, 11, "bold" if line.endswith(":") else "normal"))
            y += 40
        y = 154
        for line in right_lines:
            col = "#80deea" if line.endswith(":") else "#eceff1"
            c.create_text(675, y, anchor="w", text=line, fill=col, font=(UI_FONT, 11, "bold" if line.endswith(":") else "normal"))
            y += 40

        self._draw_button(WINDOW_W // 2 - 140, WINDOW_H - 122, WINDOW_W // 2 + 140, WINDOW_H - 74,
                          "←  Geri Dön [Esc]", lambda: setattr(self, "state", self.prev_state), font_size=12)

    def _render_game_over(self):
        c = self.canvas
        c.create_rectangle(0, 0, WINDOW_W, WINDOW_H, fill="#170b12", outline="")
        c.create_text(WINDOW_W / 2, 230, text="MASAL YARIDA KALDI...", fill="#ff5252", font=(FONT_FAMILY, 40, "bold"))
        c.create_text(WINDOW_W / 2, 296, text="Karanlık seni alt etti, ancak Masal Kitabı'nın sayfaları yeniden yazılabilir!",
                      fill="#e0d7f5", font=(FONT_FAMILY, 15))
        bx1, bx2 = WINDOW_W // 2 - 190, WINDOW_W // 2 + 190
        self._draw_button(bx1, 365, bx2, 420, "✦  Bölge Girişinde Canlan (Tam Can)", self._respawn_player,
                          bg="#27543c", hover_bg="#397a57", border="#69f0ae", font_size=12)
        self._draw_button(bx1, 440, bx2, 495, "📂  Son Kayıttan Yükle", self.load_game,
                          bg="#223752", hover_bg="#33527a", border="#4fc3f7", font_size=12, enabled=os.path.exists(SAVE_FILE))
        self._draw_button(bx1, 515, bx2, 570, "🏠  Ana Menüye Dön", lambda: setattr(self, "state", GameState.MAIN_MENU),
                          bg="#4a1c28", hover_bg="#6b293a", border="#ff8a80", font_size=12)

    def _respawn_player(self):
        self.player.hp = self.player.max_hp
        self.player.x, self.player.y = STAGE_START_POS[self.player.stage]
        self.cam_x = self.player.x - WINDOW_W / 2
        self.cam_y = self.player.y - WINDOW_H / 2
        self.grace_timer = 2.0
        self.state = GameState.EXPLORE
        self.add_toast("Şifa ışığıyla bölge girişinde canlandın!", "#69f0ae", 3.5)

    def _render_victory_ending(self):
        c = self.canvas
        c.create_rectangle(0, 0, WINDOW_W, WINDOW_H, fill="#130d26", outline="")
        for sx, sy, sr, spd in self.menu_stars:
            c.create_oval(sx - sr, sy - sr, sx + sr, sy + sr, fill="#ffd54f", outline="")
        c.create_rectangle(140, 86, WINDOW_W - 140, WINDOW_H - 86, fill="#1b1433", outline="#ffd54f", width=4)
        c.create_text(WINDOW_W / 2, 160, text="👑  BÜYÜK MASAL KİTABI KURTARILDI!  👑",
                      fill="#ffd54f", font=(FONT_FAMILY, 28, "bold"))
        story = (
            "Hikayeleri Yutan Kral Malakor yenildi ve çalınan Dört Mühür — Doğa, Ay, Kor ve Masal — "
            "yeniden Büyük Masal Kitabı'na kavuştu!\n\n"
            "Zümrüt Orman'da çiçekler açtı, Ay Bataklığı'nın suları berraklaştı, Kül Zirveleri'nin öfkesi dindi "
            "ve Masal Kalesi'nde yeni destanlar yazılmaya başlandı.\n\n"
            f"Kahraman Seviyesi: {self.player.level}  •  Keşfedilen Gizli Hazine: {len(self.player.opened_loots)}/{len(SECRET_LOOT_DB)}  •  "
            f"Toplanan Yadigar: {len(self.player.relics)}/{len(RELIC_DB)}"
        )
        c.create_text(WINDOW_W / 2, 355, text=story, fill="#f5f5f5", font=(FONT_FAMILY, 14),
                      width=WINDOW_W - 360, justify=tk.CENTER)
        self._draw_button(WINDOW_W // 2 - 200, 525, WINDOW_W // 2 + 200, 580,
                          "✦  Özgür Keşfe Devam Et (Yan Görevler & Hazineler)",
                          lambda: setattr(self, "state", GameState.EXPLORE),
                          bg="#2d573d", hover_bg="#3f7a55", border="#ffd54f", font_size=12)
        self._draw_button(WINDOW_W // 2 - 140, 598, WINDOW_W // 2 + 140, 646,
                          "💾  Zafer Kaydını Sakla", self.save_game,
                          bg="#263859", hover_bg="#375182", border="#80deea", font_size=11)


def main():
    root = tk.Tk()
    FairyTalesGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
