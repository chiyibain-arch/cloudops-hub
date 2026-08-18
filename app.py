from flask import Flask, jsonify, render_template, request
import os

import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv


# ---------------------------------------------------------
# LOAD ENVIRONMENT VARIABLES
# ---------------------------------------------------------

load_dotenv()


# ---------------------------------------------------------
# FLASK APPLICATION
# ---------------------------------------------------------

app = Flask(__name__)


# ---------------------------------------------------------
# DATABASE CONNECTION
# ---------------------------------------------------------

def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME", "cloudops"),
        user=os.getenv("DB_USER", "cloudops_app"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT", "5432")
    )


# ---------------------------------------------------------
# USER INTERFACE
# ---------------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# ---------------------------------------------------------
# API HEALTH
# ---------------------------------------------------------

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "application": "CloudOps Hub",
        "service": "Flask API",
        "status": "healthy"
    }), 200


# ---------------------------------------------------------
# DATABASE HEALTH
# ---------------------------------------------------------

@app.route("/api/database", methods=["GET"])
def database_health():
    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT version();")
        version = cursor.fetchone()

        return jsonify({
            "database": "PostgreSQL",
            "status": "connected",
            "version": version[0]
        }), 200

    except Exception as error:
        return jsonify({
            "database": "PostgreSQL",
            "status": "disconnected",
            "error": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


# =========================================================
# APPLICATIONS
# =========================================================

@app.route("/api/applications", methods=["GET"])
def get_applications():
    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            SELECT
                id,
                application_name,
                owner,
                environment,
                status,
                repository_url,
                created_at
            FROM applications
            ORDER BY id;
        """)

        applications = cursor.fetchall()

        return jsonify(applications), 200

    except Exception as error:
        return jsonify({
            "error": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


@app.route("/api/applications", methods=["POST"])
def create_application():
    conn = None
    cursor = None

    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "error": "JSON request body is required"
            }), 400

        application_name = data.get("application_name")
        owner = data.get("owner")
        environment = data.get("environment")
        status = data.get("status")
        repository_url = data.get("repository_url")

        if not application_name or not owner or not environment or not status:
            return jsonify({
                "error": (
                    "application_name, owner, environment "
                    "and status are required"
                )
            }), 400

        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            INSERT INTO applications
                (
                    application_name,
                    owner,
                    environment,
                    status,
                    repository_url
                )
            VALUES (%s, %s, %s, %s, %s)
            RETURNING
                id,
                application_name,
                owner,
                environment,
                status,
                repository_url,
                created_at;
        """, (
            application_name,
            owner,
            environment,
            status,
            repository_url
        ))

        application = cursor.fetchone()

        conn.commit()

        return jsonify(application), 201

    except Exception as error:
        if conn:
            conn.rollback()

        return jsonify({
            "error": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


# =========================================================
# SERVICES
# =========================================================

@app.route("/api/services", methods=["GET"])
def get_services():
    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            SELECT
                id,
                service_name,
                environment,
                status,
                created_at
            FROM services
            ORDER BY id;
        """)

        services = cursor.fetchall()

        return jsonify(services), 200

    except Exception as error:
        return jsonify({
            "error": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


@app.route("/api/services", methods=["POST"])
def create_service():
    conn = None
    cursor = None

    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "error": "JSON request body is required"
            }), 400

        service_name = data.get("service_name")
        environment = data.get("environment")
        status = data.get("status")

        if not service_name or not environment or not status:
            return jsonify({
                "error": (
                    "service_name, environment "
                    "and status are required"
                )
            }), 400

        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            INSERT INTO services
                (
                    service_name,
                    environment,
                    status
                )
            VALUES (%s, %s, %s)
            RETURNING
                id,
                service_name,
                environment,
                status,
                created_at;
        """, (
            service_name,
            environment,
            status
        ))

        service = cursor.fetchone()

        conn.commit()

        return jsonify(service), 201

    except Exception as error:
        if conn:
            conn.rollback()

        return jsonify({
            "error": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


# =========================================================
# ENVIRONMENTS
# =========================================================

@app.route("/api/environments", methods=["GET"])
def get_environments():
    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            SELECT
                id,
                environment_name,
                cloud_provider,
                region,
                status,
                created_at
            FROM environments
            ORDER BY id;
        """)

        environments = cursor.fetchall()

        return jsonify(environments), 200

    except Exception as error:
        return jsonify({
            "error": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


@app.route("/api/environments", methods=["POST"])
def create_environment():
    conn = None
    cursor = None

    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "error": "JSON request body is required"
            }), 400

        environment_name = data.get("environment_name")
        cloud_provider = data.get("cloud_provider")
        region = data.get("region")
        status = data.get("status")

        if not environment_name or not cloud_provider or not status:
            return jsonify({
                "error": (
                    "environment_name, cloud_provider "
                    "and status are required"
                )
            }), 400

        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            INSERT INTO environments
                (
                    environment_name,
                    cloud_provider,
                    region,
                    status
                )
            VALUES (%s, %s, %s, %s)
            RETURNING
                id,
                environment_name,
                cloud_provider,
                region,
                status,
                created_at;
        """, (
            environment_name,
            cloud_provider,
            region,
            status
        ))

        environment = cursor.fetchone()

        conn.commit()

        return jsonify(environment), 201

    except Exception as error:
        if conn:
            conn.rollback()

        return jsonify({
            "error": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


# =========================================================
# DEPLOYMENTS
# =========================================================

@app.route("/api/deployments", methods=["GET"])
def get_deployments():
    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            SELECT
                d.id,
                d.application_id,
                a.application_name,
                d.version,
                d.environment,
                d.status,
                d.deployed_by,
                d.deployed_at
            FROM deployments d
            JOIN applications a
                ON d.application_id = a.id
            ORDER BY d.id;
        """)

        deployments = cursor.fetchall()

        return jsonify(deployments), 200

    except Exception as error:
        return jsonify({
            "error": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


@app.route("/api/deployments", methods=["POST"])
def create_deployment():
    conn = None
    cursor = None

    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "error": "JSON request body is required"
            }), 400

        application_id = data.get("application_id")
        version = data.get("version")
        environment = data.get("environment")
        status = data.get("status")
        deployed_by = data.get("deployed_by")

        if (
            not application_id
            or not version
            or not environment
            or not status
            or not deployed_by
        ):
            return jsonify({
                "error": (
                    "application_id, version, environment, "
                    "status and deployed_by are required"
                )
            }), 400

        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            INSERT INTO deployments
                (
                    application_id,
                    version,
                    environment,
                    status,
                    deployed_by
                )
            VALUES (%s, %s, %s, %s, %s)
            RETURNING
                id,
                application_id,
                version,
                environment,
                status,
                deployed_by,
                deployed_at;
        """, (
            application_id,
            version,
            environment,
            status,
            deployed_by
        ))

        deployment = cursor.fetchone()

        conn.commit()

        return jsonify(deployment), 201

    except Exception as error:
        if conn:
            conn.rollback()

        return jsonify({
            "error": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


# =========================================================
# INCIDENTS
# =========================================================

@app.route("/api/incidents", methods=["GET"])
def get_incidents():
    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            SELECT
                i.id,
                i.application_id,
                a.application_name,
                i.title,
                i.severity,
                i.status,
                i.description,
                i.created_at,
                i.resolved_at
            FROM incidents i
            LEFT JOIN applications a
                ON i.application_id = a.id
            ORDER BY i.id;
        """)

        incidents = cursor.fetchall()

        return jsonify(incidents), 200

    except Exception as error:
        return jsonify({
            "error": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


@app.route("/api/incidents", methods=["POST"])
def create_incident():
    conn = None
    cursor = None

    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "error": "JSON request body is required"
            }), 400

        application_id = data.get("application_id")
        title = data.get("title")
        severity = data.get("severity")
        status = data.get("status")
        description = data.get("description")

        if not title or not severity or not status:
            return jsonify({
                "error": "title, severity and status are required"
            }), 400

        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            INSERT INTO incidents
                (
                    application_id,
                    title,
                    severity,
                    status,
                    description
                )
            VALUES (%s, %s, %s, %s, %s)
            RETURNING
                id,
                application_id,
                title,
                severity,
                status,
                description,
                created_at,
                resolved_at;
        """, (
            application_id,
            title,
            severity,
            status,
            description
        ))

        incident = cursor.fetchone()

        conn.commit()

        return jsonify(incident), 201

    except Exception as error:
        if conn:
            conn.rollback()

        return jsonify({
            "error": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ---------------------------------------------------------
# START APPLICATION SERVER
# ---------------------------------------------------------

if __name__ == "__main__":
    app.run(
        host=os.getenv("APP_HOST", "127.0.0.1"),
        port=int(os.getenv("APP_PORT", "5000")),
        debug=False
    )
