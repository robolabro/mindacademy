"""
Emailurile robolab.ro, trimise prin API-ul HTTP Resend (nu SMTP, pe care
Railway îl poate bloca în funcție de plan).

Cererea e deja salvată în baza de date când ajungem aici, iar rezultatul fiecărui
email se notează pe ea: un email căzut se vede în admin și se poate retrimite.
"""
import json
import logging
import urllib.error
import urllib.request

from django.conf import settings
from django.template.loader import render_to_string

from .models import Lead

logger = logging.getLogger(__name__)
RESEND_URL = 'https://api.resend.com/emails'


class MailError(Exception):
    pass


def send(to, subject, body, reply_to=None):
    if not settings.ROBOLAB_RESEND_API_KEY:
        raise MailError('ROBOLAB_RESEND_API_KEY nu este setată')
    payload = {
        'from': f'Robolab <{settings.ROBOLAB_FROM_EMAIL}>',
        'to': [to],
        'subject': subject,
        'text': body,
    }
    if reply_to:
        payload['reply_to'] = reply_to
    request = urllib.request.Request(
        RESEND_URL, data=json.dumps(payload).encode(),
        headers={'Authorization': f'Bearer {settings.ROBOLAB_RESEND_API_KEY}',
                 'Content-Type': 'application/json',
                 # Fără un User-Agent propriu, Resend respinge cererile Python cu 403.
                 'User-Agent': 'robolab-site/1.0'})
    try:
        with urllib.request.urlopen(request, timeout=8):
            pass
    except urllib.error.HTTPError as exc:
        raise MailError(f'Resend a răspuns {exc.code}') from exc
    except OSError as exc:
        raise MailError(f'Resend nu răspunde: {exc}') from exc


def deliver(lead):
    """Trimite emailurile care nu au plecat încă. Întoarce True dacă au plecat toate."""
    context = {'lead': lead, 'booking_url': settings.ROBOLAB_BOOKING_URL}
    jobs = [
        ('notify_status', settings.ROBOLAB_NOTIFY_EMAIL, f'Robolab: {lead}', 'notify', lead.email),
        ('confirm_status', lead.email, 'Am primit cererea ta', 'confirm', settings.ROBOLAB_NOTIFY_EMAIL),
    ]
    errors = []
    for field, to, subject, template, reply_to in jobs:
        if getattr(lead, field) == Lead.MailStatus.SENT:
            continue
        try:
            send(to, subject, render_to_string(f'robolab/email/{template}.txt', context).strip(), reply_to)
            setattr(lead, field, Lead.MailStatus.SENT)
        except MailError as exc:
            logger.error('Robolab: email %s nelivrat pentru cererea %s: %s', template, lead.pk, exc)
            setattr(lead, field, Lead.MailStatus.FAILED)
            errors.append(f'{template}: {exc}')
    lead.mail_error = '; '.join(errors)[:300]
    lead.save(update_fields=['notify_status', 'confirm_status', 'mail_error'])
    return not errors
