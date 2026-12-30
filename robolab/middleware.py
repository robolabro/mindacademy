from django.conf import settings


class RobolabHostMiddleware:
    """
    Același serviciu Railway servește două site-uri: cererile venite pe un
    domeniu din ROBOLAB_HOSTS primesc URL-urile robolab.ro, restul rămân
    pe mindacademy.ro. Validarea domeniului o face în continuare ALLOWED_HOSTS.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.hosts = {h.lower() for h in settings.ROBOLAB_HOSTS}

    def __call__(self, request):
        host = request.META.get('HTTP_HOST', '').split(':')[0].lower()
        if host not in self.hosts:
            return self.get_response(request)

        request.urlconf = 'robolab.urls'
        request.robolab_live = host in settings.ROBOLAB_LIVE_HOSTS
        response = self.get_response(request)
        if not request.robolab_live:
            # Domeniile de previzualizare nu trebuie să ajungă în Google.
            response['X-Robots-Tag'] = 'noindex, nofollow'
        return response
