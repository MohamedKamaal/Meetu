import factory 
from hosts.models import Host 
from factory.django import mute_signals
from django.db.models.signals import post_save

class HostFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Host 
    
    email = factory.Sequence(
        lambda n:f"host_{n}@yahoo.com"
    )
    full_name = factory.Faker("name")
        
@mute_signals(post_save)
class HostWithoutSignalFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Host 
    
    email = factory.Sequence(
        lambda n:f"host_{n}@yahoo.com"
    )
    full_name = factory.Faker("name")
        