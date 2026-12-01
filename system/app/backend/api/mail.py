"""E-mail for DF_AUTH_MODE=accounts (FR-79): one queue, two back ends.

Every message is written to `email_outbox` inside the transaction that caused it. With `DF_MAIL_BACKEND=outbox`
(the default, the local profile and every test) it stays there and nothing is sent: no network connection is ever
opened. With `smtp` a background task of the API (`deliver_pending`) sends what is queued and empties `body` once a
message is sent, so the request that queued it never waits on the mail server and its timing says nothing about
whether the address had an account.

A message carries a link or a notice and **never** a sequence, an observation, a result or a project name. Links put
their token in the URL fragment (`#token=`), which browsers do not send to the server, so no access log holds it.
"""
from __future__ import annotations

import logging
import smtplib
import ssl
import uuid
from datetime import UTC, datetime
from email.message import EmailMessage

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from db.models import EmailOutbox

from .config import Settings

log = logging.getLogger('api.mail')

SUBJECTS = {
    'verify': 'Confirm your address for Degron Footprint',
    'reset': 'Reset your Degron Footprint password',
    'invitation': 'You were invited to a Degron Footprint project',
    'deletion_notice': 'Your Degron Footprint account will be deleted',
    'member_notice': 'A Degron Footprint project you belong to may change owner',
    'ownership_transfer': 'You now own a Degron Footprint project',
}

BODIES = {
    'verify': ('Someone registered this address with Degron Footprint.\n\n'
               'To confirm it, open this link within {hours} hours (it works once):\n{link}\n\n'
               'If it was not you, ignore this message: nothing happens until the link is opened.\n'),
    'reset': ('Someone asked to reset the password of the Degron Footprint account of this address.\n\n'
              'To choose a new password, open this link within {minutes} minutes (it works once):\n{link}\n\n'
              'If it was not you, ignore this message: your password has not changed.\n'),
    'deletion_notice': ('Your Degron Footprint account has not been used for {idle} days.\n\n'
                        'It will be deleted on {when}, with the projects you own (a shared project passes to its '
                        'longest-standing editor). To keep it, sign in before then at {origin}\n'),
    'member_notice': ('A Degron Footprint project you are a member of belongs to an account that will be deleted on '
                      '{when} for inactivity. If you are its longest-standing editor it will pass to you; otherwise '
                      'it will be deleted. Export what you need before then from {origin}\n'),
    # Names no project on purpose (FR-79): the invitee reads the invitation after signing in.
    'invitation': ('You were invited to a project on Degron Footprint.\n\n'
                   'Sign in at {origin} and open your account page to accept or decline it.\n'),
}


def link(settings: Settings, page: str, token: str) -> str:
    return f'{settings.public_origin.rstrip("/")}/{page}#token={token}'


def queue(session: Session, to_address: str, template: str, **values: object) -> str:
    """Write one message to the outbox in the caller's transaction. Returns its id."""
    body = BODIES[template].format(**values)
    message_id = str(uuid.uuid4())
    session.add(EmailOutbox(message_id=message_id, to_address=to_address, template=template, body=body,
                            created_at=datetime.now(UTC)))
    return message_id


def _send(settings: Settings, msg: EmailMessage) -> None:
    if not settings.smtp_host:
        raise RuntimeError('DF_SMTP_HOST is not set')
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=30) as smtp:
        if settings.smtp_starttls:
            smtp.starttls(context=ssl.create_default_context())
        if settings.smtp_username:
            password = settings.smtp_password.get_secret_value() if settings.smtp_password else ''
            smtp.login(settings.smtp_username, password)
        smtp.send_message(msg)


def deliver_pending(factory: sessionmaker[Session], settings: Settings, limit: int = 50) -> int:
    """Send queued messages over SMTP (`DF_MAIL_BACKEND=smtp` only). Returns how many were sent. A failure is
    counted on the message with the exception class only — never the address or the body."""
    if settings.mail_backend != 'smtp':
        return 0
    sent = 0
    with factory() as s:
        pending = s.scalars(select(EmailOutbox).where(EmailOutbox.sent_at.is_(None), EmailOutbox.attempts < 5)
                            .order_by(EmailOutbox.created_at).limit(limit)).all()
        for m in pending:
            msg = EmailMessage()
            msg['From'] = settings.mail_from
            msg['To'] = m.to_address
            msg['Subject'] = SUBJECTS[m.template]
            msg.set_content(m.body or '')
            m.attempts += 1
            try:
                _send(settings, msg)
            except Exception as exc:                     # noqa: BLE001 - recorded, retried by the next run
                m.last_error = type(exc).__name__
                log.warning('mail not sent id=%s template=%s error=%s', m.message_id, m.template, m.last_error)
            else:
                m.sent_at = datetime.now(UTC)
                m.body = None                            # the link has left; do not keep it
                m.last_error = None
                sent += 1
            s.commit()
    return sent
