import os
from django.conf import settings
from django.db import models


class Conversation(models.Model):
    farmer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                               related_name='farmer_conversations')
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name='buyer_conversations')
    post = models.ForeignKey('listings.CropPost', null=True, blank=True,
                             on_delete=models.SET_NULL)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('farmer', 'buyer')
        ordering = ['-updated_at']

    def other_user(self, user):
        return self.buyer if user.id == self.farmer_id else self.farmer

    def __str__(self):
        return f"{self.buyer.username} ↔ {self.farmer.username}"


class Message(models.Model):
    IMAGE_EXT = ('.jpg', '.jpeg', '.png', '.gif', '.webp')

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE,
                                     related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.TextField(blank=True)
    attachment = models.FileField(upload_to='chat/%Y/%m/', blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    @property
    def filename(self):
        return os.path.basename(self.attachment.name)

    @property
    def is_image(self):
        return self.attachment.name.lower().endswith(self.IMAGE_EXT)

    def __str__(self):
        return f"{self.sender.username}: {self.text[:30] or self.filename}"