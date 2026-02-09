# Gunicorn configuration file:
# https://docs.gunicorn.org/en/stable/configure.html
# https://docs.gunicorn.org/en/stable/settings.html

import os

# On Render, web services must bind to the port number specified via the `PORT` env var.
# This env var is set automatically by Render for all web services:
# https://render.com/docs/web-services#port-binding
bind = "0.0.0.0:{}".format(os.environ.get("PORT", 5006))

# The default `sync` worker is more suited to CPU/network-bandwidth bound workloads, so we
# instead use the thread based worker type for improved support of blocking I/O workloads:
# https://docs.gunicorn.org/en/stable/design.html#server-model
#
# If you need to further improve the performance of blocking I/O workloads, you may want to
# try the `gevent` worker type, though you will need to disable `preload_app`, enable DB
# connection pooling, and be aware that gevent's monkey patching can break some packages.
#
# Note: When changing the number of instances/workers/threads you will want to make sure you
# do not exceed the maximum number of connections to external services such as DBs.
worker_class = "gthread"

# gunicorn will start this many worker processes. Adjust this based on your Render plan's
# available CPU and RAM resources.
workers = os.environ.get("WEB_CONCURRENCY", 1)

# Each `gthread` worker process will use a pool of this many threads.
threads = 5

# Workers silent for more than this many seconds are killed and restarted.
# Note: This only affects the maximum request time when using the `sync` worker.
# For all other worker types it acts only as a worker heartbeat timeout.
timeout = 20

# After receiving a restart signal, workers have this much time to finish serving requests.
graceful_timeout = 20

# The number of seconds an idle Keep-Alive connection is kept open.
keepalive = 95

# Enable logging of incoming requests to stdout.
accesslog = "-"

# Adjust which fields are included in the access log using a logfmt style.
access_log_format = 'gunicorn method=%(m)s path="%(U)s" status=%(s)s duration=%(M)sms fwd="%({x-forwarded-for}i)s" user_agent="%(a)s"'

if os.environ.get("ENVIRONMENT") == "development":
    # Automatically restart gunicorn when the app source changes in development.
    reload = True
else:
    # Load the app before the worker processes are forked, to reduce memory usage and boot times.
    # We don't enable this in development, since it's incompatible with `reload = True`.
    preload_app = True

    # Use `SO_REUSEPORT` on the listening socket, which allows for more even request
    # distribution between workers. See: https://lwn.net/Articles/542629/
    # We don't enable this in development, since it makes it harder to notice when
    # duplicate gunicorn processes have accidentally been launched (eg in different
    # terminals), since the "address already in use" error no longer occurs.
    reuse_port = True

    # Trust the `X-Forwarded-Proto` header set by the Render proxy during TLS termination,
    # so that HTTPS requests are correctly marked as secure. This allows the WSGI app (in our
    # case, Django) to distinguish between HTTP and HTTPS requests for features like
    # HTTP->HTTPS URL redirection.
    forwarded_allow_ips = "*"
