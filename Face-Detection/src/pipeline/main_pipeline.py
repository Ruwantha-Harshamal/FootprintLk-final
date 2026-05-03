"""
main_pipeline.py

Main orchestration script for OSINT face recognition pipeline
RAM-only processing: scrape → detect → embed → save to DB + FAISS → auto-deduplicate
"""

import os
import warnings

# Suppress TensorFlow warnings before any imports
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
warnings.filterwarnings('ignore', category=UserWarning, module='tensorflow')

import argparse
import logging
import sys
from urllib.parse import urlparse
from collections import defaultdict

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.core.database_manager import DatabaseManager
from src.core.face_processor import FaceProcessor
from src.core.faiss_manager import FAISSManager
from src.scraper.scraper import WebScraper
from src.core.face_clustering import auto_cluster
from config import settings as config

logger = logging.getLogger(__name__)


def extract_domain_name(url: str) -> str:
    """Extract clean domain name from URL"""
    parsed = urlparse(url)
    domain = parsed.netloc or parsed.path
    # Remove www. prefix
    if domain.startswith('www.'):
        domain = domain[4:]
    return domain


def auto_deduplicate(db: DatabaseManager, db_path: str = None):
    """
    Automatically remove duplicate images, keeping best versions
    Integrated deduplication - runs after each scrape
    """
    if db_path is None:
        from config import settings as config
        db_path = config.SQLITE_DB_PATH
    
    logger.info("\n" + "="*70)
    logger.info("AUTO-DEDUPLICATION")
    logger.info("="*70)
    
    import sqlite3
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get all images with their IDs
    cursor.execute("""
        SELECT i.id, i.image_url, i.width, i.height, COUNT(f.id) as face_count
        FROM images i
        LEFT JOIN faces f ON i.id = f.image_id
        GROUP BY i.id
        ORDER BY i.image_url
    """)
    
    all_images = cursor.fetchall()
    
    # Group by base URL (without query parameters)
    base_url_groups = defaultdict(list)
    for img_id, url, width, height, face_count in all_images:
        base_url = url.split('?')[0]
        base_url_groups[base_url].append({
            'id': img_id,
            'url': url,
            'width': width,
            'height': height,
            'face_count': face_count
        })
    
    # Find duplicates to delete
    to_delete = []
    
    for base_url, variants in base_url_groups.items():
        if len(variants) == 1:
            continue
        
        # Multiple versions - choose the best one
        best = None
        
        # Check if it's a Gravatar avatar (prefer 144x144)
        if 'gravatar.com' in base_url or 's=' in variants[0]['url']:
            # Look for 144x144 version
            for variant in variants:
                if 's=144' in variant['url']:
                    best = variant
                    break
            
            # If no 144, take the largest
            if not best:
                best = max(variants, key=lambda x: x['width'] or 0)
        else:
            # For regular images, prefer:
            # 1. Images with faces
            # 2. Largest size
            variants_with_faces = [v for v in variants if v['face_count'] > 0]
            if variants_with_faces:
                best = max(variants_with_faces, key=lambda x: x['width'] or 0)
            else:
                best = max(variants, key=lambda x: x['width'] or 0)
        
        to_delete.extend([v for v in variants if v['id'] != best['id']])
    
    # Delete duplicates
    if to_delete:
        image_ids_to_delete = [img['id'] for img in to_delete]
        placeholders = ','.join(['?'] * len(image_ids_to_delete))
        
        cursor.execute(f"DELETE FROM images WHERE id IN ({placeholders})", image_ids_to_delete)
        conn.commit()
        
        logger.info(f"✓ Removed {len(image_ids_to_delete)} duplicate images")
    else:
        logger.info("✓ No duplicates found")
    
    conn.close()
    logger.info("="*70)


