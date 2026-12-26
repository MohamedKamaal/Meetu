from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

def send_mail(
    subject:str,
    text_template:str,
    html_template:str,
    context:dict,    
    from_email:str,
    to:list[str],
):
    text_body = render_to_string(
        text_template,
        context
    )
    html_body = render_to_string(
        html_template,
        context
    )
    email = EmailMultiAlternatives(subject,text_body,from_email,to)
    email.attach_alternative(html_body,"txt/html")
    email.send()
