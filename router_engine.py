"""
Router Engine

This file decides where each message goes.
"""

from typing import Any, Dict

from backend.personalization import PersonalizationEngine

try:
    from .text_processor import analyze_message
except ImportError:  # pragma: no cover - fallback for direct script execution
    from backend.text_processor import analyze_message


class NotificationRouter:

    def __init__(self):
        print("Notification Router Started")
        self.personalization = PersonalizationEngine()
        try:
            from .image_processor import ImageProcessor
            from .voice_processor import VoiceProcessor
            self.image_processor = ImageProcessor()
            self.voice_processor = VoiceProcessor()
        except ImportError:  # pragma: no cover
            from backend.image_processor import ImageProcessor
            from backend.voice_processor import VoiceProcessor
            self.image_processor = ImageProcessor()
            self.voice_processor = VoiceProcessor()

    def detect_type(self, message):
        # Support media_type string or image/voice key presence
        media_type = message.get("media_type")
        if media_type:
            if "/" in str(media_type):
                media_type = str(media_type).split("/")[0]
            return str(media_type).lower().strip()

        if message.get("image") or message.get("media_path") and str(message.get("media_path")).lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
            return "image"

        if message.get("voice") or message.get("media_path") and str(message.get("media_path")).lower().endswith(('.mp3', '.wav', '.opus', '.ogg', '.m4a')):
            return "voice"

        return "text"

    def route_text(
        self,
        message,
        user,
        sender,
        group,
        history,
    ):
        decision = analyze_message(
            message["text"],
            user,
            sender,
            group,
            history,
        )

        user_id = user.get("user_id") or user.get("id") or "default"
        category = message.get("category", "general")
        group_name = group.get("group_name") if group else ""

        return self.personalization.personalize_v2(
            user_id=user_id,
            sender=sender.get("name") if sender else "",
            category=category,
            group=group_name,
            decision=decision,
        )

    def route_image(
        self,
        message,
        user,
        sender,
        group,
        history,
    ):
        image_path = message.get("media_path") or message.get("image")
        if not image_path:
            return {
                "label": "digest",
                "confidence": 0.50,
                "reason": "No image path provided for routing",
            }
        
        # Analyze image using visual engine
        result = self.image_processor.analyze(image_path)
        ocr_text = result.get("ocr_text", "")
        caption = result.get("caption", "")
        category_info = result.get("category", {})
        category = category_info.get("category", "general") if isinstance(category_info, dict) else str(category_info or "general")
        
        # Combine image content to text
        combined_text = f"{caption}. OCR Text: {ocr_text}"
        message_copy = message.copy()
        message_copy["text"] = combined_text
        message_copy["category"] = category
        
        # Run text routing
        decision = self.route_text(message_copy, user, sender, group, history)
        
        # Merge results
        decision["caption"] = caption
        decision["ocr_text"] = ocr_text
        decision["scam_risk"] = result.get("scam_risk", 0.0)
        decision["confidence"] = max(decision.get("confidence", 0.5), result.get("confidence", 0.5))
        return decision

    def route_voice(
        self,
        message,
        user,
        sender,
        group,
        history,
    ):
        audio_path = message.get("media_path") or message.get("voice")
        if not audio_path:
            return {
                "label": "digest",
                "confidence": 0.50,
                "reason": "No audio path provided for voice routing",
            }
            
        # Analyze voice using speech engine
        result = self.voice_processor.analyze(audio_path)
        transcript = result.get("transcript", "")
        category = result.get("category", "general")
        
        # Combine voice content to text
        message_copy = message.copy()
        message_copy["text"] = transcript
        message_copy["category"] = category
        
        # Run text routing
        decision = self.route_text(message_copy, user, sender, group, history)
        
        # Merge results
        decision["transcript"] = transcript
        decision["scam_risk"] = result.get("scam_risk", 0.0)
        decision["urgency"] = result.get("urgency_score", 0.15)
        decision["confidence"] = max(decision.get("confidence", 0.5), result.get("category_confidence", 0.5))
        return decision

    def route(
        self,
        message,
        user=None,
        sender=None,
        group=None,
        history=None,
    ):
        # Convert message to dict if it's pandas Series/other
        if not isinstance(message, dict):
            try:
                message = dict(message)
            except Exception:
                pass

        # Standardize text content
        text_content = message.get("text") or message.get("message") or message.get("message_text") or ""
        message["text"] = text_content

        user_id = message.get("user_id") or "default"
        user_id_str = str(user_id)

        # Ensure user profile exists / is populated
        if user is None:
            if not self.personalization.user_exists(user_id_str):
                self.personalization.add_user(user_id_str)
            profile = self.personalization.get_user_profile(user_id_str) or {}
            user = {
                "user_id": user_id_str,
                "name": message.get("user_name") or "User",
                "favorite_categories": profile.get("favorite_categories", []),
                "muted_categories": profile.get("muted_categories", []),
                "trusted_senders": profile.get("trusted_senders", []),
                "allow_business": profile.get("business_allowed", True),
                "scam_sensitivity": "high"
            }
        elif not isinstance(user, dict):
            try:
                user = dict(user)
            except Exception:
                pass

        # Ensure sender details
        if sender is None:
            sender_name = message.get("sender") or message.get("sender_name") or "Unknown"
            is_trusted = sender_name in user.get("trusted_senders", [])
            is_business = False
            if not self.personalization.business_df.empty:
                is_business = sender_name in self.personalization.business_df["business_name"].values
            sender = {
                "name": sender_name,
                "trusted": is_trusted,
                "business": is_business,
                "spam_score": 0.05,
            }
        elif not isinstance(sender, dict):
            try:
                sender = dict(sender)
            except Exception:
                pass

        # Ensure group details
        if group is None:
            group_name = message.get("group") or message.get("group_name") or ""
            group = {
                "group_name": group_name,
                "muted": False,
                "pinned": False,
                "mentioned": False
            }
        elif not isinstance(group, dict):
            try:
                group = dict(group)
            except Exception:
                pass

        # Ensure history details
        if history is None:
            history = {
                "previous_messages": 0,
                "open_rate": 0.50,
                "reply_rate": 0.10,
                "ignored": 0
            }
        elif not isinstance(history, dict):
            try:
                history = dict(history)
            except Exception:
                pass

        message_type = self.detect_type(message)

        if message_type == "text":
            return self.route_text(
                message,
                user,
                sender,
                group,
                history,
            )

        if message_type == "image":
            return self.route_image(
                message,
                user,
                sender,
                group,
                history,
            )

        if message_type == "voice":
            return self.route_voice(
                message,
                user,
                sender,
                group,
                history,
            )

        return {
            "label": "digest",
            "confidence": 0.50,
            "reason": "Unknown Message",
        }