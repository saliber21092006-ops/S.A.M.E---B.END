"""Tools to carry out database operations"""
import traceback
from django.utils import timezone

from chat.models import Chat, Message
from chat.serializers import MessageSerializer

class DBOperation:
    def __init__(self, query, user=None):
        self.query = query
        self.user = user

    def search_chat_conversations(self, chat_id):
        """Filters conversation in a chat using keywords"""
        if not self.query:
            raise ValueError("Query cannot be empty")

        try:
            # get the chat 
            chat = Chat.objects.get(id=chat_id, user=self.user)
            messages = Message.objects.filter(chat=chat, content__icontains=self.query).order_by("-timestamp")

            if messages:
                serializer = MessageSerializer(messages, many=True)
                return serializer.data

        except Exception:
            traceback.print_exc()
            return {
                "success": False,
                "output": None,
                "error": "An error occured"
            }

    def update_chat_title(self, chat_id, new_title: str) -> str:
        """Updates a chat conversation title with the provided chat id"""
        if not new_title:
            raise ValueError("A new title must be provided")

        try:
            chat = Chat.objects.get(id=chat_id, user=self.user)
            if chat is not None:
                chat.title = new_title
                chat.updated_at = timezone.now()
                chat.save()
                return f"Successfully updated the chat title to '{new_title}'"
        except Exception as e:
            traceback.print_exc()
            return f"Failed: {e}"