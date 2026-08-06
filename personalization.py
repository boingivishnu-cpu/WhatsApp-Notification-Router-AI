"""
===========================================
Personalization Engine
===========================================
"""

from collections import defaultdict
from pathlib import Path
from typing import Any, Dict

import pandas as pd

try:
    from .config import USERS_CSV, INTERACTIONS_CSV, GROUPS_CSV, BUSINESSES_CSV
except ImportError:  # pragma: no cover - fallback for direct script execution
    from backend.config import USERS_CSV, INTERACTIONS_CSV, GROUPS_CSV, BUSINESSES_CSV


class PersonalizationEngine:
    def __init__(self):
        self.preferences = defaultdict(dict)
        self.users_df = pd.DataFrame()
        self.interactions_df = pd.DataFrame()
        self.groups_df = pd.DataFrame()
        self.business_df = pd.DataFrame()

        print("Loading Personalization Engine...")
        self.load_datasets()
        self.build_profiles()
        self.train()
        print("Personalization Engine Ready.")

    def load_datasets(self):
        if Path(USERS_CSV).exists():
            self.users_df = pd.read_csv(USERS_CSV)
            print("Users Loaded")
        else:
            print("users.csv not found")

        if Path(INTERACTIONS_CSV).exists():
            self.interactions_df = pd.read_csv(INTERACTIONS_CSV)
            print("Interactions Loaded")
        else:
            print("interactions.csv not found")

        if Path(GROUPS_CSV).exists():
            self.groups_df = pd.read_csv(GROUPS_CSV)
            print("Groups Loaded")
        else:
            print("groups.csv not found")

        if Path(BUSINESSES_CSV).exists():
            self.business_df = pd.read_csv(BUSINESSES_CSV)
            print("Businesses Loaded")
        else:
            print("businesses.csv not found")

    def build_profiles(self):
        if self.users_df.empty:
            return

        for _, row in self.users_df.iterrows():
            user_id = str(row["user_id"])
            self.preferences[user_id] = {
                "favorite_categories": [],
                "muted_categories": [],
                "trusted_senders": [],
                "important_groups": [],
                "business_allowed": True,
                "engagement_score": 0.5,
            }

    def train(self):
        print("Learning user behaviour...")
        self.learn_trusted_senders()
        self.learn_favorite_categories()
        self.learn_muted_categories()
        self.update_all_users()
        print("Training Complete")
    def category_weight(
        self,
        user_id,
        category,
    ):

        if self.is_favorite_category(
            user_id,
            category,
        ):
            return 1.0

        if self.is_muted_category(
            user_id,
            category,
        ):
            return -1.0

        return 0.0
    def sender_weight(
        self,
        user_id,
        sender,
    ):

        if self.is_trusted_sender(
            user_id,
            sender,
        ):
            return 1.0

        return 0.0
    def group_weight(
        self,
        user_id,
        group,
    ):

        if self.is_important_group(
            user_id,
            group,
        ):
            return 1.0

        return 0.0
    def business_weight(
        self,
        user_id,
    ):

        profile = self.preferences[user_id]

        if profile["business_allowed"]:

            return 1.0

        return -1.0
    def engagement_weight(
        self,
        user_id,
    ):

        return self.preferences[user_id][
            "engagement_score"
        ]
    def preference_score(
        self,
        user_id,
        sender,
        category,
        group,
    ):

        score = 0.50

        score += (
            self.category_weight(
                user_id,
                category,
            ) * 0.25
        )

        score += (
            self.sender_weight(
                user_id,
                sender,
            ) * 0.25
        )

        score += (
            self.group_weight(
                user_id,
                group,
            ) * 0.20
        )

        score += (
            self.business_weight(
                user_id,
            ) * 0.10
        )

        score += (
            self.engagement_weight(
                user_id,
            ) * 0.20
        )

        score = max(0.0, score)

        score = min(1.0, score)

        return round(score,2)
    def apply_preference_score(
        self,
        decision,
        preference_score,
    ):

        if preference_score >= 0.90:

            decision["confidence"] += 0.15

        elif preference_score >= 0.75:

            decision["confidence"] += 0.10

        elif preference_score >= 0.60:

            decision["confidence"] += 0.05

        elif preference_score <= 0.30:

            decision["confidence"] -= 0.10

        decision["confidence"] = min(
            1.0,
            max(
                0.0,
                decision["confidence"],
            ),
        )

        return decision
    def personalize_v2(
        self,
        user_id,
        sender,
        category,
        group,
        decision,
    ):

        score = self.preference_score(

            user_id,

            sender,

            category,

            group,

        )

        decision = self.apply_preference_score(

            decision,

            score,

        )

        decision["preference_score"] = score

        return decision
    def count_user_interactions(self, user_id):
        if self.interactions_df.empty:
            return {}

        data = self.interactions_df[self.interactions_df["user_id"] == user_id]
        return data["action"].value_counts().to_dict()

    def calculate_user_score(self, user_id):
        stats = self.count_user_interactions(user_id)

        opened = stats.get("opened", 0)
        replied = stats.get("replied", 0)
        ignored = stats.get("ignored", 0)
        deleted = stats.get("deleted", 0)
        spam = stats.get("reported_spam", 0)

        score = 0.50
        score += opened * 0.02
        score += replied * 0.05
        score -= ignored * 0.03
        score -= deleted * 0.04
        score -= spam * 0.10

        score = max(0.0, score)
        score = min(1.0, score)
        return round(score, 2)

    def update_engagement_score(self, user_id):
        score = self.calculate_user_score(user_id)

        if user_id in self.preferences:
            self.preferences[user_id]["engagement_score"] = score

        return score

    def update_all_users(self):
        for user_id in self.preferences:
            self.update_engagement_score(user_id)

    def learn_trusted_senders(self):
        if self.interactions_df.empty:
            return

        replied = self.interactions_df[self.interactions_df["action"] == "replied"]

        for _, row in replied.iterrows():
            user = row["user_id"]
            sender = row["sender"]

            if sender not in self.preferences[user]["trusted_senders"]:
                self.preferences[user]["trusted_senders"].append(sender)

    def learn_favorite_categories(self):
        if self.interactions_df.empty:
            return

        opened = self.interactions_df[self.interactions_df["action"] == "opened"]

        for _, row in opened.iterrows():
            user = row["user_id"]
            category = row["category"]

            if category not in self.preferences[user]["favorite_categories"]:
                self.preferences[user]["favorite_categories"].append(category)

    def learn_muted_categories(self):
        if self.interactions_df.empty:
            return

        ignored = self.interactions_df[self.interactions_df["action"] == "ignored"]

        for _, row in ignored.iterrows():
            user = row["user_id"]
            category = row["category"]

            if category not in self.preferences[user]["muted_categories"]:
                self.preferences[user]["muted_categories"].append(category)

    def add_user(self, user_id):
        if user_id not in self.preferences:
            self.preferences[user_id] = {
                "favorite_categories": [],
                "muted_categories": [],
                "trusted_senders": [],
                "important_groups": [],
                "business_allowed": True,
                "engagement_score": 0.5,
            }

    def add_favorite_category(self, user_id, category):
        self.preferences[user_id]["favorite_categories"].append(category)

    def mute_category(self, user_id, category):
        self.preferences[user_id]["muted_categories"].append(category)

    def add_trusted_sender(self, user_id, sender):
        self.preferences[user_id]["trusted_senders"].append(sender)

    def add_important_group(self, user_id, group):
        self.preferences[user_id]["important_groups"].append(group)

    def calculate_engagement_score(self, opened, replied, ignored):
        score = 0.50
        score += opened * 0.20
        score += replied * 0.30
        score -= ignored * 0.20
        score = max(0.0, score)
        score = min(1.0, score)
        return round(score, 2)

    def is_favorite_category(self, user_id, category):
        return category in self.preferences[user_id]["favorite_categories"]

    def is_muted_category(self, user_id, category):
        return category in self.preferences[user_id]["muted_categories"]

    def is_trusted_sender(self, user_id, sender):
        return sender in self.preferences[user_id]["trusted_senders"]

    def is_important_group(self, user_id, group):
        return group in self.preferences[user_id]["important_groups"]

    def personalization_score(self, user_id, sender, category, group):
        score = 0.50

        if self.is_favorite_category(user_id, category):
            score += 0.20

        if self.is_trusted_sender(user_id, sender):
            score += 0.20

        if self.is_important_group(user_id, group):
            score += 0.15

        if self.is_muted_category(user_id, category):
            score -= 0.40

        score = max(score, 0)
        score = min(score, 1)
        return round(score, 2)

    def adjust_decision(self, decision, score):
        if score >= 0.80:
            decision["confidence"] = min(1.0, decision["confidence"] + 0.10)
            if decision["label"] == "digest":
                decision["label"] = "notify"
        elif score <= 0.25:
            decision["confidence"] = max(0.0, decision["confidence"] - 0.20)
            if decision["label"] == "notify":
                decision["label"] = "digest"

        return decision

    def personalize(self, user_id, sender, category, group, decision):
        score = self.personalization_score(user_id, sender, category, group)
        return self.adjust_decision(decision, score)

    def get_user_profile(self, user_id):
        return self.preferences.get(str(user_id), None)

    def user_exists(self, user_id):
        return str(user_id) in self.preferences


def personalize_message(
    message: str,
    user_id: str = "default",
    sender: str = "",
    category: str = "general",
    group: str = "",
    decision: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    _ = message
    engine = PersonalizationEngine()

    if decision is None:
        decision = {"label": "digest", "confidence": 0.50, "reason": "Default"}

    return engine.personalize(user_id, sender, category, group, decision)
