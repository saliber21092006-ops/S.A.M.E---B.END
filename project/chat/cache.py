from django.core.cache import cache
from django.contrib.auth.models import User
from .models import Chat

class ChatCache:
    def __init__(self, user_id):
        self.cache = cache
        self.cache_key =  user_id

    def _create(self, chats):
        user = User.objects.get(id = self.cache_key)
        key = f"chat_{user.username}_{user.id}"
        value = list(chats)
        self.cache.set(key=key, value=value, timeout=1200) #20 min timeout

    def _get(self, key):
        chats = self.cache.get(key=key)
        return chats

    def _update(self, key):
        pass

    def delete_or_clear(self, key):
        _del = self.cache.delete(key=key)
        if not _del:
            return False
        return True

class MessageCache:
    def __init__(self, chat_id):
        self.cache = cache
        self.chat_id = chat_id

    def create(self, messages):
        key = f"chat_{self.chat_id}_messages_"
        value = list(messages)
        self.cache.set(key=key, value=value, timeout=1200)

    def get(self, key):
        messages = self.cache.get(key=key)
        return messages

    def update(self, key, message=None):
        prev_msgs = self.cache.get(key)
        if not prev_msgs:
            self.create(message)
        prev_msgs.append({
            'id': message.id,
            'chat': message.chat,
            'sender': message.sender,
            'role': message.role,
            'content': message.content,
            'message_type': message.message_type,
            'attachements': message.attachments if message.attachments else [],
            'timestamp': message.timestamp,
            'updated_at': message.updated_at,
            'is_edited': message.is_edited
        })

    def delete(self, key):
        msg = self.cache.delete(key=key)
        if not msg:
            return False
        return True