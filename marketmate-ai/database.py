import sqlite3
from pathlib import Path
import pymysql
from pymysql.cursors import DictCursor
from config import Config

ACTIVE_BACKEND = "mysql"
LAST_MYSQL_ERROR = None


def _get_mysql_connection(include_db=True):
    kwargs = dict(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        charset="utf8mb4",
        cursorclass=DictCursor,
        autocommit=False,
        connect_timeout=4,
    )
    if include_db:
        kwargs["database"] = Config.MYSQL_DATABASE
    return pymysql.connect(**kwargs)


def _get_sqlite_connection():
    Path(Config.SQLITE_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(Config.SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_database():
    """Initialize MySQL schema (or clearly report and fall back to local SQLite dev DB if MySQL is not running)."""
    global ACTIVE_BACKEND, LAST_MYSQL_ERROR

    if Config.DB_BACKEND == "mysql":
        try:
            root_conn = _get_mysql_connection(include_db=False)
            with root_conn.cursor() as cur:
                cur.execute(
                    f"CREATE DATABASE IF NOT EXISTS `{Config.MYSQL_DATABASE}` "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
            root_conn.commit()
            root_conn.close()

            conn = _get_mysql_connection(include_db=True)
            schema_sql = (Path(__file__).resolve().parent / "database" / "schema.sql").read_text(encoding="utf-8")
            with conn.cursor() as cur:
                for stmt in schema_sql.split(";"):
                    clean = stmt.strip()
                    if not clean or clean.upper().startswith("CREATE DATABASE") or clean.upper().startswith("USE "):
                        continue
                    cur.execute(clean)
            conn.commit()
            conn.close()
            ACTIVE_BACKEND = "mysql"
            LAST_MYSQL_ERROR = None
            return
        except Exception as exc:
            LAST_MYSQL_ERROR = str(exc)

    # Local SQLite fallback when MySQL is unavailable on the host machine
    ACTIVE_BACKEND = "sqlite"
    conn = _get_sqlite_connection()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            email_notifications INTEGER NOT NULL DEFAULT 1,
            weekly_digest INTEGER NOT NULL DEFAULT 1,
            default_language TEXT NOT NULL DEFAULT 'English',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS business_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL UNIQUE,
            business_name TEXT NOT NULL,
            business_category TEXT NOT NULL,
            business_description TEXT NOT NULL,
            location TEXT NOT NULL,
            contact_email TEXT DEFAULT '',
            contact_phone TEXT DEFAULT '',
            website_url TEXT DEFAULT '',
            target_audience TEXT NOT NULL,
            instagram_url TEXT DEFAULT '',
            facebook_url TEXT DEFAULT '',
            whatsapp_number TEXT DEFAULT '',
            linkedin_url TEXT DEFAULT '',
            logo_path TEXT DEFAULT '',
            monthly_budget REAL DEFAULT 5000.00,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            business_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'General',
            price REAL NOT NULL DEFAULT 0.00,
            description TEXT NOT NULL,
            target_audience TEXT NOT NULL DEFAULT 'Local customers',
            image_path TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (business_id) REFERENCES business_profiles(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS generated_content (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            business_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            platform TEXT NOT NULL,
            content_type TEXT NOT NULL,
            objective TEXT NOT NULL,
            language TEXT NOT NULL DEFAULT 'English',
            tone TEXT NOT NULL,
            headline TEXT NOT NULL,
            caption TEXT NOT NULL,
            promotional_description TEXT NOT NULL,
            ad_copy TEXT NOT NULL,
            hashtags TEXT NOT NULL,
            cta TEXT NOT NULL,
            festival_angle TEXT DEFAULT '',
            source_model TEXT NOT NULL DEFAULT 'gemini-2.5-flash',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (business_id) REFERENCES business_profiles(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS marketing_campaigns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            business_id INTEGER NOT NULL,
            campaign_name TEXT NOT NULL,
            product_name TEXT NOT NULL,
            product_price REAL DEFAULT 0.00,
            objective TEXT NOT NULL,
            target_audience TEXT NOT NULL,
            channels TEXT NOT NULL,
            strategy TEXT NOT NULL,
            promotional_ideas TEXT NOT NULL,
            budget REAL NOT NULL DEFAULT 0.00,
            duration_days INTEGER NOT NULL DEFAULT 14,
            expected_kpis TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Planned',
            data_source TEXT NOT NULL DEFAULT 'User Created',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (business_id) REFERENCES business_profiles(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS customer_segments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            business_id INTEGER NOT NULL,
            segment_name TEXT NOT NULL,
            segment_type TEXT NOT NULL,
            interests TEXT NOT NULL,
            buying_behaviour TEXT NOT NULL,
            customer_needs TEXT NOT NULL,
            recommended_channels TEXT NOT NULL,
            marketing_strategy TEXT NOT NULL,
            estimated_share INTEGER NOT NULL DEFAULT 25,
            source_type TEXT NOT NULL DEFAULT 'AI Generated',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (business_id) REFERENCES business_profiles(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS customer_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            business_id INTEGER NOT NULL,
            customer_label TEXT NOT NULL,
            age_group TEXT NOT NULL,
            occupation_group TEXT NOT NULL,
            location_area TEXT DEFAULT '',
            avg_spend REAL DEFAULT 0.00,
            purchase_frequency TEXT DEFAULT 'Monthly',
            preferred_channel TEXT DEFAULT 'Instagram',
            interests TEXT DEFAULT '',
            data_origin TEXT NOT NULL DEFAULT 'Manual Entry',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (business_id) REFERENCES business_profiles(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS promotional_offers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            business_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            offer_type TEXT NOT NULL,
            offer_title TEXT NOT NULL,
            discount_value TEXT NOT NULL,
            description TEXT NOT NULL,
            target_audience TEXT NOT NULL,
            validity_period TEXT NOT NULL,
            marketing_objective TEXT NOT NULL,
            recommendation_reason TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (business_id) REFERENCES business_profiles(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS campaign_performance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            business_id INTEGER NOT NULL,
            campaign_id INTEGER DEFAULT NULL,
            campaign_name TEXT NOT NULL,
            report_month TEXT NOT NULL,
            platform TEXT NOT NULL,
            reach INTEGER NOT NULL DEFAULT 0,
            impressions INTEGER NOT NULL DEFAULT 0,
            clicks INTEGER NOT NULL DEFAULT 0,
            leads INTEGER NOT NULL DEFAULT 0,
            conversions INTEGER NOT NULL DEFAULT 0,
            spend REAL NOT NULL DEFAULT 0.00,
            revenue REAL NOT NULL DEFAULT 0.00,
            data_label TEXT NOT NULL DEFAULT 'Manual Entry',
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (business_id) REFERENCES business_profiles(id) ON DELETE CASCADE,
            FOREIGN KEY (campaign_id) REFERENCES marketing_campaigns(id) ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS ai_recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            business_id INTEGER NOT NULL,
            performance_summary TEXT NOT NULL,
            successful_campaigns TEXT NOT NULL,
            poor_campaigns TEXT NOT NULL,
            identified_issues TEXT NOT NULL,
            audience_recommendations TEXT NOT NULL,
            content_recommendations TEXT NOT NULL,
            platform_recommendations TEXT NOT NULL,
            budget_adjustments TEXT NOT NULL,
            strategy_improvements TEXT NOT NULL,
            future_opportunities TEXT NOT NULL,
            analyzed_campaigns_count INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (business_id) REFERENCES business_profiles(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'info',
            is_read INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        """
    )
    conn.commit()
    # Safe migration for existing local SQLite databases
    cols = [r[1] for r in conn.execute("PRAGMA table_info(products)").fetchall()]
    if "image_path" not in cols:
        conn.execute("ALTER TABLE products ADD COLUMN image_path TEXT DEFAULT ''")
        conn.commit()
    conn.close()


def _adapt_sql(sql):
    if ACTIVE_BACKEND == "sqlite":
        return sql.replace("%s", "?")
    return sql


def query_all(sql, params=()):
    adapted = _adapt_sql(sql)
    if ACTIVE_BACKEND == "mysql":
        conn = _get_mysql_connection(include_db=True)
        try:
            with conn.cursor() as cur:
                cur.execute(adapted, params)
                return list(cur.fetchall())
        finally:
            conn.close()
    conn = _get_sqlite_connection()
    try:
        rows = conn.execute(adapted, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def query_one(sql, params=()):
    adapted = _adapt_sql(sql)
    if ACTIVE_BACKEND == "mysql":
        conn = _get_mysql_connection(include_db=True)
        try:
            with conn.cursor() as cur:
                cur.execute(adapted, params)
                return cur.fetchone()
        finally:
            conn.close()
    conn = _get_sqlite_connection()
    try:
        row = conn.execute(adapted, params).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def execute_write(sql, params=()):
    adapted = _adapt_sql(sql)
    if ACTIVE_BACKEND == "mysql":
        conn = _get_mysql_connection(include_db=True)
        try:
            with conn.cursor() as cur:
                cur.execute(adapted, params)
                last_id = cur.lastrowid
            conn.commit()
            return last_id
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    conn = _get_sqlite_connection()
    try:
        cur = conn.execute(adapted, params)
        conn.commit()
        return cur.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_db_status():
    return {
        "active_backend": ACTIVE_BACKEND,
        "configured_backend": Config.DB_BACKEND,
        "mysql_host": Config.MYSQL_HOST,
        "mysql_database": Config.MYSQL_DATABASE,
        "last_mysql_error": LAST_MYSQL_ERROR,
    }
