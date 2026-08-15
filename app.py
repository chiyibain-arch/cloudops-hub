from flask import Flask, jsonify, render_template, request
import psycopg2
from psycopg2.extras import RealDictCursor


app = Flask(__name__)


# ---------------------------------------------------------
# DATABASE CONNECTION
# ---------------------------------------------------------

def get_db_connection():
    return psycopg2.connect(
        host="localhost",
        database="cloudops",
        user="cloudops_app",
        password="Grace@123.com",
        port="5432"
    )


# ---------------------------------------------------------
# USER INTERFACE
# ---------------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# ---------------------------------------------------------
# APPLICATION HEALTH
# ---------------------------------------------------------

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "application": "CloudOps Hub",
        "status": "healthy",
        "environment": "local"
    })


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
        })

    except Exception as error:

        return jsonify({
            "database": "PostgreSQL",
            "status": "failed",
            "error": str(error)
        }), 500

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ---------------------------------------------------------
# SERVICES
# GET = READ SERVICES
# POST = CREATE SERVICE
# ---------------------------------------------------------

@app.route("/api/services", methods=["GET", "POST"])
def services():

    if request.method == "GET":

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

            rows = cursor.fetchall()

            return jsonify(rows)

        except Exception as error:

            return jsonify({
                "error": str(error)
            }), 500

        finally:

            if cursor:
                cursor.close()

            if conn:
                conn.close()

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Request body must contain JSON."
        }), 400

    service_name = data.get("service_name")
    environment = data.get("environment")
    status = data.get("status")

    if not service_name or not environment or not status:
        return jsonify({
            "error": "service_name, environment and status are required."
        }), 400

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            INSERT INTO services
                (service_name, environment, status)
            VALUES
                (%s, %s, %s)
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


# ---------------------------------------------------------
# APPLICATIONS
# GET = READ APPLICATIONS
# POST = REGISTER APPLICATION
# ---------------------------------------------------------

@app.route("/api/applications", methods=["GET", "POST"])
def applications():

    if request.method == "GET":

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

            rows = cursor.fetchall()

            return jsonify(rows)

        except Exception as error:

            return jsonify({
                "error": str(error)
            }), 500

        finally:

            if cursor:
                cursor.close()

            if conn:
                conn.close()

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Request body must contain JSON."
        }), 400

    application_name = data.get("application_name")
    owner = data.get("owner")
    environment = data.get("environment")
    status = data.get("status")
    repository_url = data.get("repository_url")

    if not application_name or not owner or not environment or not status:
        return jsonify({
            "error":
            "application_name, owner, environment and status are required."
        }), 400

    conn = None
    cursor = None

    try:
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
            VALUES
                (%s, %s, %s, %s, %s)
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


# ---------------------------------------------------------
# ENVIRONMENTS
# GET = READ ENVIRONMENTS
# POST = CREATE ENVIRONMENT
# ---------------------------------------------------------

@app.route("/api/environments", methods=["GET", "POST"])
def environments():

    if request.method == "GET":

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

            rows = cursor.fetchall()

            return jsonify(rows)

        except Exception as error:

            return jsonify({
                "error": str(error)
            }), 500

        finally:

            if cursor:
                cursor.close()

            if conn:
                conn.close()

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Request body must contain JSON."
        }), 400

    environment_name = data.get("environment_name")
    cloud_provider = data.get("cloud_provider")
    region = data.get("region")
    status = data.get("status")

    if not environment_name or not cloud_provider or not status:
        return jsonify({
            "error":
            "environment_name, cloud_provider and status are required."
        }), 400

    conn = None
    cursor = None

    try:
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
            VALUES
                (%s, %s, %s, %s)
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


# ---------------------------------------------------------
# DEPLOYMENTS
# GET = READ DEPLOYMENTS
# POST = RECORD A REAL DEPLOYMENT
# ---------------------------------------------------------

@app.route("/api/deployments", methods=["GET", "POST"])
def deployments():

    if request.method == "GET":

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
                ORDER BY d.deployed_at DESC;
            """)

            rows = cursor.fetchall()

            return jsonify(rows)

        except Exception as error:

            return jsonify({
                "error": str(error)
            }), 500

        finally:

            if cursor:
                cursor.close()

            if conn:
                conn.close()

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Request body must contain JSON."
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
            "error":
            "application_id, version, environment, status "
            "and deployed_by are required."
        }), 400

    conn = None
    cursor = None

    try:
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
            VALUES
                (%s, %s, %s, %s, %s)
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


# ---------------------------------------------------------
# INCIDENTS
# GET = READ INCIDENTS
# POST = CREATE INCIDENT
# ---------------------------------------------------------

@app.route("/api/incidents", methods=["GET", "POST"])
def incidents():

    if request.method == "GET":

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
                ORDER BY i.created_at DESC;
            """)

            rows = cursor.fetchall()

            return jsonify(rows)

        except Exception as error:

            return jsonify({
                "error": str(error)
            }), 500

        finally:

            if cursor:
                cursor.close()

            if conn:
                conn.close()

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Request body must contain JSON."
        }), 400

    application_id = data.get("application_id")
    title = data.get("title")
    severity = data.get("severity")
    status = data.get("status")
    description = data.get("description")

    if not title or not severity or not status:
        return jsonify({
            "error": "title, severity and status are required."
        }), 400

    conn = None
    cursor = None

    try:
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
            VALUES
                (%s, %s, %s, %s, %s)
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
# REAL DASHBOARD SUMMARY
# COUNTS ARE CALCULATED FROM POSTGRESQL
# ---------------------------------------------------------

@app.route("/api/dashboard", methods=["GET"])
def dashboard():

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("SELECT COUNT(*) AS count FROM applications;")
        applications_count = cursor.fetchone()["count"]

        cursor.execute("SELECT COUNT(*) AS count FROM services;")
        services_count = cursor.fetchone()["count"]

        cursor.execute("SELECT COUNT(*) AS count FROM deployments;")
        deployments_count = cursor.fetchone()["count"]

        cursor.execute("""
            SELECT COUNT(*) AS count
            FROM incidents
            WHERE LOWER(status) <> 'resolved';
        """)
        open_incidents = cursor.fetchone()["count"]

        cursor.execute("SELECT COUNT(*) AS count FROM environments;")
        environments_count = cursor.fetchone()["count"]

        return jsonify({
            "applications": applications_count,
            "services": services_count,
            "deployments": deployments_count,
            "open_incidents": open_incidents,
            "environments": environments_count,
            "database": "connected"
        })

    except Exception as error:

        return jsonify({
            "error": str(error)
        }), 500

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ---------------------------------------------------------
# START FLASK
# ---------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
