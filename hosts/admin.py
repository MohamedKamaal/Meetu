from django.contrib import admin
from hosts.models import Host, GoogleCredentials

admin.site.register(Host)
admin.site.register(GoogleCredentials)
