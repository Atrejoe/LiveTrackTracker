''' Parse complicated input data '''
import logging
from email import message_from_bytes
from re import compile as re_compile

urlsearch = re_compile(r'"(http.*livetrack\.garmin\.com[a-zA-Z0-9\/-]*)"')

def get_livetrack_urls(email_data):
    ''' Search for and return livetrack urls from a livetrack notification email '''
    logging.debug('Parsing email (%d bytes)', len(email_data))
    message = message_from_bytes(email_data)
    body = ''
    if message.is_multipart():
        logging.debug('Email is multipart; walking parts')
        for part in message.walk():
            ctype = part.get_content_type()
            cdispo = str(part.get('Content-Disposition'))

            # skip any text/plain (txt) attachments
            if ctype == 'text/plain' and 'attachment' not in cdispo:
                body = part.get_payload(decode=True)  # decode
                logging.debug('Found plain-text body part (%d bytes)', len(body) if body else 0)
                break
    # not multipart - i.e. plain text, no attachments, keeping fingers crossed
    else:
        logging.debug('Email is not multipart; reading payload directly')
        body = message.get_payload(decode=True)

    if isinstance(body, (bytes, bytearray)):
        body = body.decode('UTF8')

    logging.debug('Email body length after decode: %d chars', len(body))

    urls = []
    url_matches = urlsearch.search(body)
    if url_matches:
        for url in url_matches.groups():
            urls.append(url)

    logging.debug('Extracted %d LiveTrack URL(s): %s', len(urls), urls)
    return urls
