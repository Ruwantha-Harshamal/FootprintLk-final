# =============================================================================
# FACEBOOK COLLECTOR
# =============================================================================
# Playwright-based collector for Facebook profile data.
# =============================================================================

"""
Facebook Collector

Collects public data from Facebook profiles using Playwright headless browser.
Supports both direct profile collection and native search-based discovery.
"""

import asyncio
import logging
import re
from typing import Dict, Any, List
from bs4 import BeautifulSoup

from .base_collector import BaseCollector
from app.osint.content_scraper import ContentScraper

logger = logging.getLogger(__name__)


class FacebookCollector(BaseCollector):
    """Facebook profile data collector with native search support."""
    
    SEARCH_URL = "https://www.facebook.com/search/people/?q={query}"
    TOP_SEARCH_URL = "https://www.facebook.com/search/top/?q={query}"
    MBASIC_SEARCH_URL = "https://mbasic.facebook.com/search/people/?q={query}"

    def __init__(self, session_manager=None, user_agent=None, proxy=None):
        super().__init__(session_manager=session_manager, user_agent=user_agent, proxy=proxy)
        self.content_scraper = ContentScraper("facebook")

    def get_platform_name(self) -> str:
        """Get platform name."""
        return "facebook"

    async def _settle_search_page(self) -> None:
        """Wait for Facebook's async search UI to render."""
        try:
            await self.page.wait_for_load_state("networkidle", timeout=20000)
        except Exception:
            pass

        await asyncio.sleep(3)

        for _ in range(2):
            await self.page.evaluate("window.scrollBy(0, 600)")
            await asyncio.sleep(2)

        try:
            await self.page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            pass

        await asyncio.sleep(3)

    async def _get_search_dom_stats(self) -> Dict[str, int]:
        """Collect small DOM diagnostics for search result pages."""
        return await self.page.evaluate("""
            () => ({
                articles: document.querySelectorAll('[role="article"]').length,
                listitems: document.querySelectorAll('[role="listitem"]').length,
                fbcdn_imgs: document.querySelectorAll('img[src*="fbcdn.net"]').length,
                all_imgs: document.querySelectorAll('img[src]').length,
                data_src_imgs: document.querySelectorAll('img[data-src]').length,
                bg_fbcdn: Array.from(document.querySelectorAll('[style*="fbcdn"]')).length,
                fb_links: document.querySelectorAll('a[href*="facebook.com"], a[href^="/"]').length,
            })
        """)

    async def _get_page_text_preview(self) -> Dict[str, str]:
        """Capture a short text preview to spot blocked or challenge pages."""
        preview = await self.page.evaluate("""
            () => {
                const title = (document.title || '').trim();
                const bodyText = (document.body?.innerText || '')
                    .replace(/\\s+/g, ' ')
                    .trim()
                    .slice(0, 600);
                return { title, bodyText };
            }
        """)
        return preview or {"title": "", "bodyText": ""}

    async def _extract_live_search_profiles(self, max_results: int) -> List[Dict[str, Any]]:
        """Extract candidate Facebook profile cards from the current page DOM."""
        return await self.page.evaluate(f"""
            () => {{
                const excluded = [
                    '/search/', '/groups/', '/pages/', '/photo', '/watch/',
                    '/marketplace/', '/gaming/', '/events/', '/notifications',
                    '/messages/', '/friends/', '/settings/', '/help/', '/ads/',
                    '/center', '/about/', '/privacy/', '/terms', '/careers/',
                    '/developers', '/login', '/signup', '/recover/',
                    '/checkpoint', '/ajax/', '/sharer/', '/dialog/', '/api/'
                ];

                function resolveHref(href) {{
                    if (!href) return null;
                    if (href.startsWith('/') && !href.startsWith('//')) {{
                        return 'https://www.facebook.com' + href;
                    }}
                    if (href.includes('facebook.com/')) return href;
                    return null;
                }}

                function normalizeUrl(href) {{
                    const idMatch = href.match(/profile\\.php\\?id=(\\d+)/);
                    if (idMatch) return 'https://www.facebook.com/profile.php?id=' + idMatch[1];
                    return href.split('?')[0].replace(/\\/$/, '');
                }}

                function isExcluded(url) {{
                    return excluded.some(ex => url.includes(ex));
                }}

                function textFromLink(link) {{
                    const direct = (link.innerText || link.textContent || '').trim();
                    if (direct) return direct;

                    const aria = (link.getAttribute('aria-label') || '').trim();
                    if (aria) return aria;

                    const nested = Array.from(link.querySelectorAll('span'))
                        .map(el => (el.textContent || '').trim())
                        .find(Boolean);
                    return nested || '';
                }}

                function findProfilePic(container) {{
                    const all = container.querySelectorAll('*');
                    for (const el of all) {{
                        const style = el.getAttribute('style') || '';
                        const bgMatch = style.match(/url\\(["']?(https?:\\/\\/[^"')]+fbcdn\\.net[^"')]+)["']?\\)/);
                        if (bgMatch) return bgMatch[1];

                        const dataSrc = el.getAttribute('data-src') || '';
                        if (dataSrc.includes('fbcdn.net')) return dataSrc;

                        if (el.tagName === 'image' || el.tagName === 'IMAGE') {{
                            const href = el.getAttribute('href') || el.getAttribute('xlink:href') || '';
                            if (href.includes('fbcdn.net')) return href;
                        }}
                    }}

                    for (const el of all) {{
                        try {{
                            const bg = window.getComputedStyle(el).backgroundImage || '';
                            const m = bg.match(/url\\(["']?(https?:\\/\\/[^"')]+fbcdn\\.net[^"')]+)["']?\\)/);
                            if (m) return m[1];
                        }} catch (e) {{}}
                    }}
                    return null;
                }}

                const roots = [
                    ...document.querySelectorAll('[role="main"] [role="article"]'),
                    ...document.querySelectorAll('[role="feed"] [role="article"]'),
                    ...document.querySelectorAll('[role="main"] [role="listitem"]'),
                    ...document.querySelectorAll('[role="main"] a[href]'),
                ];

                const seen = new Set();
                const results = [];
                const maxScanResults = {max_results * 5};

                for (const root of roots) {{
                    if (results.length >= maxScanResults) break;

                    const links = root.matches?.('a[href]') ? [root] : Array.from(root.querySelectorAll('a[href]'));
                    let profileUrl = null;
                    let profileName = null;

                    for (const link of links) {{
                        const resolved = resolveHref(link.getAttribute('href'));
                        if (!resolved || resolved.includes('__tn__')) continue;
                        if (isExcluded(resolved)) continue;

                        const url = normalizeUrl(resolved);
                        const name = textFromLink(link);
                        if (!name || name.length <= 1 || seen.has(url)) continue;

                        profileUrl = url;
                        profileName = name;
                        seen.add(url);
                        break;
                    }}

                    if (!profileUrl) continue;

                    const imgSrc = findProfilePic(root.parentElement || root);
                    results.push({{ url: profileUrl, name: profileName, imgSrc }});
                }}

                return results;
            }}
        """)

    def _page_looks_blocked(self, dom_stats: Dict[str, int], preview: Dict[str, str]) -> bool:
        """Heuristic for challenge/shell pages that should not be treated as genuine zero results."""
        title = (preview.get("title") or "").lower()
        body = (preview.get("bodyText") or "").lower()
        combined = f"{title} {body}"

        no_results_markers = [
            "no results found",
            "we couldn't find anything",
            "we didn't find anything",
        ]
        if any(marker in combined for marker in no_results_markers):
            return False

        blocked_markers = [
            "log in", "login", "sign up", "join facebook", "create new account",
            "checkpoint", "suspicious activity", "confirm it was you",
            "try again later", "temporarily blocked", "security check",
            "your account has been locked",
        ]

        dom_is_empty = (dom_stats or {}).get("fb_links", 0) == 0 and (dom_stats or {}).get("all_imgs", 0) == 0
        return dom_is_empty or any(marker in combined for marker in blocked_markers)

    def _build_profiles_from_candidates(
        self,
        raw_profiles: List[Dict[str, Any]],
        identifier: str,
        max_results: int
    ) -> List[Dict[str, Any]]:
        """Normalize extracted search candidates into profile records."""
        profiles = []
        seen_urls = set()
        query_words = identifier.lower().split()

        for item in raw_profiles:
            url = item.get("url", "")
            name = item.get("name", "")
            if not url or url in seen_urls:
                continue
            seen_urls.add(url)

            id_match = re.search(r'profile\.php\?id=(\d+)', url)
            username = id_match.group(1) if id_match else url.rstrip('/').split('/')[-1]

            name_lower = name.lower()
            username_lower = username.lower()
            if not any(word in name_lower or word in username_lower for word in query_words):
                continue

            profiles.append({
                "name": name,
                "username": username,
                "profile_url": url,
                "profile_image": item.get("imgSrc"),
                "bio": None,
                "location": None,
                "workplace": None,
                "platform": "facebook"
            })
            if len(profiles) >= max_results:
                break

        return profiles

    async def collect(self, url: str, scrape_posts: bool = False, max_posts: int = 20) -> Dict[str, Any]:
        """
        Collect data from a Facebook profile.
        
        Args:
            url: Facebook profile URL
            scrape_posts: Whether to scrape post content (Phase 2)
            max_posts: Maximum number of posts to scrape (default: 20)
        
        Returns:
            Collection results dict
        """
        result = {
            "success": False,
            "platform": "facebook",
            "url": url,
            "html": None,
            "text_blocks": {},
            "about_data": {},   # Structured data from the About page
            "posts": [],  # Phase 2: Post content
            "error": None
        }
        
        try:
            # Navigate to profile with random delay (anti-bot)
            success = await self.navigate_to_url(url, min_delay=2.0, max_delay=5.0)
            if not success:
                result["error"] = "Navigation failed"
                return result

            # Check for login wall
            has_login_wall = await self.check_login_wall()
            if has_login_wall:
                logger.warning(f"Login wall detected for {url}")
                result["error"] = "Login wall detected - session may be expired"
                return result

            # Extract HTML
            html = await self.get_page_html()
            if not html:
                result["error"] = "Failed to extract HTML"
                return result

            result["html"] = html

            # Extract text blocks — use Facebook-specific extraction
            text_blocks = await self._extract_facebook_text_blocks()
            result["text_blocks"] = text_blocks

            # Try to get the profile display name so we can filter it
            # from About page extraction (it appears in every sub-page)
            profile_name = ""
            if isinstance(text_blocks, dict):
                headings = text_blocks.get("headings", [])
                if headings:
                    profile_name = headings[0] if isinstance(headings[0], str) else ""
            if not profile_name:
                # Fallback: grab <title> or first <h1>
                try:
                    profile_name = await self.page.evaluate(
                        "() => { const h1 = document.querySelector('h1'); return h1 ? h1.textContent.trim() : ''; }"
                    ) or ""
                except Exception:
                    pass

            # Navigate to the About page to extract structured personal data
            # (work, education, city, birthday, relationship, etc.)
            about_data = await self._extract_about_page_data(url, profile_name=profile_name)
            result["about_data"] = about_data

            # Phase 2: Scrape post content if requested
            if scrape_posts and self.page:
                try:
                    logger.info(f"[Facebook] Scraping posts from {url} (max: {max_posts})...")
                    posts = await self.content_scraper.scrape_facebook_posts(self.page, url, max_posts)
                    result["posts"] = posts
                    logger.info(f"[Facebook] Scraped {len(posts)} posts")
                except Exception as e:
                    logger.warning(f"[Facebook] Post scraping failed: {e}")
                    result["posts"] = []

            result["success"] = True
            logger.info(f"Successfully collected data from {url}")

        except Exception as e:
            logger.error(f"Error collecting from Facebook {url}: {e}")
            result["error"] = str(e)

        return result

    async def _extract_facebook_text_blocks(self) -> Dict[str, Any]:
        """
        Facebook-specific text extraction that captures the intro/about
        section, profile header, and visible text from the profile page.
        Falls back to the generic base implementation on error.
        """
        if not self.page:
            return {}

        try:
            text_data = await self.page.evaluate("""
                () => {
                    const getText = (selector) => {
                        const elements = document.querySelectorAll(selector);
                        return Array.from(elements)
                            .map(el => el.textContent.trim())
                            .filter(t => t.length > 0 && t.length < 2000);
                    };

                    // 1. Standard blocks
                    const headings = getText('h1, h2, h3');
                    const paragraphs = getText('p');

                    // 2. Spans with meaningful text (Facebook renders most
                    //    profile info in nested <span> elements)
                    const spans = [];
                    document.querySelectorAll('span').forEach(el => {
                        const t = el.textContent.trim();
                        // Only grab spans that look like profile info (5-500 chars)
                        // and skip very short labels or huge blobs
                        if (t.length >= 5 && t.length <= 500) {
                            // Skip known chrome / boilerplate
                            const lower = t.toLowerCase();
                            const skip = [
                                'log in', 'sign up', 'create new account',
                                'forgot password', 'meta ©', 'privacy policy',
                                'terms of service', 'cookie', 'see more',
                                'see less', 'write something', 'add bio',
                                'english (us)', 'report', 'block'
                            ];
                            if (!skip.some(s => lower.includes(s))) {
                                spans.push(t);
                            }
                        }
                    });

                    // 3. Intro / About section: Facebook often wraps its intro
                    //    items in list items within the sidebar area
                    const intro = [];
                    document.querySelectorAll('li, [role="listitem"]').forEach(el => {
                        const t = el.textContent.trim();
                        if (t.length >= 5 && t.length <= 300) {
                            intro.push(t);
                        }
                    });

                    // 4. Divs with bio/about/description class patterns
                    const divs = getText(
                        'div[class*="bio"], div[class*="description"], div[class*="about"], div[class*="intro"]'
                    );

                    return { headings, paragraphs, spans, intro, divs };
                }
            """)

            total = sum(len(v) for v in text_data.values() if isinstance(v, list))
            logger.info(f"[Facebook] Custom text extraction: {total} items across {len(text_data)} groups")
            return text_data

        except Exception as e:
            logger.warning(f"[Facebook] Custom text extraction failed, falling back to base: {e}")
            return await self.extract_text_blocks()

    # ------------------------------------------------------------------
    # JS helper: extract visible text items from a Facebook About sub-page.
    # Accepts the profile display-name so we can skip the header chrome.
    #
    # Uses [role="main"] to scope to the page content (excludes global
    # nav/footer).  A comprehensive skip list filters Facebook UI chrome.
    # Only leaf-level spans (no child <span>) are captured to avoid
    # concatenated junk like "inFocus LK - PodcastSLIIT".
    # ------------------------------------------------------------------
    _FB_ABOUT_EXTRACT_JS = """
        (profileName) => {
            // ── Exact-match skip list (lowercased) ──
            const skipExact = new Set([
                'message', 'more', 'all', 'follow', 'following', 'unfollow',
                'like', 'share', 'send', 'save', 'copy link', 'embed',
                'home', 'about', 'photos', 'videos', 'events', 'reels',
                'friends', 'groups', 'marketplace', 'watch', 'gaming',
                'overview', 'work and education', 'places lived',
                'contact and basic info', 'family and relationships',
                'details about you', 'life events',
                'intro', 'featured', 'posts', 'check-ins',
                'music', 'movies', 'tv shows', 'books', 'likes',
                'sports', 'recent', 'reviews given',
                'create', 'notifications', 'menu',
                'work', 'education', 'places', 'relationship',
                'contact info', 'basic info', 'websites and social links',
                'search facebook',
            ]);
            // ── Partial-match skip list ──
            const skipPartial = [
                'log in', 'sign up', 'meta ©', 'privacy',
                'cookie', 'create new', 'forgot password',
                'report', 'block', 'english (u',
                'terms of service', 'see more', 'see less',
                'edit details', 'add bio', 'add workplace',
                'add a workplace', 'add current city',
                'add hometown', 'add a school', 'add a high school',
                'no places to show', 'no workplaces to show',
                'nothing to show', 'no recent to show',
                'no schools to show', 'no colleges to show',
                'accessibility', 'meta © 20', 'meta platforms',
                'add friend', 'find friends', 'cancel request',
                'friend request', 'respond', 'unfriend',
                'friends since', 'joined facebook',
                'followed by', ' friends', 'mutual friend',
                'suggested for you', 'people you may know',
                'see all friends', 'marketplace',
            ];

            function isSkip(t) {
                const low = t.toLowerCase().trim();
                if (low.length < 3) return true;
                if (skipExact.has(low)) return true;
                if (skipPartial.some(s => low.includes(s))) return true;
                // "N friends" / "N followers" pattern
                if (/^\\d[\\d,. ]*\\s*(friends?|followers?|following|mutual|photos?|videos?|posts?|likes?)/i.test(low)) return true;
                // Profile name itself
                if (profileName && low === profileName.toLowerCase().trim()) return true;
                return false;
            }

            // Use [role="main"] to scope to page content
            const root = document.querySelector('[role="main"]') || document.body;

            const aboutTexts = [];

            // Collect LEAF-LEVEL spans only (no child <span> elements)
            // to avoid concatenated text from parent containers.
            const allSpans = root.querySelectorAll('span');
            for (const span of allSpans) {
                // Skip if this span has child spans — its textContent
                // would be the concatenation of children.
                if (span.querySelector('span')) continue;

                const t = span.textContent.trim();
                if (t.length >= 3 && t.length <= 300 && !isSkip(t)) {
                    aboutTexts.push(t);
                }
            }

            // Also check list items and divs with [dir] attribute
            // (Facebook often uses dir="auto" on content divs)
            const listItems = root.querySelectorAll('li, [role="listitem"]');
            for (const li of listItems) {
                const t = li.textContent.trim();
                if (t.length >= 5 && t.length <= 400 && !isSkip(t)) {
                    aboutTexts.push(t);
                }
            }
            return [...new Set(aboutTexts)];
        }
    """

    async def _fb_load_about_page(self, url: str, profile_name: str = "") -> List[str]:
        """Navigate to a Facebook About sub-page, wait, scroll, extract text."""
        try:
            await self.page.goto(url, wait_until="domcontentloaded", timeout=20000)
        except Exception:
            pass  # timeout is non-fatal
        try:
            await self.page.wait_for_load_state("networkidle", timeout=5000)
        except Exception:
            pass
        await asyncio.sleep(0.6)
        await self.page.evaluate("window.scrollBy(0, 500)")
        await asyncio.sleep(0.35)
        items: list = await self.page.evaluate(self._FB_ABOUT_EXTRACT_JS, profile_name)
        # One quick retry scroll if page rendered late.
        if not items:
            await self.page.evaluate("window.scrollBy(0, 500)")
            await asyncio.sleep(0.3)
            items = await self.page.evaluate(self._FB_ABOUT_EXTRACT_JS, profile_name)
        return items or []

    async def _extract_about_page_data(self, profile_url: str, profile_name: str = "") -> Dict[str, Any]:
        """
        Navigate to the Facebook About page **section by section** and
        extract structured personal data.

        We visit each section-specific sub-page so we know the category from
        the URL itself:
          /about_work_and_education       → work / education
          /about_places                   → places (current city, hometown)
          /about_contact_and_basic_info   → birthday, gender, phone, etc.
          /about_family_and_relationships → relationship status, family

        Returns a dict with extracted fields; empty dict on failure.
        """
        about_data: Dict[str, Any] = {
            'work': [], 'education': [], 'places': [],
            'contact': [], 'basic_info': [], 'relationship': [],
            'personal_details': [], 'life_events': [],
            'bio': None, 'all_items': []
        }
        if not self.page:
            return about_data

        try:
            clean_url = profile_url.rstrip('/')
            is_numeric = 'profile.php' in clean_url

            # Build section URLs
            def _section_url(section_slug: str) -> str:
                if is_numeric:
                    sep = '&' if '?' in clean_url else '?'
                    return f"{clean_url}{sep}sk={section_slug}"
                return f"{clean_url}/{section_slug}"

            primary_sections = [
                ('about_work_and_education',       'work_education'),
                ('about_places',                   'places'),
                ('about_contact_and_basic_info',   'contact_basic'),
                ('about_family_and_relationships', 'relationship'),
                ('about_details',                  'personal_details'),
                ('about_life_events',              'life_events'),
                ('about_overview',                 'overview'),
            ]

            fallback_sections = {
                'work_education': [('directory_education', 'work_education')],
                'places': [('directory_places', 'places')],
                'contact_basic': [
                    ('directory_contact_info', 'contact_basic'),
                    ('directory_basic_info', 'contact_basic'),
                ],
                'relationship': [('directory_relationships', 'relationship')],
                'personal_details': [('directory_personal_details', 'personal_details')],
                'life_events': [('directory_life_events', 'life_events')],
            }

            # ── Empty-state phrases: these indicate the section has no data ──
            empty_phrases = {
                'no recent to show', 'no workplaces to show',
                'no places to show', 'no schools to show',
                'no colleges to show', 'nothing to show',
                'no contact info to show', 'no basic info to show',
                'no relationship info to show', 'no family members to show',
                'no websites to show', 'no social links to show',
                "this page isn't available",
                'the link may be broken, or the page may have been removed. check to         see if the link you\'re trying to open is correct.',
                'go to feed', 'go back', 'visit help centre',
                'social media', 'personal details', 'names',
                'family members', 'category',
            }

            # Progressive dedup: the profile intro (name, workplace,
            # education) is visible inside [role="main"] on EVERY sub-page.
            # We track items seen so far and only keep NEW items per page.
            seen_items: set = set()
            visited_urls: set = set()

            contact_kw = (
                'phone', 'mobile', 'tel', 'email', '@', 'website',
                'www.', 'http://', 'https://', 'contact', 'address'
            )

            def _add_unique(bucket: str, value: str) -> None:
                if bucket not in about_data:
                    return
                clean = value.strip()
                if not clean:
                    return
                if clean not in about_data[bucket]:
                    about_data[bucket].append(clean)

            def _route_overview_item(item_text: str) -> None:
                low = item_text.lower()
                if any(k in low for k in ('works at', 'working at', 'worked at', 'employee', 'manager', 'engineer', 'developer', 'consultant', 'analyst', 'founder', 'director', 'ceo', 'cto', 'coo', 'cfo')):
                    _add_unique('work', item_text)
                elif any(k in low for k in ('studied', 'studies', 'went to', 'goes to', 'university', 'college', 'school', 'class of', 'graduated', 'institute', 'academy', 'sliit')):
                    _add_unique('education', item_text)
                elif any(k in low for k in ('lives in', 'from ', 'hometown', 'current city', 'located in')):
                    _add_unique('places', item_text)
                elif any(k in low for k in ('relationship', 'married', 'single', 'engaged', 'divorced', 'widowed')):
                    _add_unique('relationship', item_text)
                elif any(k in low for k in contact_kw):
                    _add_unique('contact', item_text)
                elif any(k in low for k in ('birth', 'birthday', 'gender', 'pronoun', 'religion', 'religious', 'political', 'interested in', 'languages', 'language')):
                    _add_unique('basic_info', item_text)
                else:
                    _add_unique('personal_details', item_text)

            async def _visit_section(fb_slug: str, category: str) -> None:
                section_url = _section_url(fb_slug)
                if section_url in visited_urls:
                    return
                visited_urls.add(section_url)
                logger.info(f"[Facebook] About sub-page: {section_url}")
                try:
                    raw_items = await self._fb_load_about_page(
                        section_url, profile_name=profile_name
                    )

                    # Filter out empty-state messages
                    items = [
                        it for it in raw_items
                        if it.strip().lower() not in empty_phrases
                    ]

                    # Progressive dedup: keep only items NOT yet seen
                    if seen_items:
                        items = [it for it in items if it.strip().lower() not in seen_items]
                    # Record all items from this page for future pages
                    for it in items:
                        seen_items.add(it.strip().lower())
                    # Also record the raw items (before empty-phrase filter)
                    # so intro items are always excluded from later pages
                    for it in raw_items:
                        seen_items.add(it.strip().lower())

                    logger.info(
                        f"[Facebook] About [{category}] "
                        f"raw={len(raw_items)}, unique={len(items)} items: "
                        f"{items[:10]}"
                    )
                    about_data['all_items'].extend(items)

                    if category == 'work_education':
                        edu_kw = ('university', 'college', 'school',
                                  'studi', 'went to', 'goes to',
                                  'degree', 'class of', 'graduated',
                                  'high school', 'academy', 'institute',
                                  'sliit')  # known abbreviation
                        # Job-title prefixes take priority over edu keywords
                        # (e.g. "Owner and CEO at Yahansa Academy" is a workplace,
                        # not an education entry despite containing "academy")
                        work_kw = ('works at', 'working at', 'worked at',
                                   'host at', 'host of',
                                   'owner', 'ceo', 'cto', 'coo', 'cfo',
                                   'founder', 'co-founder', 'manager', 'director',
                                   'engineer', 'developer', 'employee',
                                   'self-employed', 'consultant', 'analyst',
                                   'designer', 'intern', 'present')
                        for item in items:
                            low = item.lower()
                            # Check work keywords FIRST so job-title entries
                            # like "Owner and CEO at Academy X" are never
                            # misclassified into education.
                            if any(k in low for k in work_kw):
                                about_data['work'].append(item)
                            elif any(k in low for k in edu_kw):
                                about_data['education'].append(item)
                            else:
                                # Remaining items on this page are likely
                                # organisation names or date ranges.
                                if (
                                    len(item.strip()) > 2
                                    and not item.strip().isdigit()
                                    and not re.search(r'^\d[\d,. ]*\s*(followers?|following|friends?)\b', low)
                                ):
                                    about_data['work'].append(item)

                    elif category == 'places':
                        about_data['places'].extend(items)

                    elif category == 'contact_basic':
                        for item in items:
                            low = item.lower()
                            if any(k in low for k in contact_kw):
                                _add_unique('contact', item)
                            else:
                                _add_unique('basic_info', item)

                    elif category == 'relationship':
                        for item in items:
                            _add_unique('relationship', item)

                    elif category == 'personal_details':
                        for item in items:
                            _add_unique('personal_details', item)

                    elif category == 'life_events':
                        for item in items:
                            _add_unique('life_events', item)

                    elif category == 'overview':
                        for item in items:
                            _route_overview_item(item)

                except Exception as sec_err:
                    logger.warning(
                        f"[Facebook] About sub-page [{category}] failed: {sec_err}"
                    )

            for fb_slug, category in primary_sections:
                await _visit_section(fb_slug, category)

            # Conditional fallbacks: only visit heavier directory_* routes when
            # the corresponding primary category produced no useful data.
            missing_category_keys = []
            if not about_data.get('work') and not about_data.get('education'):
                missing_category_keys.append('work_education')
            if not about_data.get('places'):
                missing_category_keys.append('places')
            if not about_data.get('contact') and not about_data.get('basic_info'):
                missing_category_keys.append('contact_basic')
            if not about_data.get('relationship'):
                missing_category_keys.append('relationship')
            if not about_data.get('personal_details'):
                missing_category_keys.append('personal_details')
            if not about_data.get('life_events'):
                missing_category_keys.append('life_events')

            if missing_category_keys:
                logger.info(
                    f"[Facebook] About fallback categories: {missing_category_keys}"
                )
            for missing_key in missing_category_keys:
                for fb_slug, category in fallback_sections.get(missing_key, []):
                    await _visit_section(fb_slug, category)

            total_items = len(about_data.get("all_items", []))
            logger.info(
                f"[Facebook] About page extracted: "
                f"{len(about_data.get('work', []))} work, "
                f"{len(about_data.get('education', []))} education, "
                f"{len(about_data.get('places', []))} places, "
                f"{len(about_data.get('relationship', []))} relationship, "
                f"{len(about_data.get('contact', []))} contact, "
                f"{len(about_data.get('basic_info', []))} basic_info, "
                f"{len(about_data.get('personal_details', []))} personal_details, "
                f"{len(about_data.get('life_events', []))} life_events, "
                f"total_items={total_items}"
            )

        except Exception as e:
            logger.warning(f"[Facebook] About page extraction failed: {e}")

        return about_data
    
    async def search(self, identifier: str, max_results: int = 3, scrape_posts: bool = False, max_posts: int = 20) -> Dict[str, Any]:
        """
        Search Facebook using native search interface.
        
        Args:
            identifier: Name or username to search for
            max_results: Maximum number of profiles to return (default: 3)
            scrape_posts: Whether to scrape post content (Phase 2)
            max_posts: Maximum number of posts to scrape per profile (default: 20)
            
        Returns:
            Dict with search results including profiles found
        """
        search_url = self.SEARCH_URL.format(query=identifier.replace(' ', '+'))
        
        result = {
            "success": False,
            "platform": "facebook",
            "query": identifier,
            "profiles": [],
            "error": None
        }
        
        try:
            logger.info(f"[Facebook] Searching for: {identifier}")

            # Navigate — catch timeout but treat as non-fatal if we land on FB
            try:
                await self.page.goto(search_url, wait_until="domcontentloaded", timeout=90000)
            except Exception as nav_err:
                logger.warning(f"[Facebook] goto timeout/error (non-fatal): {nav_err}")

            # Verify we're on a Facebook page (session redirect is fine)
            current_url = self.page.url if self.page else ""
            if "facebook.com" not in current_url:
                result["error"] = "Navigation to search page failed"
                return result

            # Check if logged in
            if await self.check_login_wall():
                result["error"] = "Not authenticated - session may be expired"
                logger.warning("[Facebook] Login wall detected during search")
                return result

            # Facebook search results load in two waves:
            #   1. Initial page shell (domcontentloaded)
            #   2. AJAX search results rendered by React
            # Strategy: wait for network to calm, then scroll to trigger the virtual
            # list renderer, then wait again for the second AJAX wave to settle.
            try:
                await self.page.wait_for_load_state("networkidle", timeout=20000)
            except Exception:
                pass  # non-fatal

            await asyncio.sleep(3)  # let React mount

            # Scroll down to force virtual list to render profile cards
            await self.page.evaluate("window.scrollBy(0, 600)")
            await asyncio.sleep(2)
            await self.page.evaluate("window.scrollBy(0, 600)")
            await asyncio.sleep(2)

            # Wait for a second networkidle after scrolling (AJAX results)
            try:
                await self.page.wait_for_load_state("networkidle", timeout=15000)
            except Exception:
                pass

            await asyncio.sleep(3)  # final React render buffer

            logger.info(f"[Facebook] Page settled at: {self.page.url}")
            
            # Diagnostic: count key DOM elements before extraction
            dom_stats = await self.page.evaluate("""
                () => ({
                    articles: document.querySelectorAll('[role="article"]').length,
                    listitems: document.querySelectorAll('[role="listitem"]').length,
                    fbcdn_imgs: document.querySelectorAll('img[src*="fbcdn.net"]').length,
                    all_imgs: document.querySelectorAll('img[src]').length,
                    data_src_imgs: document.querySelectorAll('img[data-src]').length,
                    bg_fbcdn: Array.from(document.querySelectorAll('[style*="fbcdn"]')).length,
                    fb_links: document.querySelectorAll('a[href*="facebook.com"], a[href^="/"]').length,
                })
            """)
            logger.info(f"[Facebook] DOM stats: {dom_stats}")
            
            # Extract profile links directly from the live JS-rendered DOM via
            # page.evaluate() — this avoids BeautifulSoup missing AJAX content.
            # Strategy: start from role="article" result cards (Facebook search uses
            # these for each person card). Within each card find both the profile link
            # AND the avatar image. Falls back to link-scan if no articles found.
            raw_profiles = await self.page.evaluate(f"""
                () => {{
                    const excluded = [
                        '/search/', '/groups/', '/pages/', '/photo', '/watch/',
                        '/marketplace/', '/gaming/', '/events/', '/notifications',
                        '/messages/', '/friends/', '/settings/', '/help/', '/ads/',
                        '/center', '/about/', '/privacy/', '/terms', '/careers/',
                        '/developers', '/login', '/signup', '/recover/',
                        '/checkpoint', '/ajax/', '/sharer/', '/dialog/', '/api/'
                    ];
                    
                    function resolveHref(href) {{
                        if (!href) return null;
                        if (href.startsWith('/') && !href.startsWith('//'))
                            return 'https://www.facebook.com' + href;
                        if (href.includes('facebook.com/')) return href;
                        return null;
                    }}
                    
                    function normalizeUrl(href) {{
                        const idMatch = href.match(/profile\\.php\\?id=(\\d+)/);
                        if (idMatch) return 'https://www.facebook.com/profile.php?id=' + idMatch[1];
                        return href.split('?')[0].replace(/\\/$/, '');
                    }}
                    
                    function isExcluded(url) {{
                        return excluded.some(ex => url.includes(ex));
                    }}
                    
                    function findProfilePic(container) {{
                        // Facebook renders profile avatars as CSS background-image on divs,
                        // not as <img src>. Scan all elements for background-image URLs.
                        const all = container.querySelectorAll('*');
                        for (const el of all) {{
                            // CSS background-image on inline style
                            const style = el.getAttribute('style') || '';
                            const bgMatch = style.match(/url\\(["']?(https?:\\/\\/[^"')]+fbcdn\\.net[^"')]+)["']?\\)/);
                            if (bgMatch) return bgMatch[1];
                            
                            // <img data-src> (lazy-loaded)
                            const dataSrc = el.getAttribute('data-src') || '';
                            if (dataSrc.includes('fbcdn.net')) return dataSrc;
                            
                            // SVG <image> tags
                            if (el.tagName === 'image' || el.tagName === 'IMAGE') {{
                                const href = el.getAttribute('href') || el.getAttribute('xlink:href') || '';
                                if (href.includes('fbcdn.net')) return href;
                            }}
                        }}
                        
                        // Fallback: computed style (getPropertyValue only works in browser context)
                        for (const el of all) {{
                            try {{
                                const bg = window.getComputedStyle(el).backgroundImage || '';
                                const m = bg.match(/url\\(["']?(https?:\\/\\/[^"')]+fbcdn\\.net[^"')]+)["']?\\)/);
                                if (m) return m[1];
                            }} catch (e) {{}}
                        }}
                        return null;
                    }}
                    
                    const seen = new Set();
                    const results = [];
                    const maxResults = {max_results * 4};
                    
                    // ── Strategy 1: article-based (each FB search card has role="article") ──
                    const articles = document.querySelectorAll('[role="article"]');
                    for (const article of articles) {{
                        if (results.length >= maxResults) break;
                        const links = article.querySelectorAll('a[href]');
                        let profileUrl = null, profileName = null;
                        for (const link of links) {{
                            const resolved = resolveHref(link.getAttribute('href'));
                            if (!resolved || resolved.includes('__tn__')) continue;
                            if (isExcluded(resolved)) continue;
                            const url = normalizeUrl(resolved);
                            const name = (link.innerText || link.textContent || '').trim();
                            if (name && name.length > 1 && !seen.has(url)) {{
                                profileUrl = url;
                                profileName = name;
                                seen.add(url);
                                break;
                            }}
                        }}
                        if (!profileUrl) continue;
                        const imgSrc = findProfilePic(article);
                        results.push({{ url: profileUrl, name: profileName, imgSrc }});
                    }}
                    
                    // ── Strategy 2: link scan fallback (if no articles found) ──
                    if (results.length === 0) {{
                        const links = document.querySelectorAll('a[href]');
                        for (const link of links) {{
                            if (results.length >= maxResults) break;
                            const resolved = resolveHref(link.getAttribute('href'));
                            if (!resolved || resolved.includes('__tn__')) continue;
                            if (isExcluded(resolved)) continue;
                            const url = normalizeUrl(resolved);
                            if (seen.has(url)) continue;
                            seen.add(url);
                            const name = (link.innerText || link.textContent || '').trim();
                            const imgSrc = findProfilePic(link.parentElement?.parentElement || link);
                            if (name && name.length > 1) {{
                                results.push({{ url, name, imgSrc }});
                            }}
                        }}
                    }}
                    
                    return results;
                }}
            """)
            
            logger.info(f"[Facebook] DOM extraction found {len(raw_profiles)} raw links")
            if raw_profiles:
                sample = raw_profiles[0]
                logger.info(f"[Facebook] Sample: name={sample.get('name')!r} imgSrc={'YES:'+str(sample.get('imgSrc',''))[:60] if sample.get('imgSrc') else 'NONE'}")
            
            # Filter by relevance and build profile dicts
            profiles = []
            seen_urls = set()
            query_words = identifier.lower().split()
            for item in raw_profiles:
                url = item.get("url", "")
                name = item.get("name", "")
                if not url or url in seen_urls:
                    continue
                seen_urls.add(url)
                
                # Derive username from URL
                id_match = re.search(r'profile\.php\?id=(\d+)', url)
                username = id_match.group(1) if id_match else url.rstrip('/').split('/')[-1]
                
                name_lower = name.lower()
                username_lower = username.lower()
                is_relevant = any(w in name_lower or w in username_lower for w in query_words)
                if not is_relevant:
                    continue
                
                profiles.append({
                    "name": name,
                    "username": username,
                    "profile_url": url,
                    "profile_image": item.get("imgSrc"),
                    "bio": None,
                    "location": None,
                    "workplace": None,
                    "platform": "facebook"
                })
                if len(profiles) >= max_results:
                    break
            
            # Phase 2: Optionally scrape posts from each profile
            if scrape_posts and profiles:
                logger.info(f"[Facebook] Scraping posts from {len(profiles)} profiles...")
                for profile in profiles:
                    if profile.get("profile_url"):
                        try:
                            # Navigate to profile and scrape posts
                            await self.navigate_to_url(profile["profile_url"], min_delay=2.0)
                            await asyncio.sleep(2)
                            
                            posts = await self.content_scraper.scrape_facebook_posts(
                                self.page, profile["profile_url"], max_posts
                            )
                            profile["posts"] = posts
                            logger.info(f"[Facebook] Scraped {len(posts)} posts from {profile['username']}")
                        except Exception as e:
                            logger.warning(f"[Facebook] Failed to scrape posts from {profile['username']}: {e}")
                            profile["posts"] = []
            
            result["profiles"] = profiles
            result["success"] = True
            result["profile_count"] = len(profiles)
            
            logger.info(f"[Facebook] Search found {len(profiles)} profiles for '{identifier}'")
            
        except Exception as e:
            logger.error(f"[Facebook] Search failed: {e}")
            result["error"] = str(e)
        
        return result
    
    async def search(self, identifier: str, max_results: int = 3, scrape_posts: bool = False, max_posts: int = 20) -> Dict[str, Any]:
        """
        Search Facebook using multiple search routes and better blocked-page detection.
        """
        encoded_query = identifier.replace(' ', '+')
        search_urls = [
            ("people", self.SEARCH_URL.format(query=encoded_query)),
            ("top", self.TOP_SEARCH_URL.format(query=encoded_query)),
            ("mbasic_people", self.MBASIC_SEARCH_URL.format(query=encoded_query)),
        ]

        result = {
            "success": False,
            "platform": "facebook",
            "query": identifier,
            "profiles": [],
            "error": None
        }

        try:
            logger.info(f"[Facebook] Searching for: {identifier}")

            profiles: List[Dict[str, Any]] = []
            last_error = None

            for strategy_name, search_url in search_urls:
                logger.info(f"[Facebook] Search strategy={strategy_name} url={search_url}")

                try:
                    await self.page.goto(search_url, wait_until="domcontentloaded", timeout=90000)
                except Exception as nav_err:
                    logger.warning(f"[Facebook] goto timeout/error for {strategy_name} (non-fatal): {nav_err}")

                current_url = self.page.url if self.page else ""
                if "facebook.com" not in current_url:
                    last_error = "Navigation to search page failed"
                    continue

                if await self.check_login_wall():
                    result["error"] = "Not authenticated - session may be expired"
                    logger.warning("[Facebook] Login wall detected during search")
                    return result

                await self._settle_search_page()

                logger.info(f"[Facebook] Page settled at: {self.page.url}")
                dom_stats = await self._get_search_dom_stats()
                preview = await self._get_page_text_preview()
                logger.info(f"[Facebook] DOM stats ({strategy_name}): {dom_stats}")
                logger.info(
                    f"[Facebook] Page preview ({strategy_name}): "
                    f"title={preview.get('title', '')!r} body={preview.get('bodyText', '')[:180]!r}"
                )

                raw_profiles = await self._extract_live_search_profiles(max_results)
                logger.info(f"[Facebook] DOM extraction found {len(raw_profiles)} raw links using {strategy_name}")
                if raw_profiles:
                    sample = raw_profiles[0]
                    logger.info(
                        f"[Facebook] Sample ({strategy_name}): "
                        f"name={sample.get('name')!r} "
                        f"imgSrc={'YES:'+str(sample.get('imgSrc',''))[:60] if sample.get('imgSrc') else 'NONE'}"
                    )

                profiles = self._build_profiles_from_candidates(raw_profiles, identifier, max_results)
                if profiles:
                    break

                if strategy_name == "mbasic_people":
                    html = await self.get_page_html()
                    if html:
                        parsed_profiles = self._parse_search_results(html, identifier, max_results=max_results)
                        if parsed_profiles:
                            profiles = parsed_profiles[:max_results]
                            logger.info(f"[Facebook] HTML fallback found {len(profiles)} profiles on mbasic")
                            break

                if self._page_looks_blocked(dom_stats, preview):
                    last_error = (
                        "Facebook search page loaded without results UI. "
                        "Session may be challenged, restricted, or served an unsupported layout."
                    )
                else:
                    last_error = f"No matching profiles found via {strategy_name}"

            if not profiles and last_error:
                result["error"] = last_error
                logger.warning(f"[Facebook] {last_error}")
                return result

            if scrape_posts and profiles:
                logger.info(f"[Facebook] Scraping posts from {len(profiles)} profiles...")
                for profile in profiles:
                    if profile.get("profile_url"):
                        try:
                            await self.navigate_to_url(profile["profile_url"], min_delay=2.0)
                            await asyncio.sleep(2)
                            posts = await self.content_scraper.scrape_facebook_posts(
                                self.page, profile["profile_url"], max_posts
                            )
                            profile["posts"] = posts
                            logger.info(f"[Facebook] Scraped {len(posts)} posts from {profile['username']}")
                        except Exception as e:
                            logger.warning(f"[Facebook] Failed to scrape posts from {profile['username']}: {e}")
                            profile["posts"] = []

            result["profiles"] = profiles
            result["success"] = True
            result["profile_count"] = len(profiles)

            logger.info(f"[Facebook] Search found {len(profiles)} profiles for '{identifier}'")

        except Exception as e:
            logger.error(f"[Facebook] Search failed: {e}")
            result["error"] = str(e)

        return result

    def _parse_search_results(self, html: str, query: str, max_results: int = 3) -> List[Dict]:
        """
        Parse Facebook search result HTML to extract profile information.
        
        Args:
            html: Page HTML content
            query: Original search query
            max_results: Maximum number of profiles to return
            
        Returns:
            List of profile dictionaries
        """
        soup = BeautifulSoup(html, 'html.parser')
        profiles = []
        
        try:
            # Facebook search results are in <a> tags with profile links
            # Use string matching instead of regex — BS4 regex matching fails
            # on hrefs containing URL-encoded characters (e.g. %3C / &__tn__=)
            all_links = soup.find_all('a', href=True)
            search_cards = [a for a in all_links if 'facebook.com/' in a.get('href', '')]
            
            seen_urls = set()
            
            for card in search_cards[:max_results * 10]:  # Check more cards to ensure we get max_results valid profiles
                try:
                    profile = {
                        "name": None,
                        "username": None,
                        "profile_url": None,
                        "profile_image": None,
                        "bio": None,
                        "location": None,
                        "workplace": None,
                        "platform": "facebook"
                    }
                    
                    # Extract profile URL
                    href = card.get('href', '')
                    if href:
                        # Skip Facebook's internal photo/tracking links (__tn__=%3C)
                        # — they are thumbnail anchors that duplicate the name link
                        # but have no text content, causing name extraction to fail.
                        if '__tn__' in href:
                            continue
                        if 'facebook.com' in href:
                            # profile.php?id=... — keep the numeric ID query param
                            import re as _re
                            id_match = _re.search(r'profile\.php\?id=(\d+)', href)
                            if id_match:
                                profile_url = f"https://www.facebook.com/profile.php?id={id_match.group(1)}"
                                username_part = id_match.group(1)
                            else:
                                profile_url = href.split('?')[0].rstrip('/')
                                username_part = None
                            
                            # Skip duplicate URLs
                            if profile_url in seen_urls:
                                continue
                            
                            # Non-profile paths to exclude (profile.php handled above)
                            excluded_paths = [
                                '/search/', '/groups/', '/pages/', '/photo', '/watch/', '/marketplace/',
                                '/gaming/', '/events/', '/notifications', '/messages/', '/friends/',
                                '/settings/', '/help/', '/ads/', '/center', '/about/',
                                '/privacy/', '/terms', '/careers', '/developers', '/login', '/signup',
                                '/recover', '/checkpoint', '/ajax/', '/sharer/', '/dialog/', '/api/'
                            ]
                            
                            if not id_match and any(x in profile_url.lower() for x in excluded_paths):
                                continue
                            
                            if not username_part:
                                url_parts = profile_url.split('/')
                                if len(url_parts) > 3:
                                    username_part = url_parts[-1] or url_parts[-2]
                                if not username_part:
                                    continue
                            
                            profile["profile_url"] = profile_url
                            seen_urls.add(profile_url)
                            profile["username"] = username_part
                    
                    if not profile["profile_url"]:
                        continue
                    
                    # Extract name from text content or aria-label
                    name_el = card.find('span') or card
                    if name_el:
                        profile["name"] = name_el.get_text(strip=True)
                    
                    # Try aria-label as fallback for name
                    if not profile["name"]:
                        aria_label = card.get('aria-label', '')
                        if aria_label:
                            profile["name"] = aria_label
                    
                    # Extract profile image
                    img = card.find('img')
                    if img and img.get('src'):
                        profile["profile_image"] = img['src']
                    
                    # Extract bio/description from nearby elements
                    parent = card.find_parent('div')
                    if parent:
                        # Look for description divs
                        desc_divs = parent.find_all('div', recursive=True)
                        for div in desc_divs:
                            text = div.get_text(strip=True)
                            # Look for text that might be bio (reasonable length)
                            if text and len(text) > 10 and len(text) < 500 and text != profile["name"]:
                                profile["bio"] = text
                                break
                    
                    # Only add if we have at least name and URL
                    if profile["name"] and profile["profile_url"]:
                        # Trust Facebook's own search ranking — only do a loose
                        # word-level check so that partial-name matches like
                        # "John" matching "John Doe" are kept, while completely
                        # unrelated noise is still filtered out.
                        name_lower = profile["name"].lower()
                        username_lower = (profile["username"] or "").lower()
                        query_words = query.lower().split()
                        
                        # Accept if ANY query word appears in name or username
                        is_relevant = any(
                            word in name_lower or word in username_lower
                            for word in query_words
                        )
                        
                        if not is_relevant:
                            logger.debug(f"[Facebook] Filtering out unrelated profile: {profile['name']} (@{profile['username']}) - doesn't match '{query}'")
                            continue
                        
                        profiles.append(profile)
                        
                        # Stop if we've reached max_results
                        if len(profiles) >= max_results:
                            break
                        
                except Exception as e:
                    logger.debug(f"Error parsing Facebook search card: {e}")
                    continue
        
        except Exception as e:
            logger.error(f"Error parsing Facebook search results: {e}")
        
        return profiles

    # =============================================================================
    # NEW TWO-PHASE WORKFLOW METHODS
    # =============================================================================
    
    async def search_profiles(
        self, 
        identifier: str, 
        identifier_type: str, 
        max_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Search Facebook for profiles matching the identifier.
        
        Args:
            identifier: Search term (name, email, username, etc.)
            identifier_type: Type of identifier ('name', 'email', 'username', etc.)
            max_results: Maximum number of profiles to return
        
        Returns:
            List of profile dictionaries with basic information
        """
        try:
            logger.info(f"[Facebook] Searching for '{identifier}' (type: {identifier_type})")
            
            await self.initialize_browser()
            
            # Use existing search method
            search_result = await self.search(
                identifier=identifier,
                max_results=max_results,
                scrape_posts=False
            )
            
            # Format results for the new interface
            formatted_profiles = []
            for profile in search_result.get("profiles", []):
                formatted_profile = {
                    "name": profile.get("name"),
                    "username": profile.get("username"),
                    "url": profile.get("profile_url"),
                    "profile_picture": profile.get("profile_image"),  # key used by search()
                    "bio": profile.get("bio"),
                    "verified": profile.get("verified", False),
                    "followers": None,  # Not available in search results
                    "location": profile.get("location")
                }
                formatted_profiles.append(formatted_profile)
            
            await self.close_browser()
            
            logger.info(f"[Facebook] Found {len(formatted_profiles)} profiles in search")
            return formatted_profiles
            
        except Exception as e:
            logger.error(f"[Facebook] Search profiles failed: {str(e)}")
            await self.close_browser()
            return []

    async def collect_profile(
        self,
        profile_url: str,
        scrape_posts: bool = False,
        max_posts: int = 20
    ) -> Dict[str, Any]:
        """
        Collect detailed data from a specific Facebook profile.
        
        Args:
            profile_url: Direct URL to the Facebook profile
            scrape_posts: Whether to also scrape recent posts
            max_posts: Maximum number of posts to scrape
        
        Returns:
            Dict with detailed profile data including posts if requested
        """
        try:
            logger.info(f"[Facebook] Collecting profile data from: {profile_url}")
            
            await self.initialize_browser()
            
            # Use existing collect method
            result = await self.collect(
                url=profile_url,
                scrape_posts=scrape_posts,
                max_posts=max_posts
            )
            
            await self.close_browser()
            
            if result.get("success"):
                logger.info(f"[Facebook] Successfully collected profile data")
                return result
            else:
                logger.warning(f"[Facebook] Failed to collect profile: {result.get('error', 'Unknown error')}")
                return result
                
        except Exception as e:
            logger.error(f"[Facebook] Collect profile failed: {str(e)}")
            await self.close_browser()
            return {
                "success": False,
                "error": str(e),
                "platform": "facebook",
                "url": profile_url
            }