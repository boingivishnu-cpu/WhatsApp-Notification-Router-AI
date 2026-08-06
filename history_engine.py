"""
===========================================
History Engine
===========================================
"""

from itertools import count

import pandas as pd
from pathlib import Path

from backend.config import (
    MESSAGES_CSV,
    INTERACTIONS_CSV,
)
class HistoryEngine:

    def __init__(self):

        self.messages = pd.DataFrame()

        self.interactions = pd.DataFrame()

        print("Loading History Engine...")

        self.load_data()

        print("History Engine Ready.")
    def load_data(self):

        if Path(MESSAGES_CSV).exists():

            self.messages = pd.read_csv(MESSAGES_CSV)

            print("Messages Loaded")

        else:

            print("messages.csv not found")

        if Path(INTERACTIONS_CSV).exists():

            self.interactions = pd.read_csv(INTERACTIONS_CSV)

            print("Interactions Loaded")

        else:

            print("interactions.csv not found")
    def user_history(
        self,
        user_id,
    ):

        if self.messages.empty:

            return pd.DataFrame()

        return self.messages[
            self.messages["user_id"] == user_id
        ]
    def sender_history(
        self,
        user_id,
        sender,
    ):

        history = self.user_history(user_id)

        if history.empty:

            return history

        return history[
            history["sender"] == sender
        ]
    def sender_message_count(
        self,
        user_id,
        sender,
    ):

        history = self.sender_history(
            user_id,
            sender,
        )

        return len(history)
    def reply_rate(
        self,
        user_id,
        sender,
    ):

        if self.interactions.empty:

            return 0.0

        data = self.interactions[

            (self.interactions["user_id"] == user_id)

            &

            (self.interactions["sender"] == sender)

        ]

        if len(data) == 0:

            return 0.0

        replied = len(

            data[data["action"] == "replied"]

        )

        return replied / len(data)
    def history_score(
        self,
        user_id,
        sender,
    ):

        count = self.sender_message_count(

            user_id,

            sender,

        )

        reply = self.reply_rate(

            user_id,

            sender,

        )

        score = 0.50

        score += min(count / 100, 0.30)

        score += reply * 0.20

        score = min(score, 1.0)

        return round(score, 2)
    def history_context(
        self,
        user_id,
        sender,
    ):

        return {

            "history_score": self.history_score(

                user_id,

                sender,

            ),

            "message_count": self.sender_message_count(

                user_id,

                sender,

            ),

            "reply_rate": self.reply_rate(

                user_id,

                sender,

            )

        }