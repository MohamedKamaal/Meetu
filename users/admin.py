from django.contrib import admin
from users.models import User, GoogleCredentials

admin.site.register(User)
admin.site.register(GoogleCredentials)
