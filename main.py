''' Livetrack redirect '''
# [START gae_python38_app]
# [START gae_python3_app]

import logging
import traceback

from flask import Flask, request, redirect
from werkzeug.middleware.proxy_fix import ProxyFix
from google.cloud import ndb
from parse import get_livetrack_urls
from entities import Visit, Activity

client = ndb.Client()

def ndb_wsgi_middleware(wsgi_app):
    ''' Wrap request in ndb context '''
    def middleware(environ, start_response):
        with client.context():
            return wsgi_app(environ, start_response)

    return middleware

app = Flask(__name__)
# Wrap the app in middleware.
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=2)
app.wsgi_app = ndb_wsgi_middleware(app.wsgi_app)

@app.errorhandler(Exception)
def handle_exception(e):
    """Return full traceback for unhandled exceptions so errors are visible on GCP."""
    logging.exception(e)
    return traceback.format_exc(), 500, {'Content-Type': 'text/plain'}

@app.route('/')
def redirect_to_activity():
    """On default navigation, redirect to the latest activity"""
    visit = Visit(ip=request.remote_addr)
    visit.put_async()
    lastact = Activity.query().order(-Activity.date).fetch(1)
    if not lastact:
        return 'No activities have been registered yet.', 404
    return redirect(lastact[0].url)

@app.route('/_ah/mail/<string:to_address>', methods=['POST'])
def mail(to_address: str):
    """On received email, parse an activity URL and store it"""
    logging.info('Received mail to %s (%d bytes)', to_address, len(request.data))
    urls = get_livetrack_urls(request.data)
    logging.info('Found %d URL(s) in mail: %s', len(urls), urls)

    for url in urls:
        act = Activity(url=url)
        act.put()
        logging.info('Stored activity URL: %s', url)

    return '', 204

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8080, debug=True)

# [END gae_python3_app]
# [END gae_python38_app]