def process_website(
    website_url: str,
    db: DatabaseManager,
    faiss: FAISSManager,
    face_proc: FaceProcessor,
    scraper: WebScraper
):
    """
    Complete pipeline for single website
    
    1. Scrape image URLs
    2. Download images to RAM
    3. Detect faces + generate embeddings (RAM only)
    4. Save to database + FAISS
    5. Image destroyed (never touches disk!)
    """
    logger.info("="*70)
    logger.info("🚀 STARTING WEBSITE PROCESSING")
    logger.info("="*70)
    logger.info("🌐 Website URL: %s", website_url)
    
    try:
        # Insert website record
        logger.info("📝 Registering website in database...")
        domain_name = extract_domain_name(website_url)
        website_id = db.add_website(website_url)
        logger.info("✅ Website registered with ID: %d", website_id)
        
        # Scrape image URLs
        logger.info("🔍 Starting image URL extraction...")
        image_urls = scraper.scrape_image_urls(website_url)
        
        if not image_urls:
            logger.warning("⚠️  NO IMAGES FOUND")
            logger.warning("Possible reasons:")
            logger.warning("  • Website uses heavy JavaScript rendering")
            logger.warning("  • Images are behind authentication")
            logger.warning("  • Website blocks automated access")
            logger.warning("  • Scraper configuration needs adjustment")
            db.update_website_status(website_id, 'completed', 0, 0)
            return
        
        logger.info("✅ Found %d image URLs", len(image_urls))
        
        # SMART MERGE: Filter out existing images to avoid re-processing
        logger.info("🔍 Checking for duplicate images...")
        old_image_count = db.get_website_image_count(website_id)
        new_image_urls = db.filter_new_images(image_urls)
        
        logger.info("📊 IMAGE ANALYSIS:")
        logger.info("  • Total images found: %d", len(image_urls))
        logger.info("  • New images: %d", len(new_image_urls))
        logger.info("  • Existing images (skipped): %d", len(image_urls) - len(new_image_urls))
        logger.info("  • Previous scrape had: %d images", old_image_count)
        
        # Detect suspicious changes (possible website redesign or scraper issue)
        if old_image_count > 0 and len(image_urls) < old_image_count * 0.5:
            logger.warning("="*70)
            logger.warning("⚠️  ALERT: SIGNIFICANT IMAGE COUNT DROP DETECTED!")
            logger.warning("="*70)
            logger.warning("📉 Previous scrape: %d images", old_image_count)
            logger.warning("📉 Current scrape: %d images", len(image_urls))
            logger.warning("📉 Drop: %.1f%%", (1 - len(image_urls)/old_image_count) * 100)
            logger.warning("")
            logger.warning("Possible causes:")
            logger.warning("  • Website redesign/restructure")
            logger.warning("  • Scraper configuration issue")
            logger.warning("  • Website blocking automated access")
            logger.warning("  • Temporary website issue")
            logger.warning("="*70)
        
        if not new_image_urls:
            logger.info("="*70)
            logger.info("✅ NO NEW IMAGES TO PROCESS")
            logger.info("="*70)
            logger.info("All images from this website are already in the database")
            db.update_website_timestamp(website_id)
            db.update_website_status(website_id, 'completed', len(image_urls), 0)
            return
        
        logger.info("="*70)
        logger.info("🔄 PROCESSING %d NEW IMAGES", len(new_image_urls))
        logger.info("="*70)
        
        total_faces = 0
        images_with_faces = 0
        failed_downloads = 0
        
        # Process each NEW image only
        for i, image_url in enumerate(new_image_urls, 1):
            logger.info("")
            logger.info("─" * 70)
            logger.info("📷 Image [%d/%d]", i, len(new_image_urls))
            logger.info("🔗 URL: %s", image_url)
            
            try:
                # Download image to RAM
                logger.info("⬇️  Downloading image...")
                image_bytes, width, height = scraper.download_image(image_url, website_url)
                
                if not image_bytes:
                    logger.warning("❌ Download failed - skipping")
                    failed_downloads += 1
                    continue
                
                logger.info("✅ Downloaded: %dx%d pixels, %d bytes", width, height, len(image_bytes))
                
                # Insert image record
                logger.info("💾 Saving image metadata to database...")
                image_id = db.insert_image(website_id, image_url, width, height)
                logger.info("✅ Image saved with ID: %d", image_id)
                
                # Process faces (completely in RAM!)
                logger.info("🔍 Detecting faces...")
                face_results = face_proc.process_image_bytes(image_bytes, image_url)
                
                # image_bytes is automatically garbage collected here - never saved to disk!
                
                if not face_results:
                    logger.info("ℹ️  No faces detected in this image")
                    continue
                
                images_with_faces += 1
                logger.info("✅ Found %d face(s)!", len(face_results))
                
                # Save each face to database + FAISS
                for face_idx, (bbox, confidence, thumbnail_bytes, embedding) in enumerate(face_results, 1):
                    logger.info("  💾 Saving face %d/%d (confidence: %.2f)...", face_idx, len(face_results), confidence)
                    
                    # Save to database (atomic transaction)
                    face_id = db.insert_face_complete(
                        image_id=image_id,
                        bbox=bbox,
                        confidence=confidence,
                        thumbnail_bytes=thumbnail_bytes,
                        embedding=embedding
                    )
                    
                    # Add to FAISS index
                    faiss.add_embedding(face_id, embedding)
                    logger.info("  ✅ Face saved with ID: %d", face_id)
                    
                    total_faces += 1
                    
            except Exception as e:
                logger.error("❌ Error processing image: %s", str(e))
                logger.exception("Full traceback:")
                continue
        
        # Update website timestamp (mark as freshly scraped)
        logger.info("")
        logger.info("="*70)
        logger.info("✅ PROCESSING COMPLETE")
        logger.info("="*70)
        logger.info("📊 FINAL SUMMARY:")
        logger.info("  • New images processed: %d", len(new_image_urls))
        logger.info("  • Images with faces: %d", images_with_faces)
        logger.info("  • Total faces detected: %d", total_faces)
        logger.info("  • Failed downloads: %d", failed_downloads)
        
        db.update_website_timestamp(website_id)
        
        # Update website status
        total_images_count = db.get_website_image_count(website_id)
        db.update_website_status(website_id, 'completed', total_images_count, total_faces)
        
        logger.info("  • Total images in database: %d", total_images_count)
        
        # Save FAISS index
        logger.info("💾 Saving FAISS index...")
        faiss.save_index()
        logger.info("✅ FAISS index saved")
        
        logger.info("="*70)
        logger.info("🎉 SUCCESS: %d faces from %d images", total_faces, images_with_faces)
        logger.info("="*70)
        
    except Exception as e:
        logger.error("="*70)
        logger.error("❌ WEBSITE PROCESSING FAILED")
        logger.error("="*70)
        logger.error("🌐 URL: %s", website_url)
        logger.error("❌ Error: %s", str(e))
        logger.exception("Full traceback:")
        logger.error("="*70)
        
        # Update website status to failed
        try:
            db.update_website_status(website_id, 'failed', 0, 0)
        except:
            pass
    
    # Auto-deduplicate (keep only unique images)
    auto_deduplicate(db, config.SQLITE_DB_PATH)
    
    # Auto-cluster faces (group similar faces)
    if total_faces > 0:
        logger.info("\nRunning auto-clustering...")
        try:
            num_clusters = auto_cluster(db, threshold=config.FACE_MATCH_THRESHOLD, min_samples=2)
            logger.info(f"✓ Created {num_clusters} face clusters")
        except Exception as e:
            logger.error(f"Clustering failed: {e}", exc_info=True)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="OSINT Face Recognition Pipeline - RAM-only processing"
    )
    parser.add_argument(
        '--url',
        required=True,
        help='Website URL to scrape'
    )
    parser.add_argument(
        '--db-type',
        choices=['sqlite', 'postgresql'],
        default=config.DB_TYPE,
        help='Database type (default: from config)'
    )
    parser.add_argument(
        '--headless',
        action='store_true',
        default=config.HEADLESS_BROWSER,
        help='Run browser in headless mode'
    )
    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default=config.LOG_LEVEL,
        help='Logging level'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format=config.LOG_FORMAT
    )
    
    logger.info("\n" + "="*70)
    logger.info("OSINT FACE RECOGNITION PIPELINE")
    logger.info("="*70)
    logger.info(f"Target URL: {args.url}")
    logger.info(f"Database: {args.db_type}")
    logger.info(f"Headless: {args.headless}")
    logger.info("="*70 + "\n")
    
    # Initialize components
    logger.info("Initializing components...")
    db = DatabaseManager(db_type=args.db_type)
    
    faiss_mgr = FAISSManager()
    face_processor = FaceProcessor()
    web_scraper = WebScraper(headless=args.headless)
    
    logger.info("✓ All components ready\n")
    
    try:
        # Process website
        process_website(
            args.url,
            db,
            faiss_mgr,
            face_processor,
            web_scraper
        )
        
        # Auto-deduplicate
        logger.info("\nRunning auto-deduplication...")
        auto_deduplicate(db, config.SQLITE_DB_PATH)
        
        # Show statistics
        stats = db.get_statistics()
        logger.info("\n" + "="*70)
        logger.info("FINAL STATISTICS")
        logger.info("="*70)
        for key, value in stats.items():
            logger.info(f"{key}: {value}")
        logger.info("="*70)
        
    except KeyboardInterrupt:
        logger.warning("\n\nInterrupted by user")
    except Exception as e:
        logger.error(f"\n\nPipeline failed: {e}", exc_info=True)
    finally:
        db.close()
        logger.info("\n✓ Pipeline complete")


if __name__ == '__main__':
    main()
