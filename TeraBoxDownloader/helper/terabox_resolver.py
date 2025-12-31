"""
Custom TeraBox resolver with cookie support for premium accounts.
Extends TrueLinkResolver to inject authentication cookies.
"""
import aiohttp
from truelink import TrueLinkResolver
from logging import getLogger

LOGS = getLogger(__name__)


class TrueLinkResolverWithCookies:
    """
    Wrapper around TrueLinkResolver that supports passing cookies.

    This class works around the limitation that TrueLinkResolver doesn't
    natively support cookie authentication by monkey-patching the internal
    resolver's session creation.
    """

    def __init__(self, cookies=None, timeout=30, max_retries=3, proxy=None):
        """
        Initialize resolver with optional cookies.

        Args:
            cookies (dict): Dictionary of cookies to inject (e.g., {"ndus": "value"})
            timeout (int): Request timeout in seconds
            max_retries (int): Maximum number of retry attempts
            proxy (str): Proxy URL if needed
        """
        self.cookies = cookies or {}
        self.timeout = timeout
        self.max_retries = max_retries
        self.proxy = proxy
        self._resolver = TrueLinkResolver(
            timeout=timeout,
            max_retries=max_retries,
            proxy=proxy
        )

    def _inject_cookies_into_resolver(self, internal_resolver):
        """
        Inject cookies into the internal resolver's session.

        This patches the _create_session method to add our cookies
        when the session is created.
        """
        if not self.cookies:
            return

        # Store original method
        original_create_session = internal_resolver._create_session

        async def create_session_with_cookies():
            """Patched session creation that includes cookies."""
            if not internal_resolver.session:
                # Create cookie jar with our cookies
                cookie_jar = aiohttp.CookieJar()
                cookie_jar.update_cookies(self.cookies)

                # Create session with cookies
                internal_resolver.session = aiohttp.ClientSession(
                    headers={"User-Agent": internal_resolver.USER_AGENT},
                    timeout=aiohttp.ClientTimeout(total=self.timeout),
                    proxy=self.proxy,
                    cookie_jar=cookie_jar
                )

                LOGS.info(f"Created session with {len(self.cookies)} cookie(s)")

        # Replace the method
        internal_resolver._create_session = create_session_with_cookies

    async def resolve(self, url):
        """
        Resolve a URL with cookie support.

        Args:
            url (str): The URL to resolve

        Returns:
            LinkResult or FolderResult from TrueLinkResolver
        """
        try:
            # Get the internal resolver for this URL
            internal_resolver = self._resolver._get_resolver(url)

            # Inject cookies into it
            self._inject_cookies_into_resolver(internal_resolver)

            # Now resolve the URL
            result = await self._resolver.resolve(url)

            return result

        except Exception as e:
            LOGS.error(f"Error resolving with cookies: {e}")
            raise

    def is_supported(self, url):
        """Check if URL is supported."""
        return self._resolver.is_supported(url)

    async def __aenter__(self):
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit - cleanup sessions."""
        # Close any open sessions in internal resolvers
        if hasattr(self._resolver, '_resolvers'):
            for resolver in self._resolver._resolvers.values():
                if hasattr(resolver, 'session') and resolver.session:
                    await resolver.session.close()
