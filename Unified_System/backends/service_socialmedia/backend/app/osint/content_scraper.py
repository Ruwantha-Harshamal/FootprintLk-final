# =============================================================================
# CONTENT SCRAPER
# =============================================================================
# Scrapes post content from social media profiles (Phase 2)
# Extracts captions, hashtags, mentions, locations, dates from posts
# =============================================================================

"""
Content Scraper

Deep profile scraping module that extracts post content from social media profiles.

Features:
- Instagram: Posts, captions, hashtags, locations, dates
- Facebook: Posts, text content, tagged locations, dates
- LinkedIn: Activity posts, articles, dates

Phase 2 of Deep Profile Analysis specification.
"""

import asyncio
import logging
import re
from typing import List, Dict, Optional
from datetime import datetime
from playwright.async_api import Page

logger = logging.getLogger(__name__)


# =============================================================================
# CONTENT SCRAPER CLASS
# =============================================================================

class ContentScraper:
    """
    Scrapes post content from social media profiles.
    
    Supports:
    - Instagram: Profile posts with captions, hashtags, locations
    - Facebook: Timeline posts with text and metadata
    - LinkedIn: Activity posts and articles
    """
    
    def __init__(self, platform: str):
        """
        Initialize content scraper for specific platform.
        
        Args:
            platform: Platform name (instagram, facebook, linkedin)
        """
        self.platform = platform.lower()
        logger.info(f"[{self.platform}] ContentScraper initialized")
    
    # =========================================================================
    # INSTAGRAM POST SCRAPING
    # =========================================================================
    
    async def scrape_instagram_posts(self, page: Page, profile_url: str, max_posts: int = 20) -> List[Dict]:
        """
        Scrapes posts from Instagram profile page.
        
        Args:
            page: Playwright page instance
            profile_url: Profile URL to scrape
            max_posts: Maximum number of posts to collect (default: 20)
        
        Returns:
            List of post dictionaries with:
            - post_url: Direct link to post
            - caption: Full caption text
            - hashtags: List of hashtags
            - mentions: List of mentioned users
            - tagged_location: Location name if tagged
            - date: Post date (ISO format)
            - likes: Number of likes (if visible)
        """
        logger.info(f"[instagram] Scraping posts from {profile_url} (max: {max_posts})")
        posts = []
        
        try:
            # Navigate to profile if not already there
            current_url = page.url
            if profile_url not in current_url:
                await page.goto(profile_url, wait_until="networkidle", timeout=30000)
                await asyncio.sleep(3)
            
            # Scroll to load posts
            logger.debug(f"[instagram] Scrolling to load posts...")
            for scroll in range(3):  # 3 scrolls should load ~18-24 posts
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await asyncio.sleep(2)
            
            # Extract post URLs from profile grid
            logger.debug(f"[instagram] Extracting post URLs from grid...")
            post_urls = await page.evaluate("""
                (maxPosts) => {
                    const posts = [];
                    const postLinks = document.querySelectorAll('a[href*="/p/"], a[href*="/reel/"]');
                    
                    for (const link of postLinks) {
                        const href = link.href;
                        if (href && !posts.includes(href)) {
                            posts.push(href);
                            if (posts.length >= maxPosts) break;
                        }
                    }
                    
                    return posts;
                }
            """, max_posts)
            
            logger.info(f"[instagram] Found {len(post_urls)} post URLs")
            
            # Visit each post to get detailed data
            for idx, post_url in enumerate(post_urls[:max_posts], 1):
                try:
                    logger.debug(f"[instagram] Scraping post {idx}/{len(post_urls)}: {post_url}")
                    post_data = await self._scrape_instagram_post_details(page, post_url)
                    if post_data:
                        posts.append(post_data)
                    
                    # Rate limiting
                    await asyncio.sleep(1.5)
                    
                except Exception as e:
                    logger.warning(f"[instagram] Failed to scrape post {post_url}: {e}")
                    continue
            
            logger.info(f"[instagram] Successfully scraped {len(posts)} posts")
            
        except Exception as e:
            logger.error(f"[instagram] Error scraping posts: {e}")
        
        return posts
    
    async def _scrape_instagram_post_details(self, page: Page, post_url: str) -> Optional[Dict]:
        """
        Visit individual Instagram post to extract full details.
        
        Args:
            page: Playwright page instance
            post_url: URL of the post
        
        Returns:
            Dictionary with post details or None if failed
        """
        try:
            # Navigate to post
            await page.goto(post_url, wait_until="domcontentloaded", timeout=20000)
            await asyncio.sleep(2)
            
            # Extract post data using JavaScript
            post_data = await page.evaluate("""
                () => {
                    const result = {
                        caption: '',
                        hashtags: [],
                        mentions: [],
                        tagged_location: null,
                        date: null,
                        likes: null
                    };
                    
                    // Extract caption
                    const captionSelectors = [
                        'h1',
                        '[role="dialog"] span',
                        'article span',
                        '.x193iq5w span'
                    ];
                    
                    for (const selector of captionSelectors) {
                        const elements = document.querySelectorAll(selector);
                        for (const el of elements) {
                            const text = el.textContent?.trim();
                            if (text && text.length > result.caption.length && text.length < 5000) {
                                result.caption = text;
                            }
                        }
                    }
                    
                    // Extract hashtags from caption
                    if (result.caption) {
                        const hashtagMatches = result.caption.matchAll(/#(\\w+)/g);
                        result.hashtags = [...hashtagMatches].map(m => m[1]);
                        
                        // Extract mentions
                        const mentionMatches = result.caption.matchAll(/@([a-zA-Z0-9._]+)/g);
                        result.mentions = [...mentionMatches].map(m => m[1]);
                    }
                    
                    // Extract location
                    const locationLink = document.querySelector('a[href*="/explore/locations/"]');
                    if (locationLink) {
                        result.tagged_location = locationLink.textContent?.trim();
                    }
                    
                    // Extract date
                    const timeElement = document.querySelector('time');
                    if (timeElement) {
                        result.date = timeElement.getAttribute('datetime');
                    }
                    
                    // Extract likes (if visible)
                    const likesSelectors = [
                        'section span',
                        'button span',
                        'a[href*="/liked_by/"] span'
                    ];
                    
                    for (const selector of likesSelectors) {
                        const elements = document.querySelectorAll(selector);
                        for (const el of elements) {
                            const text = el.textContent?.trim();
                            if (text && /\\d+.*like/i.test(text)) {
                                const match = text.match(/(\\d+[,\\d]*)/);
                                if (match) {
                                    result.likes = parseInt(match[1].replace(/,/g, ''));
                                    break;
                                }
                            }
                        }
                        if (result.likes) break;
                    }
                    
                    return result;
                }
            """)
            
            post_data['post_url'] = post_url
            return post_data
            
        except Exception as e:
            logger.warning(f"[instagram] Error extracting post details from {post_url}: {e}")
            return None
    
    # =========================================================================
    # FACEBOOK POST SCRAPING
    # =========================================================================
    
    async def scrape_facebook_posts(self, page: Page, profile_url: str, max_posts: int = 20) -> List[Dict]:
        """
        Scrapes posts from Facebook profile/timeline.
        
        Args:
            page: Playwright page instance
            profile_url: Profile URL to scrape
            max_posts: Maximum number of posts to collect (default: 20)
        
        Returns:
            List of post dictionaries with:
            - post_url: Direct link to post
            - text_content: Full post text
            - date: Post date (ISO format or relative)
            - reactions: Number of reactions (if visible)
            - tagged_location: Location if tagged
        """
        logger.info(f"[facebook] Scraping posts from {profile_url} (max: {max_posts})")
        posts = []
        
        try:
            # Navigate to profile if not already there
            current_url = page.url
            if profile_url not in current_url:
                await page.goto(profile_url, wait_until="networkidle", timeout=30000)
                await asyncio.sleep(3)
            
            # Scroll to load posts
            logger.debug(f"[facebook] Scrolling to load posts...")
            for scroll in range(4):  # More scrolls for Facebook's lazy loading
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await asyncio.sleep(2.5)
            
            # Extract post data from timeline
            logger.debug(f"[facebook] Extracting posts from timeline...")
            posts_data = await page.evaluate("""
                (maxPosts) => {
                    const posts = [];
                    
                    // Facebook uses various selectors for posts
                    const postElements = document.querySelectorAll('[role="article"], [data-pagelet*="FeedUnit"]');
                    
                    for (const postEl of postElements) {
                        if (posts.length >= maxPosts) break;
                        
                        try {
                            const post = {
                                text_content: '',
                                date: null,
                                post_url: null,
                                reactions: null,
                                tagged_location: null
                            };
                            
                            // Extract text content
                            const textElements = postEl.querySelectorAll('[data-ad-preview="message"], [data-ad-comet-preview="message"], div[dir="auto"]');
                            for (const el of textElements) {
                                const text = el.textContent?.trim();
                                if (text && text.length > post.text_content.length && text.length < 10000) {
                                    post.text_content = text;
                                }
                            }
                            
                            // Extract post URL
                            const linkElements = postEl.querySelectorAll('a[href*="/posts/"], a[href*="/photo"], a[href*="fbid="]');
                            for (const link of linkElements) {
                                const href = link.href;
                                if (href && !href.includes('/share/') && !href.includes('/comment/')) {
                                    post.post_url = href.split('?')[0];  // Remove query params
                                    break;
                                }
                            }
                            
                            // Extract date
                            const timeElements = postEl.querySelectorAll('span a[href*="?"], abbr, span[id]');
                            for (const el of timeElements) {
                                const text = el.textContent?.trim();
                                if (text && /\\d|min|hour|day|week|month|year|ago/i.test(text)) {
                                    post.date = text;
                                    break;
                                }
                            }
                            
                            // Extract reactions count
                            const reactionElements = postEl.querySelectorAll('span[aria-label*="reaction"]');
                            for (const el of reactionElements) {
                                const label = el.getAttribute('aria-label');
                                const match = label?.match(/(\\d+[,\\d]*)/);
                                if (match) {
                                    post.reactions = parseInt(match[1].replace(/,/g, ''));
                                    break;
                                }
                            }
                            
                            // Only add if we have meaningful content
                            if (post.text_content || post.post_url) {
                                posts.push(post);
                            }
                            
                        } catch (err) {
                            console.error('Error parsing post:', err);
                        }
                    }
                    
                    return posts;
                }
            """, max_posts)
            
            logger.info(f"[facebook] Extracted {len(posts_data)} posts from timeline")
            posts = posts_data[:max_posts]
            
        except Exception as e:
            logger.error(f"[facebook] Error scraping posts: {e}")
        
        return posts
    
    # =========================================================================
    # LINKEDIN POST SCRAPING
    # =========================================================================
    
    async def scrape_linkedin_posts(self, page: Page, profile_url: str, max_posts: int = 20) -> List[Dict]:
        """
        Scrapes activity posts from LinkedIn profile.
        
        Args:
            page: Playwright page instance
            profile_url: Profile URL to scrape
            max_posts: Maximum number of posts to collect (default: 20)
        
        Returns:
            List of post dictionaries with:
            - post_url: Direct link to post
            - text_content: Post text
            - date: Post date (relative)
            - reactions: Number of reactions
            - post_type: Type of activity (post, article, share)
        """
        logger.info(f"[linkedin] Scraping posts from {profile_url} (max: {max_posts})")
        posts = []
        
        try:
            # Navigate to activity section
            activity_url = profile_url.rstrip('/') + '/recent-activity/all/'
            logger.debug(f"[linkedin] Navigating to activity: {activity_url}")
            
            await page.goto(activity_url, wait_until="networkidle", timeout=30000)
            await asyncio.sleep(3)
            
            # Scroll to load posts
            logger.debug(f"[linkedin] Scrolling to load activity posts...")
            for scroll in range(3):
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await asyncio.sleep(2)
            
            # Extract post data
            logger.debug(f"[linkedin] Extracting posts from activity feed...")
            posts_data = await page.evaluate("""
                (maxPosts) => {
                    const posts = [];
                    
                    // LinkedIn activity posts
                    const postElements = document.querySelectorAll('.profile-creator-shared-feed-update__container, .feed-shared-update-v2');
                    
                    for (const postEl of postElements) {
                        if (posts.length >= maxPosts) break;
                        
                        try {
                            const post = {
                                text_content: '',
                                date: null,
                                post_url: null,
                                reactions: null,
                                post_type: 'post'
                            };
                            
                            // Extract text content
                            const textSelectors = [
                                '.feed-shared-update-v2__description',
                                '.feed-shared-text',
                                '.break-words'
                            ];
                            
                            for (const selector of textSelectors) {
                                const textEl = postEl.querySelector(selector);
                                if (textEl) {
                                    const text = textEl.textContent?.trim();
                                    if (text && text.length > post.text_content.length) {
                                        post.text_content = text;
                                    }
                                }
                            }
                            
                            // Extract post URL
                            const linkEl = postEl.querySelector('a[href*="/posts/"], a[href*="/activity-"]');
                            if (linkEl) {
                                post.post_url = linkEl.href.split('?')[0];
                            }
                            
                            // Extract date
                            const timeEl = postEl.querySelector('.feed-shared-actor__sub-description time, .visually-hidden time');
                            if (timeEl) {
                                post.date = timeEl.textContent?.trim();
                            }
                            
                            // Extract reactions
                            const reactionEl = postEl.querySelector('.social-details-social-counts__reactions-count');
                            if (reactionEl) {
                                const text = reactionEl.textContent?.trim();
                                const match = text?.match(/(\\d+[,\\d]*)/);
                                if (match) {
                                    post.reactions = parseInt(match[1].replace(/,/g, ''));
                                }
                            }
                            
                            // Determine post type
                            if (postEl.querySelector('[data-test-article]')) {
                                post.post_type = 'article';
                            } else if (postEl.querySelector('.feed-shared-reshare')) {
                                post.post_type = 'share';
                            }
                            
                            // Only add if we have meaningful content
                            if (post.text_content || post.post_url) {
                                posts.push(post);
                            }
                            
                        } catch (err) {
                            console.error('Error parsing post:', err);
                        }
                    }
                    
                    return posts;
                }
            """, max_posts)
            
            logger.info(f"[linkedin] Extracted {len(posts_data)} activity posts")
            posts = posts_data[:max_posts]
            
        except Exception as e:
            logger.error(f"[linkedin] Error scraping posts: {e}")
        
        return posts
    
    # =========================================================================
    # UTILITY METHODS
    # =========================================================================
    
    @staticmethod
    def extract_hashtags(text: str) -> List[str]:
        """Extract hashtags from text."""
        if not text:
            return []
        return re.findall(r'#(\w+)', text)
    
    @staticmethod
    def extract_mentions(text: str) -> List[str]:
        """Extract mentions from text."""
        if not text:
            return []
        return re.findall(r'@([a-zA-Z0-9._]+)', text)
    
    def summarize_posts(self, posts: List[Dict]) -> Dict:
        """
        Generate summary statistics for collected posts.
        
        Args:
            posts: List of post dictionaries
        
        Returns:
            Dictionary with summary stats
        """
        if not posts:
            return {
                "total_posts": 0,
                "date_range": None,
                "total_hashtags": 0,
                "total_mentions": 0
            }
        
        total_hashtags = 0
        total_mentions = 0
        dates = []
        
        for post in posts:
            # Count hashtags
            if 'hashtags' in post:
                total_hashtags += len(post['hashtags'])
            
            # Count mentions
            if 'mentions' in post:
                total_mentions += len(post['mentions'])
            
            # Collect dates
            if post.get('date'):
                dates.append(post['date'])
        
        return {
            "total_posts": len(posts),
            "date_range": {
                "earliest": min(dates) if dates else None,
                "latest": max(dates) if dates else None
            },
            "total_hashtags": total_hashtags,
            "total_mentions": total_mentions
        }
